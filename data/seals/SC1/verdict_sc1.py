"""SC1 verdict: scores a run folder exactly as BAR-SC1.md states. Exact Fractions; no bare asserts; refuses -O.
usage: verdict_sc1.py RUN_DIR [--dev]      (--dev: slots, R, thresholds taken from RUN_DIR/run_config.json and the
                                             verdict is stamped DEV, never a scorable result)
       verdict_sc1.py --selftest           (builds synthetic run folders in a temp dir; every mutation must be caught)
Item roles (BAR-SC1.md "Scored items"): P1 = REACH (referee promise), P2 = COVERAGE (lead's dev-twin prediction),
V9 = feedback-specific floor at M = 9 above the no-feedback ceiling, B7 = beats the best certified M = 7 floor,
SCORER_CTRL = the threshold scorer itself (not a null), theory-free nulls at M = 9 = descriptive (rule 15 statement).
"""
import json, os, sys, tempfile, shutil, hashlib
from fractions import Fraction

if not __debug__:
    print("refusing to run under -O"); sys.exit(2)

# ---- sealed constants (BAR-SC1.md "Scored items") ----
PINS = {  # basename -> sha256 (checked against the run's hashes.txt)
    "cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    "gbcheck.py": "17825c8aac83950a26502efb3e2cee63c9aa83f871a113723f398f71a04dd692",
    "gbrun.py": "dba5b4c7b4b0f686d7394536ec9d8d76ebf6172755af9fe491b19a0a0d84100f",
    "sc1gen.py": "7ca0e14b5eee9549305bf74274aa1327c73aa1b4fcd2790bcca09f25357bb6c3",
    "mkseed.py": "2dadce852d205f823205e263865f9aa9d64de298eb629f90e8d095b915c6a931",
    "reh.py": "a04a5c4ff2d1b09a8f6af29766d78351643ec15604d9a8fa871adfb92a3af683",
    "rsdp2.py": "aa71dd964b3634eb3af596deafd6e6a930f9d41da303b46ce219abd1e38f88ca",
    "gl4butil.py": "5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab",
}
D_SEALED = 2 ** 30
SLOTS = {"M7": {"M": 7, "RA": 24, "RB": 22, "thr": Fraction("0.270000"), "thr2": Fraction("0.262000"),
                "ceil": Fraction("0.283599151130")},     # U_7: gl4_runs/GL4-20261219-075444/certs/fb_ceil_M7.info.json:13
         "M9": {"M": 9, "RA": 16, "RB": 14, "thr": Fraction("0.230000"), "thr2": Fraction("0.212000"),
                "ceil": Fraction("0.243461463557")}}     # U_9: ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:134 (CE9)
ROUTES = ("A", "B")                      # A = sc1gen median-split scheme, B = median seed + rsdp2 polish + reh
V9_BAR = Fraction("0.184020759483")      # no-feedback ceiling U_9^nofb, GL5 39a67c221a VERDICT.json:174 (NF_U9)
NULL7 = Fraction(266714741589, 10 ** 12) # best certified M = 7 fb floor at seal time: re-h'd M=7 R=18 scheme,
                                         # ladder/reh_old/run-20261220-002556/m7r18.cert.json (was 0.266714740095, GL4B)
NULL7_OLD = Fraction("0.266714740095")   # GL4B 51dd50b2c2 R = 18 sealed value (h as shipped)
L8 = Fraction("0.245060990681")          # GL5B f4b83a4224 RC8T
NULL9 = {"quadratic": Fraction("0.237613044978"), "linear_7_8": Fraction("0.223407241267")}  # REFEREE-SC1 F2
C6_REF = Fraction(293278373613, 10 ** 12)  # median-split M=6 R=24 dev twin (sc1/dev/med_M6_R24.cert.json)
C6_TOL = Fraction(1, 10 ** 9)
U6 = Fraction("0.310520231557")          # GL4 X_FB_CEIL_M6 (item PASS inside a FAILED run; sanity only)
GB_TOL = Fraction(1, 10 ** 10)


class Fail(Exception):
    pass


def need(c, msg):
    if not c:
        raise Fail(msg)


def ge(a, b):
    return bool(a >= b)


def gt(a, b):
    return bool(a > b)


def rd(run, name):
    p = os.path.join(run, name)
    need(os.path.isfile(p), f"{name} missing")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def cert_value(run, name, M, R):
    """VALID cert.py output with header M, R and D = 2^30 (F8); returns (exact floor, json)."""
    c = rd(run, name)
    need(c.get("verdict") == "VALID", f"{name} verdict {c.get('verdict')} {str(c.get('reason', ''))[:60]}")
    need(int(c["M"]) == M, f"{name} header M={c.get('M')} != {M}")
    need(int(c["R"]) == R, f"{name} header R={c.get('R')} != {R}")
    need(int(c["D"]) == D_SEALED, f"{name} header D={c.get('D')} != 2^30")
    return Fraction(c["certified_lower_exact"]), c


def score(run, dev=False):
    res, fails = {}, []
    slots = {k: dict(v) for k, v in SLOTS.items()}
    c6_ref, v9_bar, null7 = C6_REF, V9_BAR, NULL7
    if dev:
        cfg = rd(run, "run_config.json")
        for k in slots:
            for key in ("M", "RA", "RB"):
                slots[k][key] = int(cfg[k][key])
            for key in ("thr", "thr2", "ceil"):
                slots[k][key] = Fraction(cfg[k][key])
        c6_ref = Fraction(cfg["C6_REF"]); v9_bar = Fraction(cfg["V9_BAR"]); null7 = Fraction(cfg["NULL7"])

    def item(name, fn):
        try:
            ok, info = fn()
        except Exception as e:  # per-item survival
            ok, info = False, {"error": f"{type(e).__name__}: {e}"}
        res[name] = {"pass": bool(ok), "info": info}
        if not ok:
            fails.append(name)
        print(f"{name:14s} scored {'PASS' if ok else 'FAIL'}  {json.dumps(info)}")

    def pin():
        got = {}
        with open(os.path.join(run, "hashes.txt"), encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                h, p = line.split(None, 1)
                got[os.path.basename(p.strip().lstrip("*"))] = h
        mism = [k for k, v in PINS.items() if got.get(k) != v]
        return not mism, {"mismatch": mism}
    item("PIN", pin)

    def c6():
        v, c = cert_value(run, "c6.cert.json", 6, 24)
        ok = abs(v - c6_ref) <= C6_TOL and v <= U6
        return ok, {"certified_lower": c.get("certified_lower"), "ref": str(c6_ref)}
    item("C6", c6)

    best = {}
    for k, sl in slots.items():
        def p1(k=k, sl=sl):
            vals = {}
            for r in ROUTES:
                try:
                    v, _ = cert_value(run, f"{k}{r}.cert.json", sl["M"], sl["R" + r])
                    vals[r] = v
                except Fail as e:
                    vals[r] = None
            got = [v for v in vals.values() if v is not None]
            need(got, "no VALID certificate on either route")
            L = max(got)
            best[k] = L
            info = {"role": "REACH (referee promise)"}
            info.update({r: (str(v) if v is not None else None) for r, v in vals.items()})
            info.update(L=str(L), threshold=str(sl["thr"]), margin=f"{float(L - sl['thr']):.12f}")  # nearest-ok: descriptive margin; the decision is the exact Fraction compare
            return ge(L, sl["thr"]), info
        item(f"P1_{k}", p1)

    for k, sl in slots.items():
        def p2(k=k, sl=sl):
            need(k in best, "no VALID floor (see P1)")
            L = best[k]
            return ge(L, sl["thr2"]), {"role": "COVERAGE (lead prediction from dev twins)", "L": str(L),
                                       "threshold": str(sl["thr2"]),
                                       "margin": f"{float(L - sl['thr2']):.12f}"}  # nearest-ok: descriptive margin; decision is the exact Fraction compare
        item(f"P2_{k}", p2)

    def v9():
        need("M9" in best, "no VALID M = 9 floor")
        L = best["M9"]
        return gt(L, v9_bar), {"role": "feedback-specific floor at M = 9 above the no-feedback ceiling",
                               "L9": str(L), "nofb_ceiling": str(v9_bar)}
    item("V9", v9)

    def b7():
        need("M7" in best, "no VALID M = 7 floor")
        L = best["M7"]
        return gt(L, null7), {"role": "beats the best certified M = 7 floor (lead's coin flip)",
                              "L7": str(L), "null7": str(null7)}
    item("B7", b7)

    def sane():
        need(all(k in best for k in slots), "missing floor")
        bad = [k for k in slots if not (best[k] <= slots[k]["ceil"])]
        return not bad, {"floor_above_sealed_ceiling": bad}
    item("SANE", sane)

    def gb(k):
        def f():
            M = slots[k]["M"]; worst = Fraction(0); n = 0
            for r in ROUTES:
                try:
                    v, _ = cert_value(run, f"{k}{r}.cert.json", M, slots[k]["R" + r])
                except Fail:
                    continue
                g = rd(run, f"{k}{r}.gb.json")
                need(g.get("verdict") == "VALID", f"gbcheck {k}{r} verdict {g.get('verdict')}")
                need(int(g["M"]) == M and int(g["R"]) == slots[k]["R" + r], "gbcheck header")
                gl = Fraction(g["values"]["reach_all_deltas"]["lower_bound_12"])
                worst = max(worst, abs(gl - v)); n += 1
            need(n >= 1, "no certified scheme checked")
            return worst <= GB_TOL, {"schemes": n, "max_abs_diff": str(worst)}
        return f
    for k in slots:
        item(f"GB_{k}", gb(k))

    m7 = slots["M7"]

    def plant_flip():
        vf, _ = cert_value(run, "flip7.cert.json", m7["M"], m7["RA"])
        va, _ = cert_value(run, "M7A.cert.json", m7["M"], m7["RA"])
        return gt(va, vf), {"flip": str(vf), "honest_A": str(va)}
    item("PLANT_FLIP", plant_flip)

    def plant_drop():
        # F5: the control has content only if the honest M7A closed (VALID) at the same R; else VOID-for-control
        try:
            cert_value(run, "M7A.cert.json", m7["M"], m7["RA"])
        except Fail as e:
            return False, {"status": "VOID-for-control", "why": str(e)[:80]}
        c = rd(run, "drop7.cert.json")
        r = str(c.get("reason", ""))
        return c.get("verdict") == "REJECT" and r.startswith("closure fails"), {"verdict": c.get("verdict"), "reason": r[:80]}
    item("PLANT_DROP", plant_drop)

    def scorer_ctrl():
        # always on the SEALED thresholds (also in --dev): >= for P1/P2, strict > for V9/B7
        e = Fraction(1, 10 ** 12)
        rej = {"P1_M7 at old floor 0.266714740095": ge(NULL7_OLD, SLOTS["M7"]["thr"]),
               "P1_M9 0.229999999999": ge(SLOTS["M9"]["thr"] - e, SLOTS["M9"]["thr"]),
               "P2_M7 0.261999999999": ge(SLOTS["M7"]["thr2"] - e, SLOTS["M7"]["thr2"]),
               "P2_M9 0.211999999999": ge(SLOTS["M9"]["thr2"] - e, SLOTS["M9"]["thr2"]),
               "V9 at the nofb ceiling": gt(V9_BAR, V9_BAR),
               "B7 at NULL7": gt(NULL7, NULL7)}
        acc = {f"{k} {t} exact": ge(SLOTS[k][t], SLOTS[k][t]) for k in ("M7", "M9") for t in ("thr", "thr2")}
        acc.update({"V9 ceiling + 1e-12": gt(V9_BAR + e, V9_BAR), "B7 NULL7 + 1e-12": gt(NULL7 + e, NULL7)})
        ok = (not any(rej.values())) and all(acc.values())
        return ok, {"accepted_nulls": [k for k, v in rej.items() if v], "rejected_exact": [k for k, v in acc.items() if not v]}
    item("SCORER_CTRL", scorer_ctrl)

    desc = {}
    try:   # NEAR6: near-honest plant (q = 0.45 split) at M = 6 R = 24, descriptive (referee N5)
        vn, _ = cert_value(run, "near6.cert.json", 6, 24)
        vc, _ = cert_value(run, "c6.cert.json", 6, 24)
        desc["NEAR6_descriptive"] = {"q45": str(vn), "median_C6": str(vc), "q45_below_median": bool(vn < vc),
                                     "gap": f"{float(vc - vn):.12f}"}  # nearest-ok: descriptive
    except Exception as e:
        desc["NEAR6_descriptive"] = {"error": f"{type(e).__name__}: {e}"}
    if "M9" in best:
        desc["STEP_8to9_descriptive"] = {"L9": str(best["M9"]), "L8": str(L8), "L9_below_L8": bool(best["M9"] < L8)}
        desc["NULL9_theory_free_descriptive"] = {name: {"null": str(v), "L9_above": bool(best["M9"] > v)} for name, v in NULL9.items()}
    if "M7" in best:
        desc["M7_vs_old_sealed_floor"] = {"L7": str(best["M7"]), "old": str(NULL7_OLD), "above": bool(best["M7"] > NULL7_OLD)}
    # R2-3: step errors and lost routes are reported at the headline (they never change an item's pass/fail)
    step_errors = {}
    for fn_ in sorted(os.listdir(run)):
        if fn_.endswith(".out.rc"):
            try:
                with open(os.path.join(run, fn_), encoding="utf-8") as f:
                    rc = int(f.read().strip() or "-1")
            except Exception:
                rc = -1
            if rc != 0:
                step_errors[fn_[:-7]] = {"rc": rc, "meaning": {124: "timeout", 125: "not started: wall line passed"}.get(rc, "error")}
    routes_lost = []
    for k, sl in slots.items():
        for r in ROUTES:
            try:
                cert_value(run, f"{k}{r}.cert.json", sl["M"], sl["R" + r])
            except Exception:
                routes_lost.append(f"{k}{r}")
    verdict = "HOLD" if not fails else "FAILED"
    if dev:
        verdict = "DEV-" + verdict
    out = {"verdict": verdict, "failures": fails, "routes_lost": routes_lost, "step_errors": step_errors,
           "items": res, "descriptive": desc}
    with open(os.path.join(run, "VERDICT.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    se = ", ".join(f"{k}(rc={v['rc']})" for k, v in step_errors.items()) or "none"
    head = (f"VERDICT {verdict} failures: {', '.join(fails) or 'none'}; "
            f"routes_lost: {', '.join(routes_lost) or 'none'}; step_errors: {se}")
    with open(os.path.join(run, "verdict.txt"), "w", encoding="utf-8") as f:
        f.write(head + "\n")
    print(head)
    return verdict, fails


# ---------------------------------------------------------------- selftest
def _cert(M, R, val, verdict="VALID", reason=None, D=D_SEALED):
    if verdict != "VALID":
        return {"verdict": verdict, "reason": reason}
    return {"verdict": "VALID", "M": M, "R": R, "D": D, "certified_lower_exact": str(val), "certified_lower": f"{float(val):.12f}"}


def _gb(M, R, val):
    return {"verdict": "VALID", "M": M, "R": R, "values": {"reach_all_deltas": {"lower_bound_12": f"{float(val):.12f}"}}}


GOOD = {"M7A": (7, 24, Fraction("0.271")), "M7B": (7, 22, Fraction("0.272")),
        "M9A": (9, 16, Fraction("0.231")), "M9B": (9, 14, Fraction("0.2305"))}


def _w(d, n, o):
    with open(os.path.join(d, n), "w") as f:
        json.dump(o, f)


def _good(d, c6ref):
    with open(os.path.join(d, "hashes.txt"), "w") as f:
        for k, v in PINS.items():
            f.write(f"{v}  /x/{k}\n")
    _w(d, "c6.cert.json", _cert(6, 24, c6ref))
    _w(d, "near6.cert.json", _cert(6, 24, c6ref - Fraction(1, 100)))
    for n, (M, R, v) in GOOD.items():
        _w(d, f"{n}.cert.json", _cert(M, R, v)); _w(d, f"{n}.gb.json", _gb(M, R, v))
    _w(d, "flip7.cert.json", _cert(7, 24, Fraction("0.1")))
    _w(d, "drop7.cert.json", _cert(7, 24, 0, "REJECT", "closure fails: [..]"))


def _both(d, k, val, **kw):
    for r in "AB":
        M, R, _ = GOOD[k + r]
        _w(d, f"{k}{r}.cert.json", _cert(M, R, val, **kw))


def selftest():
    global PINS, ge, gt
    PINS = {k: (v if not v.startswith("@@") else hashlib.sha256(k.encode()).hexdigest()) for k, v in PINS.items()}
    c6ref = C6_REF
    muts = {
        "pin": (lambda d: open(os.path.join(d, "hashes.txt"), "a").write("0" * 64 + "  /x/cert.py\n"), "PIN"),
        "c6_off": (lambda d: _w(d, "c6.cert.json", _cert(6, 24, c6ref + Fraction(1, 10 ** 8))), "C6"),
        "missing_c6": (lambda d: os.remove(os.path.join(d, "c6.cert.json")), "C6"),
        "m7_low": (lambda d: _both(d, "M7", Fraction("0.269999999999")), "P1_M7"),
        "m9_low": (lambda d: _both(d, "M9", Fraction("0.229999999999")), "P1_M9"),
        "m9_wrongM": (lambda d: [_w(d, f"M9{r}.cert.json", _cert(8, GOOD["M9" + r][1], Fraction("0.24"))) for r in "AB"], "P1_M9"),
        "m9_wrongR": (lambda d: [_w(d, f"M9{r}.cert.json", _cert(9, 20, Fraction("0.24"))) for r in "AB"], "P1_M9"),
        "m7_wrongD": (lambda d: [_w(d, f"M7{r}.cert.json", _cert(7, GOOD["M7" + r][1], Fraction("0.272"), D=2 ** 20)) for r in "AB"], "P1_M7"),
        "m7_reject": (lambda d: _both(d, "M7", 0, verdict="REJECT", reason="x"), "P1_M7"),
        "p2_m7_low": (lambda d: _both(d, "M7", Fraction("0.261999999999")), "P2_M7"),
        "p2_m9_low": (lambda d: _both(d, "M9", Fraction("0.211999999999")), "P2_M9"),
        "v9_at_nofb": (lambda d: _both(d, "M9", V9_BAR), "V9"),
        "v9_none": (lambda d: _both(d, "M9", 0, verdict="REJECT", reason="closure fails: x"), "V9"),
        "b7_at_null": (lambda d: _both(d, "M7", NULL7), "B7"),
        "b7_old_floor": (lambda d: _both(d, "M7", NULL7_OLD), "B7"),
        "above_ceiling": (lambda d: _w(d, "M9B.cert.json", _cert(9, 14, Fraction("0.25"))), "SANE"),
        "gb_disagree": (lambda d: _w(d, "M7B.gb.json", _gb(7, 22, Fraction("0.2715"))), "GB_M7"),
        "gb_missing": (lambda d: os.remove(os.path.join(d, "M9A.gb.json")), "GB_M9"),
        "flip_high": (lambda d: _w(d, "flip7.cert.json", _cert(7, 24, Fraction("0.271"))), "PLANT_FLIP"),
        "drop_valid": (lambda d: _w(d, "drop7.cert.json", _cert(7, 24, Fraction("0.2"))), "PLANT_DROP"),
        "drop_void": (lambda d: _w(d, "M7A.cert.json", _cert(7, 24, 0, "REJECT", "timeout")), "PLANT_DROP"),
        "scorer_loose_ge": ("LOOSE_GE", "SCORER_CTRL"),
        "scorer_loose_gt": ("LOOSE_GT", "SCORER_CTRL"),
    }
    ok = True
    base = tempfile.mkdtemp(prefix="sc1st_")
    try:
        d = os.path.join(base, "good"); os.makedirs(d); _good(d, c6ref)
        v, f = score(d)
        if v != "HOLD":
            print("SELFTEST FAIL: honest folder not HOLD", f); ok = False
        for name, (mut, expect) in muts.items():
            d = os.path.join(base, name); os.makedirs(d); _good(d, c6ref)
            ge_saved, gt_saved = ge, gt
            if mut == "LOOSE_GE":      # scorer mutation: >= with a 1e-9 slack
                ge = lambda a, b: bool(a >= b - Fraction(1, 10 ** 9))
            elif mut == "LOOSE_GT":    # scorer mutation: strict > replaced by >=
                gt = lambda a, b: bool(a >= b)
            else:
                mut(d)
            try:
                v, f = score(d)
            finally:
                ge, gt = ge_saved, gt_saved
            caught = v == "FAILED" and expect in f
            print(f"mutation {name:16s} expect {expect:11s} -> {'CAUGHT' if caught else 'MISSED'} {f}")
            ok = ok and caught
        # R2-3 headline check: one lost route + a failed step must be named in VERDICT.json and verdict.txt
        d = os.path.join(base, "route_lost"); os.makedirs(d); _good(d, c6ref)
        os.remove(os.path.join(d, "M9A.cert.json"))
        for n_, rc_ in (("M9A_cert", 0), ("M9A_gb", 1), ("M7B_pol", 124)):
            with open(os.path.join(d, n_ + ".out.rc"), "w") as f:
                f.write(f"{rc_}\n")
        v, f = score(d)
        o = rd(d, "VERDICT.json")
        with open(os.path.join(d, "verdict.txt"), encoding="utf-8") as fh:
            vt = fh.read()
        hl = (o["routes_lost"] == ["M9A"] and set(o["step_errors"]) == {"M9A_gb", "M7B_pol"}
              and o["step_errors"]["M7B_pol"]["meaning"] == "timeout" and "routes_lost: M9A" in vt and "M9A_gb(rc=1)" in vt)
        print(f"headline route_lost/step_errors -> {'CAUGHT' if hl else 'MISSED'} {o['routes_lost']} {sorted(o['step_errors'])}")
        ok = ok and hl
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print(f"SELFTEST {'PASS' if ok else 'FAIL'} ({len(muts)} mutations)")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--selftest":
        sys.exit(0 if selftest() else 1)
    if not a:
        print(__doc__); sys.exit(2)
    score(a[0], dev="--dev" in a)
