"""SC2 verdict: scores a run folder exactly as BAR-SC2.md states. Exact Fractions; no bare asserts; refuses -O.
usage: verdict_sc2.py RUN_DIR [--dev]      (--dev: M, R per route and the thresholds come from RUN_DIR/run_config.json and
                                             the verdict is stamped DEV-*, never a scorable result)
       verdict_sc2.py --selftest           (synthetic run folders in a temp dir; every mutation must be caught)
Scorer = fastcert v3 (pinned), with cert.py (pinned, sealed lineage) as the exact cross-check (XCHK) on the route-B scheme
(BAR-SC2.md "Instrument change"). L_9 = max over routes of VALID fastcert certified_lower_exact.
Item roles: CORE = controls + IMP + P2 (decide core_verdict); REACH = NL, P230 (scored, expected to fail, labelled);
theory-free nulls beyond NL = descriptive (rule 15 statement in the BAR).
"""
import json, os, sys, tempfile, shutil, hashlib
from fractions import Fraction

if not __debug__:
    print("refusing to run under -O"); sys.exit(2)

# ---- sealed constants (BAR-SC2.md "Scored items") ----
PINS = {  # basename -> sha256 (checked against the run's hashes.txt)
    "cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    "gbcheck.py": "17825c8aac83950a26502efb3e2cee63c9aa83f871a113723f398f71a04dd692",
    "gbrun.py": "dba5b4c7b4b0f686d7394536ec9d8d76ebf6172755af9fe491b19a0a0d84100f",
    "sc1gen.py": "7ca0e14b5eee9549305bf74274aa1327c73aa1b4fcd2790bcca09f25357bb6c3",
    "mkseed.py": "2dadce852d205f823205e263865f9aa9d64de298eb629f90e8d095b915c6a931",
    "reh.py": "a04a5c4ff2d1b09a8f6af29766d78351643ec15604d9a8fa871adfb92a3af683",
    "rsdp2.py": "aa71dd964b3634eb3af596deafd6e6a930f9d41da303b46ce219abd1e38f88ca",
    "gl4butil.py": "5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab",
    "fastcert.py": "eafe3153654dfe9e76b4a821586bb99a242bfd4bc34d9c9fa671ebef661b8fc5",
    "dd.py": "ea7b17a7064845290a4ddddcb72e8d18cb9252cdc89ab820a8ef91df832f64dd",
    "selftest.py": "203ef70c2585ab464ac15c37adb565af5bf4ceb8358729e445cdb1bba097004c",
    "M9B.scheme.json": "26d07548c5ad4eceec3590c39ac3c598869637b20c8945f96b3c86dfe08c61d5",  # SC1 sealed run scheme (C9B)
}
FC_SHA = PINS["fastcert.py"]
D_SEALED = 2 ** 30
# route -> (M, R).  A = sc1gen median-split scheme; B = mkseed median seed + rsdp2 polish + reh
ROUTES = {"A18": (9, 18), "A19": (9, 19), "B16": (9, 16), "B17": (9, 17)}
XROUTES = ("B16", "B17")                   # cert.py exact cross-check on every route-B scheme that fastcert certifies VALID
GBROUTES = ("B16", "B17")                  # gbcheck (seat C) on the same schemes
XREQ = "B16"                               # XCHK and GB need at least this route checked (B17 is the stretch route)
DROP_FROM, FLIP_R = "A18", 18              # PLANT_DROP source route; PLANT_FLIP anti-median at M = 9, R = 18
C9B_REF = Fraction(44001959347, 200000000000)  # SC1 sealed M9B, cert.py: sc1/runs/SC1-20261220-023824/M9B.cert.json
C9B_MR = (9, 14)
C8_REF = Fraction(119441186691, 500000000000)  # dev twin: sc1gen median M=8 R=18, fastcert (sc2/dev/medA_M8_R18.fc.json)
C8_MR = (8, 18)
C10_REF = Fraction(202768218387, 10 ** 12)  # cert.py: sc1/dev/med_M10_R16.cert.json (sc1gen median M=10 R=16, 2,522,895 points)
C10_MR = (10, 16)
TOLERATED_RC = {124: "timeout", 125: "not started: wall line passed", 126: "skipped: free RAM below cap + 6 GB", 137: "memcap cap hit"}
IMP_BAR = Fraction(44001959347, 200000000000)  # = 0.220009796735, best certified M = 9 floor at seal time (SC1 M9B)
P2_THR = Fraction("0.220800")                  # COVERAGE: lead's dev-twin projection lower edge (BAR-SC2.md)
NL_BAR = Fraction("0.223407241267")            # REACH: SC1-bar theory-free linear null (REFEREE-SC1 F2)
P230_THR = Fraction("0.230000")                # REACH: SC1 referee promise (REFEREE-SCALING.md:55)
V9_BAR = Fraction("0.184020759483")            # no-feedback ceiling U_9^nofb (GL5 39a67c221a NF_U9)
U9 = Fraction("0.243461463557")                # sealed fb ceiling at M = 9 (GL5 CE9)
NULLS_DESC = {"quadratic_sc1bar": Fraction("0.237613044978"),
              "power_lo_sc1bar": Fraction("0.228438"), "power_hi_sc1bar": Fraction("0.231250")}
L6, L7, L8 = Fraction("0.302574297068"), Fraction("0.270008538990"), Fraction("0.245060990681")  # seen fb floors
MC9 = Fraction("0.237063")                     # smooth-policy Monte Carlo at M = 9 (rb_check.out), seen
A16_SEEN, B14_SEEN = Fraction(218152004907, 10 ** 12), C9B_REF   # SC1 M9A (R=16), M9B (R=14), seen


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


def fc_value(run, name, M, R, fc_sha=None):
    """VALID fastcert output: header M, R, D = 2^30, pinned instrument sha, sabotage 0, probe pass, 0 self-check
    violations; returns (exact floor, json)."""
    c = rd(run, name)
    need(c.get("verdict") == "VALID", f"{name} verdict {c.get('verdict')} {str(c.get('reason', ''))[:60]}")
    need(int(c["M"]) == M, f"{name} header M={c.get('M')} != {M}")
    need(int(c["R"]) == R, f"{name} header R={c.get('R')} != {R}")
    need(int(c["D"]) == D_SEALED, f"{name} header D={c.get('D')} != 2^30")
    f = c.get("fastcert", {})
    need(f.get("instrument_sha256") == (fc_sha or FC_SHA), f"{name} fastcert sha {str(f.get('instrument_sha256'))[:12]}")
    need(int(f.get("options", {}).get("sabotage", -1)) == 0, f"{name} sabotage option not 0")
    need(f.get("probe") == "pass", f"{name} platform probe {f.get('probe')}")
    need(int(f.get("selfcheck_violations", -1)) == 0, f"{name} self-check violations")
    return Fraction(c["certified_lower_exact"]), c


def cp_value(run, name, M, R):
    """VALID cert.py output with header M, R, D = 2^30."""
    c = rd(run, name)
    need(c.get("verdict") == "VALID", f"{name} verdict {c.get('verdict')} {str(c.get('reason', ''))[:60]}")
    need(int(c["M"]) == M and int(c["R"]) == R and int(c["D"]) == D_SEALED, f"{name} header M/R/D")
    need("fastcert" not in c, f"{name} is not a cert.py output")
    return Fraction(c["certified_lower_exact"]), c


def timed_out(run, step):
    """rc of a STRETCH-route step that is tolerated when its output is missing: 124 timeout, 125 wall line, 126 RAM skip, 137 memcap cap hit; else None."""
    p = os.path.join(run, step + ".out.rc")
    try:
        with open(p, encoding="utf-8") as f:
            rc = int(f.read().strip())
    except Exception:
        return None
    return rc if rc in TOLERATED_RC else None


def score(run, dev=False):
    res, fails = {}, []
    routes = dict(ROUTES)
    c9b_ref, c8_ref, c8_mr = C9B_REF, C8_REF, C8_MR
    imp, p2, nl, p230, v9b, u9 = IMP_BAR, P2_THR, NL_BAR, P230_THR, V9_BAR, U9
    flip_r = FLIP_R
    if dev:
        cfg = rd(run, "run_config.json")
        routes = {k: (int(v[0]), int(v[1])) for k, v in cfg["routes"].items()}
        c8_ref = Fraction(cfg["C8_REF"]); c8_mr = tuple(cfg["C8_MR"]); flip_r = int(cfg["FLIP_R"])
        imp, p2, nl, p230 = (Fraction(cfg[k]) for k in ("IMP", "P2", "NL", "P230"))
        v9b, u9 = Fraction(cfg["V9"]), Fraction(cfg["U9"])
    core = set()

    def item(name, fn, is_core=True):
        try:
            ok, info = fn()
        except Exception as e:  # per-item survival
            ok, info = False, {"error": f"{type(e).__name__}: {e}"}
        res[name] = {"pass": bool(ok), "role": "CORE" if is_core else "REACH", "info": info}
        if is_core:
            core.add(name)
        if not ok:
            fails.append(name)
        print(f"{name:12s} scored {'PASS' if ok else 'FAIL'}  {json.dumps(info)}")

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

    def platform():
        with open(os.path.join(run, "fc_selftest.out"), encoding="utf-8") as f:
            txt = f.read()
        with open(os.path.join(run, "fc_selftest.out.rc"), encoding="utf-8") as f:
            rc = int(f.read().strip())
        return rc == 0 and "SELFTEST PASS" in txt, {"rc": rc}
    item("FC_PLATFORM", platform)

    def c9b():
        v, c = fc_value(run, "c9b.fc.json", *C9B_MR)
        return v == c9b_ref, {"fastcert": str(v), "ref_certpy_sc1": str(c9b_ref)}
    item("C9B", c9b)

    def c8():
        v, c = fc_value(run, "c8.fc.json", *c8_mr)
        return v == c8_ref, {"fastcert": str(v), "ref_dev_fastcert_own": str(c8_ref),
                             "role": "reproducibility control (reference is fastcert's own dev value)"}
    item("C8", c8)

    def c10():
        # cert.py-anchored positive control at route-A scale: sc1gen median M = 10 R = 16 rebuilt in the run
        v, c = fc_value(run, "c10.fc.json", *C10_MR)
        return v == C10_REF, {"fastcert": str(v), "ref_certpy": str(C10_REF), "points": c.get("points")}
    item("C10", c10)

    def sab():
        # negative control: the sabotage hook shifts every dd value by 1e-9; the instrument's own self-check must fire
        # (reason "INSTRUMENT FAULT ..."), not only the forced-FAULT backstop
        c = rd(run, "sab.fc.json")
        r = str(c.get("reason", ""))
        return c.get("verdict") == "FAULT" and r.startswith("INSTRUMENT FAULT"), {"verdict": c.get("verdict"), "reason": r[:90]}
    item("SAB", sab)

    best, vals = {}, {}
    for k, (M, R) in routes.items():
        try:
            vals[k] = fc_value(run, f"{k}.fc.json", M, R)[0]
        except Exception:
            vals[k] = None

    def plant_drop():
        M, R = routes[DROP_FROM]
        try:
            fc_value(run, f"{DROP_FROM}.fc.json", M, R)
        except Fail as e:
            return False, {"status": "VOID-for-control", "why": str(e)[:80]}
        c = rd(run, "drop9.fc.json")
        r = str(c.get("reason", ""))
        return c.get("verdict") == "REJECT" and r.startswith("closure fails"), {"verdict": c.get("verdict"), "reason": r[:80]}
    item("PLANT_DROP", plant_drop)

    def plant_flip():
        M, R = routes[DROP_FROM]
        vf, _ = fc_value(run, "flip9.fc.json", M, flip_r)
        va, _ = fc_value(run, f"{DROP_FROM}.fc.json", M, R)
        return gt(va, vf), {"flip": str(vf), "honest": str(va)}
    item("PLANT_FLIP", plant_flip)

    def xchk():
        # every route-B scheme with a VALID fastcert certificate must have a VALID cert.py certificate with the SAME
        # exact certified_lower_exact; B16 (XREQ) must be among them (a route without a VALID fastcert is a lost route)
        rows = {}
        for k in XROUTES:
            M, R = routes[k]
            try:
                vf, _ = fc_value(run, f"{k}.fc.json", M, R)
            except Exception:   # a lost or unreadable fastcert output = lost route (never a pass)
                rows[k] = "no VALID fastcert (route lost)"; continue
            tol = timed_out(run, f"{k}_cert")
            if k != XREQ and not os.path.isfile(os.path.join(run, f"{k}.cert.json")) and tol:
                # a stretch route whose cert.py step hit its timeout or the wall line is NOT cross-checked (recorded);
                # any other missing or non-VALID cert.py output fails the item
                rows[k] = f"not cross-checked: cert.py rc={tol} ({TOLERATED_RC[tol]})"; continue
            vc, _ = cp_value(run, f"{k}.cert.json", M, R)
            rows[k] = {"fastcert": str(vf), "certpy": str(vc), "equal": vf == vc}
            need(vf == vc, f"{k}: fastcert {vf} != cert.py {vc}")
        need(isinstance(rows.get(XREQ), dict), f"{XREQ} not cross-checked")
        return True, rows
    item("XCHK", xchk)
    xrows = res["XCHK"]["info"] if res["XCHK"]["pass"] else {}

    def gb():
        rows = {}
        for k in GBROUTES:
            M, R = routes[k]
            try:
                vf, _ = fc_value(run, f"{k}.fc.json", M, R)
            except Exception:   # a lost or unreadable fastcert output = lost route (never a pass)
                rows[k] = "no VALID fastcert (route lost)"; continue
            tol = timed_out(run, f"{k}_gb")
            if k != XREQ and not os.path.isfile(os.path.join(run, f"{k}.gb.json")) and tol:
                rows[k] = f"not checked: gbcheck rc={tol} ({TOLERATED_RC[tol]})"; continue
            g = rd(run, f"{k}.gb.json")
            need(g.get("verdict") == "VALID", f"gbcheck {k} verdict {g.get('verdict')}")
            need(int(g["M"]) == M and int(g["R"]) == R, "gbcheck header")
            gl = Fraction(g["values"]["reach_all_deltas"]["lower_bound_12"])
            rows[k] = str(abs(gl - vf))
            need(abs(gl - vf) <= Fraction(1, 10 ** 10), f"{k}: gbcheck differs by {float(abs(gl - vf)):.3e}")
        need(isinstance(rows.get(XREQ), str) and not rows[XREQ].startswith("no VALID"), f"{XREQ} not checked by gbcheck")
        return True, rows
    item("GB", gb)

    got = {k: v for k, v in vals.items() if v is not None}
    if got:
        kbest = max(got, key=lambda k: got[k])
        best["L9"], best["route"] = got[kbest], kbest

    def imp_():
        need("L9" in best, "no VALID route")
        return gt(best["L9"], imp), {"L9": str(best["L9"]), "route": best["route"], "bar": str(imp),
                                     "margin": f"{float(best['L9'] - imp):.12f}"}  # nearest-ok: descriptive margin; decision is the exact compare
    item("IMP", imp_)

    def p2_():
        need("L9" in best, "no VALID route")
        return ge(best["L9"], p2), {"L9": str(best["L9"]), "threshold": str(p2),
                                    "margin": f"{float(best['L9'] - p2):.12f}"}  # nearest-ok: descriptive margin
    item("P2", p2_)

    def sane():
        need("L9" in best, "no VALID route")
        return best["L9"] <= u9 and gt(best["L9"], v9b), {"L9": str(best["L9"]), "U9": str(u9), "V9_bar": str(v9b)}
    item("SANE", sane)

    def nl_():
        need("L9" in best, "no VALID route")
        return gt(best["L9"], nl), {"L9": str(best["L9"]), "null_linear_sc1bar": str(nl),
                                    "margin": f"{float(best['L9'] - nl):.12f}"}  # nearest-ok: descriptive margin
    item("NL", nl_, is_core=False)

    def p230_():
        need("L9" in best, "no VALID route")
        return ge(best["L9"], p230), {"L9": str(best["L9"]), "threshold": str(p230),
                                      "margin": f"{float(best['L9'] - p230):.12f}"}  # nearest-ok: descriptive margin
    item("P230", p230_, is_core=False)

    def scorer_ctrl():
        # always on the SEALED thresholds (also in --dev): strict > for IMP/NL/SANE-V9, >= for P2/P230
        e = Fraction(1, 10 ** 12)
        rej = {"IMP at the SC1 floor": gt(IMP_BAR, IMP_BAR), "NL at the null": gt(NL_BAR, NL_BAR),
               "P2 - 1e-12": ge(P2_THR - e, P2_THR), "P230 - 1e-12": ge(P230_THR - e, P230_THR),
               "V9 at the nofb ceiling": gt(V9_BAR, V9_BAR), "C9B ref + 1e-12 equal": (C9B_REF + e) == C9B_REF}
        acc = {"IMP + 1e-12": gt(IMP_BAR + e, IMP_BAR), "NL + 1e-12": gt(NL_BAR + e, NL_BAR),
               "P2 exact": ge(P2_THR, P2_THR), "P230 exact": ge(P230_THR, P230_THR)}
        ok = (not any(rej.values())) and all(acc.values())
        return ok, {"accepted_nulls": [k for k, v in rej.items() if v], "rejected_exact": [k for k, v in acc.items() if not v]}
    item("SCORER_CTRL", scorer_ctrl)

    desc = {"routes": {k: (str(v) if v is not None else None) for k, v in vals.items()}}
    rinfo = {}
    for k in routes:
        try:
            fcb = rd(run, f"{k}.fc.json").get("fastcert", {})
            rinfo[k] = {"identity_guaranteed": fcb.get("identity_guaranteed"), "exact_replica": fcb.get("exact_replica"),
                        "options": fcb.get("options")}
        except Exception as e_:
            rinfo[k] = {"error": f"{type(e_).__name__}"}
    desc["route_fastcert_flags"] = rinfo
    if "L9" in best:
        L = best["L9"]
        upd = {"linear_7_8_updated": 2 * L8 - L7, "quadratic_6_7_8_updated": L6 - 3 * L7 + 3 * L8}
        nn = dict(NULLS_DESC); nn.update(upd)
        desc["NULL9_theory_free_descriptive"] = {n: {"null": str(v), "L9_above": bool(L > v)} for n, v in nn.items()}
        rn = {}
        for k, (M, R) in routes.items():   # R-scaling null from the SEEN M = 9 points (deficit x R constant)
            if M != 9 or vals.get(k) is None:
                continue
            seen, R0 = (A16_SEEN, 16) if k.startswith("A") else (B14_SEEN, 14)
            nv = MC9 - (MC9 - seen) * R0 / R
            rn[k] = {"null": f"{float(nv):.12f}", "value": str(vals[k]), "above_null": bool(vals[k] > nv)}  # nearest-ok: descriptive
        desc["NULL_R_seen_m9_descriptive"] = rn
        xr = xrows.get(best["route"]) if isinstance(xrows, dict) else None
        desc["L9_route_crosschecked_by_certpy"] = bool(isinstance(xr, dict) and xr.get("equal") is True)
        desc["STEP_8to9_descriptive"] = {"L9": str(L), "L8": str(L8)}
    step_errors = {}
    for fn_ in sorted(os.listdir(run)):
        if fn_.endswith(".out.rc"):
            try:
                with open(os.path.join(run, fn_), encoding="utf-8") as f:
                    rc = int(f.read().strip() or "-1")
            except Exception:
                rc = -1
            if rc != 0:
                step_errors[fn_[:-7]] = {"rc": rc, "meaning": TOLERATED_RC.get(rc, "error")}
    routes_lost = [k for k, v in vals.items() if v is None]
    core_fails = [f for f in fails if f in core]
    verdict = "HOLD" if not fails else "FAILED"
    core_verdict = "HOLD" if not core_fails else "FAILED"
    if dev:
        verdict, core_verdict = "DEV-" + verdict, "DEV-" + core_verdict
    out = {"verdict": verdict, "core_verdict": core_verdict, "failures": fails, "core_failures": core_fails,
           "routes_lost": routes_lost, "step_errors": step_errors, "items": res, "descriptive": desc}
    with open(os.path.join(run, "VERDICT.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    se = ", ".join(f"{k}(rc={v['rc']})" for k, v in step_errors.items()) or "none"
    head = (f"VERDICT {verdict} (core {core_verdict}) failures: {', '.join(fails) or 'none'}; "
            f"routes_lost: {', '.join(routes_lost) or 'none'}; step_errors: {se}")
    with open(os.path.join(run, "verdict.txt"), "w", encoding="utf-8") as f:
        f.write(head + "\n")
    print(head)
    return verdict, fails


# ---------------------------------------------------------------- selftest
def _fc(M, R, val, verdict="VALID", reason=None, D=D_SEALED, sha=None, sab=0, probe="pass", viol=0):
    if verdict != "VALID":
        return {"verdict": verdict, "reason": reason}
    return {"verdict": "VALID", "M": M, "R": R, "D": D, "certified_lower_exact": str(val),
            "certified_lower": f"{float(val):.12f}",
            "fastcert": {"instrument_sha256": sha or FC_SHA, "options": {"sabotage": sab}, "probe": probe,
                         "selfcheck_violations": viol}}


def _cp(M, R, val):
    return {"verdict": "VALID", "M": M, "R": R, "D": D_SEALED, "certified_lower_exact": str(val)}


def _gb(M, R, val):
    return {"verdict": "VALID", "M": M, "R": R, "values": {"reach_all_deltas": {"lower_bound_12": f"{float(val):.12f}"}}}


GOOD = {"A18": Fraction("0.2205"), "A19": Fraction("0.2215"), "B16": Fraction("0.2225"), "B17": Fraction("0.2235")}


def _w(d, n, o):
    with open(os.path.join(d, n), "w") as f:
        json.dump(o, f)


def _good(d):
    with open(os.path.join(d, "hashes.txt"), "w") as f:
        for k, v in PINS.items():
            f.write(f"{v}  /x/{k}\n")
    with open(os.path.join(d, "fc_selftest.out"), "w") as f:
        f.write("...\nSELFTEST PASS\n")
    with open(os.path.join(d, "fc_selftest.out.rc"), "w") as f:
        f.write("0\n")
    _w(d, "c9b.fc.json", _fc(*C9B_MR, C9B_REF))
    _w(d, "c8.fc.json", _fc(*C8_MR, C8_REF))
    _w(d, "c10.fc.json", _fc(*C10_MR, C10_REF))
    _w(d, "sab.fc.json", _fc(9, 14, 0, "FAULT", "INSTRUMENT FAULT: dd enclosure does not contain the exact arb ball at 66 points"))
    for k, (M, R) in ROUTES.items():
        _w(d, f"{k}.fc.json", _fc(M, R, GOOD[k]))
    for k in XROUTES:
        _w(d, f"{k}.cert.json", _cp(*ROUTES[k], GOOD[k]))
    for k in GBROUTES:
        _w(d, f"{k}.gb.json", _gb(*ROUTES[k], GOOD[k]))
    _w(d, "flip9.fc.json", _fc(9, FLIP_R, Fraction("0.01")))
    _w(d, "drop9.fc.json", _fc(9, 18, 0, "REJECT", "closure fails: successor not listed"))


def _all_routes(d, val, **kw):
    for k, (M, R) in ROUTES.items():
        _w(d, f"{k}.fc.json", _fc(M, R, val, **kw))
    for k in XROUTES:
        _w(d, f"{k}.cert.json", _cp(*ROUTES[k], val))
    for k in GBROUTES:
        _w(d, f"{k}.gb.json", _gb(*ROUTES[k], val))


def selftest():
    global ge, gt
    e = Fraction(1, 10 ** 12)
    muts = {
        "pin": (lambda d: open(os.path.join(d, "hashes.txt"), "a").write("0" * 64 + "  /x/fastcert.py\n"), "PIN"),
        "pin_refscheme": (lambda d: open(os.path.join(d, "hashes.txt"), "a").write("1" * 64 + "  /x/M9B.scheme.json\n"), "PIN"),
        "platform_fail": (lambda d: open(os.path.join(d, "fc_selftest.out"), "w").write("SELFTEST FAIL\n"), "FC_PLATFORM"),
        "platform_rc": (lambda d: open(os.path.join(d, "fc_selftest.out.rc"), "w").write("1\n"), "FC_PLATFORM"),
        "c9b_off": (lambda d: _w(d, "c9b.fc.json", _fc(*C9B_MR, C9B_REF + e)), "C9B"),
        "c9b_wrongR": (lambda d: _w(d, "c9b.fc.json", _fc(9, 16, C9B_REF)), "C9B"),
        "c8_off": (lambda d: _w(d, "c8.fc.json", _fc(*C8_MR, C8_REF - e)), "C8"),
        "c8_missing": (lambda d: os.remove(os.path.join(d, "c8.fc.json")), "C8"),
        "c10_off": (lambda d: _w(d, "c10.fc.json", _fc(*C10_MR, C10_REF + Fraction(1, 10 ** 12))), "C10"),
        "c10_missing": (lambda d: os.remove(os.path.join(d, "c10.fc.json")), "C10"),
        "xchk_b16_cap137": (lambda d: (os.remove(os.path.join(d, "B16.cert.json")),
                                       open(os.path.join(d, "B16_cert.out.rc"), "w").write("137\n")), "XCHK"),
        "gb_b16_cap137": (lambda d: (os.remove(os.path.join(d, "B16.gb.json")),
                                     open(os.path.join(d, "B16_gb.out.rc"), "w").write("137\n")), "GB"),
        "sab_valid": (lambda d: _w(d, "sab.fc.json", _fc(9, 14, C9B_REF)), "SAB"),
        "sab_backstop_only": (lambda d: _w(d, "sab.fc.json", _fc(9, 14, 0, "FAULT", "SABOTAGE CONTROL ACTIVE: verdict forced to FAULT")), "SAB"),
        "drop_valid": (lambda d: _w(d, "drop9.fc.json", _fc(9, 18, Fraction("0.2"))), "PLANT_DROP"),
        "drop_void": (lambda d: _w(d, "A18.fc.json", _fc(9, 18, 0, "REJECT", "timeout")), "PLANT_DROP"),
        "flip_high": (lambda d: _w(d, "flip9.fc.json", _fc(9, FLIP_R, GOOD["A18"])), "PLANT_FLIP"),
        "xchk_differ": (lambda d: _w(d, "B16.cert.json", _cp(9, 16, GOOD["B16"] - e)), "XCHK"),
        "xchk_missing": (lambda d: os.remove(os.path.join(d, "B16.cert.json")), "XCHK"),
        "xchk_is_fastcert": (lambda d: _w(d, "B16.cert.json", _fc(9, 16, GOOD["B16"])), "XCHK"),
        "xchk_b17_differ": (lambda d: _w(d, "B17.cert.json", _cp(9, 17, GOOD["B17"] + e)), "XCHK"),
        "xchk_b16_lost": (lambda d: _w(d, "B16.fc.json", _fc(9, 16, 0, "REJECT", "unreadable scheme file")), "XCHK"),
        "gb_disagree": (lambda d: _w(d, "B16.gb.json", _gb(9, 16, GOOD["B16"] + Fraction(1, 10 ** 9))), "GB"),
        "gb_b17_missing": (lambda d: os.remove(os.path.join(d, "B17.gb.json")), "GB"),
        "gb_b16_lost": (lambda d: _w(d, "B16.fc.json", _fc(9, 16, 0, "REJECT", "unreadable scheme file")), "GB"),
        "xchk_b17_crash": (lambda d: (os.remove(os.path.join(d, "B17.cert.json")),
                                      open(os.path.join(d, "B17_cert.out.rc"), "w").write("1\n")), "XCHK"),
        "xchk_b16_timeout": (lambda d: (os.remove(os.path.join(d, "B16.cert.json")),
                                        open(os.path.join(d, "B16_cert.out.rc"), "w").write("124\n")), "XCHK"),
        "wrong_fc_sha": (lambda d: _all_routes(d, GOOD["B16"], sha="0" * 64), "IMP"),
        "sabotaged_route": (lambda d: _all_routes(d, GOOD["B16"], sab=1), "IMP"),
        "probe_fail_route": (lambda d: _all_routes(d, GOOD["B16"], probe="fail"), "IMP"),
        "selfcheck_viol_route": (lambda d: _all_routes(d, GOOD["B16"], viol=3), "IMP"),
        "wrongM": (lambda d: [_w(d, f"{k}.fc.json", _fc(8, R, GOOD["B16"])) for k, (M, R) in ROUTES.items()], "IMP"),
        "wrongR": (lambda d: [_w(d, f"{k}.fc.json", _fc(9, R + 1, GOOD["B16"])) for k, (M, R) in ROUTES.items()], "IMP"),
        "wrongD": (lambda d: _all_routes(d, GOOD["B16"], D=2 ** 20), "IMP"),
        "imp_at_bar": (lambda d: _all_routes(d, IMP_BAR), "IMP"),
        "p2_low": (lambda d: _all_routes(d, P2_THR - e), "P2"),
        "above_ceiling": (lambda d: _all_routes(d, U9 + e), "SANE"),
        "nl_at_null": (lambda d: _all_routes(d, NL_BAR), "NL"),
        "p230_low": (lambda d: _all_routes(d, P230_THR - e), "P230"),
        "scorer_loose_ge": ("LOOSE_GE", "SCORER_CTRL"),
        "scorer_loose_gt": ("LOOSE_GT", "SCORER_CTRL"),
    }
    ok = True
    base = tempfile.mkdtemp(prefix="sc2st_")
    try:
        # honest folder: every CORE item passes; the REACH items fail on the synthetic values (L9 0.2235 < 0.230),
        # so the honest core_verdict is HOLD and the overall verdict FAILED on P230 only
        d = os.path.join(base, "good"); os.makedirs(d); _good(d)
        v, f = score(d)
        o = rd(d, "VERDICT.json")
        if o["core_verdict"] != "HOLD" or f != ["P230"]:
            print("SELFTEST FAIL: honest folder not core-HOLD with only P230 failing", f); ok = False
        d = os.path.join(base, "good_all"); os.makedirs(d); _good(d); _all_routes(d, Fraction("0.231"))
        v, f = score(d)
        if v != "HOLD":
            print("SELFTEST FAIL: all-pass folder not HOLD", f); ok = False
        for name, (mut, expect) in muts.items():
            d = os.path.join(base, name); os.makedirs(d); _good(d); _all_routes(d, Fraction("0.231"))
            if name in ("xchk_differ", "gb_disagree", "flip_high", "drop_void", "xchk_missing", "xchk_is_fastcert",
                        "xchk_b17_differ", "xchk_b16_lost", "gb_b17_missing", "gb_b16_lost"):
                _good(d)       # these mutate the per-route GOOD values
            ge_saved, gt_saved = ge, gt
            if mut == "LOOSE_GE":
                ge = lambda a, b: bool(a >= b - Fraction(1, 10 ** 9))
            elif mut == "LOOSE_GT":
                gt = lambda a, b: bool(a >= b)
            else:
                mut(d)
            try:
                v, f = score(d)
            finally:
                ge, gt = ge_saved, gt_saved
            caught = v == "FAILED" and expect in f
            print(f"mutation {name:20s} expect {expect:11s} -> {'CAUGHT' if caught else 'MISSED'} {f}")
            ok = ok and caught
        # headline: a lost route + failed steps are named in VERDICT.json and verdict.txt
        d = os.path.join(base, "route_lost"); os.makedirs(d); _good(d)
        os.remove(os.path.join(d, "A19.fc.json"))
        _w(d, "B17.fc.json", _fc(9, 17, 0, "REJECT", "unreadable scheme file"))
        for f_ in ("B17.cert.json", "B17.gb.json"):
            os.remove(os.path.join(d, f_))
        for n_, rc_ in (("A19_gen", 1), ("A19_fc", 0), ("B17_pol", 124)):
            with open(os.path.join(d, n_ + ".out.rc"), "w") as f:
                f.write(f"{rc_}\n")
        v, f = score(d)
        o = rd(d, "VERDICT.json")
        with open(os.path.join(d, "verdict.txt"), encoding="utf-8") as fh:
            vt = fh.read()
        hl = (o["routes_lost"] == ["A19", "B17"] and set(o["step_errors"]) == {"A19_gen", "B17_pol"}
              and o["step_errors"]["B17_pol"]["meaning"] == "timeout" and "routes_lost: A19, B17" in vt
              and "A19_gen(rc=1)" in vt and o["core_verdict"] == "HOLD")
        print(f"headline route_lost/step_errors -> {'CAUGHT' if hl else 'MISSED'} {o['routes_lost']} {sorted(o['step_errors'])}")
        ok = ok and hl
        # tolerated case: the stretch route B17 has a VALID fastcert (it carries L_9) but its cert.py step hit the wall
        # line: XCHK still passes on B16, the row says "not cross-checked", and L9_route_crosschecked_by_certpy is false
        d = os.path.join(base, "b17_wall"); os.makedirs(d); _good(d)
        os.remove(os.path.join(d, "B17.cert.json"))
        with open(os.path.join(d, "B17_cert.out.rc"), "w") as f:
            f.write("125\n")
        v, f = score(d)
        o = rd(d, "VERDICT.json")
        tw = (o["items"]["XCHK"]["pass"] and str(o["items"]["XCHK"]["info"]["B17"]).startswith("not cross-checked")
              and o["descriptive"]["L9_route_crosschecked_by_certpy"] is False and o["core_verdict"] == "HOLD")
        print(f"tolerated B17 cert.py wall line -> {'OK' if tw else 'WRONG'}")
        ok = ok and tw
        # tolerated: B17 cert.py AND gbcheck killed at the memcap cap (rc 137, outputs missing) -> XCHK / GB pass on B16,
        # rows say 137 "memcap cap hit", step_errors carry the 137 label, core HOLD
        d = os.path.join(base, "b17_cap137"); os.makedirs(d); _good(d)
        for f_, s_ in (("B17.cert.json", "B17_cert"), ("B17.gb.json", "B17_gb")):
            os.remove(os.path.join(d, f_))
            with open(os.path.join(d, s_ + ".out.rc"), "w") as f:
                f.write("137\n")
        v, f = score(d)
        o = rd(d, "VERDICT.json")
        tc = (o["items"]["XCHK"]["pass"] and o["items"]["GB"]["pass"] and "137" in str(o["items"]["XCHK"]["info"]["B17"])
              and "memcap cap hit" in str(o["items"]["GB"]["info"]["B17"])
              and o["step_errors"]["B17_cert"]["meaning"] == "memcap cap hit" and o["core_verdict"] == "HOLD")
        print(f"tolerated B17 cert.py+gbcheck rc 137 -> {'OK' if tc else 'WRONG'}")
        ok = ok and tc
        # tolerated: a truncated (unparseable) B17.fc.json is a lost route, not a scoring crash (XCHK / GB still pass)
        d = os.path.join(base, "b17_truncated"); os.makedirs(d); _good(d)
        with open(os.path.join(d, "B17.fc.json"), "w") as f:
            f.write('{"verdict": "VAL')
        v, f = score(d)
        o = rd(d, "VERDICT.json")
        tt = (o["items"]["XCHK"]["pass"] and o["items"]["GB"]["pass"] and "B17" in o["routes_lost"]
              and o["core_verdict"] == "HOLD")
        print(f"tolerated truncated B17.fc.json -> {'OK' if tt else 'WRONG'}")
        ok = ok and tt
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
