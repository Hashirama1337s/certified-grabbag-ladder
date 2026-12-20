"""Independent checks of Theorem A (window law) for the K=2 known-state feedback game.

Game in the 'lift-and-chop' form (Lemma 1 of PROOF-C1): config n on cells 0..M.  The sender lifts every
chip at cell j to cell j (input 0) or j+1 (input 1) of a row of M+2 cells, giving v; the adversary keeps
v[0..M] (output 0) or v[1..M+1] (output 1).  Win = at most one chip after T rounds.

This solver is written from that form only (it does not import the earlier seat's code).  It enumerates
every lift v through its prefix sums V(p) in [S(p-1), S(p)].

Checks:
 (1) exact game value == window law with N* for every config with entries <= cap (exhaustive) at small T;
 (2) the constructive sender (Bellman-Ford on the difference constraints of Lemma 3) always returns a lift
     whose two children satisfy the window law at T-1, for every config satisfying it at T;
 (3) negative control: with N*(u)+1 in place of N* at one u, check (1) fails.
Usage: python verify_c2.py
"""
import sys, itertools
from functools import lru_cache
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from nstar import nstar


def make_game(M):
    @lru_cache(maxsize=None)
    def win(T, n):
        tot = sum(n)
        if tot <= 1:
            return True
        if T == 0 or tot > (1 << T):
            return False
        S = [0]
        for x in n:
            S.append(S[-1] + x)          # S[p+1] = n_0+..+n_p
        # V(p) for p = 0..M, V(-1)=0, V(M+1)=tot ; bounds S(p-1) <= V(p) <= S(p)
        ranges = [range(S[p], S[p + 1] + 1) for p in range(M + 1)]
        for Vs in itertools.product(*ranges):
            V = (0,) + Vs + (tot,)
            v = [V[p + 1] - V[p] for p in range(M + 2)]
            c0, c1 = tuple(v[:M + 1]), tuple(v[1:])
            if win(T - 1, min(c0, c0[::-1])) and win(T - 1, min(c1, c1[::-1])):
                return True
        return False
    return win


def window_ok(n, T, N):
    M = len(n) - 1
    for i in range(M + 1):
        s = 0
        for k in range(i, M + 1):
            s += n[k]
            if s > N[T + k - i]:
                return False
    return True


def constructive_lift(n, T, N):
    """Lemma 3: solve V(k)-V(j) <= D(k-j), S(p-1)<=V(p)<=S(p) by Bellman-Ford; return v or None."""
    M = len(n) - 1
    tot = sum(n)
    S = [0]
    for x in n:
        S.append(S[-1] + x)
    nodes = list(range(-1, M + 2))          # V(-1..M+1)
    src = 'src'
    edges = []                              # (u, w, c): x_w - x_u <= c
    for j in range(-1, M + 2):
        for k in range(j + 1, M + 2):
            if (j, k) == (-1, M + 1):
                continue
            edges.append((j, k, N[T - 2 + (k - j)]))
    lo = {p: S[p] for p in range(0, M + 1)}             # V(p) >= S(p-1) = n_0..n_{p-1}
    up = {p: S[p + 1] for p in range(0, M + 1)}
    lo[-1] = up[-1] = 0
    lo[M + 1] = up[M + 1] = tot
    for p in nodes:
        edges.append((src, p, up[p]))
        edges.append((p, src, -lo[p]))
    dist = {p: 0 for p in nodes}
    dist[src] = 0
    allv = nodes + [src]
    for _ in range(len(allv) + 1):
        ch = False
        for u, w, c in edges:
            if dist[u] + c < dist[w]:
                dist[w] = dist[u] + c
                ch = True
        if not ch:
            break
    else:
        return None
    if ch:
        return None
    V = {p: dist[p] - dist[src] for p in nodes}
    return [V[p] - V[p - 1] for p in range(0, M + 2)]


if __name__ == '__main__':
    plan = [(1, 9, 12), (2, 10, 9), (3, 11, 5), (4, 12, 3), (5, 12, 2)]
    grand = 0
    for M, Tmax, cap in plan:
        N, _ = nstar(M, Tmax + M + 5)
        win = make_game(M)
        mism = 0; tested = 0; cons_fail = 0; cons_tested = 0
        for T in range(0, Tmax + 1):
            c = min(cap, N[T] + 1)
            for n in itertools.product(range(c + 1), repeat=M + 1):
                if sum(n) <= 1:
                    continue
                pred = window_ok(n, T, N)
                act = win(T, min(n, n[::-1]))
                tested += 1
                if pred != act:
                    mism += 1
                    if mism <= 5:
                        print('  MISMATCH', M, T, n, pred, act)
                if pred and T >= 1:
                    cons_tested += 1
                    v = constructive_lift(n, T, N)
                    ok = v is not None and all(x >= 0 for x in v) and \
                        window_ok(tuple(v[:M + 1]), T - 1, N) and window_ok(tuple(v[1:]), T - 1, N)
                    # v must be a legal lift: prefix sums between S(p-1) and S(p)
                    if ok:
                        Vp = 0; Sp = 0
                        for p in range(M + 1):
                            Vp += v[p]; Sprev = Sp; Sp += n[p]
                            ok &= Sprev <= Vp <= Sp
                    if not ok:
                        cons_fail += 1
        grand += mism + cons_fail
        print(f"M={M} T=0..{Tmax} cap={cap}: game-vs-law tested {tested}, mismatches {mism}; "
              f"constructive lifts tested {cons_tested}, failures {cons_fail}", flush=True)
    # negative control: perturb N* at one point
    M = 2
    N, _ = nstar(M, 30)
    Nbad = list(N); Nbad[7] += 1
    win = make_game(M)
    bad = sum(1 for T in range(0, 9) for n in itertools.product(range(N[T] + 2), repeat=3)
              if sum(n) > 1 and window_ok(n, T, Nbad) != win(T, min(n, n[::-1])))
    print(f"negative control (M=2, N*(7)+1): mismatches {bad} (must be > 0)")
    print("PASS" if grand == 0 and bad > 0 else "FAIL")
