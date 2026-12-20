"""BAR-GL4 verdict (DRAFT, UNSEALED).   usage: verdict_gl4.py RUN_DIR   |   verdict_gl4.py --selftest

Scores the run folder written by run_gl4.sh against the predictions FIXED in PRED-GL4.json (sha pinned in
plan_gl4.json; written and logged 2026-12-19 05:56 before any computation at a new bag size).
 - Feedback ceilings are RE-CHECKED here with the sealed qcert.check (two log engines); never read from a log.
 - Feedback floors are read from the sealed cert.py JSON in RUN_DIR; no-feedback bounds from the sealed Instrument A /
   floor_cert transcripts (exact rational rho_up; 14-dp floor endpoint rounded DOWN).
 - Brackets per bag size = intersection of the new bound and the sealed rung-3 bound (both certified).
 - Every comparison is in exact rationals; every gate is a strict bool; every item is wrapped (an error FAILS that
   item only); VERDICT.json is always written; json has no default=str.
Refuses to run under python -O."""
import sys, os, re, json, hashlib, copy, shutil, tempfile, subprocess
from fractions import Fraction as Fr
from decimal import Decimal

if not __debug__:
    raise SystemExit("verdict_gl4.py refuses to run under python -O")

HERE = os.path.dirname(os.path.abspath(__file__))
G3A = "<LAB>/ladder/gl3a"
sys.path.insert(0, HERE)
sys.path.insert(1, G3A)
sys.path.insert(2, G3A + "/floor")
import fit_gl4                    # noqa: E402  (pow3 enclosures only)
import qcert                      # noqa: E402  sealed GL3A checker
import null_r1                    # noqa: E402  sealed GL3A closed form
import cert as fcert              # noqa: E402  sealed GL3A floor certifier (re-run on E-deciding schemes)
import flint                      # noqa: E402
flint.ctx.cap = 10
flint.ctx.prec = 192

A_HEAD = re.compile(r"^cert \S+: M=(\d+) K=(\d+) k=(\d+) states=\d+ state-actions=\d+ \(all checked\); T rows in open simplex: PASS", re.M)
A_EXACT = re.compile(r"rho_up exact = (\d+)/(\d+)")
A_15 = re.compile(r"\[15 dp: (0\.\d{15})\]")
F_HEAD = re.compile(r"^floor_cert: M=(\d+) K=2 input=(\S+) \(sha256 \w+\) N=(\d+)\s*$", re.M)
F_END = re.compile(r"^\s*CERTIFIED L_N >= (0\.\d{14}) \(rounded DOWN\)\s*$", re.M)
KERNEL = re.compile(r"published kernel sha256 (\w{16}), trapcommon (\w{16})")


def sb(v, name):
    """strict bool: a real bool (numpy bool coerced) or TypeError"""
    if isinstance(v, bool):
        return v
    if type(v).__module__ == "numpy" and type(v).__name__ in ("bool", "bool_", "bool8"):
        return bool(v)
    raise TypeError(f"gate {name}={v!r} is {type(v).__name__}, not bool")


def D(s):
    return Fr(Decimal(s))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def rd_text(p):
    return open(p, encoding="utf-8", errors="replace").read()


def rc_of(p):
    return int(open(p + ".rc").read().strip())


def dec(x, nd=12):
    q = Decimal(x.numerator) / Decimal(x.denominator)
    return format(q.quantize(Decimal(1).scaleb(-nd)), "f")   # nearest-ok: report column, never a bound


def exact_bounds(ball):
    m, e = ball.mid().man_exp()
    r, re_ = ball.rad().man_exp()
    mid = Fr(int(m)) * Fr(2) ** int(e)
    rad = Fr(int(r)) * Fr(2) ** int(re_)
    return mid - rad, mid + rad


def log2phi():
    five = flint.arb(5)
    return exact_bounds(((1 + five.sqrt()) / 2).log() / flint.arb(2).log())


class Score:
    def __init__(self):
        self.items, self.ok = {}, True

    def item(self, name, passed, scored=True, **kw):
        p = sb(passed, name)
        self.items[name] = dict(passed=p, scored=bool(scored), **kw)
        if scored and not p:
            self.ok = False
        print(f"{'PASS' if p else 'FAIL'}{'' if scored else ' (descriptive)'} {name} "
              + json.dumps({k: v for k, v in kw.items()}, sort_keys=True))

    def guarded(self, name, fn, scored=True):
        try:
            fn()
        except Exception as e:      # every non-fence error fails THIS item only (sealed-test rule 9)
            self.item(name, False, scored=scored, error=f"{type(e).__name__}: {e}")


def a_transcript(path, M):
    t = rd_text(path)
    h = A_HEAD.findall(t)
    if len(h) != 1 or int(h[0][0]) != M or int(h[0][1]) != 2:
        raise ValueError(f"header {h} not M={M} K=2")
    ex = A_EXACT.findall(t)
    if len(ex) != 1:
        raise ValueError("no exact rho_up")
    if "VERDICT: PASS" not in t or rc_of(path) != 0:
        raise ValueError("Instrument A did not PASS")
    return Fr(int(ex[0][0]), int(ex[0][1])), int(h[0][2])


def f_transcript(path, M, pins):
    t = rd_text(path)
    h = F_HEAD.findall(t)
    if len(h) != 1 or int(h[0][0]) != M:
        raise ValueError(f"floor header {h} not M={M}")
    e = F_END.findall(t)
    if len(e) != 1:
        raise ValueError("no CERTIFIED line")
    kk = KERNEL.findall(t)
    if len(kk) != 1 or not pins["kernel"].startswith(kk[0][0]) or not pins["trapcommon"].startswith(kk[0][1]):
        raise ValueError(f"published kernel line {kk} does not match pins")
    if "VERDICT: PASS" not in t or rc_of(path) != 0:
        raise ValueError("floor_cert did not PASS")
    return D(e[0]), int(h[0][2])


def scaled_s(L, U, M):
    """outward enclosure of s_M = (M+1)^(2/3) C_M given C_M in [L, U]"""
    lo, hi = fit_gl4.pow3(M + 1, 2)
    return L * lo, U * hi


def run(rd, plan_path=None):
    """plan_path: the plan is loaded from the gl4 folder (HERE), never from the run copy; the run copy must match it."""
    S = Score()
    plan_path = plan_path or os.path.join(HERE, "plan_gl4.json")
    plan = json.load(open(plan_path))
    pred = json.load(open(os.path.join(rd, "PRED-GL4.json")))
    bl = os.path.join(rd, "build.log")
    dev = os.path.exists(bl) and "DEV=1" in rd_text(bl)
    planted = os.path.exists(os.path.join(rd, "PLANTED.txt"))
    settle = {"verdict_gl4.py": sha(os.path.abspath(__file__)), "run_gl4.sh": sha(os.path.join(HERE, "run_gl4.sh")),
              "plan_gl4.json": sha(plan_path)}
    print("SETTLE hashes (compare with the seal):", json.dumps(settle, sort_keys=True))

    def plancopy():
        a, b = sha(plan_path), sha(os.path.join(rd, "plan_gl4.json"))
        S.item("PLAN", a == b, plan=a[:16], run_copy=b[:16])
    S.guarded("PLAN", plancopy)
    if dev:     # plumbing dry run: dev orders/depths; the verdict is labelled DEV and is never a result
        plan = copy.deepcopy(plan)
        plan["nofb"]["ceil_k"] = plan["dev"]["ceil_k"]
        plan["nofb"]["floor_N"] = plan["dev"]["floor_N"]
    br = {}            # (ch, M) -> [L, U] combined
    newb = {}          # (ch, M) -> {"L": .., "U": ..} new bounds only

    # ---- PIN ----
    def pin():
        bad = []
        listed = {}
        for line in rd_text(os.path.join(rd, "hashes.txt")).splitlines():
            parts = line.split()
            if len(parts) == 2:
                listed[parts[1].lstrip("*")] = parts[0]
        for p, h in plan["pins"].items():
            if listed.get(p) != h:
                bad.append(p)
        S.item("PIN", len(bad) == 0, mismatched=bad, n=len(plan["pins"]))
    S.guarded("PIN", pin)

    # ---- FIT: the predictions are the sealed ones and re-derive byte for byte from the sealed inputs ----
    def fit():
        a = sha(os.path.join(rd, "PRED-GL4.json"))
        b = sha(os.path.join(rd, "PRED_re.json"))
        S.item("FIT", a == plan["pred_sha256"] and b == a, pred=a[:16], rerun=b[:16])
    S.guarded("FIT", fit)

    # ---- controls ----
    def pc_fb():
        cert = json.load(open(plan["pc_fb_cert"]))
        v, info = qcert.check(cert)
        U = D(info["certified_upper"])
        lo, hi = log2phi()
        S.item("PC_FB_M1", v == "VALID" and hi <= U and U - lo <= Fr(1, 10 ** 11), verdict=v, U=info.get("certified_upper"))
    S.guarded("PC_FB_M1", pc_fb)

    def pc_nf():
        t = rd_text(os.path.join(rd, "pc_nf_M1.out"))
        m = A_15.findall(t)
        S.item("PC_NF_M1", len(m) == 1 and m[0] == plan["pc_nf_value15"] and "VERDICT: PASS" in t
               and rc_of(os.path.join(rd, "pc_nf_M1.out")) == 0, value15=m[0] if m else None)
    S.guarded("PC_NF_M1", pc_nf)

    for M in plan["n4_fb"]:
        def n4(M=M):
            j = json.load(open(os.path.join(rd, f"null_M{M}_R1.json")))
            cf_lo, cf_hi = exact_bounds(null_r1.closed(M))
            ep = j["exact_pi"]
            lo, hi = Fr(ep["rate_lo_exact"]), Fr(ep["rate_hi_exact"])
            ok = (j.get("verdict") == "VALID" and j.get("M") == M and ep.get("ok") is True and lo <= cf_lo
                  and cf_hi <= hi and hi - lo <= Fr(1, 10 ** 12) and D(j["certified_lower"]) <= lo)
            S.item(f"N4_FB_M{M}", ok, exact_pi=[ep.get("rate_lo"), ep.get("rate_hi")], poisson=j.get("certified_lower"))
        S.guarded(f"N4_FB_M{M}", n4)

    # ---- feedback brackets ----
    sealedfb = {int(m): (D(v[0]), D(v[1])) for m, v in pred["brackets"]["fb"].items()}
    sealednf = {int(m): (D(v[0]), D(v[1])) for m, v in pred["brackets"]["nofb"].items()}
    # Feedback floors: every entry listed in plan["fb"]["floors"][M] is scored; the bracket floor is the MAX over the
    # entries that pass. Adding a further pinned floor instrument (e.g. rung 4b) is a plan entry of kind "cmd", no new code.
    for M in plan["fb"]["new"]:
        for ent in plan["fb"]["floors"][str(M)]:
            def xf(M=M, ent=ent):
                name = ent["name"]
                if ent["kind"] == "gl3a_cert":
                    jp = os.path.join(rd, ent["json"])
                    j = json.load(open(jp))
                    rc = rc_of(os.path.join(rd, ent["json"][:-5] + ".out"))
                    L = D(j["certified_lower"])
                    Rw = plan["dev"]["fb_R"][str(M)] if dev else ent["R"]
                    ok = (j.get("verdict") == "VALID" and j.get("M") == M and 0 < L < 1 and rc == 0
                          and j.get("R") == Rw and j.get("D") == ent["D"])
                    re_ok = None
                    if ok and ent["recheck"]:      # E-deciding floor: re-run the sealed cert.py on the scheme here
                        v2 = fcert.certify(json.load(open(os.path.join(rd, ent["scheme"]))), 0)
                        re_ok = v2 == j
                        ok = re_ok
                    S.item(name, ok, L=j.get("certified_lower"), R=j.get("R"), R_planned=Rw, D=j.get("D"), rc=rc,
                           points=j.get("points"), recheck=re_ok)
                elif ent["kind"] == "cmd":         # pinned checker script, run here; it must print one CERTIFIED line
                    chk = ent["checker"]
                    if plan["pins"].get(chk) is None or sha(chk) != plan["pins"][chk]:
                        raise ValueError(f"checker {chk} not pinned or sha mismatch")
                    args = [a.replace("{rd}", rd) for a in ent["args"]]
                    pr = subprocess.run([sys.executable, chk] + args, capture_output=True, text=True, timeout=ent.get("timeout", 3600))
                    m = re.findall(ent["regex"], pr.stdout, re.M)
                    ok = pr.returncode == 0 and len(m) == 1
                    L = D(m[0]) if ok else None
                    ok = ok and 0 < L < 1
                    S.item(name, ok, L=m[0] if m else None, rc=pr.returncode, checker=chk)
                else:
                    raise ValueError(f"unknown floor kind {ent['kind']}")
                if ok:
                    nb = newb.setdefault(("fb", M), {})
                    nb["L"] = L if nb.get("L") is None else max(nb["L"], L)
                    nb.setdefault("floors", []).append(name)
            S.guarded(ent["name"], xf)
    for M in plan["fb"]["ceil_new"]:
        def xc(M=M):
            cert = json.load(open(os.path.join(rd, "certs", f"fb_ceil_M{M}.json")))
            v, info = qcert.check(cert)
            ok = v == "VALID" and info.get("M") == M
            S.item(f"X_FB_CEIL_M{M}", ok, verdict=v, U=info.get("certified_upper"), nodes=info.get("nodes"))
            if ok:
                U = D(info["certified_upper"])
                newb.setdefault(("fb", M), {})["U"] = U
                t = copy.deepcopy(cert)
                t["rho"] = format(Decimal(info["certified_upper"]) - Decimal("1e-12"), "f")
                v2, _ = qcert.check(t)
                S.item(f"N1_FB_CEIL_M{M}", v2 == "REJECT", verdict=v2, claim=t["rho"])
        S.guarded(f"X_FB_CEIL_M{M}", xc)

    # ---- no-feedback ceilings (best accepted k) and N1 on every k ----
    for M in plan["nofb"]["new"]:
        def xn(M=M):
            best = None
            for k in plan["nofb"]["ceil_k"][str(M)]:
                p = os.path.join(rd, f"a_M{M}_k{k}.out")
                try:
                    U, kk = a_transcript(p, M)
                    if kk != k:
                        raise ValueError("k mismatch")
                    ok1 = True
                except Exception as e:      # this k not certified; others may be
                    ok1, U = False, None
                    S.item(f"X_NF_CEIL_M{M}_k{k}", False, scored=False, error=str(e))
                if ok1:
                    n1 = os.path.join(rd, f"n1_M{M}_k{k}.out")
                    t = rd_text(n1)
                    S.item(f"N1_NF_M{M}_k{k}", "REJECTED" in t and rc_of(n1) == 1, rc=rc_of(n1))
                    best = U if best is None else min(best, U)
            S.item(f"X_NF_CEIL_M{M}", best is not None, U=dec(best) if best is not None else None)
            if best is not None:
                newb.setdefault(("nofb", M), {})["U"] = best
        S.guarded(f"X_NF_CEIL_M{M}", xn)
        def xnf(M=M):
            L, N = f_transcript(os.path.join(rd, f"f_M{M}.out"), M, plan["kernel_pins"])
            S.item(f"X_NF_FLOOR_M{M}", N == plan["nofb"]["floor_N"][str(M)], L=dec(L, 14), N=N)
            if N == plan["nofb"]["floor_N"][str(M)]:
                newb.setdefault(("nofb", M), {})["L"] = L
        S.guarded(f"X_NF_FLOOR_M{M}", xnf)
    M7 = plan["nofb"]["floor_null_M"]
    def n5():
        p = os.path.join(rd, f"n5_M{M7}.out")
        S.item(f"N5_NF_M{M7}", "REJECTED" in rd_text(p) and rc_of(p) == 1, rc=rc_of(p))
    S.guarded(f"N5_NF_M{M7}", n5)
    def n4n():
        p = os.path.join(rd, f"n4_M{M7}.out")
        S.item(f"N4_NF_M{M7}", "REJECTED" in rd_text(p) and rc_of(p) == 1, rc=rc_of(p))
    S.guarded(f"N4_NF_M{M7}", n4n)

    # ---- combined brackets, widths, theory consistency ----
    for ch, sealed in (("fb", sealedfb), ("nofb", sealednf)):
        for M in plan[ch]["new"]:
            def wp(ch=ch, M=M, sealed=sealed):
                nb = newb.get((ch, M), {})
                Ls = [x for x in (nb.get("L"), sealed.get(M, (None, None))[0]) if x is not None]
                Us = [x for x in (nb.get("U"), sealed.get(M, (None, None))[1]) if x is not None]
                if not Ls or not Us:
                    S.item(f"P_{ch}_M{M}", False, error="no certified bracket")
                    raise ValueError("no certified bracket")
                L, U = max(Ls), min(Us)
                br[(ch, M)] = (L, U)
                S.item(f"BR_{ch}_M{M}", L <= U, L=dec(L), U=dec(U))
                if L > U:
                    raise ValueError("floor above ceiling")
                S.item(f"W_{ch}_M{M}", U - L <= D(plan[ch]["W"][str(M)]), width=dec(U - L, 9), target=plan[ch]["W"][str(M)])
                T = [D(x) for x in pred["bands"][f"{ch}:T"][str(M)]]
                S.item(f"P_{ch}_M{M}", L <= T[1] and T[0] <= U, T=pred["bands"][f"{ch}:T"][str(M)])
                for mod in ("A2", "A3", "N1", "N3"):
                    b = [D(x) for x in pred["bands"][f"{ch}:{mod}"][str(M)]]
                    S.item(f"D_{ch}_M{M}_{mod}_excluded", U < b[0] or L > b[1], scored=False, band=pred["bands"][f"{ch}:{mod}"][str(M)])
            S.guarded(f"W_{ch}_M{M}", wp)

    # ---- E items = CONTROL "N3(1..5) excluded" (frozen thresholds; REFEREE-GL4 sec. 2: not evidence for T) ----
    for ev in plan["evidence"]:
        ch, M, nul = ev["ch"], ev["M"], ev["null"]
        def ei(ch=ch, M=M, nul=nul):
            L, U = br[(ch, M)]
            T = [D(x) for x in pred["bands"][f"{ch}:T"][str(M)]]
            N = [D(x) for x in pred["bands"][f"{ch}:{nul}"][str(M)]]
            if not (N[1] < T[0] or T[1] < N[0]):
                raise ValueError("bands not disjoint: not an evidence point")
            hitT = L <= T[1] and T[0] <= U
            hitN = L <= N[1] and N[0] <= U
            outcome = "WIN" if (hitT and not hitN) else ("LOSS" if (hitN and not hitT) else
                      ("UNRESOLVED" if (hitT and hitN) else "BOTH_EXCLUDED"))
            S.item(f"E_{ch}_M{M}_vs_{nul}", outcome == "WIN", role="CONTROL: N3(1..5) excluded (not evidence)", outcome=outcome, T=pred["bands"][f"{ch}:T"][str(M)],
                   null=pred["bands"][f"{ch}:{nul}"][str(M)], L=dec(L), U=dec(U))
        S.guarded(f"E_{ch}_M{M}_vs_{nul}", ei)

    # ---- CERTIFICATION items (not predictions): strict decrease C_M > C_{M+1} at every step touching a new M,
    #      decided by exact comparison L_M > U_{M+1} of the combined brackets (Chen-Sakai: monotonicity open, grep :1684) ----
    #      scored at plan["mono"], DESCRIPTIVE ("certified if reached") at plan["mono_desc"]; plus the scored
    #      falsification NOINC at every step in plan["noinc"]: FAILS iff a certified increase L_{M+1} > U_M appears.
    sealed_of = {"fb": sealedfb, "nofb": sealednf}

    def pair(ch, M):
        b0 = br.get((ch, M)) or sealed_of[ch].get(M)
        b1 = br.get((ch, M + 1)) or sealed_of[ch].get(M + 1)
        if b0 is None or b1 is None:
            raise ValueError("missing bracket")
        return b0, b1
    for ch in ("fb", "nofb"):
        for M, scored in [(m, True) for m in plan["mono"][ch]] + [(m, False) for m in plan["mono_desc"].get(ch, [])]:
            def mono(ch=ch, M=M, scored=scored):
                b0, b1 = pair(ch, M)
                S.item(f"MONO_{ch}_{M}to{M+1}", b0[0] > b1[1], scored=scored,
                       role="CERTIFICATION (not a prediction): strict decrease" + ("" if scored else ", certified if reached"),
                       L_M=dec(b0[0]), U_next=dec(b1[1]), margin=dec(b0[0] - b1[1], 9))
            S.guarded(f"MONO_{ch}_{M}to{M+1}", mono, scored=scored)
        for M in plan["noinc"][ch]:
            def noinc(ch=ch, M=M):
                b0, b1 = pair(ch, M)
                S.item(f"NOINC_{ch}_{M}to{M+1}", not (b1[0] > b0[1]), role="FALSIFICATION: fails iff certified increase",
                       L_next=dec(b1[0]), U_M=dec(b0[1]))
            S.guarded(f"NOINC_{ch}_{M}to{M+1}", noinc)

    # ---- feedback step signs of s_M = (M+1)^(2/3) C^fb_M (scored only where certified) ----
    for M in plan["steps"]:
        def st(M=M):
            b0 = br.get(("fb", M)) or sealedfb.get(M)
            b1 = br.get(("fb", M + 1))
            if b0 is None or b1 is None:
                raise ValueError("missing bracket")
            s0 = scaled_s(b0[0], b0[1], M)
            s1 = scaled_s(b1[0], b1[1], M + 1)
            cert = "down" if s1[1] < s0[0] else ("up" if s1[0] > s0[1] else "not certified")
            predT = pred["steps"]["fb:T"][str(M)][2]
            if cert == "not certified" or predT == "undecided":
                S.item(f"S_fb_{M}to{M+1}", True, scored=False, certified=cert, predicted=predT,
                       A2=pred["steps"]["fb:A2"][str(M)][2], A3=pred["steps"]["fb:A3"][str(M)][2],
                       N1=pred["steps"]["fb:N1"][str(M)][2], N3=pred["steps"]["fb:N3"][str(M)][2])
            else:
                S.item(f"S_fb_{M}to{M+1}", cert == predT, certified=cert, predicted=predT)
        S.guarded(f"S_fb_{M}to{M+1}", st, scored=False)

    verdict = ("PLANTED-" if planted else "") + ("DEV-" if dev else "") + ("HOLD" if S.ok else "FAILED")
    expected_false = sorted(k for k, v in S.items.items() if not v["scored"] and not v["passed"])
    print("VERDICT", verdict)
    json.dump(dict(items=S.items, verdict=verdict, expected_false=expected_false, settle=settle),
              open(os.path.join(rd, "VERDICT.json"), "w"), indent=1)
    return verdict, S


# ------------------------------------------------------------------ selftest
def selftest():
    """Builds synthetic run folders from REAL sealed rung-3 certificates/outputs (relabelled bag sizes where noted) and
    fabricated transcripts, then checks: the good set HOLDs; each planted error FAILS exactly its items; nothing crashes."""
    base = tempfile.mkdtemp(prefix="gl4_selftest_")
    plan = json.load(open(os.path.join(HERE, "plan_gl4.json")))
    pred_path = os.path.join(HERE, "PRED-GL4.json")
    pred = json.load(open(pred_path))
    # small plan: feedback new M = 4, 5 with new ceilings from the sealed GL3A certificates (real, VALID)
    sp = copy.deepcopy(plan)
    sp["fb"]["new"] = [4, 5]; sp["fb"]["ceil_new"] = [4, 5]
    sp["nofb"]["new"] = [7]; sp["nofb"]["ceil_k"] = {"7": [8]}; sp["nofb"]["floor_N"] = {"7": 22}
    sp["evidence"] = [{"ch": "fb", "M": 5, "null": "N3"}]
    sp["steps"] = [3, 4]
    sp["mono"] = {"fb": [3, 4], "nofb": [6]}
    sp["mono_desc"] = {"fb": [5]}       # fb M = 6 absent here: a descriptive miss must not fail the verdict
    sp["noinc"] = {"fb": [3, 4], "nofb": [6]}
    sp["n4_fb"] = [5]
    sp["pins"] = {}
    DEVRUN = "<LAB>/gl4_runs/GL4-20261219-062408-DEV"   # real cert.py output + scheme (dev R=8) for M=4
    chk = os.path.join(base, "chk.py")           # stand-in for a later pinned floor instrument (plan entry kind "cmd")
    open(chk, "w").write("import sys\nl = open(sys.argv[1]).read().split()\nprint('CERTIFIED_LOWER', l[1])\nsys.exit(int(l[0]))\n")
    sp["pins"][chk] = sha(chk)
    sp["fb"]["floors"] = {
        "4": [{"kind": "gl3a_cert", "name": "X_FB_FLOOR_M4", "json": "floor_fb_M4.json", "scheme": "scheme_fb_M4.json",
               "R": 8, "D": 1073741824, "recheck": True},
              {"kind": "cmd", "name": "X_FB_FLOOR_M4_extra", "checker": chk, "args": ["{rd}/chk_in.txt"],
               "regex": r"^CERTIFIED_LOWER (0\.\d+)\s*$"}],
        "5": [{"kind": "gl3a_cert", "name": "X_FB_FLOOR_M5", "json": "floor_fb_M5.json", "scheme": "-", "R": 0,
               "D": 1073741824, "recheck": False}]}
    TB = [D(x) for x in pred["bands"]["nofb:T"]["7"]]
    good_L7 = TB[0] - Fr(1, 200)            # bracket that meets T and fits W_7

    def build(name):
        rd = os.path.join(base, name)
        os.makedirs(os.path.join(rd, "certs"))
        shutil.copy(pred_path, os.path.join(rd, "PRED-GL4.json"))
        shutil.copy(pred_path, os.path.join(rd, "PRED_re.json"))
        p2 = copy.deepcopy(sp); p2["pred_sha256"] = sha(pred_path)
        json.dump(p2, open(os.path.join(rd, "plan_gl4.json"), "w"))
        shutil.copy(os.path.join(rd, "plan_gl4.json"), os.path.join(base, f"plan_{name}.json"))   # the "HERE" plan
        open(os.path.join(rd, "hashes.txt"), "w").write(f"{sp['pins'][chk]} *{chk}\n")
        for f in ("floor_fb_M4.json", "scheme_fb_M4.json", "floor_fb_M4.out.rc"):
            shutil.copy(os.path.join(DEVRUN, f), os.path.join(rd, f))
        open(os.path.join(rd, "chk_in.txt"), "w").write("0 0.386000000000\n")
        for M in (4, 5):
            shutil.copy(f"{G3A}/certs/ceil_M{M}.json", os.path.join(rd, "certs", f"fb_ceil_M{M}.json"))
        # feedback floors: M=4 real dev cert.py output (re-checked) + the "cmd" extra floor 0.386 (above the sealed
        # floor, so the bracket floor must be the max = 0.386); M=5 synthetic, above the N3 band and inside T (a WIN)
        TL5 = pred["bands"]["fb:T"]["5"][0]
        json.dump({"verdict": "VALID", "M": 5, "R": 0, "D": 1073741824, "certified_lower": TL5},
                  open(os.path.join(rd, "floor_fb_M5.json"), "w"))
        open(os.path.join(rd, "floor_fb_M5.out.rc"), "w").write("0")
        # N4 null at M=5: the real GL3A output
        shutil.copy(f"{G3A}/runs/GL3A-20261219-015219/null_M5_R1.json", os.path.join(rd, "null_M5_R1.json"))
        def w(fn, text, rc):
            open(os.path.join(rd, fn), "w").write(text)
            open(os.path.join(rd, fn + ".rc"), "w").write(str(rc))
        w("pc_nf_M1.out", f"x  rho_up <= 0.574968285761 (exact rational, rounded UP)  [15 dp: {plan['pc_nf_value15']}]\nVERDICT: PASS\n", 0)
        U7 = TB[1] + Fr(1, 1000)
        w("a_M7_k8.out", "cert c.json: M=7 K=2 k=8 states=2048 state-actions=4096 (all checked); T rows in open simplex: PASS\n"
          f"  rho_up <= x (exact rational, rounded UP)\n  span h <= 1  rho_up exact = {U7.numerator}/{U7.denominator}\nVERDICT: PASS\n", 0)
        w("n1_M7_k8.out", "  claim U = x: REJECTED (1 violated state-actions)\nVERDICT: FAIL\n", 1)
        kp = plan["kernel_pins"]
        fl = "floor_cert: M=7 K=2 input=i.txt (sha256 abcd) N=22\n" + \
             f"  published kernel sha256 {kp['kernel'][:16]}, trapcommon {kp['trapcommon'][:16]}\n" + \
             f"  CERTIFIED L_N >= {format(Decimal(good_L7.numerator) / Decimal(good_L7.denominator), '.14f')} (rounded DOWN)\nVERDICT: PASS\n"
        w("f_M7.out", fl, 0)
        w("n5_M7.out", "  claim L = x: REJECTED\nVERDICT: FAIL\n", 1)
        w("n4_M7.out", "  claim L = x: REJECTED\nVERDICT: FAIL\n", 1)
        return rd

    def score(rd):
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            v, S = run(rd, os.path.join(base, f"plan_{os.path.basename(rd)}.json"))
        score.last = S
        return v, {k: x["passed"] for k, x in S.items.items() if x["scored"]}

    ok = True
    rd = build("good")
    v, good = score(rd)
    print(f"selftest good: {v} ({sum(good.values())}/{len(good)} scored items pass)")
    # W_fb_M5 may legitimately fail if the synthetic bracket is wide: the expected good set is "everything passes
    # except the width items the synthetic data cannot meet" -> require the named core items explicitly
    if score.last.items.get("BR_fb_M4", {}).get("L") != "0.386000000000":
        print("selftest FAIL: bracket floor is not the max over listed floors:", score.last.items.get("BR_fb_M4")); ok = False
    if v != "HOLD" or "MONO_fb_5to6" not in json.load(open(os.path.join(rd, "VERDICT.json")))["expected_false"]:
        print("selftest FAIL: descriptive MONO miss changed the verdict or is not in expected_false"); ok = False
    core = ["MONO_fb_3to4", "MONO_fb_4to5", "MONO_nofb_6to7", "NOINC_fb_3to4", "NOINC_fb_4to5", "NOINC_nofb_6to7", "PLAN", "X_FB_FLOOR_M4_extra", "FIT", "PC_FB_M1", "PC_NF_M1", "N4_FB_M5", "X_FB_FLOOR_M4", "X_FB_FLOOR_M5", "X_FB_CEIL_M4", "X_FB_CEIL_M5",
            "N1_FB_CEIL_M4", "N1_FB_CEIL_M5", "X_NF_CEIL_M7", "N1_NF_M7_k8", "X_NF_FLOOR_M7", "N5_NF_M7", "N4_NF_M7",
            "P_fb_M4", "P_fb_M5", "P_nofb_M7", "E_fb_M5_vs_N3", "W_nofb_M7"]
    miss = [c for c in core if good.get(c) is not True]
    if miss:
        print("selftest FAIL: good set core items not passing:", miss); ok = False

    def rewrite(path, f):
        t = rd_text(path)          # read BEFORE opening for write
        open(path, "w").write(f(t))

    plants = {
        "rho_low": (lambda rd: (lambda c: (c.update(rho=str(Decimal(c["rho"]) - Decimal("1e-9"))),
                                           json.dump(c, open(os.path.join(rd, "certs", "fb_ceil_M5.json"), "w"))))(
                                json.load(open(os.path.join(rd, "certs", "fb_ceil_M5.json")))), ["X_FB_CEIL_M5"]),
        "floor_missing": (lambda rd: os.remove(os.path.join(rd, "f_M7.out")), ["X_NF_FLOOR_M7"]),
        "floor_negative": (lambda rd: json.dump({"verdict": "VALID", "M": 5, "certified_lower": "(negative)"},
                                                open(os.path.join(rd, "floor_fb_M5.json"), "w")), ["X_FB_FLOOR_M5", "E_fb_M5_vs_N3"]),
        "floor_wrongM": (lambda rd: json.dump({"verdict": "VALID", "M": 6, "certified_lower": "0.3"},
                                              open(os.path.join(rd, "floor_fb_M5.json"), "w")), ["X_FB_FLOOR_M5", "E_fb_M5_vs_N3"]),
        "floor_rc": (lambda rd: open(os.path.join(rd, "floor_fb_M4.out.rc"), "w").write("1"), ["X_FB_FLOOR_M4"]),
        "floor_R": (lambda rd: rewrite(os.path.join(rd, "floor_fb_M4.json"), lambda t: t.replace('"R": 8', '"R": 9')),
                    ["X_FB_FLOOR_M4"]),
        "floor_D": (lambda rd: rewrite(os.path.join(rd, "floor_fb_M4.json"), lambda t: t.replace('"D": 1073741824', '"D": 1073741823')),
                    ["X_FB_FLOOR_M4"]),
        "floor_recheck": (lambda rd: rewrite(os.path.join(rd, "floor_fb_M4.json"), lambda t: t.replace(
            '"certified_lower": "0.354', '"certified_lower": "0.364')), ["X_FB_FLOOR_M4"]),
        "extra_floor_fails": (lambda rd: open(os.path.join(rd, "chk_in.txt"), "w").write("1 0.386000000000\n"),
                              ["X_FB_FLOOR_M4_extra"]),
        "mono_fails": (lambda rd: rewrite(os.path.join(rd, "a_M7_k8.out"), lambda t: re.sub(
            r"rho_up exact = \d+/\d+", "rho_up exact = 23/100", t)), ["MONO_nofb_6to7"]),
        "increase": (lambda rd: rewrite(os.path.join(rd, "f_M7.out"), lambda t: re.sub(
            r"CERTIFIED L_N >= 0\.\d{14}", "CERTIFIED L_N >= 0.24000000000000", t)), ["NOINC_nofb_6to7"]),
        "consistent_increase": (lambda rd: (rewrite(os.path.join(rd, "f_M7.out"), lambda t: re.sub(
            r"CERTIFIED L_N >= 0\.\d{14}", "CERTIFIED L_N >= 0.24000000000000", t)),
            rewrite(os.path.join(rd, "a_M7_k8.out"), lambda t: re.sub(r"rho_up exact = \d+/\d+", "rho_up exact = 1/4", t))),
            ["NOINC_nofb_6to7"], ["NOINC_nofb_6to7", "W_nofb_M7", "MONO_nofb_6to7", "P_nofb_M7"]),
        "plan_copy": (lambda rd: open(os.path.join(rd, "plan_gl4.json"), "a").write(" "), ["PLAN"]),
        "fit_changed": (lambda rd: open(os.path.join(rd, "PRED_re.json"), "a").write(" "), ["FIT"]),
        "n1_accepts": (lambda rd: (open(os.path.join(rd, "n1_M7_k8.out"), "w").write("claim U = x: ACCEPTED\nVERDICT: PASS\n"),
                                   open(os.path.join(rd, "n1_M7_k8.out.rc"), "w").write("0")), ["N1_NF_M7_k8"]),
        "kernel_sha": (lambda rd: rewrite(os.path.join(rd, "f_M7.out"),
                                          lambda t: t.replace(plan["kernel_pins"]["kernel"][:16], "0" * 16)), ["X_NF_FLOOR_M7"]),
        "null_fair_accepted": (lambda rd: open(os.path.join(rd, "n4_M7.out.rc"), "w").write("0"), ["N4_NF_M7"]),
        "evidence_loss": (lambda rd: json.dump({"verdict": "VALID", "M": 5, "R": 0, "D": 1073741824, "certified_lower": "0.3354"},
                                               open(os.path.join(rd, "floor_fb_M5.json"), "w")), ["E_fb_M5_vs_N3"]),
        "theory_excluded": (lambda rd: rewrite(os.path.join(rd, "a_M7_k8.out"), lambda t: re.sub(
            r"rho_up exact = \d+/\d+", f"rho_up exact = {(TB[0] - Fr(1, 1000)).numerator}/{(TB[0] - Fr(1, 1000)).denominator}", t)),
            ["P_nofb_M7"]),
    }
    for name, spec in plants.items():
        fn, expect = spec[0], spec[1]
        only = spec[2] if len(spec) > 2 else None   # if given: the newly failing set must be a subset of it
        rd = build("bad_" + name)
        fn(rd)
        try:
            v, res = score(rd)
        except Exception as e:
            print(f"selftest FAIL: {name} crashed the verdict: {e}"); ok = False; continue
        newly = sorted(k for k in res if good.get(k) is True and res[k] is False)
        if not set(expect) <= set(newly) or v != "FAILED" or (only is not None and not set(newly) <= set(only)):
            print(f"selftest FAIL: plant {name}: expected {expect} to fail, newly failing {newly}, verdict {v}"); ok = False
        elif not os.path.exists(os.path.join(rd, "VERDICT.json")):
            print(f"selftest FAIL: plant {name}: no VERDICT.json"); ok = False
        else:
            print(f"selftest plant {name}: newly failing {newly} (expected {expect}) verdict {v}")
    rd = build("planted_label")
    open(os.path.join(rd, "PLANTED.txt"), "w").write("x\n")
    v, _ = score(rd)
    if not v.startswith("PLANTED-"):
        print("selftest FAIL: PLANTED.txt present but verdict", v); ok = False
    else:
        print("selftest planted label:", v)
    # strict bool gate
    try:
        sb("True", "x"); print("selftest FAIL: string gate accepted"); ok = False
    except TypeError:
        pass
    shutil.rmtree(base, ignore_errors=True)
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        sys.exit(selftest())
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    v, _ = run(sys.argv[1])
    sys.exit(0)
