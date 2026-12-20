"""Window-law cross-check (M = 4): the zero-error feasible set F_T computed exhaustively by ze5 / crosscheck
equals the set of integer 5-tuples (n0..n4) >= 0 with, for every interval [i, k] of states,
sum_{j=i..k} n_j <= N(T + k - i).  Counts compared to |F_T| from ze5/crosscheck_log.txt lines 31-33.
Negative controls: (a) drop the widest-interval inequality, (b) raise one N value by 1. Both must change the count.
"""
import numpy as np, sys

CONTROL = [1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27, 32, 43]  # N(1..20), verdict_ze5.py:8 (sealed)
SEALED = {21: 54, 22: 64, 23: 86, 24: 107}                                      # ZE5 HOLD e5dd99b578
FSIZE = {18: 3982396, 19: 12096909, 20: 37475383}                              # ze5/crosscheck_log.txt:31-33

def table(bump=None):
    Nv = {t + 1: v for t, v in enumerate(CONTROL)}
    Nv.update(SEALED)
    if bump is not None:
        Nv[bump] += 1
    return Nv

def count(T, Nv, drop_widest=False):
    N = lambda t: Nv[t]
    D = N(T) + 1
    r = np.arange(D)
    n2 = r[:, None]; n3 = r[None, :]
    total = 0
    for n0 in range(D):
        for n1 in range(D):
            if n0 + n1 > N(T + 1):
                break
            ok = (n1 + n2 <= N(T + 1)) & (n2 + n3 <= N(T + 1))
            ok &= (n0 + n1 + n2 <= N(T + 2)) & (n1 + n2 + n3 <= N(T + 2))
            ok &= (n0 + n1 + n2 + n3 <= N(T + 3))
            ub = np.full((D, D), N(T))
            ub = np.minimum(ub, N(T + 1) - n3)
            ub = np.minimum(ub, N(T + 2) - n2 - n3)
            ub = np.minimum(ub, N(T + 3) - n1 - n2 - n3)
            if not drop_widest:
                ub = np.minimum(ub, N(T + 4) - n0 - n1 - n2 - n3)
            total += int(np.where(ok & (ub >= 0), ub + 1, 0).sum())
    return total

ok_all = True
for T in (18, 19, 20):
    c = count(T, table())
    a = count(T, table(), drop_widest=True)
    b = count(T, table(bump=T + 4))
    match = (c == FSIZE[T]); ctrl = (a != FSIZE[T]) and (b != FSIZE[T])
    ok_all &= match and ctrl
    print(f"T={T}: window-law count {c}  |F_T| {FSIZE[T]}  match={match} | null drop-widest {a}, null N(T+4)+1 {b}  controls_fail_as_required={ctrl}")
print("WINDOW-LAW CHECK", "PASS" if ok_all else "FAIL")
sys.exit(0 if ok_all else 1)
