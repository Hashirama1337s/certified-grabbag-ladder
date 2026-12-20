"""BAR-TD2C verdict script.  Scores the transcripts that run_td2c.sh wrote into a run folder; runs nothing itself.
Exit 0 = HOLD, 1 = FAILED.  Every item is scored on its own: an error while scoring one item (missing transcript,
unparsable line, exception) fails THAT item with the error text and the others are still scored.
Writes <rundir>/verdict.json (plain str/bool values only; no default= in json.dump).
usage: verdict_td2c.py RUNDIR
       verdict_td2c.py --selftest   (synthetic transcripts: one good set must HOLD, each bad set must FAIL the
                                     item it breaks while every other item still passes)"""
import sys, re, os, json
from fractions import Fraction
from decimal import Decimal, getcontext

# ---- constants (thresholds; the stated gains are the seats' own printed values, PROOF-TD2C.md / seatB REPORT.md)
FLOOR = Fraction("0.57493196741")        # certified trapdoor floor 0.57493196741521 (seal 2cbf9db44e P1) rounded DOWN
FLOOR_SEALED = Fraction("0.57493196741521")
LIT = Fraction("0.572")                  # literature trapdoor floor, bits (arXiv:1911.02113 eq. (18); Chen-Sakai Table I)
PHI = Fraction("0.6942419136")           # log2((1+sqrt 5)/2) = 0.69424191363... rounded DOWN
CERTS = {  # name: (M, k, stated gain)
    "A_M2_k1": (2, 1, "0.574062957915"), "A_M2_k2": (2, 2, "0.554394152747"), "A_M2_k8": (2, 8, "0.543264360099"),
    "B_M2_k12": (2, 12, "0.5426110740845"), "A_M1_k8": (1, 8, "0.694750734145"), "B_M1_k12": (1, 12, "0.6942641276799")}
HEAD = ("A_M2_k2", "A_M2_k8", "B_M2_k12")
NULL1 = {"A_M2_k2": "0.554394152746", "A_M2_k8": "0.543264360098", "B_M2_k12": "0.5426110740835"}
CLAIM = {"floor": "0.57493196741", "572": "0.572", "phi": "0.6942419136"}


def claim_of(cert, test):
    if test in CLAIM:
        return Fraction(CLAIM[test])
    if test == "n1":
        return Fraction(NULL1[cert])
    return Fraction(CERTS[cert][2])           # stated, n2, n3


A_SELF = re.compile(r"\(S1\) kernel PASS\s+\(S2\) DP worst \S+ PASS\s+\(S3\) codes worst I-\(nU\+span\) \S+ PASS\s+"
                    r"self-consistency PASS")
A_HEAD = re.compile(r"^cert \S+: M=(\d+) k=(\d+) states=\d+ state-actions=(\d+) \(all checked\); T in \(0,1\): PASS", re.M)
A_U = re.compile(r"^  U_up <= (\d+\.\d+) \(exact rational, rounded UP\)", re.M)
A_CLAIM = re.compile(r"^  claim U = (\S+): (ACCEPTED|REJECTED \((\d+) violated state-actions\))\s*$", re.M)
A_VERD = re.compile(r"^VERDICT: (PASS|FAIL)\s*$", re.M)
B_STAT = re.compile(r"^(VALID|REJECTED) \| (.*)$", re.M)
B_RHO = re.compile(r"^rho = (\S+)\s*$", re.M)


def get(T, name):
    if name not in T:
        raise KeyError(f"missing transcript {name}")
    return T[name]


def check_A(T, cert, test, accept):
    """seat A checker transcript: self-tests pass, right (M,k), claim parsed and equal to the plan, verdict + rc."""
    txt, rc = get(T, f"a_{cert}_{test}")
    M, k, _ = CERTS[cert]
    if test == "n3":
        M = 1
    if "Traceback" in txt:
        raise ValueError("Traceback in transcript")
    h = A_HEAD.search(txt)
    if not h or (int(h.group(1)), int(h.group(2))) != (M, k):
        raise ValueError(f"header M/k not ({M},{k})")
    if int(h.group(3)) != 2 * (M + 1) * 2 ** k:
        raise ValueError("state-action count wrong")
    if not A_SELF.search(txt):
        raise ValueError("self-test line missing or not PASS")
    u = A_U.search(txt)
    if not u:
        raise ValueError("U_up line missing")
    U = Fraction(u.group(1))
    cl = A_CLAIM.findall(txt)
    if len(cl) != 1:
        raise ValueError(f"{len(cl)} claim lines (want 1)")
    if Fraction(cl[0][0]) != claim_of(cert, test):
        raise ValueError(f"claim {cl[0][0]} != planned {claim_of(cert, test)}")
    v = A_VERD.search(txt)
    if accept:
        ok = cl[0][1] == "ACCEPTED" and v and v.group(1) == "PASS" and rc == 0 and U <= claim_of(cert, test) + Fraction(1, 10 ** 12)
    else:
        ok = cl[0][1].startswith("REJECTED") and int(cl[0][2]) >= 1 and v and v.group(1) == "FAIL" and rc == 1
    return bool(ok), U, f"a_{cert}_{test}: {cl[0][1].split(' (')[0]} rc={rc}"


def check_B(T, cert, test, accept):
    """seat B checker transcript: one status line, rho equal to the plan; REJECTED must be a violated inequality."""
    txt, rc = get(T, f"b_{cert}_{test}")
    if "Traceback" in txt:
        raise ValueError("Traceback in transcript")
    s = B_STAT.findall(txt); r = B_RHO.findall(txt)
    if len(s) != 1 or len(r) != 1:
        raise ValueError("status/rho line missing")
    if Fraction(r[0]) != claim_of(cert, test):
        raise ValueError(f"rho {r[0]} != planned {claim_of(cert, test)}")
    if rc != 0:
        raise ValueError(f"certify.py rc={rc}")
    if accept:
        ok = s[0][0] == "VALID" and s[0][1].startswith("all ")
    else:
        ok = s[0][0] == "REJECTED" and s[0][1].startswith("violated at")
    return bool(ok), f"b_{cert}_{test}: {s[0][0]}"


def item_adapters(T):
    names = [n for n in T if n.startswith(("conv_", "null_"))]
    need = (["conv_B_M2_k12_toA", "conv_B_M1_k12_toA"] + [f"null_{c}_{n}" for c in HEAD for n in ("n2", "n3")]
            + [f"conv_{c}_{t}_toB" for c in HEAD for t in ("floor", "572", "n1", "n2", "n3")])
    miss = [n for n in need if n not in T]
    if miss:
        return False, f"missing adapter transcripts: {miss[:4]}"
    bad = []
    for n in names:
        txt, rc = T[n]
        good = (rc == 0 and ("round-trip exact: PASS" in txt if n.startswith("conv_") else "mknull: " in txt)
                and "Traceback" not in txt)
        if not good:
            bad.append(n)
    return not bad, f"{len(names)} adapter steps, failed: {bad[:4]}"


def item_constants(_T):
    getcontext().prec = 60
    l2phi = ((1 + Decimal(5).sqrt()) / 2).ln() / Decimal(2).ln()
    ok = (FLOOR <= FLOOR_SEALED and LIT < FLOOR and Decimal(PHI.numerator) / Decimal(PHI.denominator) < l2phi
          and all(Fraction(CERTS[c][2]) - Fraction(NULL1[c]) == Fraction(1, 10 ** 12) for c in HEAD)
          and all(Fraction(CERTS[c][2]) < LIT for c in HEAD) and Fraction(CERTS["A_M2_k1"][2]) < FLOOR
          and all(Fraction(CERTS[c][2]) >= PHI for c in ("A_M1_k8", "B_M1_k12")))
    return ok, f"floor <= sealed endpoint, 0.572 < floor, PHI < log2 phi = {str(l2phi)[:16]}, null1 = stated - 1e-12"


def item_valid(T, cert, tests):
    det = []; ok = True
    for t in tests:
        a, U, da = check_A(T, cert, t, True); b, db = check_B(T, cert, t, True)
        ok &= a and b; det += [da, db]
        if t == "stated" and not U <= Fraction(CERTS[cert][2]) + Fraction(1, 10 ** 12):   # A prints 12 dp, rounded up
            ok = False; det.append("A's printed U_up above the stated gain + 1e-12")
    return ok, "; ".join(det)


def item_pc(T, cert):
    a1, U, d1 = check_A(T, cert, "stated", True); a2, U2, d2 = check_A(T, cert, "phi", False)
    b1, d3 = check_B(T, cert, "stated", True); b2, d4 = check_B(T, cert, "phi", False)
    ok = a1 and a2 and b1 and b2 and U >= PHI and U2 >= PHI
    return ok, "; ".join([d1, d2, d3, d4]) + f"; A U_up >= log2 phi (down): {U >= PHI}"


def item_null(T, cert, n):
    a, _, da = check_A(T, cert, n, False); b, db = check_B(T, cert, n, False)
    return a and b, f"{da}; {db}"


ITEMS = ([("K0 constants", item_constants), ("C0 adapters", item_adapters)]
         + [(f"X {c} VALID both checkers at stated, 0.57493196741, 0.572",
             (lambda c: lambda T: item_valid(T, c, ("stated", "floor", "572")))(c)) for c in HEAD]
         + [("X A_M2_k1 VALID both checkers at stated, 0.57493196741",
             lambda T: item_valid(T, "A_M2_k1", ("stated", "floor")))]
         + [(f"PC {c} >= log2 phi both checkers", (lambda c: lambda T: item_pc(T, c))(c)) for c in ("A_M1_k8", "B_M1_k12")]
         + [(f"N{n[1]} {c} {lab} REJECTED both checkers", (lambda c, n: lambda T: item_null(T, c, n))(c, n))
            for n, lab in (("n1", "rho - 1e-12"), ("n2", "perturbed Q"), ("n3", "M2 read as M1")) for c in HEAD])


def score(T):
    out = []
    for name, fn in ITEMS:
        try:
            ok, det = fn(T)
            ok = bool(ok)
        except Exception as e:            # per-item error survival
            ok, det = False, f"ERROR {type(e).__name__}: {e}"
        out.append({"id": name, "pass": ok, "detail": str(det)})
    return all(r["pass"] for r in out), out


def load_dir(d):
    T = {}
    for f in os.listdir(d):
        if f.endswith(".out") and f != "verdict.out":
            n = f[:-4]
            try:
                rc = int(open(os.path.join(d, n + ".rc")).read().strip())
            except Exception:
                rc = -999
            T[n] = (open(os.path.join(d, f), encoding="utf-8", errors="replace").read(), rc)
    return T


# ---------------------------------------------------------------- selftest
def synth_A(M, k, U, claim, accept):
    s = (f"cert x.json: M={M} k={k} states={(M + 1) * 2 ** k} state-actions={2 * (M + 1) * 2 ** k} (all checked); "
         f"T in (0,1): PASS\n  U_up <= {U} (exact rational, rounded UP)  argmax (z,q,x)=(0, 1, 0)\n"
         "  per-state best-action value range [0.5, 0.5] (Bellman near-equality check)\n"
         "  (S1) kernel PASS  (S2) DP worst -1.00e+00 PASS  (S3) codes worst I-(nU+span) -1.000 PASS  "
         "self-consistency PASS\n")
    s += f"  claim U = {claim}: " + ("ACCEPTED\nVERDICT: PASS\n" if accept else
                                      "REJECTED (7 violated state-actions)\nVERDICT: FAIL\n")
    return s + "memcap: exit 0, peak 0.1 GB of 6.00 GB cap\n", 0 if accept else 1


def synth_B(rho, accept):
    s = ("VALID | all 24 inequalities hold; min lower margin [1e-14] at (s,c,x)=(0, 1, 0)\n" if accept else
         "REJECTED | violated at s=0 c=1 x=0: margin ball [-1e-12 +/- 1e-20]\n")
    return s + f"rho = {rho}\nmemcap: exit 0, peak 0.0 GB of 6.00 GB cap\n", 0


def good_set():
    T = {}
    U = {"A_M2_k1": "0.574062957915", "A_M2_k2": "0.554394152747", "A_M2_k8": "0.543264360099",
         "B_M2_k12": "0.542611074085", "A_M1_k8": "0.694750734145", "B_M1_k12": "0.694264127680"}
    plan = [(c, t, True) for c in HEAD for t in ("stated", "floor", "572")]
    plan += [("A_M2_k1", t, True) for t in ("stated", "floor")]
    plan += [(c, t, t == "stated") for c in ("A_M1_k8", "B_M1_k12") for t in ("stated", "phi")]
    plan += [(c, n, False) for c in HEAD for n in ("n1", "n2", "n3")]
    for c, t, acc in plan:
        M, k, _ = CERTS[c]
        cl = claim_of(c, t)
        u = U[c] if acc or t == "phi" else ("0.6950" if t == "n3" else "0.60")
        T[f"a_{c}_{t}"] = synth_A(1 if t == "n3" else M, k, u, cl, acc)
        T[f"b_{c}_{t}"] = synth_B(str(cl), acc)
    for c in HEAD:
        for t in ("floor", "572", "n1", "n2", "n3"):
            T[f"conv_{c}_{t}_toB"] = ("convert: a -> b (B) rho=1; round-trip exact: PASS\n", 0)
        for n in ("n2", "n3"):
            T[f"null_{c}_{n}"] = ("mknull: a -> b: x\n", 0)
    for c in ("B_M2_k12", "B_M1_k12"):
        T[f"conv_{c}_toA"] = ("convert: a -> b (A); round-trip exact: PASS\n", 0)
    return T


def selftest():
    G = good_set()
    ok, rows = score(G)
    res = [("good set HOLDs", ok and all(r["pass"] for r in rows))]
    if not res[0][1]:
        print("\n".join(f"  {r['id']}: {r['pass']} {r['detail']}" for r in rows if not r["pass"]))

    def bad(label, key, val, broken):
        T = dict(G)
        if val is None:
            T.pop(key)
        else:
            T[key] = val
        okb, rws = score(T)
        failed = [r["id"] for r in rws if not r["pass"]]
        res.append((f"bad '{label}' FAILs exactly item(s) starting {broken}",
                    (not okb) and failed and all(f.startswith(broken) for f in failed)))

    bad("B checker rejects headline at 0.572", "b_B_M2_k12_572", synth_B("0.572", False), "X B_M2_k12")
    bad("A checker rejects A_M2_k8 at floor", "a_A_M2_k8_floor", synth_A(2, 8, "0.6", Fraction(CLAIM["floor"]), False),
        "X A_M2_k8")
    bad("null accepted by A", "a_B_M2_k12_n2", synth_A(2, 12, "0.54", Fraction("0.5426110740845"), True),
        "N2 B_M2_k12")
    bad("B rejects null for the wrong reason", "b_A_M2_k2_n1",
        ("REJECTED | p outside (0,1): test law\nrho = 0.554394152746\n", 0), "N1 A_M2_k2")
    bad("positive control broken (accepts below log2 phi)", "a_A_M1_k8_phi",
        synth_A(1, 8, "0.69", Fraction(CLAIM["phi"]), True), "PC A_M1_k8")
    bad("missing transcript survives", "b_A_M2_k8_n3", None, "N3 A_M2_k8")
    bad("Traceback in B transcript", "b_B_M1_k12_stated", ("Traceback (most recent call last):\nrho = 1\n", 1),
        "PC B_M1_k12")
    bad("A self-test line missing", "a_A_M2_k1_stated",
        (G["a_A_M2_k1_stated"][0].replace("self-consistency PASS", "self-consistency FAIL"), 0), "X A_M2_k1")
    bad("A claim differs from plan", "a_A_M2_k2_stated", synth_A(2, 2, "0.554394152747", Fraction("0.5545"), True),
        "X A_M2_k2")
    bad("rc 0 on a REJECTED A run", "a_A_M2_k8_n1",
        (synth_A(2, 8, "0.543264360099", Fraction(NULL1["A_M2_k8"]), False)[0], 0), "N1 A_M2_k8")
    bad("adapter round trip failed", "conv_A_M2_k8_n2_toB", ("convert: ROUND-TRIP FAIL\n", 1), "C0")
    bad("A header shows wrong M for asM1 null", "a_B_M2_k12_n3",
        synth_A(2, 12, "0.6", Fraction("0.5426110740845"), False), "N3 B_M2_k12")
    # the verdict file must round-trip with real bools
    js = json.loads(json.dumps({"items": rows}))
    res.append(("verdict.json bools are real bools", all(isinstance(r["pass"], bool) for r in js["items"])))
    for n, r in res:
        print(("PASS " if r else "FAIL ") + n)
    sys.exit(0 if all(r for _, r in res) else 1)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    d = sys.argv[1]
    ok, rows = score(load_dir(d))
    for r in rows:
        print(f"{r['id']}: {'PASS' if r['pass'] else 'FAIL'}  | {r['detail']}")
    print("VERDICT:", "HOLD" if ok else "FAILED")
    with open(os.path.join(d, "verdict.json"), "w") as fh:
        json.dump({"bar": "BAR-TD2C", "verdict": "HOLD" if ok else "FAILED", "items": rows}, fh, indent=1)
    sys.exit(0 if ok else 1)
