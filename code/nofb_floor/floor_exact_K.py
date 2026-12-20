"""floor_exact_K.py (gl3b): exact finite-block floor L_N for the grabbag channel with K colours (any K >= 2, M >= 1),
from a stationary order-1 "sticky" input: P(X_t = X_{t-1}) = a, every other colour (1-a)/(K-1); a rational.
(order 0, i.e. i.i.d. uniform, is a = 1/K.)
Hidden chain H = (c, z): c = last input, z = composition (z_0..z_{K-1}), sum z = M. One step: x ~ theta(.|c),
y with W(y|z,x) = (z_y + [x=y])/(M+1) (Chen-Sakai arXiv:2611.24700 eq. (12)), next (x, z + e_x - e_y).
L_N = sum_h pi(h) [H(Y^N|H_0=h) - H(Y^{N-1}|H_0=h)] - E_pi H(W(.|Z,X)) (bits); C_{M,K} >= L_N (seatB_gl2 REPORT
Theorem L, any K: the proof uses only the Markov property, unifilarity and Chen-Sakai eq. (102)).
Exact: pi (fmpq_mat, rank n-1 of P - I checked, pi P = pi exactly); every word probability an integer over D^m.
Logs: arb 256 bits. Printed: lower endpoint rounded DOWN (12 dp).
Self-tests on every call: (F1) kernel against explicit ball enumeration, every (z, x); (F3) word probabilities sum
to 1 exactly at every length; (F2) word probabilities against exact Fraction path enumeration (ball kernel), all
words of length <= 3 from every start.
usage: floor_exact_K.py M K a N [--claim L]     (a as p/q)"""
import sys, itertools
from fractions import Fraction as F
from decimal import Decimal, ROUND_FLOOR, getcontext
from math import lcm
from flint import arb, fmpz, fmpq, fmpq_mat, ctx

ctx.prec = 256
ctx.cap = 64
getcontext().prec = 120


def need(c, msg):
    if not c:
        print("REFUSED:", msg); print("VERDICT: FAIL"); sys.exit(1)


def main(argv):
    claim = None
    if "--claim" in argv:
        i = argv.index("--claim"); claim = argv[i + 1]; del argv[i:i + 2]
    M, K, a, N = int(argv[0]), int(argv[1]), F(argv[2]), int(argv[3])
    need(M >= 1 and K >= 2 and N >= 2 and 0 < a < 1, "need M>=1, K>=2, N>=2, 0<a<1")
    comps = sorted([c for c in itertools.product(range(M + 1), repeat=K) if sum(c) == M], key=lambda c: tuple(reversed(c)))
    S = [(c, z) for c in range(K) for z in comps]
    ix = {s: i for i, s in enumerate(S)}
    n = len(S)

    def th(c, x):
        return a if x == c else (1 - a) / (K - 1)

    def ker(z, x):
        out = []
        for y in range(K):
            w = z[y] + (1 if x == y else 0)
            if w:
                zn = list(z); zn[x] += 1; zn[y] -= 1
                out.append((y, w, tuple(zn)))
        return out

    def ker_balls(z, x):
        bag = [col for col in range(K) for _ in range(z[col])] + [x]
        acc = {}
        for i, b in enumerate(bag):
            rest = bag[:i] + bag[i + 1:]
            key = (b, tuple(rest.count(col) for col in range(K)))
            acc[key] = acc.get(key, 0) + F(1, M + 1)
        return acc
    F1 = all({(y, zn): F(w, M + 1) for y, w, zn in ker(z, x)} == ker_balls(z, x) for z in comps for x in range(K))
    step = []
    for (c, z) in S:
        lst = []
        for x in range(K):
            for y, w, zn in ker(z, x):
                lst.append((y, th(c, x) * F(w, M + 1), ix[(x, zn)]))
        step.append(lst)
    flat = [fmpq(0)] * (n * n)
    for i in range(n):
        for y, p, j in step[i]:
            flat[j * n + i] += fmpq(p.numerator, p.denominator)
    for i in range(n):
        flat[i * n + i] -= 1
    need(fmpq_mat(n, n, flat).rank() == n - 1, "stationary law must be unique (rank n-1)")
    for j in range(n):
        flat[(n - 1) * n + j] = fmpq(1)
    x = fmpq_mat(n, n, flat).solve(fmpq_mat(n, 1, [fmpq(0)] * (n - 1) + [fmpq(1)]))
    pi = [F(int(x[i, 0].p), int(x[i, 0].q)) for i in range(n)]
    need(sum(pi) == 1 and all(p >= 0 for p in pi), "pi probability vector")
    acc = [F(0)] * n
    for i in range(n):
        for y, p, j in step[i]:
            acc[j] += pi[i] * p
    need(acc == pi, "pi P = pi exactly")
    ln2 = arb(2).log()
    EH = arb(0)
    for (c, z) in S:
        for xx in range(K):
            e = arb(0)
            for y, w, zn in ker(z, xx):
                q = arb(fmpq(w, M + 1)); e -= q * q.log()
            wt = pi[ix[(c, z)]] * th(c, xx)
            EH += arb(fmpq(wt.numerator, wt.denominator)) * e / ln2
    D = 1
    for lst in step:
        for _, p, _ in lst:
            D = lcm(D, p.denominator)
    A = [[[] for _ in range(n)] for _ in range(K)]
    for i in range(n):
        for y, p, j in step[i]:
            A[y][i].append((j, int(p * D)))
    lnD = arb(fmpz(D)).log()

    def Hseq(i0):
        sums = [[arb(0), 0] for _ in range(N + 1)]
        stack = [({i0: 1}, 0)]
        while stack:
            v, m = stack.pop()
            if m > 0:
                t = sum(v.values())
                sums[m][0] += arb(fmpz(t)) * arb(fmpz(t)).log(); sums[m][1] += t
            if m == N:
                continue
            for y in range(K):
                nv = {}
                for i, aa in v.items():
                    for j, w in A[y][i]:
                        nv[j] = nv.get(j, 0) + aa * w
                if nv:
                    stack.append((nv, m + 1))
        out = []
        for m in range(1, N + 1):
            need(sums[m][1] == D ** m, "F3: word probabilities sum to 1")
            out.append((arb(m) * lnD - sums[m][0] / arb(fmpz(D ** m))) / ln2)
        return out
    F2 = True
    for i0 in range(n):
        for L in range(1, min(3, N) + 1):
            for ys in itertools.product(range(K), repeat=L):
                v = {i0: 1}
                for y in ys:
                    nv = {}
                    for i, aa in v.items():
                        for j, w in A[y][i]:
                            nv[j] = nv.get(j, 0) + aa * w
                    v = nv
                lay = {S[i0]: F(1)}
                for y in ys:
                    nl = {}
                    for (c, z), p in lay.items():
                        for xx in range(K):
                            for (yy, zn), q in ker_balls(z, xx).items():
                                if yy == y:
                                    nl[(xx, zn)] = nl.get((xx, zn), 0) + p * th(c, xx) * q
                    lay = nl
                if F(sum(v.values()), D ** L) != sum(lay.values(), F(0)):
                    F2 = False
    Lb = arb(0)
    for i in range(n):
        if pi[i]:
            H = Hseq(i)
            Lb += arb(fmpq(pi[i].numerator, pi[i].denominator)) * (H[N - 1] - H[N - 2])
    Lb -= EH
    m, e = Lb.lower().man_exp(); m, e = int(m), int(e)
    lo = F(m * 2 ** e) if e >= 0 else F(m, 2 ** (-e))
    d12 = (Decimal(lo.numerator) / Decimal(lo.denominator)).quantize(Decimal("1e-12"), rounding=ROUND_FLOOR)
    need(F(str(d12)) <= lo, "printed decimal <= endpoint")
    print(f"floor_exact_K: M={M} K={K} a={a} N={N}: hidden states {n}; pi unique, exact")
    print(f"  E_pi H(W) enclosure {EH.str(15, radius=True)}")
    print(f"  L_N enclosure {Lb.str(20, radius=True)}")
    print(f"  L_N >= {d12} (lower endpoint, rounded DOWN)")
    print(f"  (F1) kernel vs balls {'PASS' if F1 else 'FAIL'}  (F2) words vs ball paths (len<=3) {'PASS' if F2 else 'FAIL'}  (F3) PASS")
    rc = 0 if (F1 and F2) else 1
    if claim is not None:
        if lo >= F(claim):
            print(f"  claim L = {claim}: ACCEPTED")
        else:
            print(f"  claim L = {claim}: REJECTED"); rc = 1
    print("VERDICT:", "PASS" if rc == 0 else "FAIL")
    return rc


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
