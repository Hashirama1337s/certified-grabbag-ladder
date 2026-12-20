"""ceil_opt.py (gl3b, UNTRUSTED float solver): minimise rho*(T) of the collapsed feedforward dual for the grabbag
channel, any M, K, order k. Entropy-smoothed relative value iteration (soft gain, temperature 1/beta in bits),
L-BFGS on the logits of T, gradient by the envelope theorem (occupation of the soft policy pushed through the
window). Port of build-ub3/opt_collapsed.py to general (M, K) using the operators of ladder/gl2/ceil_ff.py.
Then: snap T (den 2^40), hard RVI for h, snap h (den 2^56), write a certificate for
ladder/gl2/seal/verify_collapsed_gb.py (K=2: grabbag T1_num format; K>2: general T_num format).
Nothing here is trusted: the exact verifier decides.
usage: ceil_opt.py M K k OUT.json [--init T.npy] [--betas 1e3,1e4,1e5,1e6] [--maxiter 200] [--tmax S] [--saveT T.npy]"""
import sys, json, time, math, argparse
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, "<LAB>/ladder/gl3b")
from gbm import Model, G_of_T, step_h, rvi, stationary, push, lift_T

LN2 = math.log(2.0)
TDEN = 2 ** 40
HDEN = 2 ** 56


class Prob:
    def __init__(self, md, k):
        self.md, self.k = md, k
        self.h = None; self.mu = None; self.nev = 0

    def soft(self, T, beta):
        md, k = self.md, self.k
        G = G_of_T(md, T, k)
        self.h, gmin, gmax, it, Q = rvi(md, G, k, self.h, beta=beta, tol=1e-12)
        m = Q.max(2, keepdims=True)
        e = np.exp2(beta * (Q - m)); pol = e / e.sum(2, keepdims=True)
        Bv = (m[:, :, 0] + np.log2(e.sum(2)) / beta).reshape(-1)
        gs = Bv - self.h
        gm = gs.max()
        wst = np.exp2(np.clip(beta * (gs - gm), -1000, 0))
        # soft max over states of the per-state soft gains (multichain-safe); occupation started on the top states
        f = float(gm + np.log2(wst.sum()) / beta)
        self.mu, nu, it2 = stationary(md, pol, k, wst / wst.sum(), tol=1e-12)
        B = push(md, nu, k)
        J = np.einsum('zqa,zay->qy', B, md.W)
        grad_u = -(J - T * J.sum(1, keepdims=True)) / LN2
        self.nev += 1
        return gmax, f, grad_u

    def hard(self, T, tol=1e-14, maxit=200000):
        G = G_of_T(self.md, T, self.k)
        self.h, gmin, gmax, it, Q = rvi(self.md, G, self.k, self.h, beta=None, tol=tol, maxit=maxit)
        return gmin, gmax, it


def softmax_rows(u):
    u = u - u.max(1, keepdims=True)
    e = np.exp(u); return e / e.sum(1, keepdims=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("M", type=int); ap.add_argument("K", type=int); ap.add_argument("k", type=int)
    ap.add_argument("out")
    ap.add_argument("--init", default=None)
    ap.add_argument("--betas", default="1e3,1e4,1e5,1e6")
    ap.add_argument("--maxiter", type=int, default=200)
    ap.add_argument("--tmax", type=float, default=480.0)
    ap.add_argument("--saveT", default=None)
    a = ap.parse_args()
    t0 = time.time()
    md = Model(a.M, a.K); k = a.k; K = a.K; nq = K ** k
    if a.init:
        Ti = np.load(a.init)
        if Ti.ndim == 1:
            Ti = np.stack([1 - Ti, Ti], 1)
        T = lift_T(Ti, k)
    else:
        T = np.full((nq, K), 1.0 / K)
    T = np.clip(T, 1e-9, None); T /= T.sum(1, keepdims=True)
    P = Prob(md, k)
    gmin, gmax, it = P.hard(T, tol=1e-12)
    print(f"M={a.M} K={K} k={k} states={md.nz * nq}: init hard rho*(T) in [{gmin:.10f},{gmax:.10f}] ({it} its, "
          f"{time.time() - t0:.1f}s)", flush=True)
    best = (gmax, T.copy())
    betas = [] if a.betas == "none" else [float(b) for b in a.betas.split(",")]
    for beta in betas:
        if time.time() - t0 > a.tmax:
            break
        ts = time.time()

        lastu = [None]

        def fg(uf):
            lastu[0] = uf.copy()
            Tn = np.clip(softmax_rows(uf.reshape(nq, K)), 1e-12, None)
            _, f, g = P.soft(Tn, beta)
            return f, g.reshape(-1)
        u0 = np.log(T).reshape(-1)

        class Stop(Exception):
            pass

        def cb(xk):
            if time.time() - t0 > a.tmax:
                raise Stop()
        try:
            res = minimize(fg, u0, jac=True, method="L-BFGS-B", callback=cb,
                           options=dict(maxiter=a.maxiter, ftol=1e-15, gtol=1e-12, maxcor=30))
            ux = res.x; nit = res.nit; fun = res.fun
        except Stop:
            ux = lastu[0]; nit = -1; fun = float('nan')
        if ux is not None:
            T = np.clip(softmax_rows(ux.reshape(nq, K)), 1e-12, None); T /= T.sum(1, keepdims=True)
        gmin, gmax, it = P.hard(T, tol=1e-12)
        if gmax < best[0]:
            best = (gmax, T.copy())
        print(f"  beta={beta:g}: soft f={fun:.10f} nit={nit} nev={P.nev} | hard rho*(T) in [{gmin:.10f},{gmax:.10f}] "
              f"({time.time() - ts:.1f}s)", flush=True)
    T = best[1]
    if a.saveT:
        np.save(a.saveT, T)
    # snap T to den 2^40 (every entry >= 1, row sums exact)
    num = np.maximum(np.round(T * TDEN).astype(np.int64), 1)
    num[:, -1] = TDEN - num[:, :-1].sum(1)
    if (num < 1).any():
        print("snap failed"); sys.exit(1)
    Tq = num / TDEN
    gmin, gmax, it = P.hard(Tq, tol=1e-15, maxit=400000)
    h = P.h - P.h.min()
    hn = [int(round(v * HDEN)) for v in h]
    if K == 2:
        C = dict(channel="grabbag", K=2, M=a.M, k=k, T1_num=[int(v) for v in num[:, 1]], T_den=TDEN,
                 h_num=hn, h_den=HDEN)
    else:
        C = dict(channel="grabbag", K=K, M=a.M, k=k, T_num=[[int(v) for v in r] for r in num], T_den=TDEN,
                 h_num=hn, h_den=HDEN)
    C["index"] = ("q = (y_{t-k}..y_{t-1}) base K oldest = MSB; h_num[z*K^k + w], z in verify_collapsed_gb "
                  "composition order, w = (x_{j+1}..x_{j+k}) oldest = MSB")
    C["builder"] = "ladder/gl3b/ceil_opt.py (untrusted float solver)"
    C["solver_info"] = dict(float_rho_min=float(gmin), float_rho_max=float(gmax), rvi_iters=int(it), betas=betas,
                            init=a.init)
    json.dump(C, open(a.out, "w"))
    print(f"  snapped T: hard RVI {it} its, float bracket [{gmin:.13f},{gmax:.13f}]; wrote {a.out}; "
          f"total {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
