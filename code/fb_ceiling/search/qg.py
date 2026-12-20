"""GL3A float search (no rigour): Q-graph upper bound on the feedback capacity of the grabbag
channel (K = 2, M balls kept).  The bound itself is certified separately by qcert.py.

Bound family (seat B's derivation, BAR-TD2C): for ANY deterministic output graph z' = nxt[z][y] and any
test law Q(y|z) in (0,1),  C^fb <= rho  whenever
    rho + h(s,z) >= r(s,z,x) + sum_y W(y|x,s) h(s+x-y, nxt[z][y])   for all s, z, x,
    r(s,z,x) = sum_y W(y|x,s) log2(W(y|x,s)/Q(y|z)),   W(1|x,s) = (s+x)/(M+1).

Search: zero-sum game  min_Q max_mu <mu, r(Q)>.  Q-player plays follow-the-leader on cumulative
occupation counts (log loss is exp-concave), mu-player best-responds (relative value iteration).
"""
import numpy as np


def build(M, nxt):
    nxt = np.asarray(nxt, dtype=np.int64)
    C = nxt.shape[0]
    S = M + 1
    n = S * C
    s = np.repeat(np.arange(S), C)
    c = np.tile(np.arange(C), S)
    NX = np.zeros((2, 2, n), dtype=np.int64)
    W = np.zeros((2, 2, n))
    for x in (0, 1):
        w1 = (s + x) / (M + 1.0)
        for y in (0, 1):
            sp = s + x - y
            ok = (sp >= 0) & (sp <= M)
            NX[x, y] = np.clip(sp, 0, M) * C + nxt[c, y]
            W[x, y] = np.where(ok, w1 if y == 1 else 1 - w1, 0.0)
    return dict(M=M, C=C, n=n, s=s, c=c, NX=NX, W=W, nxt=nxt)


def _xl(W, q):
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.where(W > 0, W * (np.log2(np.where(W > 0, W, 1.0)) - np.log2(q)), 0.0)


def rewards(G, p):
    q1 = p[G['c']]
    return np.stack([_xl(G['W'][x, 0], 1 - q1) + _xl(G['W'][x, 1], q1) for x in (0, 1)])


def bell(G, r, h):
    W, NX = G['W'], G['NX']
    return np.stack([r[x] + W[x, 0] * h[NX[x, 0]] + W[x, 1] * h[NX[x, 1]] for x in (0, 1)])


def rvi(G, p, h=None, tau=0.5, tol=1e-12, maxit=100000):
    r = rewards(G, p)
    h = np.zeros(G['n']) if h is None else h.copy()
    for it in range(maxit):
        v = bell(G, r, h)
        d = v.max(0) - h
        lo, hi = d.min(), d.max()
        if hi - lo < tol:
            break
        h = h + tau * d
        h -= h[0]
    v = bell(G, r, h)
    d = v.max(0) - h
    return h, d.min(), d.max(), v.argmax(0), it


def occupation(G, pol, pi=None, iters=20000, tol=1e-13):
    n = G['n']
    idx = np.arange(n)
    W, NX = G['W'], G['NX']
    w0, w1 = W[pol, 0, idx], W[pol, 1, idx]
    n0, n1 = NX[pol, 0, idx], NX[pol, 1, idx]
    pi = np.full(n, 1.0 / n) if pi is None else pi
    for _ in range(iters):
        new = 0.5 * pi + np.bincount(n0, 0.5 * pi * w0, n) + np.bincount(n1, 0.5 * pi * w1, n)
        if np.abs(new - pi).sum() < tol:
            pi = new
            break
        pi = new
    C = G['C']
    num = np.bincount(G['c'], pi * w1, C)
    den = np.bincount(G['c'], pi, C)
    return pi, num, den


def optimise(G, p0, rounds=60, verbose=True, clip=1e-12, w0=1.0):
    """FTL: p_t = cumulative N1/N.  prior pseudo-count w0 * (p0) per node (seeded by p0)."""
    C = G['C']
    p = np.clip(p0.copy(), clip, 1 - clip)
    N1 = w0 * p * 1e-6
    N = np.full(C, w0 * 1e-6)
    h, pi = None, None
    best = (np.inf, None, None)
    hist = []
    for t in range(rounds):
        h, lo, hi, pol, it = rvi(G, p, h)
        hist.append(hi)
        if hi < best[0]:
            best = (hi, p.copy(), h.copy())
        pi, num, den = occupation(G, pol, pi)
        N1 += num
        N += den
        p = np.clip(N1 / N, clip, 1 - clip)
        if verbose and (t % 5 == 0 or t == rounds - 1):
            print(f"  round {t:3d} gain<= {hi:.10f} (lo {lo:.10f}) best {best[0]:.10f} rvi_it {it}", flush=True)  # nearest-ok: diagnostic, not a certified bound
    return best, hist


def debruijn(k):
    C = 1 << k
    c = np.arange(C)
    return np.stack([(c << 1) & (C - 1), ((c << 1) | 1) & (C - 1)], axis=1)


def soft_rvi(G, p, tau, h=None, lazy=0.5, tol=1e-11, maxit=100000):
    r = rewards(G, p)
    h = np.zeros(G['n']) if h is None else h.copy()
    for it in range(maxit):
        v = bell(G, r, h)
        m = v.max(0)
        T = m + tau * np.log(np.exp((v[0] - m) / tau) + np.exp((v[1] - m) / tau))
        d = T - h
        if d.max() - d.min() < tol:
            break
        h = h + lazy * d
        h -= h[0]
    v = bell(G, r, h)
    m = v.max(0)
    e = np.exp((v - m) / tau)
    pol1 = e[1] / e.sum(0)
    return h, pol1


def soft_occupation(G, pol1, pi=None, iters=20000, tol=1e-13):
    n = G['n']
    W, NX = G['W'], G['NX']
    pi = np.full(n, 1.0 / n) if pi is None else pi
    a = [1 - pol1, pol1]
    for _ in range(iters):
        new = 0.5 * pi
        for x in (0, 1):
            for y in (0, 1):
                new = new + np.bincount(NX[x, y], 0.5 * pi * a[x] * W[x, y], n)
        if np.abs(new - pi).sum() < tol:
            pi = new
            break
        pi = new
    C = G['C']
    num = sum(np.bincount(G['c'], pi * a[x] * W[x, 1], C) for x in (0, 1))
    den = np.bincount(G['c'], pi, C)
    return pi, num, den


def optimise_soft(G, p0, taus=(0.05, 0.02, 0.01, 0.005, 0.002, 0.001, 5e-4, 2e-4, 1e-4), per=30, damp=0.5,
                  verbose=True, clip=1e-12, h=None):
    p = np.clip(p0.copy(), clip, 1 - clip)
    hs, pi = None, None
    best = (np.inf, None, None)
    for tau in taus:
        for t in range(per):
            hs, pol1 = soft_rvi(G, p, tau, hs)
            pi, num, den = soft_occupation(G, pol1, pi)
            tgt = np.where(den > 1e-300, num / np.maximum(den, 1e-300), p)
            p = np.clip((1 - damp) * p + damp * tgt, clip, 1 - clip)
        h, lo, hi, pol, it = rvi(G, p, h)
        if hi < best[0]:
            best = (hi, p.copy(), h.copy())
        if verbose:
            print(f"  tau {tau:.1e}: hard gain<= {hi:.10f} best {best[0]:.10f}", flush=True)  # nearest-ok: diagnostic, not a certified bound
    return best


def evaluate(G, r, pol1, h=None, lazy=0.5, tol=1e-12, maxit=200000):
    """average reward and bias of the stochastic policy pol1 = P(x=1|state)."""
    rr = (1 - pol1) * r[0] + pol1 * r[1]
    W, NX = G['W'], G['NX']
    h = np.zeros(G['n']) if h is None else h.copy()
    for it in range(maxit):
        Ph = sum((pol1 if x else 1 - pol1) * W[x, y] * h[NX[x, y]] for x in (0, 1) for y in (0, 1))
        d = rr + Ph - h
        if d.max() - d.min() < tol:
            break
        h = h + lazy * d
        h -= h[0]
    return h, d.mean(), it


def optimise_pmd(G, pol1=None, eta=2.0, rounds=200, verbose=True, clip=1e-12, every=10, h=None):
    n = G['n']
    th = np.zeros(n) if pol1 is None else np.log(pol1 / (1 - pol1))
    pi, he, hh = None, None, h
    best = (np.inf, None, None)
    for t in range(rounds):
        pol1 = 1 / (1 + np.exp(-th))
        pi, num, den = soft_occupation(G, pol1, pi, tol=1e-12)
        p = np.clip(np.where(den > 1e-300, num / np.maximum(den, 1e-300), 0.5), clip, 1 - clip)
        r = rewards(G, p)
        he, g, it = evaluate(G, r, pol1, he, tol=1e-10)
        v = bell(G, r, he)
        th = np.clip(th + eta * (v[1] - v[0]), -40, 40)
        if t % every == 0 or t == rounds - 1:
            hh, lo, hi, pol, it2 = rvi(G, p, hh)
            if hi < best[0]:
                best = (hi, p.copy(), hh.copy())
            if verbose:
                print(f"  pmd {t:4d}: policy gain {g:.10f}  hard gain<= {hi:.10f} best {best[0]:.10f} ev_it {it} rvi_it {it2}", flush=True)  # nearest-ok: diagnostic, not a certified bound
    return best, pol1
