"""BAR-GL3B verdict script. Scores the transcripts run_gl3b.sh wrote into a run folder against the sealed plan
(plan_gl3b.json); runs no checker itself. Exit 0 = HOLD, 1 = FAILED. Every item is scored on its own: an error while
scoring one item (missing transcript, unparsable line, Traceback, wrong exit code) fails THAT item, and the others are
still scored. Writes <rundir>/verdict.json (plain str/bool values).
Exact rational comparisons only (fractions.Fraction); no float formatting of bounds.
usage: verdict_gl3b.py RUNDIR [--plan PLAN.json]
       verdict_gl3b.py --selftest   (synthetic transcripts: the good set must HOLD; each bad set must FAIL exactly the
                                    item(s) it breaks)"""
import sys, re, os, json
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan_gl3b.json")

A_HEAD = re.compile(r"^cert \S+: M=(\d+) K=(\d+) k=(\d+) states=\d+ state-actions=\d+ \(all checked\); "
                    r"T rows in open simplex: PASS", re.M)
A_RHO = re.compile(r"^  rho_up <= (\d\.\d{12}) \(exact rational, rounded UP\)  \[15 dp: (\d\.\d{15})\]", re.M)
A_SELF = re.compile(r"\(S1\) kernel vs balls PASS  \(S3\) recursion vs paths PASS  \(S4\) certificate g_up vs paths "
                    r"(PASS|skipped \(large\))")
A_CLAIM = re.compile(r"^  claim U = (\S+): (ACCEPTED|REJECTED \((\d+) violated state-actions\))\s*$", re.M)
VERD = re.compile(r"^VERDICT: (PASS|FAIL)\s*$", re.M)
# ref_ceil.py prints f"0.{dec:015d}" with dec = ceil(1e15 * rho) (ref_ceil.py line 88); a value >= 1 shows 16+ digits
R_RHO = re.compile(r": M=(\d+) k=(\d+) rho_up\(ref, rounded up 15dp\) = 0\.(\d{15,})  argmax=", re.M)
F_HEAD = re.compile(r"^floor_cert: M=(\d+) K=2 input=(\S+) \(sha256 \w+\) N=(\d+)\s*$", re.M)
F_HID = re.compile(r"^  hidden states (\d+); pi unique \(rank n-1 checked\), exact;", re.M)
F_LO = re.compile(r"^  CERTIFIED L_N >= (-?\d+\.\d{14}) \(rounded DOWN\)\s*$", re.M)
F_CLAIM = re.compile(r"^  claim L = (\S+): (ACCEPTED|REJECTED)\s*$", re.M)
E_HEAD = re.compile(r"^floor_exact_K: M=(\d+) K=(\d+) a=(\S+) N=(\d+): hidden states (\d+); pi unique, exact", re.M)
E_LO = re.compile(r"^  L_N >= (-?\d\.\d{12}) \(lower endpoint, rounded DOWN\)\s*$", re.M)
E_SELF = re.compile(r"\(F1\) kernel vs balls PASS  \(F2\) words vs ball paths \(len<=3\) PASS  \(F3\) PASS")
E_CLAIM = re.compile(r"^  claim L = (\S+): (ACCEPTED|REJECTED)\s*$", re.M)
F_KER = re.compile(r"^  published kernel sha256 ([0-9a-f]{16}), trapcommon ([0-9a-f]{16})\s*$", re.M)
F_E = re.compile(r"^  rigorous kernel error bound E <= (\d\.\d{3}e-\d+) \(rounded UP\)\s*$", re.M)
E_ENC = re.compile(r"^  L_N enclosure \[(-?\d+\.\d+) \+/- ([0-9.]+e-\d+)\]\s*$", re.M)
KPIN = {}   # set by score(): {"cert_backward2.py": sha16, "trapcommon.py": sha16}
B_LO = re.compile(r"^  L_N >= (\d\.\d{12}) \(lower endpoint, rounded DOWN\)  \[15 dp: (\d\.\d{15})\]", re.M)
B_SELF = re.compile(r"\(F1\) kernel vs balls PASS  \(F2\) word probabilities vs ball paths \(len<=4\) PASS  "
                    r"\(F3\) word sums = 1 at every length PASS")


class Bad(Exception):
    pass


def chk(c, msg):
    if not c:
        raise Bad(msg)


def get(T, name, rc_want=0):
    chk(name in T, f"missing transcript {name}")
    txt, rc = T[name]
    chk("Traceback" not in txt, f"Traceback in {name}")
    chk(rc == rc_want, f"{name}: exit code {rc}, want {rc_want}")
    return txt


def one(rx, txt, name, what):
    m = rx.findall(txt)
    chk(len(m) == 1, f"{name}: want exactly one {what} line, found {len(m)}")
    return m[0]


def A_ok(T, name, M, K, k, claim, accept):
    """Instrument A transcript: header, self-tests, claim line and verdict as planned. Returns exact rho_up (15 dp)."""
    txt = get(T, name, 0 if accept else 1)
    h = one(A_HEAD, txt, name, "header")
    chk((int(h[0]), int(h[1]), int(h[2])) == (M, K, k), f"{name}: header {h} != {(M, K, k)}")
    r12, r15 = one(A_RHO, txt, name, "rho_up")
    one(A_SELF, txt, name, "self-test PASS")
    c = one(A_CLAIM, txt, name, "claim")
    chk(c[0] == claim, f"{name}: claim line {c[0]} != planned {claim}")
    if accept:
        chk(c[1] == "ACCEPTED", f"{name}: claim not ACCEPTED")
        chk(Fr(r12) <= Fr(claim), f"{name}: printed rho_up {r12} > claim {claim}")
        chk(one(VERD, txt, name, "VERDICT") == "PASS", f"{name}: VERDICT not PASS")
    else:
        chk(c[1].startswith("REJECTED") and int(c[2]) >= 1, f"{name}: claim not REJECTED")
        chk(Fr(r15) > Fr(claim), f"{name}: printed 15-dp rho_up {r15} not above the null claim")
        chk(one(VERD, txt, name, "VERDICT") == "FAIL", f"{name}: VERDICT not FAIL")
    return Fr(r15)


def R_val(T, name, M, k):
    txt = get(T, name, 0)
    m = one(R_RHO, txt, name, "ref rho_up")
    chk((int(m[0]), int(m[1])) == (M, k), f"{name}: ref header {(m[0], m[1])} != {(M, k)}")
    return Fr(int(m[2]), 10 ** 15)


def F_ok(T, name, M, N, claim, accept):
    txt = get(T, name, 0 if accept else 1)
    h = one(F_HEAD, txt, name, "floor header")
    chk((int(h[0]), int(h[2])) == (M, N), f"{name}: floor header {(h[0], h[2])} != {(M, N)}")
    one(F_HID, txt, name, "hidden/pi line")
    kk = one(F_KER, txt, name, "published kernel sha line")
    chk(kk == (KPIN.get("cert_backward2.py"), KPIN.get("trapcommon.py")), f"{name}: kernel sha {kk} != pinned")
    lo = Fr(one(F_LO, txt, name, "CERTIFIED"))
    if claim is not None:
        c = one(F_CLAIM, txt, name, "claim")
        chk(c[0] == claim, f"{name}: claim line {c[0]} != planned {claim}")
        chk(c[1] == ("ACCEPTED" if accept else "REJECTED"), f"{name}: claim {c[1]}, planned "
            f"{'ACCEPTED' if accept else 'REJECTED'}")
        chk((lo >= Fr(claim)) == accept, f"{name}: printed endpoint vs claim disagrees with the plan")
    chk(one(VERD, txt, name, "VERDICT") == ("PASS" if accept else "FAIL"), f"{name}: VERDICT")
    return lo


def E_ok(T, name, M, K, N, claim, accept, a=None):
    txt = get(T, name, 0 if accept else 1)
    h = one(E_HEAD, txt, name, "header")
    chk((int(h[0]), int(h[1]), int(h[3])) == (M, K, N), f"{name}: header {h} != {(M, K, N)}")
    chk(a is None or Fr(h[2]) == Fr(a), f"{name}: input a={h[2]} != planned {a}")
    lo = Fr(one(E_LO, txt, name, "L_N"))
    one(E_SELF, txt, name, "self-test PASS")
    c = one(E_CLAIM, txt, name, "claim")
    chk(c[0] == claim, f"{name}: claim line {c[0]} != planned {claim}")
    chk(c[1] == ("ACCEPTED" if accept else "REJECTED"), f"{name}: claim {c[1]}")
    chk((lo >= Fr(claim)) == accept, f"{name}: printed endpoint vs claim disagrees with the plan")
    chk(one(VERD, txt, name, "VERDICT") == ("PASS" if accept else "FAIL"), f"{name}: VERDICT")
    return lo


def B_val(T, name):
    txt = get(T, name, 0)
    one(B_SELF, txt, name, "Instrument B self-tests")
    return Fr(one(B_LO, txt, name, "Instrument B L_N")[1])


def score(T, P):
    items = {}

    def item(iid, fn):
        try:
            fn(); items[iid] = (True, "")
        except Bad as e:
            items[iid] = (False, str(e))
        except Exception as e:  # any scoring error fails only this item
            items[iid] = (False, f"{type(e).__name__}: {e}")
    U = {c["id"]: Fr(c["claim"]) for c in P["ceil"]}
    L = {f["id"]: Fr(f["claim"]) for f in P["floor"] + P["floorK"]}
    L.update({c["id"]: Fr(c["value"]) for c in P.get("cited_floor", [])})
    U.update({p["id"]: Fr(p["as_ceiling"]) for p in P["pc_ceil"] if "as_ceiling" in p})
    L.update({p["id"]: Fr(p["as_floor"]) for p in P["pc_floor"] if "as_floor" in p})
    KPIN.clear(); KPIN.update({os.path.basename(k["path"]): k["sha256"][:16] for k in P["kernel_pins"]})
    # H0: the run's hashes.txt shows the pinned published kernel files (full sha256)
    def h0():
        txt = get(T, "hashes.txt", 0)
        rows = [l.split() for l in txt.splitlines() if l.strip()]
        for k in P["kernel_pins"]:
            chk(any(r[0] == k["sha256"] and r[-1].lstrip("*").endswith(os.path.basename(k["path"])) for r in rows),
                f"hashes.txt: {k['path']} not at pinned sha256 {k['sha256'][:16]}")
    item("H0", h0)
    # K0: plan constants
    def k0():
        for c in P["ceil"]:
            chk(Fr(c["claim"]) - Fr(c["null_claim"]) == Fr("1e-12"), f"{c['id']}: null claim != claim - 1e-12")
        for f in P["floor"]:
            chk(Fr(f["null_claim"]) - Fr(f["claim"]) == Fr("1e-10"), f"{f['id']}: null claim != claim + 1e-10")
        for f in P["floor"]:
            chk(f["N4"] == f["N"], f"{f['id']}: N4 null must run at the planned N")
        for f in P["floorK"]:
            chk(Fr(f["null_a"]) == Fr(1, f["K"]), f"{f['id']}: wrong-input null must be a = 1/K")
        for row in P["rows"]:
            chk(L[row["floor"]] < U[row["ceil"]], f"row {row['row']}: floor >= ceiling")
    item("K0", k0)
    for c in P["ceil"]:
        def fc(c=c):
            v = A_ok(T, "a_" + c["id"], c["M"], c["K"], c["k"], c["claim"], True)
            if c.get("ref"):
                rv = R_val(T, "r_" + c["id"], c["M"], c["k"])
                chk(rv <= Fr(c["claim"]), f"{c['id']}: ref value {rv} > claim")
                chk(rv == v, f"{c['id']}: ref 15 dp {rv} != A 15 dp {v}")
        item("X " + c["id"], fc)

        def fn1(c=c):
            A_ok(T, "n1_" + c["id"], c["M"], c["K"], c["k"], c["null_claim"], False)
        item("N1 " + c["id"], fn1)
    for c in P["null_T"]:
        def fn2(c=c):
            cc = next(x for x in P["ceil"] if x["id"] == c)
            A_ok(T, "n2_" + c, cc["M"], cc["K"], cc["k"], cc["claim"], False)
            if cc.get("ref"):
                chk(R_val(T, "rn2_" + c, cc["M"], cc["k"]) > Fr(cc["claim"]), f"{c}: ref did not reject the null")
        item("N2 " + c, fn2)
    for f in P["floor"]:
        def ff(f=f):
            F_ok(T, "f_" + f["id"], f["M"], f["N"], f["claim"], True)
        item("X " + f["id"], ff)

        def fn5(f=f):
            F_ok(T, "n5_" + f["id"], f["M"], f["N"], f["null_claim"], False)
        item("N5 " + f["id"], fn5)

        def fn4(f=f):
            F_ok(T, "n4_" + f["id"], f["M"], f["N4"], f["claim"], False)
        item("N4 " + f["id"], fn4)
    for f in P["floorK"]:
        def fk(f=f):
            E_ok(T, "e_" + f["id"], f["M"], f["K"], f["N"], f["claim"], True, f["a"])
        item("X " + f["id"], fk)

        def fk5(f=f):
            E_ok(T, "en5_" + f["id"], f["M"], f["K"], f["N"], f["null_claim"], False, f["a"])
        item("N5 " + f["id"], fk5)

        def fna(f=f):
            E_ok(T, "na_" + f["id"], f["M"], f["K"], f["N"], f["claim"], False, f["null_a"])
        item("NA " + f["id"], fna)
    for x in P["xcheck"]:
        def fx(x=x):
            a = F_ok(T, "fx_" + x["id"], x["M"], x["N"], None, True)
            b = B_val(T, "bx_" + x["id"])
            chk(abs(a - b) <= Fr("1e-12"), f"{x['id']}: floor_cert {a} vs Instrument B {b} differ by > 1e-12")
        item("XC " + x["id"], fx)
    for p in P["pc_ceil"]:
        def fp(p=p):
            txt = get(T, "pc_" + p["id"], 0)
            r12, r15 = one(A_RHO, txt, "pc_" + p["id"], "rho_up")
            chk(r15 == p["value15"], f"{p['id']}: 15 dp {r15} != published {p['value15']}")
        item("PC " + p["id"], fp)
    for p in P["pc_floor"]:
        def fq(p=p):
            v = F_ok(T, "pc_" + p["id"], p["M"], p["N"], None, True)
            E = Fr(one(F_E, get(T, "pc_" + p["id"], 0), "pc_" + p["id"], "kernel error bound"))
            win = E + Fr(p["extra"])
            chk(v <= Fr(p["value"]), f"{p['id']}: endpoint {v} above the target {p['value']}")
            chk(Fr(p["value"]) - v <= win, f"{p['id']}: endpoint {v} more than E + {p['extra']} below {p['value']}")
            if "as_floor" in p:
                chk(v >= Fr(p["as_floor"]), f"{p['id']}: endpoint {v} below its use as a floor {p['as_floor']}")
        item("PC " + p["id"], fq)
    for p in P.get("pc_floorK", []):
        def fe(p=p):
            nm = "pc_" + p["id"]
            txt = get(T, nm, 0)
            h = one(E_HEAD, txt, nm, "header")
            chk((int(h[0]), int(h[1]), Fr(h[2]), int(h[3])) == (p["M"], p["K"], Fr(p["a"]), p["N"]), f"{nm}: header {h}")
            one(E_SELF, txt, nm, "self-test PASS")
            mid, rad = one(E_ENC, txt, nm, "L_N enclosure")
            lo, hi = Fr(mid) - Fr(rad), Fr(mid) + Fr(rad)
            t0, t1 = Fr(p["value"]), Fr(p["value"]) + Fr(p["width"])
            chk(lo <= t1 and hi >= t0, f"{nm}: enclosure [{mid} +/- {rad}] misses the target [{p['value']}, +{p['width']}]")
            chk(one(VERD, txt, nm, "VERDICT") == "PASS", f"{nm}: VERDICT")
        item("PC " + p["id"], fe)
    for s in P["sep"]:
        def fs(s=s):
            chk(L[s["floor"]] - U[s["ceil"]] > 0, f"{s['id']}: floor {L[s['floor']]} <= ceiling {U[s['ceil']]}")
            chk(items.get("X " + s["ceil"], items.get("PC " + s["ceil"], (False,)))[0],
                f"{s['id']}: its ceiling item failed")
            if s["ceil"] in [p["id"] for p in P["pc_ceil"]]:
                pv = next(p for p in P["pc_ceil"] if p["id"] == s["ceil"])
                chk(Fr(pv["value15"]) <= Fr(pv["as_ceiling"]), f"{s['id']}: cited ceiling below its 15-dp value")
            fid = s["floor"]
            if fid in [c["id"] for c in P.get("cited_floor", [])]:
                return
            chk(items.get("X " + fid, items.get("PC " + fid, (False,)))[0], f"{s['id']}: its floor item failed")
        item("SEP " + s["id"], fs)
    ok = all(v[0] for v in items.values())
    return ok, items


def load_run(rundir):
    T = {}
    for fn in os.listdir(rundir):
        if fn.endswith(".out"):
            name = fn[:-4]
            txt = open(os.path.join(rundir, fn), errors="replace").read()
            rcf = os.path.join(rundir, name + ".rc")
            rc = int(open(rcf).read().strip()) if os.path.exists(rcf) else -999
            T[name] = (txt, rc)
    hp = os.path.join(rundir, "hashes.txt")
    if os.path.exists(hp):
        T["hashes.txt"] = (open(hp, errors="replace").read(), 0)
    return T


# ------------------------------------------------------------------ self-test
def synth(P):
    """a transcript set that must HOLD for plan P."""
    T = {}
    KP = {os.path.basename(k["path"]): k["sha256"][:16] for k in P["kernel_pins"]}
    T["hashes.txt"] = ("".join(f"{k['sha256']} *{k['path']}\n" for k in P["kernel_pins"]), 0)

    def a_txt(M, K, k, rho12, rho15, claim, acc):
        s = (f"sha256 0\ncert x.json: M={M} K={K} k={k} states=1 state-actions=2 (all checked); T rows in open simplex: PASS\n"
             f"  rho_up <= {rho12} (exact rational, rounded UP)  [15 dp: {rho15}]  argmax (z, x_1..x_k, a) = (0, '0', 0)\n"
             f"  span h <= 1\n  (S1) kernel vs balls PASS  (S3) recursion vs paths PASS  (S4) certificate g_up vs paths PASS\n")
        s += f"  claim U = {claim}: " + ("ACCEPTED\nVERDICT: PASS\n" if acc else "REJECTED (3 violated state-actions)\nVERDICT: FAIL\n")
        return s

    def f_txt(M, N, lo14, claim, acc):
        s = (f"floor_cert: M={M} K=2 input=x.txt (sha256 0) N={N}\n"
             f"  published kernel sha256 {KP['cert_backward2.py']}, trapcommon {KP['trapcommon.py']}\n"
             f"  hidden states 6; pi unique (rank n-1 checked), exact; amin 1; nb 1\n"
             f"  rigorous kernel error bound E <= 1.000e-13 (rounded UP)\n  CERTIFIED L_N >= {lo14} (rounded DOWN)\n")
        if claim is not None:
            s += f"  claim L = {claim}: " + ("ACCEPTED\n" if acc else "REJECTED\n")
        return s + ("VERDICT: PASS\n" if acc else "VERDICT: FAIL\n")

    def e_txt(M, K, N, lo12, claim, acc, a="1/2"):
        return (f"floor_exact_K: M={M} K={K} a={a} N={N}: hidden states 6; pi unique, exact\n  L_N >= {lo12} (lower endpoint, rounded DOWN)\n"
                f"  (F1) kernel vs balls PASS  (F2) words vs ball paths (len<=3) PASS  (F3) PASS\n  claim L = {claim}: "
                + ("ACCEPTED\nVERDICT: PASS\n" if acc else "REJECTED\nVERDICT: FAIL\n"))

    for c in P["ceil"]:
        U = Fr(c["claim"])
        v15 = dec(U - Fr("3e-13"), 15)
        T["a_" + c["id"]] = (a_txt(c["M"], c["K"], c["k"], c["claim"], v15, c["claim"], True), 0)
        T["n1_" + c["id"]] = (a_txt(c["M"], c["K"], c["k"], c["claim"], v15, c["null_claim"], False), 1)
        if c.get("ref"):
            T["r_" + c["id"]] = (f"x.json: M={c['M']} k={c['k']} rho_up(ref, rounded up 15dp) = {v15}  argmax=(0) max ball rad 1e-70\n", 0)
    for cid in P["null_T"]:
        c = next(x for x in P["ceil"] if x["id"] == cid)
        hi = dec(Fr(c["claim"]) + Fr("0.01"), 15)
        T["n2_" + cid] = (a_txt(c["M"], c["K"], c["k"], dec(Fr(c["claim"]) + Fr("0.01"), 12), hi, c["claim"], False), 1)
        if c.get("ref"):
            T["rn2_" + cid] = (f"x.json: M={c['M']} k={c['k']} rho_up(ref, rounded up 15dp) = {hi}  argmax=(0) max ball rad 1e-70\n", 0)
    for f in P["floor"]:
        lo = dec(Fr(f["claim"]) + Fr("2e-14"), 14)
        T["f_" + f["id"]] = (f_txt(f["M"], f["N"], lo, f["claim"], True), 0)
        T["n5_" + f["id"]] = (f_txt(f["M"], f["N"], lo, f["null_claim"], False), 1)
        T["n4_" + f["id"]] = (f_txt(f["M"], f["N4"], dec(Fr(f["claim"]) - Fr("0.05"), 14), f["claim"], False), 1)
    for f in P["floorK"]:
        lo = dec(Fr(f["claim"]), 12)
        T["e_" + f["id"]] = (e_txt(f["M"], f["K"], f["N"], lo, f["claim"], True, f["a"]), 0)
        T["en5_" + f["id"]] = (e_txt(f["M"], f["K"], f["N"], lo, f["null_claim"], False, f["a"]), 1)
        T["na_" + f["id"]] = (e_txt(f["M"], f["K"], f["N"], dec(Fr(f["claim"]) - Fr("0.05"), 12), f["claim"], False, f["null_a"]), 1)
    for x in P["xcheck"]:
        T["fx_" + x["id"]] = (f_txt(x["M"], x["N"], "0.40000000000000", None, True), 0)
        T["bx_" + x["id"]] = ("floor: ...\n  L_N >= 0.400000000000 (lower endpoint, rounded DOWN)  [15 dp: 0.400000000000000]\n"
                              "  (F1) kernel vs balls PASS  (F2) word probabilities vs ball paths (len<=4) PASS  (F3) word sums = 1 at every length PASS\nVERDICT: PASS\n", 0)
    for p in P["pc_ceil"]:
        T["pc_" + p["id"]] = (a_txt(1, 2, 1, dec(Fr(p["value15"]), 12, up=True), p["value15"], "9", True).replace("  claim U = 9: ACCEPTED\n", ""), 0)
    for p in P["pc_floor"]:
        T["pc_" + p["id"]] = (f_txt(p["M"], p["N"], dec(Fr(p["value"]), 14), None, True), 0)
    for p in P.get("pc_floorK", []):
        T["pc_" + p["id"]] = (f"floor_exact_K: M={p['M']} K={p['K']} a={p['a']} N={p['N']}: hidden states 6; pi unique, exact\n"
                              f"  L_N enclosure [{dec(Fr(p['value']) + Fr(p['width']) / 2, 20)} +/- 1.00e-21]\n"
                              "  (F1) kernel vs balls PASS  (F2) words vs ball paths (len<=3) PASS  (F3) PASS\nVERDICT: PASS\n", 0)
    return T


def dec(x, d, up=False):
    """exact decimal string of x truncated (floor) or rounded up to d places; x >= 0."""
    s = 10 ** d
    n = (x.numerator * s) // x.denominator
    if up and Fr(n, s) < x:
        n += 1
    return f"{n // s}.{n % s:0{d}d}"


def selftest():
    P = json.load(open(PLAN))
    good = synth(P)
    ok, items = score(good, P)
    allok = ok
    print(f"good set: {'HOLD' if ok else 'FAILED'} ({sum(v[0] for v in items.values())}/{len(items)})")
    for k, v in items.items():
        if not v[0]:
            print("   ", k, v[1])
    bads = []
    c0 = P["ceil"][0]["id"]; f0 = P["floor"][0]["id"]
    # bad 1: ceiling claim rejected
    B = dict(good); t, r = B["a_" + c0]; B["a_" + c0] = (t.replace("ACCEPTED", "REJECTED (1 violated state-actions)"), 1)
    bads.append(("a ceiling REJECTED", B, {"X " + c0} | {"SEP " + s["id"] for s in P["sep"] if s["ceil"] == c0}))
    # bad 2: missing floor transcript
    B = dict(good); del B["f_" + f0]
    bads.append(("missing floor transcript", B, {"X " + f0} | {"SEP " + s["id"] for s in P["sep"] if s["floor"] == f0}))
    # bad 3: null not rejected
    B = dict(good); t, r = B["n1_" + c0]; B["n1_" + c0] = (t.replace("REJECTED (3 violated state-actions)", "ACCEPTED").replace("VERDICT: FAIL", "VERDICT: PASS"), 0)
    bads.append(("N1 null accepted", B, {"N1 " + c0}))
    # bad 4: Traceback in a floor null
    B = dict(good); t, r = B["n5_" + f0]; B["n5_" + f0] = (t + "Traceback (most recent call last):\n", r)
    bads.append(("Traceback", B, {"N5 " + f0}))
    # bad 5: xcheck disagreement
    if P["xcheck"]:
        x0 = P["xcheck"][0]["id"]
        B = dict(good); t, r = B["bx_" + x0]; B["bx_" + x0] = (t.replace("[15 dp: 0.400000000000000]", "[15 dp: 0.400000000010000]"), r)
        bads.append(("xcheck mismatch", B, {"XC " + x0}))
    # bad 6: published control off by one unit
    p0 = P["pc_ceil"][0]
    B = dict(good); t, r = B["pc_" + p0["id"]]
    v = p0["value15"]; w = dec(Fr(v) + Fr("1e-15"), 15)
    B["pc_" + p0["id"]] = (t.replace(f"[15 dp: {v}]", f"[15 dp: {w}]"), r)
    bads.append(("PC off by 1e-15", B, {"PC " + p0["id"]} | {"SEP " + s["id"] for s in P["sep"] if s["ceil"] == p0["id"]}))
    # bad 7: wrong exit code on a stated floor
    B = dict(good); t, r = B["f_" + f0]; B["f_" + f0] = (t, 1)
    bads.append(("rc 1 on a stated floor", B, {"X " + f0} | {"SEP " + s["id"] for s in P["sep"] if s["floor"] == f0}))
    # bad 8: ceiling header with the wrong M
    B = dict(good); t, r = B["a_" + c0]; c0M = P["ceil"][0]["M"]
    B["a_" + c0] = (t.replace(f"M={c0M} K=", f"M={c0M + 7} K="), r)
    bads.append(("wrong M in header", B, {"X " + c0} | {"SEP " + s["id"] for s in P["sep"] if s["ceil"] == c0}))
    # bad 9: floorK claim mismatched
    if P["floorK"]:
        e0 = P["floorK"][0]["id"]
        B = dict(good); t, r = B["e_" + e0]; B["e_" + e0] = (t.replace(f"claim L = {P['floorK'][0]['claim']}", "claim L = 0.1"), r)
        bads.append(("floorK claim line differs", B, {"X " + e0} | {"SEP " + s["id"] for s in P["sep"] if s["floor"] == e0}))
    # bad 10: a floor transcript shows a different published kernel
    B = dict(good); t, r = B["f_" + f0]; kp = P["kernel_pins"][0]["sha256"][:16]
    B["f_" + f0] = (t.replace(f"kernel sha256 {kp}", "kernel sha256 " + "0" * 16), r)
    bads.append(("kernel sha changed", B, {"X " + f0} | {"SEP " + s["id"] for s in P["sep"] if s["floor"] == f0}))
    # bad 11: hashes.txt pin mismatch
    B = dict(good); B["hashes.txt"] = (good["hashes.txt"][0].replace(P["kernel_pins"][1]["sha256"], "1" * 64), 0)
    bads.append(("hashes pin mismatch", B, {"H0"}))
    # bad 12: PC floor endpoint drifts below target by more than E + extra
    q0 = P["pc_floor"][0]; B = dict(good); t, r = B["pc_" + q0["id"]]
    B["pc_" + q0["id"]] = (t.replace(f"L_N >= {dec(Fr(q0['value']), 14)}", f"L_N >= {dec(Fr(q0['value']) - Fr('2e-13'), 14)}"), r)
    bads.append(("PC floor drift", B, {"PC " + q0["id"]} | {"SEP " + s["id"] for s in P["sep"] if s["floor"] == q0["id"]}))
    # bad 13: wrong-input null accepted
    if P["floorK"]:
        e0 = P["floorK"][0]["id"]; B = dict(good); t, r = B["na_" + e0]
        B["na_" + e0] = (t.replace("REJECTED\nVERDICT: FAIL", "ACCEPTED\nVERDICT: PASS"), 0)
        bads.append(("wrong-input null accepted", B, {"NA " + e0}))
    # bad 14: floor_exact_K positive control off target
    if P.get("pc_floorK"):
        k0p = P["pc_floorK"][0]; B = dict(good); t, r = B["pc_" + k0p["id"]]
        B["pc_" + k0p["id"]] = (re.sub(r"enclosure \[\S+", "enclosure [0.4", t), r)
        bads.append(("PF_EK off target", B, {"PC " + k0p["id"]}))
    for desc, B, want in bads:
        ok, items = score(B, P)
        failed = {k for k, v in items.items() if not v[0]}
        good_b = (not ok) and failed == want
        allok = allok and good_b
        print(f"bad set '{desc}': {'ok' if good_b else 'WRONG'} (failed {sorted(failed)}, want {sorted(want)})")
    # json bools are real bools
    js = json.loads(json.dumps({k: {"pass": v[0], "why": v[1]} for k, v in items.items()}))
    jb = all(isinstance(v["pass"], bool) for v in js.values())
    allok = allok and jb
    print("json bools:", "ok" if jb else "WRONG")
    print("SELFTEST", "PASS" if allok else "FAIL")
    return 0 if allok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(selftest())
    if "--plan" in a:
        i = a.index("--plan"); PLAN = a[i + 1]; del a[i:i + 2]
    if len(a) != 1:
        print(__doc__); sys.exit(2)
    P = json.load(open(PLAN))
    T = load_run(a[0])
    ok, items = score(T, P)
    for k, v in items.items():
        print(f"{'PASS' if v[0] else 'FAIL'}  {k}" + (f"  -- {v[1]}" if v[1] else ""))
    print(f"{sum(v[0] for v in items.values())}/{len(items)} items pass")
    print("VERDICT:", "HOLD" if ok else "FAILED")
    json.dump({"verdict": "HOLD" if ok else "FAILED",
               "items": {k: {"pass": bool(v[0]), "why": str(v[1])} for k, v in items.items()}},
              open(os.path.join(a[0], "verdict.json"), "w"), indent=1)
    sys.exit(0 if ok else 1)
