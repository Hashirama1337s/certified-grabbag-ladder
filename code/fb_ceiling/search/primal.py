"""Convex primal for a fixed Q-graph (search only): max over stationary occupation mu(s,z,x) of
H(Y|Z) - H(Y|X,S) [bits] on the flow polytope; minimising Q is mu(y|z).  cvxpy + Clarabel."""
import numpy as np, cvxpy as cp, scipy.sparse as sp


def h2(w):
    w = np.asarray(w, float); o = np.zeros_like(w); m = (w > 0) & (w < 1)
    o[m] = -(w[m] * np.log2(w[m]) + (1 - w[m]) * np.log2(1 - w[m])); return o


def solve(G, tight=True, verbose=False):
    n, C = G['n'], G['C']
    nv = 2 * n
    mu = cp.Variable(nv, nonneg=True)
    rows, cols, vals = [], [], []
    for x in (0, 1):
        for y in (0, 1):
            w = G['W'][x, y]; m = w > 0; src = np.nonzero(m)[0]
            rows.append(G['NX'][x, y][m]); cols.append(x * n + src); vals.append(w[m])
        rows.append(np.arange(n)); cols.append(x * n + np.arange(n)); vals.append(-np.ones(n))
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, nv))
    cidx = np.concatenate([G['c'], G['c']])
    Ny = [sp.csr_matrix((np.concatenate([G['W'][0, y], G['W'][1, y]]), (cidx, np.arange(nv))), shape=(C, nv)) for y in (0, 1)]
    D = sp.csr_matrix((np.ones(nv), (cidx, np.arange(nv))), shape=(C, nv))
    hx = np.concatenate([h2(G['W'][0, 1]), h2(G['W'][1, 1])])
    n0, n1, d = Ny[0] @ mu, Ny[1] @ mu, D @ mu
    obj = (-cp.sum(cp.rel_entr(n0, d)) - cp.sum(cp.rel_entr(n1, d))) / np.log(2.0) - hx @ mu
    prob = cp.Problem(cp.Maximize(obj), [A @ mu == 0, cp.sum(mu) == 1])
    kw = dict(tol_gap_abs=1e-12, tol_gap_rel=1e-12, tol_feas=1e-12, max_iter=500) if tight else {}
    prob.solve(solver='CLARABEL', verbose=verbose, **kw)
    m = np.maximum(mu.value, 0)
    return prob.value, Ny[1] @ m, D @ m, m
