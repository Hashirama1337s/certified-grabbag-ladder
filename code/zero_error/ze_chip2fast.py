"""Faster exact K=2 known-state feedback chip game (same game as ze_chip2.py).

Extra (rigorous) pruning: feasibility is monotone under deleting chips, so every child position count
must be <= Nmax(T-1) (max over start positions of the single-pile value, computed bottom-up).
Splits are built position by position, pruning as soon as a child count is fixed and too large.
"""
import sys
sys.setrecursionlimit(100000)


def solve(M, Tmax, verbose=True):
    Npile = {0: 1}
    memo = {}

    def canon(n):
        r = tuple(reversed(n))
        return min(n, r)

    def feas(T, n):
        tot = sum(n)
        if tot <= 1:
            return True
        if T == 0 or tot > (1 << T):
            return False
        if max(n) > Npile.get(T, 1 << 60):
            return False
        key = (T, n)
        if key in memo:
            return memo[key]
        cap = Npile[T - 1]
        lim = 1 << (T - 1)
        up = [0] * (M + 1)
        res = False

        def rec(j):
            nonlocal res
            # positions < j have up fixed
            if j == M + 1:
                stay = [n[i] - up[i] for i in range(M + 1)]
                c1M = up[M]
                if c1M > cap:
                    return False
                c0 = tuple(stay[i] + (up[i - 1] if i > 0 else 0) for i in range(M + 1))
                c1 = tuple(up[i] + (stay[i + 1] if i < M else 0) for i in range(M + 1))
                if sum(c0) > lim or sum(c1) > lim:
                    return False
                return feas(T - 1, canon(c0)) and feas(T - 1, canon(c1))
            for u in range(n[j] + 1):
                up[j] = u
                st = n[j] - u
                # c0_j = stay_j + up_{j-1} fixed now
                if st + (up[j - 1] if j > 0 else 0) > cap:
                    continue
                # c1_{j-1} = up_{j-1} + stay_j fixed now
                if j > 0 and up[j - 1] + st > cap:
                    continue
                if rec(j + 1):
                    return True
            return False

        res = rec(0)
        memo[key] = res
        return res

    out = {}
    for T in range(1, Tmax + 1):
        vals = []
        Npile[T] = 1 << 60  # temporarily unbounded for this level
        for j0 in range(M + 1):
            N = 1
            while True:
                n = [0] * (M + 1)
                n[j0] = N + 1
                if feas(T, canon(tuple(n))):
                    N += 1
                else:
                    break
            vals.append(N)
        Npile[T] = max(vals)
        # memo entries at level T computed with unbounded Npile[T] are still exact (no pruning used at level T itself)
        out[T] = vals
        if verbose:
            print(f"fast M={M} T={T} Nmax by start j: {vals}", flush=True)
    return out, feas, canon


if __name__ == '__main__':
    import time
    M, Tmax = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    solve(M, Tmax)
    print(f"[{time.time()-t0:.1f}s]")
