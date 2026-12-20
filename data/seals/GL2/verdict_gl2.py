"""BAR-GL2 verdict script. Scores the transcripts run_gl2.sh wrote into a run folder; runs no checker itself.
Exit 0 = HOLD, 1 = FAILED. Every item is scored on its own: an error while scoring one item (missing transcript,
unparsable line, exception) fails THAT item with the error text, and the others are still scored.
Writes <rundir>/verdict.json (plain str/bool values; no default= in json.dump).
usage: verdict_gl2.py RUNDIR
       verdict_gl2.py --selftest   (synthetic transcripts: the good set must HOLD; each bad set must FAIL exactly the
                                    item(s) it breaks)"""
import sys, re, os, json
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_FLOOR, getcontext

getcontext().prec = 80
# ---- headline claims (decimals rounded the safe way: ceilings UP, floors DOWN) and the planned null claims
U3, U4 = Fr("0.371563749856"), Fr("0.309695905236")      # C_3 <= U3 (M=3,k=2), C_4 <= U4 (M=4,k=3)
L2, L3 = Fr("0.4137170125"), Fr("0.332480967845")        # C_2 >= L2 (f=3/14,N=8), C_3 >= L3 (f=1/6,N=10)
U3_N1, U4_N1 = Fr("0.371563749855"), Fr("0.309695905235")  # stated - 1e-12
L2_N5, L3_N5 = Fr("0.4137170126"), Fr("0.332480967945")      # floor claims raised 1e-10 above the claim
U2PC = Fr("0.440224755860")                                 # M=2, k=2 consistency certificate, claimed gain
MARGIN = Fr("0.01")
CEIL = {"M3": (3, 2, U3, "(2, '11', 0)"), "M4": (4, 3, U4, "(0, '001', 1)")}
FLOOR = {"F2": (2, 8, L2, "3/14"), "F3": (3, 10, L3, "1/6")}
# published / lab M = 1 targets (15 dp, rounded up) and the published verifier's argmax
PUB = {"k3": ("0.578638551235890", "(1, '110', 0)", 3), "k4": ("0.576155708535299", "(1, '1000', 0)", 4),
       "k7": ("0.575232734722443", "(0, '1000101', 1)", 7), "k8": ("0.575133916824167", "(1, '11111010', 0)", 8),
       "k11": ("0.575008505467843", "(1, '11011110110', 0)", 11),
       "k13": ("0.574977689196035", "(0, '1000000110010', 0)", 13),
       "k15sm": ("0.574968594274944", "(1, '111001101111111', 1)", 15),
       "k15cont": ("0.574968285760847", "(0, '011001000001101', 1)", 15)}
REFPUB = ("k3", "k4", "k7", "k8", "k11", "k13")
LB1 = Fr("0.574129234755855")       # sealed fac3ef4afd: L_14 >= 0.574129234755855 (lead/theta_k4.txt)
TD2C_M3_FB = Fr("0.4515750")        # TD2C side reading, M=3 k=8 feedback ceiling (feedback >= no feedback)


def down6(x):
    """a margin, printed rounded DOWN to 6 dp (a lower bound on the exact margin)."""
    return (Decimal(x.numerator) / Decimal(x.denominator)).quantize(Decimal("1e-6"), rounding=ROUND_FLOOR)


def log2_dec(x):
    return Decimal(x).ln() / Decimal(2).ln()


L2_32_LO = log2_dec(3) - 1 - Decimal("1e-60")     # log2(3/2), rounded down / up
L2_32_HI = log2_dec(3) - 1 + Decimal("1e-60")

A_HEAD = re.compile(r"^cert \S+: M=(\d+) K=2 k=(\d+) states=\d+ state-actions=\d+ \(all checked\); "
                    r"T rows in open simplex: PASS", re.M)
A_RHO = re.compile(r"^  rho_up <= (\d\.\d{12}) \(exact rational, rounded UP\)  \[15 dp: (\d\.\d{15})\]  "
                   r"argmax \(z, x_1\.\.x_k, a\) = (\(.*\))\s*$", re.M)
A_SELF = re.compile(r"\(S1\) kernel vs balls PASS  \(S3\) recursion vs paths PASS  \(S4\) certificate g_up vs paths "
                    r"(PASS|skipped \(large\))")
A_CLAIM = re.compile(r"^  claim U = (\S+): (ACCEPTED|REJECTED \((\d+) violated state-actions\))\s*$", re.M)
VERD = re.compile(r"^VERDICT: (PASS|FAIL)\s*$", re.M)
R_RHO = re.compile(r": M=(\d+) k=(\d+) rho_up\(ref, rounded up 15dp\) = (\d\.\d{15})  argmax=(\(.*?\))  max ball", re.M)
B_HEAD = re.compile(r"^floor: M=(\d+) K=2 theta=(\S+) \(order (\d+), sha256 \w+\) N=(\d+)\s*$", re.M)
B_HID = re.compile(r"^  hidden states (\d+); pi unique \(rank (\d+) = n-1\), pi >= 0, pi P = pi exactly", re.M)
B_LO = re.compile(r"^  L_N >= (\d\.\d{12}) \(lower endpoint, rounded DOWN\)  \[15 dp: (\d\.\d{15})\]", re.M)
B_SELF = re.compile(r"\(F1\) kernel vs balls PASS  \(F2\) word probabilities vs ball paths \(len<=4\) PASS  "
                    r"\(F3\) word sums = 1 at every length PASS")
B_CLAIM = re.compile(r"^  claim L = (\S+): (ACCEPTED|REJECTED \(lower endpoint below the claim\))\s*$", re.M)
F_HEAD = re.compile(r"^M=(\d+) N=(\d+) f=(\d+)/(\d+): pi=\[(.*)\]\s*$", re.M)
F_LO = re.compile(r"^  L_N lower endpoint rounded DOWN 12dp = (\d\.\d{12})  \(rad", re.M)


def get(T, name):
    if name not in T:
        raise KeyError(f"missing transcript {name}")
    txt, rc = T[name]
    if "Traceback" in txt:
        raise ValueError(f"Traceback in {name}")
    return txt, rc


def A(T, name, M, k, claim=None, accept=None):
    """Instrument A transcript -> (ok, rho12, rho15, argmax). ok: header (M,k), self-tests, claim/verdict/rc as planned."""
    txt, rc = get(T, name)
    h = A_HEAD.search(txt)
    if not h or (int(h.group(1)), int(h.group(2))) != (M, k):
        raise ValueError(f"{name}: header M/k not ({M},{k})")
    r = A_RHO.search(txt)
    if not r:
        raise ValueError(f"{name}: rho_up line missing")
    if not A_SELF.search(txt):
        raise ValueError(f"{name}: self-test line missing or not PASS")
    v = VERD.search(txt)
    cl = A_CLAIM.findall(txt)
    if claim is None:
        ok = not cl and v and v.group(1) == "PASS" and rc == 0
    else:
        if len(cl) != 1 or Fr(cl[0][0]) != claim:
            raise ValueError(f"{name}: claim line missing or not the planned {claim}")
        if accept:
            ok = cl[0][1] == "ACCEPTED" and v and v.group(1) == "PASS" and rc == 0
        else:
            ok = cl[0][1].startswith("REJECTED") and int(cl[0][2]) >= 1 and v and v.group(1) == "FAIL" and rc == 1
    return bool(ok), Fr(r.group(1)), Fr(r.group(2)), r.group(3)


def R(T, name, M, k):
    txt, rc = get(T, name)
    r = R_RHO.search(txt)
    if not r or (int(r.group(1)), int(r.group(2))) != (M, k) or rc != 0:
        raise ValueError(f"{name}: ref_ceil line missing, wrong (M,k) or rc={rc}")
    return Fr(r.group(3)), r.group(4)


def B(T, name, M, N, claim, accept):
    txt, rc = get(T, name)
    h = B_HEAD.search(txt)
    if not h or (int(h.group(1)), int(h.group(4))) != (M, N):
        raise ValueError(f"{name}: header M/N not ({M},{N})")
    hid = B_HID.search(txt); lo = B_LO.search(txt)
    if not hid or not lo or not B_SELF.search(txt):
        raise ValueError(f"{name}: hidden/pi line, L_N line or self-test line missing or not PASS")
    cl = B_CLAIM.findall(txt); v = VERD.search(txt)
    if len(cl) != 1 or Fr(cl[0][0]) != claim:
        raise ValueError(f"{name}: claim line missing or not the planned {claim}")
    if accept:
        ok = cl[0][1] == "ACCEPTED" and v and v.group(1) == "PASS" and rc == 0
    else:
        ok = cl[0][1].startswith("REJECTED") and v and v.group(1) == "FAIL" and rc == 1
    return bool(ok), Fr(lo.group(1)), Fr(lo.group(2)), int(hid.group(1))


def F(T, name, M, N, f):
    txt, rc = get(T, name)
    h = F_HEAD.search(txt); lo = F_LO.search(txt)
    if not h or not lo or rc != 0 or (int(h.group(1)), int(h.group(2))) != (M, N) or \
            Fr(int(h.group(3)), int(h.group(4))) != Fr(f):
        raise ValueError(f"{name}: ref_floor lines missing, wrong (M,N,f) or rc={rc}")
    pi = [Fr(p.strip().strip("'")) for p in h.group(5).split(",")]
    return Fr(lo.group(1)), pi


# ---------------------------------------------------------------- items
def item_constants(_T):
    ok = (U3_N1 == U3 - Fr(1, 10 ** 12) and U4_N1 == U4 - Fr(1, 10 ** 12) and L2_N5 == L2 + Fr(1, 10 ** 10)
          and L3_N5 == L3 + Fr(1, 10 ** 10) and L2 - U3 >= MARGIN and L3 - U4 >= MARGIN
          and Fr(1, 3) < U3 and Fr(1, 4) < U4        # the zero-error floors 1/(M+1) cannot separate either rung
          and TD2C_M3_FB >= U3 and L2 <= U2PC and L3 <= U3)
    return ok, (f"L2-U3 >= {down6(L2 - U3)}, L3-U4 >= {down6(L3 - U4)} (>= 0.01 exact); "
                f"zero-error 1/3 < U3, 1/4 < U4; null claims = stated -/+ planned step")


def item_ceil(T, c):
    M, k, U, arg = CEIL[c]
    a, a12, a15, aarg = A(T, f"a_{c}_stated", M, k, U, True)
    r15, rarg = R(T, f"r_{c}_stated", M, k)
    ok = a and a12 == U and r15 <= U and r15 == a15 and aarg == arg
    return ok, f"A: rho_up<= {a12} [{a15}] argmax {aarg} accepted={a}; ref: {r15} argmax {rarg}; claim {U}"


def item_floor(T, c):
    M, N, L, f = FLOOR[c]
    b, b12, b15, nh = B(T, f"b_{c}_stated", M, N, L, True)
    f12, pi = F(T, f"f_{c}_stated", M, N, f)
    ok = b and b12 >= L and f12 >= L and f12 == b12
    return ok, f"B: L_N >= {b12} [{b15}] accepted={b}; ref: {f12}; claim {L}"


def item_sep(T, rung):
    c, fl = ("M3", "F2") if rung == 2 else ("M4", "F3")
    M, k, U, _ = CEIL[c]; Mf, N, L, f = FLOOR[fl]
    _, a12, _, _ = A(T, f"a_{c}_stated", M, k, U, True)
    r15, _ = R(T, f"r_{c}_stated", M, k)
    _, b12, _, _ = B(T, f"b_{fl}_stated", Mf, N, L, True)
    f12, _ = F(T, f"f_{fl}_stated", Mf, N, f)
    ok = b12 - a12 >= MARGIN and f12 - r15 >= MARGIN
    return ok, (f"(A,B): {b12} - {a12} >= {down6(b12 - a12)}; (ref,ref): {f12} - {r15} >= "
                f"{down6(f12 - r15)}; need >= 0.01")


def item_ws(T):
    """Lemma WS (PROOF-GL2 Section B): per start pair h = (u0, z0) the input law is that of a Markov source started at
    u0, independent of z0; eq. (102) per pair; penalty log2 |H| with |H| = 2(M+1). Scored: |H| read from both floor
    checkers equals 2(M+1) = 6 (M=2) and 8 (M=3); the referee's exact pi is a probability vector on exactly those
    pairs; and the explicit finite-n chain B_n = ((n-N+1) L - (N-1) - 2 log2|H|)/n exceeds the rung's ceiling at some
    n0 <= 10^4 (n0 computed exactly, log2|H| rounded up)."""
    det = []; ok = True
    for fl, c in (("F2", "M3"), ("F3", "M4")):
        Mf, N, L, f = FLOOR[fl]; U = CEIL[c][2]
        _, b12, _, nh = B(T, f"b_{fl}_stated", Mf, N, L, True)
        f12, pi = F(T, f"f_{fl}_stated", Mf, N, f)
        H = 2 * (Mf + 1)
        pen = log2_dec(H) + Decimal("1e-60")
        Ld = Decimal(b12.numerator) / Decimal(b12.denominator); Ud = Decimal(U.numerator) / Decimal(U.denominator)
        n0 = int(((N - 1) * (Ld + 1) + 2 * pen) / (Ld - Ud)) + 1 if Ld > Ud else None
        good = (nh == H and len(pi) == H and sum(pi) == 1 and all(p >= 0 for p in pi) and n0 is not None
                and n0 <= 10 ** 4 and ((n0 - N + 1) * Ld - (N - 1) - 2 * pen) / n0 > Ud)
        ok &= good
        det.append(f"{fl}: |H| = {nh} (B), {len(pi)} (ref), want {H}; sum pi = {sum(pi)}; penalty log2 {H} <= "
                   f"{str(pen)[:10]}; n0 = {n0}")
    return ok, "; ".join(det)


def item_pc1(T):
    det = []; ok = True
    for n, (v15, arg, k) in PUB.items():
        a, _, a15, aarg = A(T, f"a_pc1_{n}", 1, k)
        good = a and a15 == Fr(v15) and aarg == arg
        if n in REFPUB:
            r15, _ = R(T, f"r_pc1_{n}", 1, k)
            good = good and r15 == Fr(v15)
        ok &= good
        det.append(f"{n}:{'ok' if good else 'BAD'}")
    return ok, "15 dp (+ argmax for A) equal to the published / lab verifier: " + " ".join(det)


def item_pc2(T):
    _, a12, a15, _ = A(T, "a_pc2", 1, 1)
    a, _, _, _ = A(T, "a_pc2", 1, 1)
    r15, _ = R(T, "r_pc2", 1, 1)
    d = lambda x: Decimal(x.numerator) / Decimal(x.denominator)
    ok = a and all(L2_32_LO <= d(v) <= L2_32_HI + Decimal("1e-6") for v in (a15, r15))
    return ok, f"A {a15}, ref {r15}; log2(3/2) = {str(L2_32_LO)[:17]}; window [log2(3/2), +1e-6]"


def item_pc3(T):
    b, b12, b15, nh = B(T, "b_pc3", 1, 14, LB1, True)
    return b and b15 == LB1 and nh == 32, f"B on lead/theta_k4.txt N=14: [15 dp: {b15}] vs sealed {LB1}; |H| = {nh}"


def item_pc4(T):
    a, a12, a15, _ = A(T, "a_pc4", 2, 2, U2PC, True)
    r15, _ = R(T, "r_pc4", 2, 2)
    f12, _ = F(T, "f_F2_stated", 2, 8, "3/14")
    _, b12, _, _ = B(T, "b_F2_stated", 2, 8, L2, True)
    r3, _ = R(T, "r_M3_stated", 3, 2)
    f3, _ = F(T, "f_F3_stated", 3, 10, "1/6")
    ok = a and r15 <= U2PC and min(a15, r15) >= max(b12, f12) and r3 >= f3
    return ok, f"ceiling(M=2) A {a15} ref {r15} >= floor(M=2) {b12}; ceiling(M=3) ref {r3} >= floor(M=3) {f3}"


def item_n1(T, c):
    M, k, U, _ = CEIL[c]; Un = U3_N1 if c == "M3" else U4_N1
    a, _, _, _ = A(T, f"a_{c}_n1", M, k, Un, False)
    r15, _ = R(T, f"r_{c}_stated", M, k)       # ref_ceil has no claim flag: its 15-dp value read against the claim
    return a and r15 > Un, f"A rejected={a}; ref {r15} > {Un}: {r15 > Un}"


def item_n23(T, c, n):
    M, k, U, _ = CEIL[c]
    Mr = M - 1 if n == "n3" else M
    a, _, a15, _ = A(T, f"a_{c}_{n}", Mr, k, U, False)
    r15, _ = R(T, f"r_{c}_{n}", Mr, k)
    txt, rc = get(T, f"null_{c}_{n}")
    built = rc == 0 and "mknull: " in txt
    return a and r15 > U and built, f"null built={built}; A rejected={a} ({a15}); ref {r15} > {U}: {r15 > U}"


def item_n4(T, c):
    M, N, L, _ = FLOOR[c]
    b, b12, _, _ = B(T, f"b_{c}_n4", M, N, L, False)
    f12, _ = F(T, f"f_{c}_n4", M, N, "1/4")
    return b and f12 < L, f"input f=1/4: B rejected={b} ({b12}); ref {f12} < {L}: {f12 < L}"


def item_n5(T, c):
    M, N, L, f = FLOOR[c]; Ln = L2_N5 if c == "F2" else L3_N5
    b, b12, _, _ = B(T, f"b_{c}_n5", M, N, Ln, False)
    f12, _ = F(T, f"f_{c}_stated", M, N, f)    # ref_floor has no claim flag: its 12-dp floor read against the claim
    return b and f12 < Ln, f"claim {Ln}: B rejected={b}; ref {f12} < {Ln}: {f12 < Ln}"


ITEMS = ([("K0 constants", item_constants), ("WS worst-state transfer", item_ws),
          ("X C3 ceiling M=3 k=2 <= 0.371563749856 both checkers", lambda T: item_ceil(T, "M3")),
          ("X C4 ceiling M=4 k=3 <= 0.309695905236 both checkers", lambda T: item_ceil(T, "M4")),
          ("X C2 floor M=2 N=8 >= 0.4137170125 both checkers", lambda T: item_floor(T, "F2")),
          ("X C3 floor M=3 N=10 >= 0.332480967845 both checkers", lambda T: item_floor(T, "F3")),
          ("SEP rung 2 (C3 < C2) margin >= 0.01", lambda T: item_sep(T, 2)),
          ("SEP rung 3 (C4 < C3) margin >= 0.01", lambda T: item_sep(T, 3)),
          ("PC1 published M=1 certificates", item_pc1), ("PC2 log2(3/2) at M=1 k=1", item_pc2),
          ("PC3 sealed LB1 floor via Instrument B", item_pc3), ("PC4 ceiling >= floor consistency", item_pc4)]
         + [(f"N1 {c} rho - 1e-12 REJECTED", (lambda c: lambda T: item_n1(T, c))(c)) for c in CEIL]
         + [(f"N2 {c} perturbed T REJECTED both", (lambda c: lambda T: item_n23(T, c, "n2"))(c)) for c in CEIL]
         + [(f"N3 {c} read as M-1 REJECTED both", (lambda c: lambda T: item_n23(T, c, "n3"))(c)) for c in CEIL]
         + [(f"N4 {c} perturbed input REJECTED both", (lambda c: lambda T: item_n4(T, c))(c)) for c in FLOOR]
         + [(f"N5 {c} claim + 1e-10 REJECTED both", (lambda c: lambda T: item_n5(T, c))(c)) for c in FLOOR])


def _dec(m):
    """display only: p/q with q = 2^a 5^b shown as its exact terminating decimal."""
    p, q = int(m.group(1)), int(m.group(2)); r = q
    for f in (2, 5):
        while r % f == 0:
            r //= f
    if r != 1 or q == 1:
        return m.group(0)
    return format(Decimal(p) / Decimal(q), "f")


def score(T):
    out = []
    for name, fn in ITEMS:
        try:
            ok, det = fn(T)
            ok = bool(ok)
        except Exception as e:
            ok, det = False, f"ERROR {type(e).__name__}: {e}"
        out.append({"id": name, "pass": ok, "detail": re.sub(r"\b(\d+)/(\d+)\b", _dec, str(det))})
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


# ---------------------------------------------------------------- selftest (synthetic transcripts)
def sA(M, k, r12, r15, arg, claim=None, accept=True, s4="PASS"):
    s = (f"sha256 0\ncert x.json: M={M} K=2 k={k} states=1 state-actions=2 (all checked); T rows in open simplex: PASS\n"
         f"  rho_up <= {r12} (exact rational, rounded UP)  [15 dp: {r15}]  argmax (z, x_1..x_k, a) = {arg}\n"
         f"  span h <= 0.5  rho_up exact = 1/2\n  (S1) kernel vs balls PASS  (S3) recursion vs paths PASS  "
         f"(S4) certificate g_up vs paths {s4}\n")
    if claim is not None:
        s += f"  claim U = {claim}: " + ("ACCEPTED\n" if accept else "REJECTED (3 violated state-actions)\n")
    s += "VERDICT: " + ("PASS" if accept else "FAIL") + "\n"
    return s, 0 if accept else 1


def sR(M, k, r15, arg="(0, '0', 0)"):
    return f"x.json: M={M} k={k} rho_up(ref, rounded up 15dp) = {r15}  argmax={arg}  max ball rad 1e-76\n  span h = 0.5\n", 0


def sB(M, N, l12, l15, claim, accept, nh):
    s = (f"floor: M={M} K=2 theta=t.txt (order 1, sha256 abc) N={N}\n  hidden states {nh}; pi unique (rank {nh - 1} = n-1),"
         f" pi >= 0, pi P = pi exactly; pi = []\n  L_N >= {l12} (lower endpoint, rounded DOWN)  [15 dp: {l15}]\n"
         "  (F1) kernel vs balls PASS  (F2) word probabilities vs ball paths (len<=4) PASS  (F3) word sums = 1 at "
         f"every length PASS\n  claim L = {claim}: " + ("ACCEPTED\nVERDICT: PASS\n" if accept else
                                                    "REJECTED (lower endpoint below the claim)\nVERDICT: FAIL\n"))
    return s, 0 if accept else 1


def sF(M, N, f, l12, pi):
    return f"M={M} N={N} f={f}: pi={[str(p) for p in pi]}\n  L_N lower endpoint rounded DOWN 12dp = {l12}  (rad 1e-74)\n", 0


def good_set():
    T = {}
    pi6 = ["31/104", "9/52", "3/104", "3/104", "9/52", "31/104"]
    pi8 = ["19/80", "13/80", "7/80", "1/80", "1/80", "7/80", "13/80", "19/80"]
    T["a_M3_stated"] = sA(3, 2, "0.371563749856", "0.371563749855404", "(2, '11', 0)", U3, True)
    T["r_M3_stated"] = sR(3, 2, "0.371563749855404")
    T["a_M4_stated"] = sA(4, 3, "0.309695905236", "0.309695905235462", "(0, '001', 1)", U4, True)
    T["r_M4_stated"] = sR(4, 3, "0.309695905235462")
    T["b_F2_stated"] = sB(2, 8, "0.413717012566", "0.413717012566314", L2, True, 6)
    T["f_F2_stated"] = sF(2, 8, "3/14", "0.413717012566", pi6)
    T["b_F3_stated"] = sB(3, 10, "0.332480967845", "0.332480967845802", L3, True, 8)
    T["f_F3_stated"] = sF(3, 10, "1/6", "0.332480967845", pi8)
    for n, (v15, arg, k) in PUB.items():
        T[f"a_pc1_{n}"] = sA(1, k, v15[:14], v15, arg, s4="PASS" if k <= 8 else "skipped (large)")
        if n in REFPUB:
            T[f"r_pc1_{n}"] = sR(1, k, v15)
    T["a_pc2"] = sA(1, 1, "0.584963188653", "0.584963188652308", "(0, '0', 1)")
    T["r_pc2"] = sR(1, 1, "0.584963188652308")
    T["b_pc3"] = sB(1, 14, "0.574129234755", "0.574129234755855", LB1, True, 32)
    T["a_pc4"] = sA(2, 2, "0.440224755860", "0.440224755859549", "(0, '00', 1)", U2PC, True)
    T["r_pc4"] = sR(2, 2, "0.440224755859549")
    for c, (M, k, U, _) in CEIL.items():
        T[f"null_{c}_n2"] = ("mknull: perturbT\n", 0); T[f"null_{c}_n3"] = ("mknull: asM\n", 0)
        T[f"a_{c}_n1"] = sA(M, k, "0.371563749856", "0.371563749855404", "(0, '0', 0)", U - Fr(1, 10 ** 12), False)
        T[f"a_{c}_n2"] = sA(M, k, "0.672802425994", "0.672802425993682", "(0, '0', 0)", U, False)
        T[f"r_{c}_n2"] = sR(M, k, "0.672802425993682")
        T[f"a_{c}_n3"] = sA(M - 1, k, "0.581104311498", "0.581104311497307", "(0, '0', 0)", U, False)
        T[f"r_{c}_n3"] = sR(M - 1, k, "0.581104311497307")
    for c, (M, N, L, f) in FLOOR.items():
        T[f"b_{c}_n4"] = sB(M, N, "0.300000000000", "0.300000000000000", L, False, 2 * (M + 1))
        T[f"f_{c}_n4"] = sF(M, N, "1/4", "0.300000000000", pi6 if M == 2 else pi8)
        lo = "0.413717012566" if c == "F2" else "0.332480967845"
        T[f"b_{c}_n5"] = sB(M, N, lo, lo + "000", L + Fr(1, 10 ** 10), False, 2 * (M + 1))
    return T


def selftest():
    G = good_set()
    ok, rows = score(G)
    res = [("good set HOLDs", ok)]
    if not ok:
        print("\n".join(f"  {r['id']}: {r['pass']} {r['detail']}" for r in rows if not r["pass"]))

    def bad(label, key, val, broken):
        T = dict(G)
        if val is None:
            T.pop(key)
        else:
            T[key] = val
        okb, rws = score(T)
        failed = [r["id"] for r in rws if not r["pass"]]
        res.append((f"bad '{label}' FAILs exactly {broken}", (not okb) and failed
                    and all(any(f.startswith(b) for b in broken) for f in failed)
                    and all(any(f.startswith(b) for f in failed) for b in broken)))

    pi6 = ["31/104", "9/52", "3/104", "3/104", "9/52", "31/104"]
    bad("A rejects the M3 headline", "a_M3_stated",
        sA(3, 2, "0.371563749856", "0.371563749855404", "(2, '11', 0)", U3, False),
        ["X C3 ceiling"])
    bad("ref ceiling above claim", "r_M4_stated", sR(4, 3, "0.309695905236001"), ["X C4 ceiling"])
    bad("ref floor below claim (N5 then still rejects)", "f_F3_stated",
        sF(3, 10, "1/6", "0.332480967844", ["19/80", "13/80", "7/80", "1/80", "1/80", "7/80", "13/80", "19/80"]),
        ["X C3 floor"])
    bad("floor checkers disagree on |H|", "b_F2_stated", sB(2, 8, "0.413717012566", "0.413717012566314", L2, True, 5),
        ["WS"])
    bad("ref pi not a probability vector", "f_F2_stated", sF(2, 8, "3/14", "0.413717012566", pi6[:5] + ["1/104"]),
        ["WS"])
    bad("published k13 not reproduced", "a_pc1_k13",
        sA(1, 13, "0.574977689197", "0.574977689196036", PUB["k13"][1], s4="skipped (large)"), ["PC1"])
    bad("argmax differs at k15cont", "a_pc1_k15cont",
        sA(1, 15, "0.574968285761", PUB["k15cont"][0], "(1, '011001000001101', 1)", s4="skipped (large)"), ["PC1"])
    bad("log2(3/2) control below the known value", "r_pc2", sR(1, 1, "0.584962500721000"), ["PC2"])
    bad("LB1 not reproduced", "b_pc3", sB(1, 14, "0.574129234755", "0.574129234755854", LB1, True, 32), ["PC3"])
    bad("N1 accepted by A", "a_M3_n1", sA(3, 2, "0.371563749856", "0.371563749855404", "(2, '11', 0)", U3_N1, True),
        ["N1 M3"])
    bad("N2 accepted by ref", "r_M4_n2", sR(4, 3, "0.309695905235000"), ["N2 M4"])
    bad("N3 header shows wrong M", "a_M3_n3", sA(3, 2, "0.581104311498", "0.581104311497307", "(0, '0', 0)", U3, False), ["N3 M3"])
    bad("N3 null builder failed", "null_M4_n3", ("Traceback (most recent call last):\n", 1), ["N3 M4"])
    bad("N4 accepted by B", "b_F2_n4", sB(2, 8, "0.420000000000", "0.420000000000000", L2, True, 6), ["N4 F2"])
    bad("N5 accepted by B", "b_F3_n5", sB(3, 10, "0.332480967945", "0.332480967945000", L3_N5, True, 8), ["N5 F3"])
    bad("missing transcript survives", "f_F3_n4", None, ["N4 F3"])
    bad("self-test FAIL in A", "a_pc1_k7", (G["a_pc1_k7"][0].replace("recursion vs paths PASS",
                                                                    "recursion vs paths FAIL"), 0), ["PC1"])
    bad("rc 0 on a REJECTED A run", "a_M4_n1", (G["a_M4_n1"][0], 0), ["N1 M4"])
    js = json.loads(json.dumps({"items": rows}))
    res.append(("verdict.json bools are real bools", all(isinstance(r["pass"], bool) for r in js["items"])))
    for n, r in res:
        print(("PASS " if r else "FAIL ") + n)
    print(f"SELFTEST {sum(1 for _, r in res if r)}/{len(res)}")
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
        json.dump({"bar": "BAR-GL2", "verdict": "HOLD" if ok else "FAILED", "items": rows}, fh, indent=1)
    sys.exit(0 if ok else 1)
