"""INSTRUMENT A (BAR-GL2): exact verifier of collapsed feedforward (no-feedback) dual certificates for the Chen-Sakai
grabbag channel, any M >= 1, any K >= 2 (M = 1, K = 2 is Blackwell's trapdoor channel).

Theorem used (PROOF-GL2.md, Steps 1-6): for any order-k test law T(y|q) in the open simplex and any real h on the
collapsed states w = (z, x_1..x_k),  C_{M,K} <= rho_cert(T,h) := max_{w,a} [ G(w,a) + (P_a h)(w) - h(w) ],
  G(w,a) = g(z; x_1..x_k, a) = E[ D( W(.|Z_k, a) || T(.|Y_1..Y_k) ) | Z_0 = z, inputs x_1..x_k ]   (bits),
  (P_a h)(w) = sum_y W(y|z,x_1) h(z + e_{x_1} - e_y, x_2..x_k, a),
  W(y|z,x) = (z_y + [x = y]) / (M+1)   (Chen-Sakai arXiv:2611.24700 eq. (12)).

What this program computes: an exact rational rho_up >= rho_cert(T,h).
  - every -log2 T(y|q) is enclosed by an arb ball (256 bits) and replaced by the ball's upper endpoint rounded UP to a
    multiple of 2^-64; every sum_y W log2 W (minus the entropy of a kernel row) likewise (exact when W is dyadic);
  - g_up is obtained from these upper values by the general one-step recursion (PROOF-GL2.md Step 6), computed in
    Python integers scaled by (M+1)^(k+1) 2^64 (all weights are multiples of 1/(M+1), all >= 0, so g_up >= g);
  - residuals g_up + P_a h - h are exact rationals; rho_up is their maximum, printed ROUNDED UP (Decimal ROUND_CEILING).
Self-tests on every call (exit 1 on any failure):
  (S1) closed-form kernel against explicit ball-by-ball enumeration (ordered bag, uniform draw), every z, x, and the
       n-step joint law of (Y^n, Z_n) for n <= 3, exact;
  (S3) the integer recursion against brute-force path enumeration (ball kernel, exact Fractions) on random rational
       terminal tables, k = 1..4, every (z, window, a);
  (S4) if the certificate is small (k <= 8 and at most 4096 state-actions), the certificate's own g_up against path
       enumeration, every entry.
Certificate formats (json):
  grabbag  : {"M","K"(=2),"k","T1_num":[T(1|q)*T_den],"T_den","h_num","h_den"}, h index z*2^k + window  (z = #colour-1)
  trapdoor : {"channel":"trapdoor","k","T0_num":[T(0|q)*T_den],"T_den","h_num","h_den"} (published format; M = 1,
             h index s*2^k + window, s = colour of the retained ball = z)
  general  : {"M","K","k","T_num":[[T(y|q)*T_den for y]],"T_den","h_num","h_den"}, compositions ordered by
             (z_{K-1},...,z_0) ascending (for K = 2 this is z = #colour-1 ascending)
  q and windows: base-K numbers, oldest symbol most significant.
usage: verify_collapsed_gb.py CERT.json [--claim U] [--M M]   (--M only overrides M for the trapdoor format)
Exit 0 iff all self-tests pass and (if --claim) rho_up <= U exactly."""
import sys, json, itertools, random, hashlib
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_CEILING, getcontext
import numpy as np
from flint import arb, fmpq, ctx

ctx.prec = 256
ctx.cap = 64
getcontext().prec = 120
P_LOG = 64


def need(cond, msg="internal check failed"):
    """explicit check that survives python -O (lab rule 12-18): print REFUSED and exit 1."""
    if not cond:
        print("REFUSED:", msg)
        print("VERDICT: FAIL")
        sys.exit(1)


# ---------------------------------------------------------------- channel (trusted base)
def compositions(M, K):
    cs = [c for c in itertools.product(range(M + 1), repeat=K) if sum(c) == M]
    return sorted(cs, key=lambda c: tuple(reversed(c)))


def kernel(c, x, M):
    """closed form, Chen-Sakai eq. (12): list of (y, weight numerator over M+1, next composition)."""
    out = []
    for y in range(len(c)):
        w = c[y] + (1 if x == y else 0)
        if w > 0:
            n = list(c); n[x] += 1; n[y] -= 1
            out.append((y, w, tuple(n)))
    return out


def kernel_balls(c, x, M):
    """independent: explicit ordered bag of M balls plus the inserted ball, each drawn with probability 1/(M+1)."""
    bag = [col for col in range(len(c)) for _ in range(c[col])] + [x]
    need(len(bag) == M + 1, 'len(bag) == M + 1')
    acc = {}
    for i, b in enumerate(bag):
        rest = bag[:i] + bag[i + 1:]
        n = tuple(rest.count(col) for col in range(len(c)))
        acc[(b, n)] = acc.get((b, n), 0) + Fr(1, M + 1)
    return acc


def selftest_S1(M, K):
    cs = compositions(M, K)
    for c in cs:
        for x in range(K):
            a = {(y, n): Fr(w, M + 1) for y, w, n in kernel(c, x, M)}
            if a != kernel_balls(c, x, M):
                return False
    # n-step joint law of (y^n, z_n), n <= 3
    for n in range(1, 4):
        for c in cs:
            for xs in itertools.product(range(K), repeat=n):
                A = {((), c): Fr(1)}; B = {((), c): Fr(1)}
                for x in xs:
                    A2 = {}; B2 = {}
                    for (ys, z), p in A.items():
                        for y, w, zn in kernel(z, x, M):
                            key = (ys + (y,), zn); A2[key] = A2.get(key, 0) + p * Fr(w, M + 1)
                    for (ys, z), p in B.items():
                        for (y, zn), q in kernel_balls(z, x, M).items():
                            key = (ys + (y,), zn); B2[key] = B2.get(key, 0) + p * q
                    A, B = A2, B2
                if A != B:
                    return False
    return True


# ---------------------------------------------------------------- the integer recursion (PROOF-GL2 Step 6)
def g_recursion(M, K, k, cs, term):
    """term: numpy object array, shape (nz, K,...,K [k slots], K [a]) holding integers V_k(z, y_1..y_k, a).
    Returns V_0 (same shape, slots now hold x_1..x_k) with V_0 = (M+1)^k * E[V_k(Z_k, Y_1..Y_k, a)] exactly:
    V_m(z, y_1..y_m, x_{m+1}, ...) = sum_y (M+1) W(y|z,x_{m+1}) V_{m+1}(z + e_x - e_y, y_1..y_m, y, ...)."""
    cid = {c: i for i, c in enumerate(cs)}
    V = term
    for m in range(k - 1, -1, -1):
        new = np.empty_like(V)
        for zi, c in enumerate(cs):
            for x in range(K):
                acc = None
                for y, w, zn in kernel(c, x, M):
                    sl = V[(cid[zn],) + (slice(None),) * m + (y,)]
                    acc = sl * w if acc is None else acc + sl * w
                new[(zi,) + (slice(None),) * m + (x,)] = acc
        V = new
    return V


def g_brute(M, K, k, cs, term, zi, xs, a):
    """path enumeration with the ball kernel (independent of kernel()), exact Fractions; returns E[term] (unscaled)."""
    lay = {((), cs[zi]): Fr(1)}
    for x in xs:
        nl = {}
        for (ys, z), p in lay.items():
            for (y, zn), q in kernel_balls(z, x, M).items():
                key = (ys + (y,), zn); nl[key] = nl.get(key, 0) + p * q
        lay = nl
    cid = {c: i for i, c in enumerate(cs)}
    return sum(p * term[(cid[z],) + ys + (a,)] for (ys, z), p in lay.items())


def selftest_S3(M, K, seed=20261218):
    rnd = random.Random(seed)
    cs = compositions(M, K)
    for k in range(1, 5):
        if len(cs) * K ** (k + 1) > 4096:
            break
        shape = (len(cs),) + (K,) * (k + 1)
        term = np.empty(shape, dtype=object)
        for idx in itertools.product(*[range(s) for s in shape]):
            term[idx] = rnd.randint(-10 ** 9, 10 ** 9)
        V0 = g_recursion(M, K, k, cs, term)
        for zi in range(len(cs)):
            for xs in itertools.product(range(K), repeat=k):
                for a in range(K):
                    if Fr(V0[(zi,) + xs + (a,)], (M + 1) ** k) != g_brute(M, K, k, cs, term, zi, xs, a):
                        return False
    return True


# ---------------------------------------------------------------- rigorous log upper bounds
def exact_upper(b):
    m, e = b.upper().man_exp(); m, e = int(m), int(e)
    return Fr(m * 2 ** e) if e >= 0 else Fr(m, 2 ** (-e))


def up_grid(v):
    """smallest integer N with N / 2^P_LOG >= v (v an exact Fraction)."""
    return -((-v.numerator * 2 ** P_LOG) // v.denominator)


def pow2_log(p):
    """exact log2 p if p = 2^j (j integer), else None."""
    n, d = p.numerator, p.denominator
    if n & (n - 1) == 0 and d & (d - 1) == 0:
        return n.bit_length() - d.bit_length()
    return None


LN2 = None


def neglog2_up(p):
    """integer L with L/2^64 >= -log2 p, p an exact Fraction in (0,1]."""
    j = pow2_log(p)
    if j is not None:
        return -j * 2 ** P_LOG
    return up_grid(exact_upper(-(arb(fmpq(p.numerator, p.denominator)).log() / LN2)))


def negent_up(ws, D):
    """integer E with E/2^64 >= sum_i (w_i/D) log2 (w_i/D) (minus the entropy of a row)."""
    tot = Fr(0); ball = arb(0); exact = True
    for w in ws:
        p = Fr(w, D)
        j = pow2_log(p)
        if j is not None:
            tot += p * j
        else:
            exact = False
            q = arb(fmpq(p.numerator, p.denominator)); ball += q * q.log() / LN2
    if exact:
        return up_grid(tot)
    return up_grid(tot + exact_upper(ball))


# ---------------------------------------------------------------- certificate
def load(path, Mover=None):
    C = json.load(open(path))
    k = int(C["k"])
    if "T0_num" in C:       # published trapdoor format
        M = int(Mover) if Mover is not None else 1; K = 2; den = int(C["T_den"])
        T = [[int(v), den - int(v)] for v in C["T0_num"]]
    elif "T1_num" in C:
        M = int(C["M"]); K = int(C.get("K", 2)); den = int(C["T_den"])
        need(K == 2, "T1_num format is K = 2 only")
        T = [[den - int(v), int(v)] for v in C["T1_num"]]
    else:
        M = int(C["M"]); K = int(C["K"]); den = int(C["T_den"])
        T = [[int(v) for v in row] for row in C["T_num"]]
    hden = int(C["h_den"]); hnum = [int(v) for v in C["h_num"]]
    return M, K, k, T, den, hnum, hden


def verify(path, claim=None, Mover=None):
    global LN2
    LN2 = arb(2).log()
    M, K, k, T, den, hnum, hden = load(path, Mover)
    cs = compositions(M, K); nz = len(cs); nq = K ** k
    ok_shape = (len(T) == nq and all(len(r) == K for r in T) and len(hnum) == nz * nq and hden > 0)
    ok_T = ok_shape and all(sum(r) == den and all(0 < v < den for v in r) for r in T)
    print(f"cert {path.replace(chr(92), '/').split('/')[-1]}: M={M} K={K} k={k} states={nz * nq} "
          f"state-actions={nz * nq * K} (all checked); T rows in open simplex: {'PASS' if ok_T else 'FAIL'}")
    if not ok_T:
        print("VERDICT: FAIL (certificate shape or T outside the open simplex)")
        return 1
    S1 = selftest_S1(M, K); S3 = selftest_S3(M, K)
    # upper values: L[q][y] >= -log2 T(y|q), NE[z][a] >= -H(W(.|z,a)), both in units 2^-64
    L = [[neglog2_up(Fr(T[q][y], den)) for y in range(K)] for q in range(nq)]
    NE = [[negent_up([w for _, w, _ in kernel(c, a, M)], M + 1) for a in range(K)] for c in cs]
    # terminal V_k(z, y_1..y_k, a) = (M+1) 2^64 r_up(a, z, q),  r_up = NE + sum_y W L
    term = np.empty((nz,) + (K,) * (k + 1), dtype=object)
    for zi, c in enumerate(cs):
        for a in range(K):
            row = kernel(c, a, M)
            for q in range(nq):
                ys = tuple((q // K ** (k - 1 - i)) % K for i in range(k))
                term[(zi,) + ys + (a,)] = (M + 1) * NE[zi][a] + sum(w * L[q][y] for y, w, _ in row)
    V0 = g_recursion(M, K, k, cs, term)
    S = (M + 1) ** (k + 1) * 2 ** P_LOG          # g_up = V0 / S
    S4 = None
    if k <= 8 and nz * nq * K <= 4096:
        S4 = True
        for zi in range(nz):
            for xs in itertools.product(range(K), repeat=k):
                for a in range(K):
                    if Fr(V0[(zi,) + xs + (a,)], S) != g_brute(M, K, k, cs, term, zi, xs, a) / ((M + 1) * 2 ** P_LOG):
                        S4 = False
    # residuals over a common denominator D = S * hden * (M+1)
    cid = {c: i for i, c in enumerate(cs)}
    D = S * hden * (M + 1)
    best = None; arg = None; nviol = 0
    claimF = Fr(claim) if claim is not None else None
    res = []
    for zi, c in enumerate(cs):
        for w in range(nq):
            xs = tuple((w // K ** (k - 1 - i)) % K for i in range(k))
            tail = w % (K ** (k - 1)) if k > 1 else 0
            hw = hnum[zi * nq + w]
            for a in range(K):
                nxt = tail * K + a
                Ph = sum(wt * hnum[cid[zn] * nq + nxt] for _, wt, zn in kernel(c, xs[0], M))  # (M+1) hden P_a h
                num = V0[(zi,) + xs + (a,)] * hden * (M + 1) + Ph * S - hw * S * (M + 1)
                if best is None or num > best:
                    best, arg = num, (zi if K == 2 else c, ''.join(map(str, xs)), a)
                if claimF is not None and num * claimF.denominator > claimF.numerator * D:
                    nviol += 1
    rho_up = Fr(best, D)
    d12 = Decimal(rho_up.numerator) / Decimal(rho_up.denominator)
    up12 = d12.quantize(Decimal(1).scaleb(-12), rounding=ROUND_CEILING)
    up15 = d12.quantize(Decimal(1).scaleb(-15), rounding=ROUND_CEILING)
    need(Fr(str(up12)) >= rho_up and Fr(str(up15)) >= rho_up, 'Fr(str(up12)) >= rho_up and Fr(str(up15)) >= rho_up')
    span = Fr(max(hnum) - min(hnum), hden)
    span_up = (Decimal(span.numerator) / Decimal(span.denominator)).quantize(Decimal("1e-9"), rounding=ROUND_CEILING)
    print(f"  rho_up <= {up12} (exact rational, rounded UP)  [15 dp: {up15}]  argmax (z, x_1..x_k, a) = {arg}")
    print(f"  span h <= {span_up}  rho_up exact = {rho_up.numerator}/{rho_up.denominator}"[:200])
    s4 = "PASS" if S4 else ("skipped (large)" if S4 is None else "FAIL")
    selfok = S1 and S3 and S4 is not False
    print(f"  (S1) kernel vs balls {'PASS' if S1 else 'FAIL'}  (S3) recursion vs paths {'PASS' if S3 else 'FAIL'}  "
          f"(S4) certificate g_up vs paths {s4}")
    rc = 0 if selfok else 1
    if claimF is not None:
        if rho_up <= claimF:
            print(f"  claim U = {claim}: ACCEPTED")
        else:
            print(f"  claim U = {claim}: REJECTED ({nviol} violated state-actions)")
            rc = 1
    print("VERDICT:", "PASS" if rc == 0 else "FAIL")
    return rc


if __name__ == "__main__":
    a = sys.argv[1:]
    claim = None; Mover = None
    if "--claim" in a:
        i = a.index("--claim"); claim = a[i + 1]; del a[i:i + 2]
    if "--M" in a:
        i = a.index("--M"); Mover = a[i + 1]; del a[i:i + 2]
    if len(a) != 1:
        print(__doc__); sys.exit(2)
    print("sha256", hashlib.sha256(open(a[0], "rb").read()).hexdigest()[:16])
    sys.exit(verify(a[0], claim, Mover))
