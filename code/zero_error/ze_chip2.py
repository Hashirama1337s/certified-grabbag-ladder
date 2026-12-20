"""K=2 known-state zero-error feedback game as a chip game (exact, integer).

Chip at position j = number of colour-1 balls in the bag along that message's path (0..M).
Round: sender moves each chip by x in {0,1} (insert colour x); adversary picks output y in {0,1};
chip goes to j+x-y and dies if outside [0,M] (y not in its bag). Sender wins if <=1 chip survives T rounds.
Equivalent to ze_feedback.make_known for K=2 (cross-checked in main).
"""
import sys, itertools
from functools import lru_cache
sys.setrecursionlimit(100000)


def make(M):
    def canon(n):
        r = tuple(reversed(n))
        return min(n, r)

    @lru_cache(maxsize=None)
    def feas(T, n):
        tot = sum(n)
        if tot <= 1:
            return True
        if T == 0 or tot > (1 << T):
            return False
        ranges = [range(nj + 1) for nj in n]  # up_j
        for up in itertools.product(*ranges):
            stay = [nj - u for nj, u in zip(n, up)]
            # y=0: n'_j = stay_j + up_{j-1}; up_M dies
            c0 = tuple(stay[j] + (up[j - 1] if j > 0 else 0) for j in range(M + 1))
            if sum(c0) > (1 << (T - 1)):
                continue
            # y=1: n'_j = up_j + stay_{j+1}; stay_0 dies
            c1 = tuple(up[j] + (stay[j + 1] if j < M else 0) for j in range(M + 1))
            if sum(c1) > (1 << (T - 1)):
                continue
            if feas(T - 1, canon(c0)) and feas(T - 1, canon(c1)):
                return True
        return False

    return feas, canon


def nmax(M, T, j0):
    feas, canon = make(M)
    N = 1
    while True:
        n = [0] * (M + 1)
        n[j0] = N + 1
        if feas(T, canon(tuple(n))):
            N += 1
        else:
            return N


if __name__ == '__main__':
    M, Tmax = int(sys.argv[1]), int(sys.argv[2])
    import time
    t0 = time.time()
    for T in range(1, Tmax + 1):
        vals = [nmax(M, T, j) for j in range(M + 1)]
        print(f"chip2 M={M} T={T} Nmax by start j: {vals}  [{time.time()-t0:.1f}s]", flush=True)
