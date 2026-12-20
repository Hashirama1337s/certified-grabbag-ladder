"""BAR-GL4B verdict.   usage: verdict_gl4b.py RUN_DIR   |   verdict_gl4b.py --selftest DEV_RUN_DIR

Scores a run folder written by run_gl4b.sh against PRED-GL4B.json (sha pinned below; written and logged 2026-12-19
08:30, before any route-2 value at M >= 5 existed). Only the sealed checker's JSON output is scored (REFEREE-GL4B
Fix 1): for every certified value the verdict checks verdict == "VALID", the checker's M == the target M, R and D ==
the planned values, the scheme file's sha256 now == the sha recorded by the driver BEFORE the checker ran, and the
checker output's sha256 now == the sha the driver recorded after it. No value is ever read from an rsdp log.
Every comparison is in exact rationals; every gate is a strict bool; every item is wrapped (an error FAILS that item
only, recorded with its message); VERDICT.json is always written; json.dump has no default=str; printed widths are
rounded OUTWARD with Decimal. Refuses python -O. No bare asserts."""
import sys, os, json, hashlib, shutil, tempfile, traceback
from fractions import Fraction as Fr
from decimal import Decimal, getcontext, ROUND_FLOOR, ROUND_CEILING

if not __debug__:
    raise SystemExit("verdict_gl4b.py refuses to run under python -O")
getcontext().prec = 80

SEAL = "<LAB>/ladder/gl4b/seal"
sys.path.insert(0, SEAL)
import fit_gl4b as FB     # noqa: E402  sealed with this verdict (joint_refuted, load_brackets)

B = "<LAB>/ladder/gl4b"
G1 = "<LAB>/ladder/gl1"
G3F = "<LAB>/ladder/gl3a/floor"
PINS = {
    B + "/rsdp.py": "98935670958c92e5f1cd500d7af1455a092a2251f913260b484ccf06b84d8cf4",
    B + "/design_gl4b.py": "bf054bdfca863f7e22721f7f3b7b7caab98622dd7b4d4006d9e465d054f70df8",
    G3F + "/cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    G1 + "/cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    G1 + "/dp.py": "29d793640944269c891a1672d5d946fc310a7ee1a95bf7a6f001af629c0c7253",
    G3F + "/make_scheme.py": "0c9bc8f09f149d93e8ed302e92e5e8a4ae633f506928d3e6f08b1cd54428f361",
    G3F + "/dp_M5_N16_L3.npz": "1b09bc4ed1fd5fe30c246497b253e9dd54016d6aa5babd6480a4f3f62b333120",
    G3F + "/dp_M3_N48_L5.npz": "c01687dd55ca98f1b925cfbb81477216f1302af238082761f23b8e9d686a3333",
    G1 + "/dp_M1_N120_L21.npz": "09995413aa6fabdd9591b9247b599fc47b5b92604dded1edec45f14cf11913dc",
    G1 + "/dp_M3_N36_L6.npz": "2ff17f60c7612b0030c23b267d3bbc4570828c7fef11f8e3ff3a8b1acb7fd84f",
    G1 + "/dp_M4_N16_L5.npz": "ec7cf947e15c30f73ed7f0b16ca34b89b6243f53bdcc001724b3d907b07d75a1",
    B + "/dev/rs_M4_R80.json": "d51f5a02bbb43d713dd5a5ed79c478f8ce39369de2265a77dec4eddca2ba3529",
    SEAL + "/fit_gl4b.py": "e36a2cb280de4b9cfef1571e33dd699656e327586e1eb9ca6f18d0fac79f82e0",
    SEAL + "/PRED-GL4B.json": "8eab289d2a4498f4a41c386b97c8fe3f1fbcd4605096afe4b17680f8ec8f2a74",
    SEAL + "/gl4butil.py": "5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab",
    SEAL + "/run_gl4b.sh": "2dc0c3d69028ab2e3395c638e0e9870936514b56b821ab6ede18b23a142d9374",
    "<LAB>/ladder/gl4/fit_gl4.py": "6f0065586e19cdfc1430c1703d45e4625bb1a9eebdbe53aba61032b5e9a2928e",
    "<LAB>/ladder/gl3a/pred_gl3a.json": "9bf52cd23f97d9a894caedd68e58f1842f45e1c0f9bf695e14547c6846f48dd9",
}
D_PLAN = 1073741824
MAIN_ITEMS = ("5,5," + G3F + "/dp_M5_N16_L3.npz,48,12 6,6,gen,12,2,24,12 7,7,gen,10,2,18,12")
PLAN = {5: dict(M=5, R=48), 6: dict(M=6, R=24), 7: dict(M=7, R=18)}
# comparators (all printed in BAR-GL4B Sec. 4; checked against PRED-GL4B.json below)
U5_SEALED = "0.344137028314"          # GL3A sealed ceiling C^fb_5 (pred_gl3a.json "U"["5"])
L5_SEALED = "0.335408556844"          # GL3A sealed floor  C^fb_5 (pred_gl3a.json "L"["5"])
C1_VALUE = "0.387935272976"           # REFEREE-GL4B re-run of rs_M4_R80.json
LOG2PHI_FLOOR12 = "0.694241913630"    # floor of log2((1+sqrt5)/2) = 0.6942419136306173...
C2_BELOW = Fr(1, 10 ** 4)             # positive content: C2 must be within 1e-4 below log2 phi
THR = {"A3:1..5": {5: "0.343896073131", 6: "0.310018650677", 7: "0.283343206394"},
       "A3:2..5": {5: "0.344137028315", 6: "0.310435408663", 7: "0.283870269784"}}
DESCRIPTIVE_MODELS = ("A2:3..5", "A3:3..5", "N2:2..5", "N2:3..5", "N3:2..5", "N3:3..5", "N1:3..5")
DET_SHA = "3327a797124450584985fca2d7b2b8ebb4e4a3aa714ef9617356ce80888088b2"
MUT_REASON = "weights do not sum to 1"


class Bad(Exception):
    pass


def need(c, m):
    if not c:
        raise Bad(m)


def sb(v, name):
    if isinstance(v, bool):
        return v
    raise TypeError(f"gate {name}={v!r} is {type(v).__name__}, not bool")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def dec(x, nd, up):
    q = Decimal(x.numerator) / Decimal(x.denominator)
    return str(q.quantize(Decimal(1).scaleb(-nd), rounding=ROUND_CEILING if up else ROUND_FLOOR))


def Q(s):
    need(isinstance(s, str), f"decimal string expected, got {type(s).__name__}")
    return Fr(Decimal(s))


def read_sha_file(p):
    need(os.path.isfile(p), f"missing sha record {os.path.basename(p)}")
    t = open(p).read().strip()
    need(len(t) == 64 and all(c in "0123456789abcdef" for c in t), f"malformed sha record {os.path.basename(p)}")
    return t


def load_json(p):
    need(os.path.isfile(p), f"missing {os.path.basename(p)}")
    return json.load(open(p))


def certified(run, stem, M, R, scheme_path=None, scheme_sha_expected=None, want_cert_sha=True):
    """the Fix-1 identity chain; returns the exact certified floor"""
    sp_ = scheme_path or os.path.join(run, stem + ".scheme.json")
    rec = read_sha_file(os.path.join(run, stem + ".scheme.sha"))
    need(os.path.isfile(sp_), f"{stem}: scheme file missing")
    now = sha(sp_)
    need(now == rec, f"{stem}: scheme sha now {now[:12]} != recorded {rec[:12]}")
    if scheme_sha_expected is not None:
        need(rec == scheme_sha_expected, f"{stem}: scheme sha {rec[:12]} != pinned {scheme_sha_expected[:12]}")
    sch = load_json(sp_)
    need(type(sch.get("M")) is int and sch["M"] == M, f"{stem}: scheme M {sch.get('M')!r} != target {M}")
    cp = os.path.join(run, stem + ".cert.json")
    c = load_json(cp)
    if want_cert_sha:
        crec = read_sha_file(os.path.join(run, stem + ".cert.sha"))
        need(sha(cp) == crec, f"{stem}: checker output changed after the run")
    need(c.get("verdict") == "VALID", f"{stem}: checker verdict {c.get('verdict')!r} ({c.get('reason', '')})")
    for k, v in (("M", M), ("R", R), ("D", D_PLAN)):
        need(type(c.get(k)) is int and c[k] == v, f"{stem}: checker {k} {c.get(k)!r} != target {v}")
    need(type(c.get("points")) is int and type(c.get("reachable")) is int, f"{stem}: points/reachable fields")
    x = Fr(c["certified_lower_exact"])
    need(dec(x, 12, False) == c["certified_lower"], f"{stem}: exact / decimal mismatch")
    need(0 < x < 1, f"{stem}: floor outside (0, 1)")
    return x, c


def score(run, selftest_settings=None):
    res = {"run": run.replace("\\", "/"), "items": {}, "floors": {}, "descriptive": {}, "expected_false": []}
    items = res["items"]

    def item(name, scored, fn):
        try:
            ok, det = fn()
            items[name] = {"scored": scored, "pass": sb(ok, name), "detail": det}
        except Exception as e:     # an error fails this item only
            items[name] = {"scored": scored, "pass": False, "error": f"{type(e).__name__}: {e}"}

    st = selftest_settings if selftest_settings is not None else open(os.path.join(run, "settings.txt")).read()
    main = ("ITEMS=" + MAIN_ITEMS + " ") in st and "DEV=0 " in st and "PLANT=0 " in st
    label = "" if main else ("PLANTED-" if "PLANT=0 " not in st else "DEV-")
    res["label"] = label
    res["main_settings"] = main

    def pin():
        h = {}
        for ln in open(os.path.join(run, "hashes.txt")).read().splitlines():
            parts = ln.split()
            if len(parts) == 2:
                h[parts[1].lstrip("*")] = parts[0]
        bad = []
        for p, s in PINS.items():
            if h.get(p) != s or sha(p) != s:
                bad.append(os.path.basename(p))
        return len(bad) == 0, {"mismatch": bad}
    item("PIN", True, pin)

    def pred():
        P = json.load(open(SEAL + "/PRED-GL4B.json"))
        bad = []
        for key, row in THR.items():
            for M, v in row.items():
                if P["refute_thr"][key][str(M)] != v:
                    bad.append(f"{key}:{M}")
        need(P["brackets"]["5"] == [L5_SEALED, U5_SEALED], "sealed M=5 bracket differs from PRED")
        return len(bad) == 0, {"threshold_mismatch": bad}
    item("PRED", True, pred)

    # ---- controls ----
    def c1():
        x, c = certified(run, "c1", 4, 80, scheme_path=B + "/dev/rs_M4_R80.json",
                         scheme_sha_expected=PINS[B + "/dev/rs_M4_R80.json"])
        return c["certified_lower"] == C1_VALUE, {"certified_lower": c["certified_lower"], "expected": C1_VALUE}
    item("C1", True, c1)

    def c2():
        x, c = certified(run, "c2", 1, 1000)
        top = Q(LOG2PHI_FLOOR12)
        return (x < top) and (x > top - C2_BELOW), {"certified_lower": c["certified_lower"], "log2phi_floor12": LOG2PHI_FLOOR12,
                                                    "gap_below_upper": dec(top - x, 15, True)}
    item("C2", True, c2)

    l2 = Decimal(2).ln()
    cf = (Decimal(3).ln() / l2 - 1) * Decimal(3) / 8            # (3/8)(log2 3 - 1), 80 digits
    cf_lo, cf_hi = Fr(cf) - Fr(1, 10 ** 60), Fr(cf) + Fr(1, 10 ** 60)

    def c3():
        x, c = certified(run, "c3", 3, 48)
        ok1 = (x <= cf_hi) and (x >= cf_lo - Fr(1, 10 ** 12))
        ep = c.get("exact_pi")
        need(isinstance(ep, dict) and ep.get("ok") is True, "c3: exact_pi missing or not ok")
        ok2 = (Fr(ep["rate_lo_exact"]) <= cf_hi) and (Fr(ep["rate_hi_exact"]) >= cf_lo)
        return ok1 and ok2, {"certified_lower": c["certified_lower"], "closed_form_30": dec(Fr(cf), 30, False),
                             "floor_within_1e-12": ok1, "exact_pi_contains": ok2}
    item("C3", True, c3)

    def c3_valid():
        c = load_json(os.path.join(run, "c3.cert.json"))
        return c.get("verdict") == "VALID"

    def c4a():
        need(c3_valid(), "c4a: honest C3 scheme not VALID, so the mutation has no content")
        c = load_json(os.path.join(run, "c4a.cert.json"))
        r = c.get("reason", "")
        return c.get("verdict") == "REJECT" and isinstance(r, str) and r.startswith("closure fails"), {"verdict": c.get("verdict"), "reason": r}
    item("C4a", True, c4a)

    def c4b():
        need(c3_valid(), "c4b: honest C3 scheme not VALID, so the mutation has no content")
        a = open(G3F + "/cert.py").read().split("\n")
        m = open(os.path.join(run, "c4b_cert_mut.py")).read().split("\n")
        need(len(a) == len(m), "c4b: mutated copy has a different line count")
        diff = [i for i in range(len(a)) if a[i] != m[i]]
        need(len(diff) == 1 and "GL4B MUTATION CONTROL" in m[diff[0]], f"c4b: mutated copy differs in {len(diff)} lines")
        c = load_json(os.path.join(run, "c4b.cert.json"))
        return c.get("verdict") == "REJECT" and c.get("reason") == MUT_REASON, {"verdict": c.get("verdict"), "reason": c.get("reason")}
    item("C4b", True, c4b)

    # ---- main items ----
    plan = PLAN
    if not main:
        plan = {}
        for tok in st.split("ITEMS=")[1].split(" D=")[0].split():
            f = tok.split(",")
            plan[int(f[0])] = dict(M=int(f[1]), R=int(f[5] if f[2] == "gen" else f[3]))
    floors = {}
    for lab in sorted(plan):
        def mk(lab=lab):
            x, c = certified(run, f"m{lab}", plan[lab]["M"], plan[lab]["R"])
            floors[lab] = x
            return True, {"M": c["M"], "R": c["R"], "points": c["points"], "certified_lower": c["certified_lower"]}
        item(f"F{lab}", False, mk)
    res["floors"] = {str(k): dec(v, 12, False) for k, v in floors.items()}

    def cov():
        miss = [lab for lab in (5, 6, 7) if lab not in floors or not items.get(f"F{lab}", {}).get("pass", False)]
        return len(miss) == 0, {"missing": miss}
    item("COV", True, cov)

    def x5():
        need(5 in floors, "no certified M=5 floor")
        return floors[5] < Q(U5_SEALED), {"L5": dec(floors[5], 12, False), "U5_sealed": U5_SEALED,
                                           "width_U5_minus_L5": dec(Q(U5_SEALED) - floors[5], 9, True)}
    item("X5", True, x5)

    def g5():
        need(5 in floors, "no certified M=5 floor")
        return floors[5] > Q(L5_SEALED), {"L5": dec(floors[5], 12, False), "L5_GL3A": L5_SEALED,
                                           "gain": dec(floors[5] - Q(L5_SEALED), 9, False)}
    item("G5", True, g5)

    fb = FB.load_brackets()
    jfl = {lab: max(v, Q(L5_SEALED)) if lab == 5 else v for lab, v in floors.items() if lab in (5, 6, 7)}

    def survive(key):
        model, rng = key.split(":")
        s0, s1 = (int(t) for t in rng.split(".."))
        fs = list(range(s0, s1 + 1))
        per = {str(M): bool(jfl[M] > Q(THR[key][M])) for M in sorted(jfl) if key in THR}
        joint = sb(FB.joint_refuted(model, fb, fs, jfl), "joint") if jfl else False
        return per, joint

    for name, key in (("S1", "A3:1..5"), ("S2", "A3:2..5")):
        def sv(key=key):
            need(len(jfl) > 0, "no certified floors")
            per, joint = survive(key)
            refuted = any(per.values()) or joint
            return (not refuted), {"model": key, "pointwise_refuted": per, "joint_refuted": joint,
                                   "thresholds": THR[key]}
        item(name, True, sv)

    for key in DESCRIPTIVE_MODELS:
        try:
            model, rng = key.split(":")
            s0, s1 = (int(t) for t in rng.split(".."))
            P = json.load(open(SEAL + "/PRED-GL4B.json"))
            thr = P["refute_thr"][key]
            per = {str(M): bool(jfl[M] > Q(thr[str(M)])) for M in sorted(jfl)}
            joint = sb(FB.joint_refuted(model, fb, list(range(s0, s1 + 1)), jfl), "joint") if jfl else False
            r = {"pointwise_refuted": per, "joint_refuted": joint, "refuted": bool(any(per.values()) or joint)}
        except Exception as e:
            r = {"error": f"{type(e).__name__}: {e}", "refuted": False}
        res["descriptive"][key] = r
        if r["refuted"] is False:
            res["expected_false"].append(f"descriptive.{key}.refuted")
    dp = os.path.join(run, "det.scheme.sha")
    if os.path.isfile(dp):
        same = read_sha_file(dp) == DET_SHA
        res["descriptive"]["DET"] = {"byte_identical_to_rs_M3_R300": same}
        if not same:
            res["expected_false"].append("descriptive.DET.byte_identical_to_rs_M3_R300")

    scored = {k: v for k, v in items.items() if v["scored"]}
    allpass = all(v["pass"] is True for v in scored.values())
    res["scored_failures"] = sorted(k for k, v in scored.items() if v["pass"] is not True)
    res["verdict"] = label + ("HOLD" if (allpass and main) else "FAILED")
    for k, v in items.items():
        if v["pass"] is False and v["scored"] is False:      # descriptive F items only; a scored FAIL is never "expected"
            res["expected_false"].append(f"items.{k}.pass")
    return res


def write(run, res):
    json.dump(res, open(os.path.join(run, "VERDICT.json"), "w"), indent=1)
    for k, v in res["items"].items():
        print(f"{k:5s} {'scored' if v['scored'] else 'descr.'} {'PASS' if v['pass'] else 'FAIL'}  "
              + json.dumps(v.get("detail", v.get("error")))[:300])
    for k, v in res["descriptive"].items():
        print("descriptive", k, json.dumps(v))
    print("floors", res["floors"])
    print("VERDICT", res["verdict"], "failures:", ", ".join(res["scored_failures"]) or "none")


# ---------------- selftest: plants on a synthetic main-like run built from a DEV run's controls ----------------
def selftest(devrun):
    base = tempfile.mkdtemp(prefix="gl4b_selftest_")
    try:
        good = os.path.join(base, "good")
        os.makedirs(good)
        for f in os.listdir(devrun):
            if f.startswith(("c1.", "c2.", "c3.", "c4a.", "c4b")) or f == "hashes.txt":
                shutil.copy(os.path.join(devrun, f), good)
        fake = {5: Fr(3395, 10000), 6: Fr(3040, 10000), 7: Fr(2760, 10000)}   # synthetic, NOT data
        for lab, x in fake.items():
            M, R = PLAN[lab]["M"], PLAN[lab]["R"]
            spath = os.path.join(good, f"m{lab}.scheme.json")
            json.dump({"M": M, "R": R, "D": D_PLAN, "points": [], "num": []}, open(spath, "w"))
            open(os.path.join(good, f"m{lab}.scheme.sha"), "w").write(sha(spath) + "\n")
            cp = os.path.join(good, f"m{lab}.cert.json")
            json.dump({"verdict": "VALID", "M": M, "R": R, "D": D_PLAN, "points": 10, "reachable": 10,
                       "certified_lower": dec(x, 12, False), "certified_lower_exact": str(x)}, open(cp, "w"))
            open(os.path.join(good, f"m{lab}.cert.sha"), "w").write(sha(cp) + "\n")
        open(os.path.join(good, "det.scheme.sha"), "w").write(DET_SHA + "\n")
        ST = f"TAG=x DEV=0 PLANT=0 ITEMS={MAIN_ITEMS} D={D_PLAN}\n"
        r0 = score(good, ST)
        out = {"baseline": r0["verdict"], "baseline_failures": r0["scored_failures"], "plants": {}}
        okall = r0["verdict"] == "HOLD"

        def plant(name, fn, expect, st=ST):
            d = os.path.join(base, name)
            shutil.copytree(good, d)
            fn(d)
            r = score(d, st)
            flipped = [k for k in expect if r["items"].get(k, {}).get("pass") is False]
            ok = (r["verdict"] != "HOLD") and len(flipped) == len(expect)
            out["plants"][name] = {"verdict": r["verdict"], "expect_fail": expect, "failed": r["scored_failures"], "ok": ok}
            return ok

        def edit_cert(lab, **kw):
            def f(d):
                cp = os.path.join(d, f"m{lab}.cert.json")
                c = json.load(open(cp))
                c.update(kw)
                json.dump(c, open(cp, "w"))
                open(os.path.join(d, f"m{lab}.cert.sha"), "w").write(sha(cp) + "\n")
            return f

        def set_floor(lab, x):
            return edit_cert(lab, certified_lower=dec(x, 12, False), certified_lower_exact=str(x))

        def wrong_scheme_M(d):
            sp_ = os.path.join(d, "m6.scheme.json")
            s = json.load(open(sp_)); s["M"] = 4; json.dump(s, open(sp_, "w"))
            open(os.path.join(d, "m6.scheme.sha"), "w").write(sha(sp_) + "\n")

        def swap_scheme(d):
            open(os.path.join(d, "m5.scheme.json"), "a").write(" ")

        def cert_changed(d):
            open(os.path.join(d, "m7.cert.json"), "a").write(" ")

        def rm(f):
            return lambda d: os.remove(os.path.join(d, f))

        def c1_off(d):
            cp = os.path.join(d, "c1.cert.json"); c = json.load(open(cp))
            c["certified_lower"] = "0.387935272975"; c["certified_lower_exact"] = "387935272975/1000000000000"
            json.dump(c, open(cp, "w"))
            open(os.path.join(d, "c1.cert.sha"), "w").write(sha(cp) + "\n")

        def c3_off(d):
            cp = os.path.join(d, "c3.cert.json"); c = json.load(open(cp))
            c["certified_lower"] = "0.219360937760"; c["certified_lower_exact"] = "21936093776/100000000000"
            json.dump(c, open(cp, "w"))
            open(os.path.join(d, "c3.cert.sha"), "w").write(sha(cp) + "\n")

        def c4a_valid(d):
            json.dump({"verdict": "VALID"}, open(os.path.join(d, "c4a.cert.json"), "w"))

        def c4b_valid(d):
            json.dump({"verdict": "VALID"}, open(os.path.join(d, "c4b.cert.json"), "w"))

        def c2_above(d):
            cp = os.path.join(d, "c2.cert.json"); c = json.load(open(cp))
            c["certified_lower"] = "0.694241913631"; c["certified_lower_exact"] = "694241913631/1000000000000"
            json.dump(c, open(cp, "w"))
            open(os.path.join(d, "c2.cert.sha"), "w").write(sha(cp) + "\n")

        P = []
        P.append(plant("cert_wrong_M", edit_cert(5, M=4), ["COV", "X5", "G5"]))
        P.append(plant("scheme_wrong_M", wrong_scheme_M, ["COV"]))
        P.append(plant("scheme_sha_changed", swap_scheme, ["COV", "X5", "G5"]))
        P.append(plant("cert_output_changed", cert_changed, ["COV"]))
        P.append(plant("cert_REJECT", edit_cert(6, verdict="REJECT", reason="closure fails: planted"), ["COV"]))
        P.append(plant("cert_wrong_R", edit_cert(7, R=17), ["COV"]))
        P.append(plant("missing_item", rm("m7.cert.json"), ["COV"]))
        P.append(plant("L5_above_U5", set_floor(5, Fr(3442, 10000)), ["X5", "S1"]))
        P.append(plant("L5_not_gain", set_floor(5, Fr(3354, 10000)), ["G5"]))
        P.append(plant("A3_1_refuted_M6", set_floor(6, Fr(3102, 10000)), ["S1"]))
        P.append(plant("A3_both_refuted_M7", set_floor(7, Fr(2840, 10000)), ["S1", "S2"]))
        P.append(plant("c1_off", c1_off, ["C1"]))
        P.append(plant("c2_above_log2phi", c2_above, ["C2"]))
        P.append(plant("c3_off", c3_off, ["C3"]))
        P.append(plant("c4a_mutation_accepted", c4a_valid, ["C4a"]))
        P.append(plant("c4b_mutation_accepted", c4b_valid, ["C4b"]))
        P.append(plant("hashes_missing", rm("hashes.txt"), ["PIN"]))
        P.append(plant("dev_label", lambda d: None, [], st=ST.replace("DEV=0", "DEV=1")))
        P.append(plant("planted_label", lambda d: None, [], st=ST.replace("PLANT=0", "PLANT=2")))
        okall = okall and all(P)
        out["selftest_pass"] = bool(okall)
        print(json.dumps(out, indent=1))
        return 0 if okall else 1
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--selftest":
        sys.exit(selftest(a[1]))
    if len(a) != 1:
        raise SystemExit(__doc__)
    try:
        r = score(a[0])
    except Exception:
        r = {"verdict": "FAILED", "fatal": traceback.format_exc(), "expected_false": []}
    write(a[0], r) if "items" in r else json.dump(r, open(os.path.join(a[0], "VERDICT.json"), "w"), indent=1)
    print("VERDICT", r["verdict"])
