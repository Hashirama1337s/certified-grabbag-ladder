"""design_gl4b.py - SEARCH SIDE (float, no rigour needed; the certifier accepts any scheme).

Builds a deterministic output Q-graph for the grabbag channel (K = 2, any M) from a belief-MDP policy table
(gl1 dp.py output: lattice points 'pts' at resolution R and actions 'U'):
  node  = a point of the simplex lattice at resolution Nq (cumulative-coordinate rounding of a belief),
  u_q   = Kuhn-interpolated DP action at the node's lattice belief, rounded to a multiple of 2^-DB,
  edge  = nxt[q][y] = node of round_Nq( Bayes(b_q, u_q, y) ),  BFS from delta_0 (node 0).
Generalises seat B's design3.py (M = 2) to every M.
usage: design_gl4b.py dp.npz Nq out.json [--DB 24] [--maxnodes 3000000]
"""
import sys, json, time
import numpy as np


def kuhn_table(pts, U):
    """lattice resolution R, index array over cumulative coordinates."""
    M = pts.shape[1] - 1
    nz = pts[pts > 1e-12]
    R = int(round(1.0 / nz.min()))
    ip = np.rint(pts * R).astype(np.int64)
    if not np.all(ip.sum(1) == R):
        sys.exit('dp table is not a lattice of resolution R')
    cum = np.cumsum(ip, axis=1)[:, :-1]
    idx = -np.ones((R + 1,) * M, dtype=np.int64)
    idx[tuple(cum.T)] = np.arange(len(ip))
    return R, idx


def kuhn_interp(R, idx, U, b):
    """b (n, M+1) beliefs -> interpolated U (n, M+1)."""
    M = b.shape[1] - 1
    t = np.clip(np.cumsum(b, axis=1)[:, :-1] * R, 0, R)
    t = np.maximum.accumulate(t, axis=1)
    fl = np.minimum(np.floor(t), R).astype(np.int64)
    fr = t - fl
    fr[fl >= R] = 0.0
    order = np.argsort(-fr, axis=1, kind='stable')
    frs = np.take_along_axis(fr, order, axis=1)
    v = fl.copy()
    out = (1 - frs[:, :1]) * U[idx[tuple(v.T)]]
    rr = np.arange(len(b))
    for j in range(M):
        v[rr, order[:, j]] += 1
        vv = np.minimum(v, R)
        vv = np.maximum.accumulate(vv, axis=1)
        w = frs[:, j] - (frs[:, j + 1] if j + 1 < M else 0.0)
        ii = idx[tuple(vv.T)]
        ii = np.where(ii >= 0, ii, 0)
        out += w[:, None] * U[ii]
    return np.clip(out, 0.0, 1.0)


def bayes(M, b, u):
    n = b.shape[0]; S = M + 1
    A = [np.zeros((n, S)), np.zeros((n, S))]
    for s in range(S):
        for x in (0, 1):
            m = b[:, s] * (u[:, s] if x else 1 - u[:, s])
            w = (s + x) / (M + 1)
            if s + x <= M: A[0][:, s + x] += m * (1 - w)
            if s + x >= 1: A[1][:, s + x - 1] += m * w
    return A


def snap_cum(b, Nq):
    c = np.rint(np.cumsum(b, axis=1)[:, :-1] * Nq).astype(np.int64)
    c = np.clip(np.maximum.accumulate(c, axis=1), 0, Nq)
    return c


def build(M, R, idx, U, Nq, DB=24, maxnodes=3_000_000, upol=None):
    S = M + 1; W1 = Nq + 1
    pw = np.array([W1 ** (M - 1 - k) for k in range(M)], dtype=np.int64)
    start = np.full((1, M), Nq, dtype=np.int64)
    index = {int((start @ pw)[0]): 0}
    cums = [start[0]]
    nxt = []; Us = []
    p = 0
    while p < len(cums):
        cb = np.array(cums[p:p + 100000]); B = len(cb)
        cnt = np.diff(np.concatenate([np.zeros((B, 1), np.int64), cb, np.full((B, 1), Nq, np.int64)], axis=1), axis=1)
        b = cnt / Nq
        u = kuhn_interp(R, idx, U, b) if upol is None else upol(b)
        uq = np.rint(u * 2 ** DB).astype(np.int64)
        Us.append(uq)
        A = bayes(M, b, uq / 2 ** DB)
        row = np.zeros((B, 2), np.int64)
        for y in (0, 1):
            T = A[y].sum(1)
            nb = np.where(T[:, None] > 0, A[y] / np.where(T > 0, T, 1)[:, None], b)
            keys = snap_cum(nb, Nq) @ pw
            for i, k in enumerate(keys.tolist()):
                t = index.get(k)
                if t is None:
                    t = len(cums); index[k] = t
                    rem = k; c = np.empty(M, np.int64)
                    for j in range(M - 1, -1, -1):
                        c[j] = rem % W1; rem //= W1
                    cums.append(c)
                row[i, y] = t
        nxt.append(row)
        p += B
        if len(cums) > maxnodes:
            sys.exit('graph too large')
    return np.concatenate(nxt), np.concatenate(Us), np.array(cums)


def write_scheme(M, nxt, Uq, DB, fn, extra=None):
    D = 2 ** DB
    js = {'M': M, 'nxt': nxt.tolist(), 'D': D,
          'u': [[f'{int(a)}/{D}' for a in row] for row in Uq]}
    if extra: js.update(extra)
    json.dump(js, open(fn, 'w'))


if __name__ == '__main__':
    a = sys.argv[1:]
    DB = 24; maxn = 3_000_000
    if '--DB' in a:
        i = a.index('--DB'); DB = int(a[i + 1]); del a[i:i + 2]
    if '--maxnodes' in a:
        i = a.index('--maxnodes'); maxn = int(a[i + 1]); del a[i:i + 2]
    dpf, Nq, out = a[0], int(a[1]), a[2]
    t0 = time.time()
    d = np.load(dpf)
    pts, U = d['pts'], d['U']
    M = pts.shape[1] - 1
    R, idx = kuhn_table(pts, U)
    nxt, Uq, cums = build(M, R, idx, U, Nq, DB, maxn)
    write_scheme(M, nxt, Uq, DB, out, {'design': {'dp': dpf, 'R': R, 'Nq': Nq}})
    print('M', M, 'R', R, 'Nq', Nq, 'nodes', len(nxt), 'seconds', round(time.time() - t0, 1))
