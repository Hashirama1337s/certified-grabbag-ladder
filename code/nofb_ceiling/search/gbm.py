"""gbm.py (gl3b, UNTRUSTED float helpers): grabbag channel model + collapsed-dual operators, general M, K.
Channel (Chen-Sakai arXiv:2611.24700 eq. (12)): W(y|z,x) = (z_y + [x=y])/(M+1), z' = z + e_x - e_y.
Compositions ordered as verify_collapsed_gb.py: sorted by reversed tuple (K=2: z = #colour-1 ascending).
Windows / contexts: base-K numbers, oldest symbol most significant.
Operators copied (with faster scatter) from ladder/gl2/ceil_ff.py; nothing here is trusted."""
import itertools
import numpy as np


class Model:
    def __init__(self, M, K):
        self.M, self.K = M, K
        cs = [c for c in itertools.product(range(M + 1), repeat=K) if sum(c) == M]
        cs = sorted(cs, key=lambda c: tuple(reversed(c)))
        self.comps = cs
        cid = {c: i for i, c in enumerate(cs)}
        nz = self.nz = len(cs)
        W = np.zeros((nz, K, K)); NZ = np.zeros((nz, K, K), dtype=np.int64)
        for i, c in enumerate(cs):
            for x in range(K):
                for y in range(K):
                    p = (c[y] + (x == y)) / (M + 1)
                    W[i, x, y] = p
                    if p > 0:
                        cc = list(c); cc[x] += 1; cc[y] -= 1
                        NZ[i, x, y] = cid[tuple(cc)]
        self.W, self.NZ = W, NZ
        with np.errstate(divide='ignore', invalid='ignore'):
            self.WlogW = np.where(W > 0, W * np.log2(W), 0.0)
        self.HW = -self.WlogW.sum(2)
        # valid (z) lists per (x,y)
        self.valid = {(x, y): np.nonzero(W[:, x, y] > 0)[0] for x in range(K) for y in range(K)}


def G_of_T(md, T, k):
    """T [K^k, K] -> G[z, window, a] (bits)."""
    K, nz = md.K, md.nz
    nq = K ** k
    lT = -np.log2(T)
    V = (md.WlogW.sum(2))[:, None, :] + np.einsum('zay,qy->zqa', md.W, lT)
    for m in range(k, 0, -1):
        pre, post = K ** (m - 1), K ** (k - m)
        V5 = V.reshape(nz, pre, K, post, K)
        out = np.empty_like(V5)
        for x in range(K):
            acc = 0.0
            for y in range(K):
                acc = acc + md.W[:, x, y][:, None, None, None] * V5[md.NZ[:, x, y], :, y, :, :]
            out[:, :, x, :, :] = acc
        V = out.reshape(nz, nq, K)
    return V


def step_h(md, h, k):
    K, nz = md.K, md.nz
    nq = K ** k
    tail = nq // K
    Hn = h.reshape(nz, tail, K)
    out = np.empty((nz, K, tail, K))
    for x1 in range(K):
        acc = 0.0
        for y in range(K):
            acc = acc + md.W[:, x1, y][:, None, None] * Hn[md.NZ[:, x1, y]]
        out[:, x1] = acc
    return out.reshape(nz, nq, K)


def step_mass(md, nu, k):
    """nu[z, window, a] -> next-state mass [z', window'] (window' = tail*K + a)."""
    K, nz = md.K, md.nz
    nq = K ** k
    tail = nq // K
    N5 = nu.reshape(nz, K, tail, K)
    out = np.zeros((nz, tail, K))
    for x1 in range(K):
        for y in range(K):
            v = md.valid[(x1, y)]
            out[md.NZ[v, x1, y]] += md.W[v, x1, y][:, None, None] * N5[v, x1]
    return out.reshape(nz, nq)


def push(md, nu, k):
    """occupation nu[z, window, a] (z = bag k steps back) -> B[z_k, q, a] (q = outputs over the window)."""
    K, nz = md.K, md.nz
    nq = K ** k
    B = nu
    for m in range(1, k + 1):
        pre, post = K ** (m - 1), K ** (k - m)
        B5 = B.reshape(nz, pre, K, post, K)
        out = np.zeros_like(B5)
        for x in range(K):
            for y in range(K):
                v = md.valid[(x, y)]
                out[md.NZ[v, x, y], :, y] += md.W[v, x, y][:, None, None, None] * B5[v, :, x]
        B = out.reshape(nz, nq, K)
    return B


def rvi(md, G, k, h=None, beta=None, tol=1e-13, maxit=50000, tau=0.5, tmax=None):
    import time
    nz = md.nz; nq = md.K ** k
    h = np.zeros(nz * nq) if h is None else h.copy()
    t0 = time.time(); last = (np.inf, -np.inf)
    for it in range(maxit):
        Q = G + step_h(md, h, k)
        m = Q.max(2)
        if beta is None:
            Bv = m
        else:
            Bv = m + np.log2(np.exp2(beta * (Q - m[:, :, None])).sum(2)) / beta
        Bv = Bv.reshape(-1)
        gs = Bv - h
        gmin, gmax = gs.min(), gs.max()
        if gmax - gmin < tol:
            break
        if it % 200 == 199:
            if gmax >= last[0] - 1e-15 and gmin <= last[1] + 1e-15:
                break
            last = (gmax, gmin)
        if tmax is not None and time.time() - t0 > tmax:
            break
        h = tau * h + (1 - tau) * Bv
        h -= h.max()
    return h, gmin, gmax, it, Q


def stationary(md, pol, k, mu=None, tol=1e-13, maxit=50000, tau=0.5):
    """pol[z, window, a] stochastic policy; returns occupation nu[z, window, a]."""
    nz = md.nz; nq = md.K ** k
    mu = np.full(nz * nq, 1.0 / (nz * nq)) if mu is None else mu.copy()
    for it in range(maxit):
        nu = mu.reshape(nz, nq, 1) * pol
        nm = step_mass(md, nu, k).reshape(-1)
        nm = tau * mu + (1 - tau) * nm
        nm /= nm.sum()
        if np.abs(nm - mu).sum() < tol:
            mu = nm; break
        mu = nm
    return mu, mu.reshape(nz, nq, 1) * pol, it


def lift_T(T, k):
    """order-k' law -> order-k law (k >= k'): T_k(.|q) = T_k'(.|last k' outputs)."""
    K = T.shape[1]
    nq = K ** k
    return T[np.arange(nq) % T.shape[0]].copy()
