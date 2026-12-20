"""mkseed.py - SEARCH side: write an rsdp2 seed npz {pts, U, V} for the chosen policy (median, q45, antimedian, or smooth with float a) on the FULL
coarse lattice of resolution R0 (replaces the full-lattice DP seed, which is infeasible at M >= 8 with a fine grid).
  pts: all compositions of R0 / R0 (float), U: the policy u_v(s) (float, num/D),
  V: float relative values (Poisson, bicgstab) of that chain snapped on the R0 lattice.
rsdp2 uses U for points it has not optimised yet and V (offset-aligned) for values outside its known set.
GUARD NOTE: rsdp2.py:279-282 (`hmap.get(p, 0.0)`, pinned, never edit) gives h = 0 to exact-closure points missing
from its float store; that can wreck the certificate (M=10 R=10 dev: 0.0190 instead of 0.1953; GL5 M=8 R=20:
0.175153 instead of 0.245722). Every rsdp2 output MUST go through sc1/reh.py before cert.py (run_sc1.sh does this).
usage: mkseed.py M R0 a out.npz [--r 1.0]
"""
import sys, itertools, time
import numpy as np
import scipy.sparse as sp
sys.path.insert(0, '<LAB>/ladder/sc1')
from sc1gen import policy_num, successors, h2, poisson


def compositions(n, k):
    for c in itertools.combinations(range(n + k - 1), k - 1):
        prev = -1; out = []
        for x in c:
            out.append(x - prev - 1); prev = x
        out.append(n + k - 2 - prev)
        yield out


def main():
    a_ = sys.argv[1:]
    rpull = 1.0
    if '--r' in a_:
        i = a_.index('--r'); rpull = float(a_[i + 1]); del a_[i:i + 2]
    M, R0, a, out = int(a_[0]), int(a_[1]), (a_[2] if a_[2] in ('median', 'antimedian', 'q45') else float(a_[2])), a_[3]
    D = 2 ** 30; S = M + 1; Q = R0 * D * (M + 1)
    t0 = time.time()
    P = np.array(list(compositions(R0, S)), np.int64)
    n = len(P)
    W1 = R0 + 1
    pw = np.array([W1 ** (M - 1 - k) for k in range(M)], np.int64)
    keys = np.cumsum(P, 1)[:, :-1] @ pw
    o = np.argsort(keys); sk = keys[o]
    N = policy_num(P, M, R0, a, rpull, D)
    succ, T1 = successors(P, N, M, R0, D)
    rows, cols, vals = [], [], []
    for V, W in succ:
        m = W > 0
        k = V[m] @ pw
        j = np.searchsorted(sk, k)
        if not np.all(sk[np.minimum(j, n - 1)] == k):
            sys.exit('vertex outside the full lattice')
        rows.append(np.broadcast_to(np.arange(n)[:, None], W.shape)[m]); cols.append(o[j]); vals.append(W[m] / Q)
    Pm = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    b = P / R0; u = N / D; s = np.arange(S)
    r = h2(T1 / Q) - (b * (u * h2((s + 1) / (M + 1))[None, :] + (1 - u) * h2(s / (M + 1))[None, :])).sum(1)
    g, h, lo, hi = poisson(Pm, r)
    print(f'seed M={M} R0={R0} a={a} points {n} float gain {g:.10f} resid [{lo:.3e},{hi:.3e}] t={time.time() - t0:.1f}s', flush=True)  # nearest-ok: float diagnostic
    np.savez(out, pts=b, U=u, V=h, gain=g, a=a, r_pull=rpull)


if __name__ == '__main__':
    main()
