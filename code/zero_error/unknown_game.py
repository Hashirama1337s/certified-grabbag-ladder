"""Unknown-initial-bag feedback game, K=2, in lift-and-chop form with interval chips.

A message whose initial bag is unknown is an interval [lo,hi] of still-possible cells (Lemma U1 in
PROOF-C1).  Lift: the whole interval goes to [lo,hi] (input 0) or [lo+1,hi+1] (input 1) in 0..M+1.
Chop: output 0 keeps cells 0..M, output 1 keeps cells 1..M+1 (shifted down).  Empty interval = dead.
Win = at most one message alive after T rounds.

Config = tuple of counts over the interval types (lo,hi), 0<=lo<=hi<=M, in fixed order.
Usage: python unknown_game.py M Tmax      -> prints N_unk(T) for the pile of [0,M] intervals.
"""
import sys, itertools
from functools import lru_cache


def make(M):
    types = [(lo, hi) for lo in range(M + 1) for hi in range(lo, M + 1)]
    idx = {t: i for i, t in enumerate(types)}
    refl = [idx[(M - hi, M - lo)] for (lo, hi) in types]
    nT = len(types)

    def child_type(lo, hi, x, y):
        lo, hi = lo + x, hi + x                     # lift
        if y == 0:
            lo, hi = lo, min(hi, M)
        else:
            lo, hi = max(lo, 1) - 1, hi - 1
        return idx[(lo, hi)] if lo <= hi else None

    trans = [[[child_type(lo, hi, x, y) for y in (0, 1)] for x in (0, 1)] for (lo, hi) in types]

    def canon(n):
        r = [0] * nT
        for i in range(nT):
            r[refl[i]] = n[i]
        r = tuple(r)
        return min(n, r)

    @lru_cache(maxsize=None)
    def win(T, n):
        tot = sum(n)
        if tot <= 1:
            return True
        if T == 0 or tot > (1 << T):
            return False
        occ = [i for i in range(nT) if n[i]]
        for ups in itertools.product(*[range(n[i] + 1) for i in occ]):
            ch = [[0] * nT, [0] * nT]
            for i, u in zip(occ, ups):
                for x, m in ((0, n[i] - u), (1, u)):
                    if m:
                        for y in (0, 1):
                            t = trans[i][x][y]
                            if t is not None:
                                ch[y][t] += m
            if win(T - 1, canon(tuple(ch[0]))) and win(T - 1, canon(tuple(ch[1]))):
                return True
        return False

    return types, idx, win, canon


def nmax(M, T, make_out=None):
    types, idx, win, canon = make_out or make(M)
    full = idx[(0, M)]
    N = 1
    while True:
        n = [0] * len(types)
        n[full] = N + 1
        if win(T, canon(tuple(n))):
            N += 1
        else:
            return N


if __name__ == '__main__':
    import time
    M, Tmax = int(sys.argv[1]), int(sys.argv[2])
    mk = make(M)
    t0 = time.time()
    for T in range(1, Tmax + 1):
        print(f"unknown M={M} T={T} N_unk={nmax(M, T, mk)} [{time.time() - t0:.1f}s]", flush=True)
