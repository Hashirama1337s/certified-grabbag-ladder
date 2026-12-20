"""N*(u): the closed recursion proved in PROOF-C1-2026-12-19.md (Theorem A).

  N*(u) = 1                                         for 0 <= u <= M
  N*(u) = min_{a+b=M+2, a,b>=1} N*(u-a) + N*(u-b)    for u >= M+1

Checks (all exact integer arithmetic, except the float root lambda):
  1. N* equals every computed game table N(T) in ../fast_M*.txt (M=1..6) and the M=4 table to T=18.
  2. N* is nondecreasing and satisfies property (P) on the whole range.
  3. lambda^(u-M) <= N*(u) <= lambda^u (Theorem B bounds), lambda root of x^-a + x^-b = 1, a,b balanced.
  4. Where the balanced split is (or is not) the minimiser: transients listed.
Usage: python nstar.py
"""
import re, glob, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ZE = os.path.dirname(HERE)


def nstar(M, U):
    N = [1] * (U + 1)
    arg = [None] * (U + 1)
    for u in range(M + 1, U + 1):
        best = None
        for a in range(1, M + 2):
            b = M + 2 - a
            v = N[u - a] + N[u - b]
            if best is None or v < best:
                best, arg[u] = v, (a, b)
        N[u] = best
    return N, arg


def lam(M):
    a, b = M // 2 + 1, (M + 1) // 2 + 1
    lo, hi = 1.0, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid ** -a + mid ** -b > 1:
            lo = mid
        else:
            hi = mid
    return lo


def tables():
    out = {}
    for f in sorted(glob.glob(os.path.join(ZE, 'fast_M*.txt'))):
        for line in open(f):
            m = re.match(r'fast M=(\d+) T=(\d+) Nmax by start j: \[(.*)\]', line)
            if m:
                M, T = int(m.group(1)), int(m.group(2))
                vals = [int(x) for x in m.group(3).split(',')]
                out.setdefault(M, {})[T] = vals
    return out


if __name__ == '__main__':
    tab = tables()
    allok = True
    for M in range(1, 7):
        N, arg = nstar(M, 400)
        T = tab.get(M, {})
        mism = [(t, v, N[t]) for t, v in T.items() if any(x != N[t] for x in v)]
        allok &= not mism
        print(f"M={M}: game table T=1..{max(T) if T else 0} vs N*: mismatches {mism}")
        print(f"   N*(1..24) = {N[1:25]}")
        # monotone and (P)
        mono = all(N[u + 1] >= N[u] for u in range(400))
        P = all(N[u] <= N[u - a] + N[u - b] for u in range(0, 401)
                for a in range(1, M + 2) for b in range(1, M + 3 - a) if u - a >= 0 and u - b >= 0)
        L = lam(M)
        bnd = all(L ** (u - M) <= N[u] * (1 + 1e-12) and N[u] <= L ** u * (1 + 1e-12) for u in range(0, 300))
        a0 = M // 2 + 1
        nonbal = [u for u in range(M + 1, 401) if N[u] != N[u - a0] + N[u - (M + 2 - a0)]]
        rate = math.log2(N[400]) / 400
        print(f"   monotone {mono}  (P) {P}  bounds {bnd}  lambda={L:.12f} log2 lambda={math.log2(L):.12f}"
              f"  log2(N*(400))/400={rate:.6f}")
        print(f"   u where balanced split is NOT a minimiser (u<=400): {nonbal[:30]}{' ...' if len(nonbal) > 30 else ''} (count {len(nonbal)})")
    print("ALL TABLES MATCH" if allok else "MISMATCH FOUND")
