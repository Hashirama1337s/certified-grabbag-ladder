"""GL1 float search only (no rigour): belief-MDP value iteration for the grabbag channel
(K=2 colours, M retained balls) with feedback and initial state known to both ends.

State of the bag: s = number of colour-1 balls, 0..M.  Input x in {0,1} is added, one of the
M+1 balls is drawn uniformly: W(y=1|x,s) = (s+x)/(M+1); s' = s+x-y.
Decoder belief b = P(S | y-past) on the simplex over 0..M.  Action u_s = P(x=1 | s).
reward r(b,u) = h(P(y=1)) - sum_s b_s sum_x u(x|s) h((s+x)/(M+1));  b' = filter(b,u,y).
Interpolation: Kuhn triangulation in cumulative coordinates of the simplex lattice 1/N.
"""
import itertools, sys, time, os
import numpy as np


def h2(w):
    w = np.clip(w, 1e-300, 1 - 1e-16)
    out = -(w * np.log2(w) + (1 - w) * np.log2(1 - w))
    return np.where((w <= 1e-300) | (w >= 1 - 1e-16), 0.0, out)


class Grid:
    def __init__(self, M, N):
        self.M, self.N, self.n = M, N, M + 1
        pts = [t for t in itertools.product(range(N + 1), repeat=M + 1) if sum(t) == N]
        self.ipts = np.array(pts, dtype=np.int64)
        self.pts = self.ipts / N
        cum = np.cumsum(self.ipts, axis=1)[:, :-1]
        self.idx = -np.ones((N + 1,) * M, dtype=np.int64)
        self.idx[tuple(cum.T)] = np.arange(len(pts))

    def interp(self, V, b):
        """V on grid, b (..., n) beliefs -> interpolated V."""
        N, M = self.N, self.M
        t = np.clip(np.cumsum(b, axis=-1)[..., :-1] * N, 0, N)
        t = np.maximum.accumulate(t, axis=-1)
        fl = np.minimum(np.floor(t), N - 1).astype(np.int64)
        fr = t - fl
        # order: descending fr, ties -> larger index first
        key = -fr * 4 - np.arange(M) * 1e-12
        order = np.argsort(key, axis=-1)
        frs = np.take_along_axis(fr, order, axis=-1)
        out = np.zeros(b.shape[:-1])
        vert = fl.copy()
        w0 = 1 - frs[..., 0]
        out += w0 * V[self.idx[tuple(np.moveaxis(vert, -1, 0))]]
        for j in range(M):
            np.put_along_axis(vert, order[..., j:j + 1], np.take_along_axis(vert, order[..., j:j + 1], -1) + 1, -1)
            vv = np.minimum(vert, N)
            w = frs[..., j] - (frs[..., j + 1] if j + 1 < M else 0)
            ii = self.idx[tuple(np.moveaxis(vv, -1, 0))]
            out += w * V[np.where(ii >= 0, ii, 0)]
        return out


def step(M, b, u):
    """b, u broadcastable (..., n).  returns r, p1, b0, b1"""
    s = np.arange(M + 1)
    w1 = (s + 1) / (M + 1)
    w0 = s / (M + 1)
    p1 = (b * (u * w1 + (1 - u) * w0)).sum(-1)
    hc = (b * (u * h2(w1) + (1 - u) * h2(w0))).sum(-1)
    r = h2(p1) - hc
    shape = np.broadcast(b, u).shape
    n0 = np.zeros(shape)
    n1 = np.zeros(shape)
    for ss in range(M + 1):
        for x in (0, 1):
            m = b[..., ss] * (u[..., ss] if x else 1 - u[..., ss])
            w = (ss + x) / (M + 1)
            if ss + x <= M:
                n0[..., ss + x] += m * (1 - w)
            if ss + x >= 1:
                n1[..., ss + x - 1] += m * w
    q0 = n0.sum(-1, keepdims=True)
    q1 = n1.sum(-1, keepdims=True)
    bb = np.broadcast_to(b, shape)
    b0 = np.where(q0 > 1e-300, n0 / np.maximum(q0, 1e-300), bb)
    b1 = np.where(q1 > 1e-300, n1 / np.maximum(q1, 1e-300), bb)
    return r, p1, b0, b1


def bellman(G, V, acts, chunk=200000):
    P = len(G.pts)
    A = len(acts)
    best = np.full(P, -np.inf)
    barg = np.zeros(P, dtype=np.int64)
    per = max(1, chunk // A)
    for i0 in range(0, P, per):
        b = G.pts[i0:i0 + per, None, :]
        r, p1, b0, b1 = step(G.M, b, acts[None, :, :])
        q = r + (1 - p1) * G.interp(V, b0) + p1 * G.interp(V, b1)
        a = q.argmax(1)
        best[i0:i0 + per] = q[np.arange(len(a)), a]
        barg[i0:i0 + per] = a
    return best, barg


def qvals(G, V, b, u):
    r, p1, b0, b1 = step(G.M, b, u)
    return r + (1 - p1) * G.interp(V, b0) + p1 * G.interp(V, b1)


def solve(M, N, levels=11, iters=300, eval_sweeps=5, refine=3, verbose=True):
    G = Grid(M, N)
    lv = np.linspace(0, 1, levels)
    acts = np.array(list(itertools.product(lv, repeat=M + 1)))
    V = np.zeros(len(G.pts))
    t0 = time.time()
    U = None
    for it in range(iters):
        TV, a = bellman(G, V, acts)
        U = acts[a]
        lo, hi = (TV - V).min(), (TV - V).max()
        V = TV - TV[0]
        for _ in range(eval_sweeps):
            TV2 = qvals(G, V, G.pts, U)
            V = TV2 - TV2[0]
        if verbose and (it % 20 == 0 or hi - lo < 1e-6):
            print(f"it {it} span [{lo:.7f},{hi:.7f}] t={time.time()-t0:.0f}s", flush=True)
        if hi - lo < 1e-6:
            break
    # local refinement of actions around the grid optimum (continuous, coordinatewise)
    step_sz = lv[1] - lv[0]
    for rr in range(refine):
        step_sz /= 4
        for _ in range(3):
            for c in range(M + 1):
                cands = []
                for d in np.linspace(-2, 2, 9) * step_sz:
                    Uc = U.copy()
                    Uc[:, c] = np.clip(U[:, c] + d, 0, 1)
                    cands.append(Uc)
                qs = np.stack([qvals(G, V, G.pts, Uc) for Uc in cands])
                k = qs.argmax(0)
                U = np.stack(cands)[k, np.arange(len(k))]
            for _ in range(40):
                TV2 = qvals(G, V, G.pts, U)
                d = TV2 - V
                V = TV2 - TV2[0]
        if verbose:
            print(f"refine {rr}: span [{d.min():.7f},{d.max():.7f}]", flush=True)
    return dict(G=G, V=V, U=U, lo=d.min(), hi=d.max())


def policy_at(sol, b):
    """nearest-grid-point action (for simulation / graph building)."""
    G = sol['G']
    from scipy.spatial import cKDTree
    if 'tree' not in sol:
        sol['tree'] = cKDTree(G.pts)
    return sol['U'][sol['tree'].query(b)[1]]


if __name__ == '__main__':
    M, N, lev = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    ref = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    sol = solve(M, N, levels=lev, refine=ref)
    np.savez(os.environ.get("GL1_OUT", "<LAB>/ladder/gl1") + f"/dp_M{M}_N{N}_L{lev}.npz", pts=sol['G'].pts, V=sol['V'], U=sol['U'],
             lo=sol['lo'], hi=sol['hi'])
    print(f"M={M} N={N} levels={lev}: DP average reward in [{sol['lo']:.12f}, {sol['hi']:.12f}]")  # nearest-ok: float search diagnostic, not a bound
