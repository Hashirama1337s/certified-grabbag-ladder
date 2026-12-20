"""GL3A search side (no rigour): deterministic output graphs for the Q-graph ceiling.

belief_window(M, R, k, pol): node = (c, w) with c a lattice point of K_R (snapped decoder belief of the
state k outputs ago, computed with a REFERENCE policy pol) and w the last k outputs.  On output y:
    c' = snap_R(filter(c, pol(c), w_oldest)) ,  w' = (w[1:], y)          (k = 0: c' = snap(filter(c, ., y)))
Any deterministic graph gives a valid bound; the belief labels only decide which histories share a Q.
"""
import numpy as np
from collections import deque


def filt(M, b, u, y):
    n = M + 1
    nb = np.zeros(n)
    for s in range(n):
        for x in (0, 1):
            px = u[s] if x else 1 - u[s]
            w = (s + x) / (M + 1)
            py = w if y else 1 - w
            sp = s + x - y
            if 0 <= sp <= M:
                nb[sp] += b[s] * px * py
    t = nb.sum()
    return nb / t if t > 0 else b


def snap(b, R):
    cum = np.rint(np.cumsum(b)[:-1] * R).astype(np.int64)
    cum = np.clip(np.maximum.accumulate(cum), 0, R)
    return tuple(np.diff(np.concatenate([[0], cum, [R]])).tolist())


def dp_policy(npz):
    from scipy.spatial import cKDTree
    d = np.load(npz)
    tree = cKDTree(d['pts'])
    U = d['U']
    cache = {}

    def pol(b):
        key = tuple(np.round(b, 12))
        if key not in cache:
            cache[key] = U[tree.query(b)[1]]
        return cache[key]
    return pol


def belief_window(M, R, k, pol, start=None, maxnodes=2_000_000):
    n = M + 1
    if start is None:
        start = tuple([R] + [0] * M)
    step_cache = {}

    def cstep(c, y):
        key = (c, y)
        if key not in step_cache:
            b = np.array(c, float) / R
            step_cache[key] = snap(filt(M, b, pol(b), y), R)
        return step_cache[key]
    mask = (1 << k) - 1
    z0 = (start, 0)
    idx = {z0: 0}
    nodes = [z0]
    nxt = []
    i = 0
    while i < len(nodes):
        c, w = nodes[i]
        row = []
        for y in (0, 1):
            if k == 0:
                z = (cstep(c, y), 0)
            else:
                old = (w >> (k - 1)) & 1
                z = (cstep(c, old), ((w << 1) | y) & mask)
            if z not in idx:
                idx[z] = len(nodes)
                nodes.append(z)
                if len(nodes) > maxnodes:
                    raise RuntimeError("graph too large")
            row.append(idx[z])
        nxt.append(row)
        i += 1
    return np.array(nxt, dtype=np.int64), nodes


def node_belief(M, R, k, pol, nodes):
    """belief at the present for each node: filter the cell belief through the window (search only)."""
    out = []
    for c, w in nodes:
        b = np.array(c, float) / R
        for j in range(k - 1, -1, -1):
            b = filt(M, b, pol(b), (w >> j) & 1)
        out.append(b)
    return np.array(out)


def pruned(M, R, k, pol, K, iters=3000):
    """fine graph, keep the K nodes of largest reference-chain occupation, redirect every edge into a
    dropped node to the nearest kept node (present-belief L1).  Still a deterministic output graph."""
    from scipy.spatial import cKDTree
    nxt, nodes = belief_window(M, R, k, pol)
    B = node_belief(M, R, k, pol, nodes)
    U = np.array([pol(b) for b in B])
    s = np.arange(M + 1)
    q1 = np.clip((B * (s + U)).sum(1) / (M + 1), 0, 1)
    C = len(nxt)
    pi = np.full(C, 1.0 / C)
    for _ in range(iters):
        pi = 0.5 * pi + 0.5 * (np.bincount(nxt[:, 0], pi * (1 - q1), C) + np.bincount(nxt[:, 1], pi * q1, C))
    if K >= C:
        return nxt, nodes, pi
    keep = np.argsort(-pi)[:K]
    if 0 not in set(keep.tolist()):
        keep[-1] = 0
    keep = np.sort(keep)
    newid = -np.ones(C, dtype=np.int64)
    newid[keep] = np.arange(len(keep))
    tree = cKDTree(B[keep])
    drop = np.nonzero(newid < 0)[0]
    if len(drop):
        _, nn = tree.query(B[drop], p=1)
        newid[drop] = nn
    nx2 = newid[nxt[keep]]
    return nx2, [nodes[i] for i in keep], pi[keep]
