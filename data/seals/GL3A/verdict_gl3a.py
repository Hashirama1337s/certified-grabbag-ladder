"""BAR-GL3A verdict.  usage: verdict_gl3a.py RUN_DIR      |   verdict_gl3a.py --selftest

Re-checks every CEILING certificate itself (qcert.check, two log engines), and reads the FLOOR
certifier outputs that run_gl3a.sh wrote into RUN_DIR (gl1 cert.py, seat B cert4.py), after checking
the sha256 of every scheme/certificate against the pins below.  Never trusts a log line.
No bare asserts; every comparison of bounds is in exact rationals.  Prints PASS/FAIL per item.
"""
import sys, os, json, hashlib, copy
from fractions import Fraction as Fr
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qcert                      # noqa: E402
import flint                      # noqa: E402
flint.ctx.cap = 10
flint.ctx.prec = 192

# ---------------- predictions (filled from DISCLOSED unsealed probes; see BAR-GL3A.md) -------------
PRED = None   # loaded from RUN_DIR/pred_gl3a.json in run()


def _strict_bool(v, name="gate"):
    """Real bool only (numpy bool coerced); a string/int/None gate raises (mirrors lab strict_bool.py)."""
    if isinstance(v, bool):
        return v
    if type(v).__module__ == "numpy" and type(v).__name__ in ("bool", "bool_", "bool8"):
        return bool(v)
    raise TypeError(f"gate {name}={v!r} is {type(v).__name__}, not bool")


def _raises(fn):
    try:
        fn()
    except TypeError:
        return True
    return False


def _jdefault(o):
    """json default for log lines: numpy bool -> bool; Fraction/Decimal -> exact str; anything else repr."""
    if type(o).__module__ == "numpy" and type(o).__name__ in ("bool", "bool_", "bool8"):
        return bool(o)
    if isinstance(o, (Fr, Decimal)):
        return str(o)
    return repr(o)
# PRED = {"U": {M: "0.xxxxxxxxxxxx"}, "L": {M: "0.xxxxxxxxxxxx"}, "Lsrc": {M: "file in RUN_DIR"},
#         "W": {M: "max width"}, "sha": {relpath: sha256}, "rebuild": {...}}


def F(s):
    return Fr(Decimal(s))


def log2phi_ball():
    five = flint.arb(5)
    return ((1 + five.sqrt()) / 2).log() / flint.arb(2).log()


def exact_bounds(ball):
    m, e = ball.mid().man_exp()
    r, re_ = ball.rad().man_exp()
    mid = Fr(int(m)) * Fr(2) ** int(e)
    rad = Fr(int(r)) * Fr(2) ** int(re_)
    return mid - rad, mid + rad


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tamper_suite(cert, tag):
    """each tampered copy must REJECT; raising rho must stay VALID.  Strict catches: the h and Q plants
    are far below what a float checker resolves at these margins (h - 1e-11 at qcert's binding point,
    Q +- 2^-20 at the binding node)."""
    out = {}
    v, info = qcert.check(cert)
    if v != "VALID":
        return {"base": False}
    s, c, x = info["argmax"]
    QB, HB = cert["QB"], cert["HB"]
    t = copy.deepcopy(cert); t["rho"] = str(Decimal(cert["rho"]) - Decimal("1e-12"))
    out["rho_minus_1e-12"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); t["h"][s][c] -= max(1, int(Fr(1 << HB, 10 ** 11)))
    out["h_at_argmax_minus_1e-11"] = qcert.check(t)[0] == "REJECT"
    for sign, nm in ((1, "plus"), (-1, "minus")):
        t = copy.deepcopy(cert); t["pa"][c] += sign * (1 << max(0, QB - 20))
        out[f"Q_at_argmax_{nm}_2^-20"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); t["pa"][0] = 0
    out["Q_zero"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); t["next"][0][1] = len(t["next"])
    out["graph_out_of_range"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); t["M"] = cert["M"] + 1
    out["read_as_M_plus_1"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); t["h"][0][0] = 0.5
    out["float_h"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); del t["pa"]
    out["missing_field"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(cert); t["rho"] = str(Decimal(cert["rho"]) + Decimal("1e-6"))
    out["rho_plus_1e-6_valid"] = qcert.check(t)[0] == "VALID"
    return out


def _load(path):
    with open(path) as f:
        j = json.load(f)
    if not isinstance(j, dict):
        raise ValueError("not a JSON object")
    return j


def _floor_value(j):
    """certified floor string from a gl1 cert.py or seat B cert4.py output, else None."""
    if "rate_lower_bits_12" in j:
        v = j["rate_lower_bits_12"]
    elif j.get("verdict") == "VALID":
        v = j.get("certified_lower")
    else:
        return None
    F(v)                                   # raises on "(negative)" or junk -> caller scores FAIL
    return v


def run(rd):
    global PRED
    res = {}
    ok_all = True

    def item(name, ok, **kw):
        nonlocal ok_all
        ok = _strict_bool(ok, name)        # a gate is a real bool, never a 'True'/'False' string
        res[name] = dict(ok=ok, **kw)
        ok_all = ok_all and ok
        print(("PASS " if ok else "FAIL ") + name + " " + json.dumps(kw, default=_jdefault), flush=True)

    def guarded(name, fn):
        try:
            fn()
        except Exception as e:                 # any crash scores FAIL for that item only
            item(name, False, error=f"{type(e).__name__}: {e}")

    try:
        PRED = _load(os.path.join(rd, "pred_gl3a.json"))
    except Exception as e:
        item("PRED", False, error=str(e))
        json.dump(dict(items=res, verdict="FAILED"), open(os.path.join(rd, "VERDICT.json"), "w"), indent=1)
        print("VERDICT FAILED")
        return 1
    U, L, LS = {}, {}, {}

    def pins():
        bad = [p for p, h in PRED["sha"].items() if not os.path.exists(os.path.join(rd, p)) or sha(os.path.join(rd, p)) != h]
        bad += [p for p, h in PRED["ext_sha"].items() if not os.path.exists(p) or sha(p) != h]
        item("PIN", not bad, mismatched=bad)
    guarded("PIN", pins)

    for M in sorted(PRED["U"], key=int):
        def ceil(M=M):
            cert = _load(os.path.join(rd, f"certs/ceil_M{M}.json"))
            v, info = qcert.check(cert)
            ok = v == "VALID" and int(cert["M"]) == int(M) and info.get("certified_upper") == PRED["U"][M] \
                and F(cert["rho"]) == F(PRED["U"][M])
            if ok:
                U[M] = F(PRED["U"][M])
            item(f"C{M}", ok, verdict=v, certified_upper=info.get("certified_upper"), predicted=PRED["U"][M],
                 engines=[info.get("rho_needed_arb"), info.get("rho_needed_iv")])
        guarded(f"C{M}", ceil)

    # floors: every source scored at its own predicted value; the row floor is the max
    for M in sorted(PRED["Lsrc"], key=int):
        def flo(M=M):
            vals = {}
            for src, want in PRED["Lsrc"][M].items():
                try:
                    j = _load(os.path.join(rd, src))
                    v = _floor_value(j)
                    if v is not None and "cert_sha256" in j:      # seat B cert4: instrument + scheme pins
                        if j.get("cert_sha256") != PRED["seatB_floor_cert_sha"] or j.get("scheme_sha256") != PRED["seatB_scheme_sha"]:
                            v = None
                except Exception:
                    v = None
                vals[src] = v
                item(f"F{M}:{src}", v is not None and F(v) == F(want), got=v, predicted=want)
                if v is not None:
                    LS[(M, src)] = F(v)
            good = [F(v) for v in vals.values() if v is not None]
            if good:
                L[M] = max(good)
            item(f"F{M}", bool(good) and max(good) == F(PRED["L"][M]), floor=PRED["L"][M])
        guarded(f"F{M}", flo)

    def pc():
        lo, hi = exact_bounds(log2phi_ball())
        ok = L["1"] <= lo and hi <= U["1"] and U["1"] - lo <= Fr(1, 10 ** 11) and hi - L["1"] <= Fr(1, 10 ** 8)
        item("PC", ok, L1=PRED["L"]["1"], U1=PRED["U"]["1"])
    guarded("PC", pc)

    # widths: each row against its scored floor; M = 2 twice (sealed gl1 floor = scored, seat B = descriptive)
    for M in sorted(PRED["W"], key=int):
        def wid(M=M):
            Lm = LS[(M, PRED["Wsrc"][M])]
            w = U[M] - Lm
            item(f"W{M}", Lm <= U[M] and w <= F(PRED["W"][M]), against=PRED["Wsrc"][M],
                 width_upper=qcert.ceil_str(w, 9), bar=PRED["W"][M])
        guarded(f"W{M}", wid)
    def w2b():
        w = U["2"] - LS[("2", PRED["W2_seatB_src"])]
        item("W2-seatB", w <= F(PRED["W2_seatB"]), against=PRED["W2_seatB_src"], width_upper=qcert.ceil_str(w, 9),
             bar=PRED["W2_seatB"], note="pre-stated 2e-5 target; seat-B floor refereed (REFEREE-SEATB-GL1), produced by cert5.py")
    guarded("W2-seatB", w2b)

    def order():
        ok = all(U[str(m + 1)] < L[str(m)] for m in range(1, 5))
        item("ORDER", ok, note="U_{M+1} < L_M for M = 1..4")
    guarded("ORDER", order)

    for M in ("2", "3"):
        def tam(M=M):
            t = tamper_suite(_load(os.path.join(rd, f"certs/ceil_M{M}.json")), M)
            t = {k: _strict_bool(v, k) for k, v in t.items()}
            item(f"N1_M{M}", all(t.values()) and len(t) == 10, **t)
        guarded(f"N1_M{M}", tam)

    for name in PRED["third"]:
        def third(name=name):
            txt = open(os.path.join(rd, name)).read()
            M = name.split("_M")[1].split(".")[0]
            rho_line = [l for l in txt.splitlines() if l.startswith("rho =")]
            ok = txt.startswith("VALID") and bool(rho_line) and F(rho_line[0].split("=")[1].strip()) == U.get(M, F(-1))
            item(f"N2_{name}", ok, head=txt[:100])
        guarded(f"N2_{name}", third)

    for name, bar in PRED["rebuild"].items():
        def reb(name=name, bar=bar):
            cert = _load(os.path.join(rd, name))
            v, info = qcert.check(cert)
            M = str(cert.get("M"))
            ok = v == "VALID" and F(cert["rho"]) <= F(bar) and F(cert["rho"]) >= L[M]
            item(f"N3_{name}", ok, verdict=v, rho=info.get("certified_upper"), bar=bar,
                 note="rebuilt ceiling must be valid, at most the bar, and >= the certified floor L_M")
        guarded(f"N3_{name}", reb)

    import null_r1
    for M in ("3", "4", "5"):
        def n4(M=M):
            j = _load(os.path.join(rd, f"null_M{M}_R1.json"))
            cf_lo, cf_hi = exact_bounds(null_r1.closed(int(M)))
            ep = j["exact_pi"]
            lo, hi = Fr(ep["rate_lo_exact"]), Fr(ep["rate_hi_exact"])
            ok = j.get("verdict") == "VALID" and ep.get("ok") is True and lo <= cf_lo and cf_hi <= hi \
                and hi - lo <= Fr(1, 10 ** 12) and F(j["certified_lower"]) <= lo
            item(f"N4_M{M}", ok, exact_pi=[ep.get("rate_lo"), ep.get("rate_hi")],
                 closed_form=str(Decimal(cf_lo.numerator) / Decimal(cf_lo.denominator))[:18],
                 poisson_floor=j.get("certified_lower"))
        guarded(f"N4_M{M}", n4)

    print("VERDICT", "HOLD" if ok_all else "FAILED")
    json.dump(dict(items=res, verdict="HOLD" if ok_all else "FAILED"), open(os.path.join(rd, "VERDICT.json"), "w"), indent=1)
    return 0 if ok_all else 1


# ------------------------------------------------ selftest ----------------------------------------
def _tiny_cert(M, k, p_rule, QB=24, HB=40, iters=4000):
    import numpy as np
    C = 1 << k
    nxt = [[(c << 1) & (C - 1), ((c << 1) | 1) & (C - 1)] for c in range(C)]
    pa = [max(1, min((1 << QB) - 1, int(round(p_rule(c) * (1 << QB))))) for c in range(C)]
    S = M + 1
    h = np.zeros((S, C))
    p = np.array(pa) / (1 << QB)
    for _ in range(iters):
        new = np.full((S, C), -np.inf)
        for s in range(S):
            for x in (0, 1):
                w1 = (s + x) / (M + 1)
                tot = np.zeros(C)
                for y, w in ((0, 1 - w1), (1, w1)):
                    if w <= 0:
                        continue
                    q = p if y else 1 - p
                    tot += w * (np.log2(w) - np.log2(q) + h[s + x - y][[e[y] for e in nxt]])
                new[s] = np.maximum(new[s], tot)
        h = 0.5 * h + 0.5 * (new - new[0, 0])
    cert = dict(M=M, QB=QB, HB=HB, next=nxt, pa=pa, h=[[int(round(v * (1 << HB))) for v in row] for row in h], rho="0")
    cert["rho"] = qcert.ceil_str(qcert.tight(cert), 12)
    return cert


def selftest():
    checks = {}
    lo, hi = exact_bounds(log2phi_ball())
    c1 = _tiny_cert(1, 3, lambda c: 0.5 if c & 1 == 0 else 0.3)
    v, info = qcert.check(c1)
    checks["tiny M=1 certificate VALID"] = v == "VALID"
    checks["tiny M=1 bound >= log2 phi (it must be: every valid ceiling is >= capacity)"] = F(c1["rho"]) >= hi
    checks["arb and iv engines agree"] = info.get("rho_needed_arb") == info.get("rho_needed_iv")
    t = copy.deepcopy(c1); t["rho"] = "0.69"
    checks["fake rho 0.69 < log2 phi REJECTED"] = qcert.check(t)[0] == "REJECT"
    t = copy.deepcopy(c1); t["rho"] = str(Decimal(c1["rho"]) - Decimal("1e-12"))
    checks["rho - 1e-12 REJECTED (tight)"] = qcert.check(t)[0] == "REJECT"
    tam = tamper_suite(c1, "1")
    checks["tamper suite on tiny cert"] = all(tam.values()) and len(tam) == 10
    for bad in ({}, {"M": 1}, dict(c1, pa=[0.5] * len(c1["pa"])), dict(c1, next=[[0]] * len(c1["next"])),
                dict(c1, QB=True), dict(c1, rho="abc"), dict(c1, h=c1["h"][:1]), "notadict"):
        try:
            r = qcert.check(bad)[0]
        except Exception as e:            # a crash is a FAIL of the instrument
            r = "CRASH " + type(e).__name__
        checks.setdefault("malformed -> REJECT (no crash)", True)
        checks["malformed -> REJECT (no crash)"] &= (r == "REJECT")
    c2 = _tiny_cert(2, 3, lambda c: 0.4)
    checks["tiny M=2 certificate VALID"] = qcert.check(c2)[0] == "VALID"
    checks["M=2 certificate read as M=1 REJECTED"] = qcert.check(dict(c2, M=1))[0] == "REJECT"
    x = Fr(1, 3)
    checks["outward printing"] = qcert.ceil_str(x, 12) == "0.333333333334" and qcert.floor_str(x, 12) == "0.333333333333" \
        and F(qcert.ceil_str(x, 12)) >= x and F(qcert.floor_str(x, 12)) <= x
    checks["string gate 'False' raises (strict bool)"] = _raises(lambda: _strict_bool("False"))
    checks["log default keeps a bool a bool"] = json.dumps({"g": True}, default=_jdefault) == '{"g": true}'
    for k, v in checks.items():
        checks[k] = _strict_bool(v, k)
        print(("ok   " if v else "BAD  ") + k)
    good = all(checks.values())
    print("SELFTEST", "PASS" if good else "FAIL")
    return 0 if good else 1


if __name__ == "__main__":
    if sys.flags.optimize:
        print("refusing to run under -O"); sys.exit(2)
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    sys.exit(run(sys.argv[1]))
