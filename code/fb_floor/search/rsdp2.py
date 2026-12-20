"""rsdp.py - SEARCH SIDE (float; no rigour needed): reachable-set dynamic programming for lattice-snapped
feedback schemes of the grabbag channel (K = 2, any M), certified afterwards by the SEALED gl1 instrument
ladder/gl1/cert.py (sha ec57adf7...), unchanged.

The gl1 floor scheme (BAR-GL1, make_scheme.py): the encoder tracks a lattice point V of K_R; given V = v and its
state s it sends x = 1 w.p. u_v(s); after output y the Bayes posterior is split onto its Kuhn cell and V' is drawn
with the genie weights.  gl1 found the policy by value iteration on the FULL lattice (cost ~ R^M points).
Here the policy is optimised only on the set of lattice points that the current policy actually reaches from the
point masses (policy iteration on a growing closed set).  Successor points outside the set take their value from a
coarse full-lattice DP at resolution R0 (Kuhn-interpolated, offset-aligned).  The coarse DP also seeds the policy.

usage: rsdp2.py coarse_dp.npz R out_scheme.json [--iters 8] [--D 1073741824] [--quiet] [--write-each]  (best-iterate output)
Writes a cert.py scheme {M, R, D, points, num, h} built by an EXACT (Fraction) closure pass.
"""
import sys, os, json, time, itertools
from fractions import Fraction as F
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

sys.path.insert(0, '<LAB>/ladder/gl4b')
from design_gl4b import kuhn_table, kuhn_interp


def h2(w):
    w = np.clip(w, 1e-300, 1 - 1e-16)
    o = -(w * np.log2(w) + (1 - w) * np.log2(1 - w))
    return np.where((w <= 1e-300) | (w >= 1 - 1e-16), 0.0, o)


class Lat:
    def __init__(self, M, R):
        self.M, self.R, self.S = M, R, M + 1
        self.W = R + 1
        self.pw = np.array([self.W ** (M - 1 - k) for k in range(M)], dtype=np.int64)

    def key(self, cum):
        return cum @ self.pw

    def comp(self, cum):
        B = len(cum)
        return np.diff(np.concatenate([np.zeros((B, 1), np.int64), cum, np.full((B, 1), self.R, np.int64)], 1), axis=1)


def step(L, cum, U):
    """float transitions of lattice points cum (n,M) under actions U (n,S):
    reward r (n,), and for y in 0,1: prob (n,), vertices (n,M+1,M), weights (n,M+1)."""
    M, R, S = L.M, L.R, L.S
    b = L.comp(cum) / R
    s = np.arange(S)
    w1 = (s + 1) / (M + 1); w0 = s / (M + 1)
    p1 = (b * (U * w1 + (1 - U) * w0)).sum(1)
    r = h2(p1) - (b * (U * h2(w1) + (1 - U) * h2(w0))).sum(1)
    A = [np.zeros_like(b), np.zeros_like(b)]
    for ss in range(S):
        for x in (0, 1):
            m = b[:, ss] * (U[:, ss] if x else 1 - U[:, ss])
            w = (ss + x) / (M + 1)
            if ss + x <= M: A[0][:, ss + x] += m * (1 - w)
            if ss + x >= 1: A[1][:, ss + x - 1] += m * w
    out = []
    for y in (0, 1):
        T = A[y].sum(1)
        nb = A[y] / np.where(T > 0, T, 1)[:, None]
        t = np.clip(np.cumsum(nb, 1)[:, :-1] * R, 0, R)
        t = np.maximum.accumulate(t, 1)
        fl = np.floor(t + 1e-12).astype(np.int64)
        fl = np.minimum(fl, R)
        fr = np.clip(t - fl, 0, 1)
        fr[fl >= R] = 0
        order = np.argsort(-fr, 1, kind='stable')
        frs = np.take_along_axis(fr, order, 1)
        V = np.empty((len(b), M + 1, M), np.int64); Wt = np.empty((len(b), M + 1))
        v = fl.copy(); V[:, 0] = v; Wt[:, 0] = 1 - frs[:, 0]
        rr = np.arange(len(b))
        for j in range(M):
            v = v.copy(); v[rr, order[:, j]] += 1
            V[:, j + 1] = np.maximum.accumulate(np.minimum(v, R), 1)
            Wt[:, j + 1] = frs[:, j] - (frs[:, j + 1] if j + 1 < M else 0)
        Wt = np.where(T[:, None] > 0, np.clip(Wt, 0, 1), 0.0)
        out.append((T, V, Wt))
    return r, out


class Ext:
    """value outside the known set: coarse DP V (Kuhn-interpolated) + offset."""
    def __init__(self, d):
        self.R0, self.idx = kuhn_table(d['pts'], d['U'])
        self.V0 = d['V'][:, None]; self.U0 = d['U']; self.off = 0.0

    def V(self, b):
        return kuhn_interp(self.R0, self.idx, self.V0, b)[:, 0] if False else self._interp(b)

    def _interp(self, b):
        # kuhn_interp clips to [0,1]; V needs no clip -> reimplement without clip via U-shaped trick
        return interp_raw(self.R0, self.idx, self.V0[:, 0], b) + self.off

    def U(self, b):
        return kuhn_interp(self.R0, self.idx, self.U0, b)


def interp_raw(R, idx, f, b):
    M = b.shape[1] - 1
    t = np.clip(np.cumsum(b, axis=1)[:, :-1] * R, 0, R)
    t = np.maximum.accumulate(t, axis=1)
    fl = np.minimum(np.floor(t), R).astype(np.int64)
    fr = t - fl; fr[fl >= R] = 0.0
    order = np.argsort(-fr, axis=1, kind='stable')
    frs = np.take_along_axis(fr, order, axis=1)
    v = fl.copy(); out = (1 - frs[:, 0]) * f[idx[tuple(v.T)]]
    rr = np.arange(len(b))
    for j in range(M):
        v[rr, order[:, j]] += 1
        vv = np.maximum.accumulate(np.minimum(v, R), axis=1)
        w = frs[:, j] - (frs[:, j + 1] if j + 1 < M else 0.0)
        ii = idx[tuple(vv.T)]
        out += w * f[np.where(ii >= 0, ii, 0)]
    return out


class Store:
    def __init__(self, L):
        self.L = L; self.cum = np.zeros((0, L.M), np.int64); self.U = np.zeros((0, L.S)); self.keys = np.zeros(0, np.int64)
        self.sk = np.zeros(0, np.int64); self.so = np.zeros(0, np.int64)

    def add(self, cum, U):
        self.cum = np.concatenate([self.cum, cum]); self.U = np.concatenate([self.U, U])
        self.keys = np.concatenate([self.keys, self.L.key(cum)])
        self.so = np.argsort(self.keys, kind='stable'); self.sk = self.keys[self.so]

    def find(self, keys):
        if len(self.sk) == 0: return -np.ones(len(keys), np.int64)
        p = np.searchsorted(self.sk, keys); p = np.minimum(p, len(self.sk) - 1)
        hit = self.sk[p] == keys
        return np.where(hit, self.so[p], -1)


def closure(L, st, ext, Upol=None):
    """closed reachable set from the point masses under the stored policy (new points: ext policy).
    returns (cum, U, rows, cols, probs, r) over the closed set, in store order."""
    S, M, R = L.S, L.M, L.R
    deltas = np.array([[R if k >= s + 1 else 0 for k in range(M)] for s in range(S)], np.int64)
    # cum of delta_s: c_k = R if k >= s+1 (k = 1..M) -> index k-1
    deltas = np.array([[R if (k + 1) >= s + 1 else 0 for k in range(M)] for s in range(S)], np.int64)
    miss = st.find(L.key(deltas)) < 0
    if miss.any():
        st.add(deltas[miss], ext.U(L.comp(deltas[miss]) / R))
    reach = np.zeros(len(st.keys), bool)
    front = st.find(L.key(deltas)); reach[front] = True
    while len(front):
        r, out = step(L, st.cum[front], st.U[front])
        nk = []
        for T, V, Wt in out:
            pos = Wt > 0
            nk.append(L.key(V[pos]))
        nk = np.unique(np.concatenate(nk))
        idx = st.find(nk)
        new = nk[idx < 0]
        if len(new):
            c = np.empty((len(new), M), np.int64); rem = new.copy()
            for k in range(M - 1, -1, -1):
                c[:, k] = rem % L.W; rem //= L.W
            st.add(c, ext.U(L.comp(c) / R))
            reach = np.concatenate([reach, np.zeros(len(new), bool)])
            idx = st.find(nk)
        f2 = idx[~reach[idx]]
        f2 = np.unique(f2)
        reach[f2] = True
        front = f2
    ids = np.nonzero(reach)[0]
    return ids


def chain(L, st, ids):
    pos = -np.ones(len(st.keys), np.int64); pos[ids] = np.arange(len(ids))
    r, out = step(L, st.cum[ids], st.U[ids])
    rows, cols, vals = [], [], []
    for T, V, Wt in out:
        for j in range(L.M + 1):
            m = Wt[:, j] > 0
            k = st.find(L.key(V[m, j]))
            rows.append(np.nonzero(m)[0]); cols.append(pos[k]); vals.append(T[m] * Wt[m, j])
    rows = np.concatenate(rows); cols = np.concatenate(cols); vals = np.concatenate(vals)
    if np.any(cols < 0): raise RuntimeError('closure broken')
    P = sp.csr_matrix((vals, (rows, cols)), shape=(len(ids), len(ids)))
    return P, r


def evaluate(P, r, h0=None):
    n = len(r)
    def mv(z):
        hh = np.array(z, float).ravel().copy(); g = hh[0]; hh[0] = 0.0
        return hh - P @ hh + g
    A = spla.LinearOperator((n, n), matvec=mv, dtype=float)
    x, info = spla.bicgstab(A, r, x0=h0, rtol=1e-13, maxiter=20000)
    g = x[0]; h = x.copy(); h[0] = 0.0
    d = r + P @ h - h
    return g, h, d.min(), d.max()


def improve(L, st, ids, Vk, ext, rounds=3, step0=0.1):
    """coordinatewise search on u at every point of ids, values Vk on ids, ext outside."""
    pos = -np.ones(len(st.keys), np.int64); pos[ids] = np.arange(len(ids))
    cum = st.cum[ids]; U = st.U[ids].copy()

    def Q(Uc):
        r, out = step(L, cum, Uc)
        q = r.copy()
        for T, V, Wt in out:
            for j in range(L.M + 1):
                vv = V[:, j]
                k = st.find(L.key(vv))
                pk = np.where(k >= 0, pos[np.maximum(k, 0)], -1)
                val = np.where(pk >= 0, Vk[np.maximum(pk, 0)], 0.0)
                outm = pk < 0
                if outm.any():
                    val[outm] = ext.V(L.comp(vv[outm]) / L.R)
                q += T * Wt[:, j] * val
        return q
    stp = step0
    best = Q(U)
    for _ in range(rounds):
        for c in range(L.S):
            for d in (-2, -1, 1, 2):
                Uc = U.copy(); Uc[:, c] = np.clip(U[:, c] + d * stp, 0, 1)
                q = Q(Uc)
                b = q > best + 1e-15
                U[b] = Uc[b]; best = np.where(b, q, best)
        stp /= 3
    st.U[ids] = U


def exact_scheme(L, st, ids, D, h_float, out):
    """exact Fraction closure from the point masses (cert.py semantics); unknown points: nearest known policy."""
    M, R, S = L.M, L.R, L.S
    def pol(v):
        cum = np.cumsum(v)[:-1][None, :]
        k = st.find(L.key(np.array(cum, np.int64)))[0]
        u = st.U[k] if k >= 0 else st.U[ids[np.argmin(np.abs(st.cum[ids] - cum).sum(1))]]
        return [int(round(float(np.clip(x, 0, 1)) * D)) for x in u]
    def kuhn(beta):
        cum = list(itertools.accumulate(beta))[:-1]
        t = [c * R for c in cum]
        fl = [int(x.numerator // x.denominator) for x in t]
        fr = [x - f for x, f in zip(t, fl)]
        order = sorted(range(M), key=lambda i: (-fr[i], -i))
        verts = [(list(fl), 1 - fr[order[0]])]
        cur = list(fl)
        for j in range(M):
            cur = list(cur); cur[order[j]] += 1
            verts.append((cur, fr[order[j]] - (fr[order[j + 1]] if j + 1 < M else 0)))
        res = []
        for cu, w in verts:
            if w == 0: continue
            res.append((tuple([cu[0]] + [cu[i] - cu[i - 1] for i in range(1, M)] + [R - cu[-1]]), w))
        return res
    starts = [tuple(R if i == s else 0 for i in range(S)) for s in range(S)]
    pts, idx, nums = [], {}, []
    for s0 in starts:
        idx[s0] = len(pts); pts.append(s0)
    i = 0
    while i < len(pts):
        v = pts[i]; num = pol(v); nums.append(num)
        b = [F(a, R) for a in v]; u = [F(k, D) for k in num]
        for y in (0, 1):
            nb = [F(0)] * S
            for s in range(S):
                for x in (0, 1):
                    px = u[s] if x else 1 - u[s]
                    w = F(s + x, M + 1); py = w if y else 1 - w
                    if 0 <= s + x - y <= M: nb[s + x - y] += b[s] * px * py
            tot = sum(nb)
            if tot == 0: continue
            for vv, lam in kuhn([z / tot for z in nb]):
                if vv not in idx:
                    idx[vv] = len(pts); pts.append(vv)
        i += 1
    # h hint: float relative values at known points (any h is admissible for cert.py)
    hmap = {}
    for k, ii in enumerate(ids):
        c = st.cum[ii]; comp = tuple(int(a) for a in L.comp(c[None, :])[0]); hmap[comp] = float(h_float[k])
    hh = [hmap.get(p, 0.0) for p in pts]
    json.dump(dict(M=M, R=R, D=D, policy='rsdp', search_sha256=__import__('hashlib').sha256(open(__file__, 'rb').read()).hexdigest(), points=[list(p) for p in pts], num=nums, h=hh), open(out, 'w'))
    return len(pts)


def restore(st, snap):
    """put the store back into the snapshotted state (points added later are dropped, policy U restored)."""
    n = snap['n']
    st.cum = st.cum[:n]; st.keys = st.keys[:n]; st.U = snap['U']
    st.so = np.argsort(st.keys, kind='stable'); st.sk = st.keys[st.so]


def main():
    a = sys.argv[1:]
    iters = 8; D = 2 ** 30; quiet = False
    if '--iters' in a: i = a.index('--iters'); iters = int(a[i + 1]); del a[i:i + 2]
    if '--D' in a: i = a.index('--D'); D = int(a[i + 1]); del a[i:i + 2]
    if '--quiet' in a: quiet = True; a.remove('--quiet')
    write_each = '--write-each' in a
    if write_each: a.remove('--write-each')
    perturb = '--debug-perturb-last' in a   # hidden test hook: degrade the policy feeding the last iterate
    if perturb: a.remove('--debug-perturb-last')
    dpf, R, out = a[0], int(a[1]), a[2]
    t0 = time.time()
    d = np.load(dpf); M = d['pts'].shape[1] - 1
    L = Lat(M, R); ext = Ext(d); st = Store(L)
    best_g = -np.inf; snap = None
    for it in range(iters):
        ids = closure(L, st, ext)
        P, r = chain(L, st, ids)
        g, hv, lo, hi = evaluate(P, r)
        # align the coarse value with the fine one on the known set
        bk = L.comp(st.cum[ids]) / R
        ext.off = 0.0; ext.off = float(np.mean(hv - ext.V(bk)))
        isbest = bool(g > best_g)
        msg = f'it {it} points {len(ids)} t={time.time() - t0:.0f}s'
        if not quiet: msg += f' float gain {g:.10f} span {hi - lo:.1e}'  # nearest-ok: float search diagnostic, not a bound
        msg += ' NEW BEST' if isbest else ' (not best)'
        print(msg, flush=True)
        if isbest:
            best_g = g
            # compact snapshot: policy array, store length, reachable ids, relative values (improve() mutates st.U in place)
            snap = dict(it=it, n=len(st.keys), U=st.U.copy(), ids=ids.copy(), hv=hv.copy())
            if write_each:
                base, ext_ = os.path.splitext(out)
                exact_scheme(L, st, ids, D, hv, f'{base}_it{it}{ext_}')
        if it == iters - 1: break
        improve(L, st, ids, hv, ext)
        if perturb and it == iters - 2:
            rng = np.random.default_rng(12345)
            st.U[ids] = np.clip(st.U[ids] + rng.uniform(-0.4, 0.4, st.U[ids].shape), 0, 1)
            print('DEBUG: policy for last iterate perturbed', flush=True)
    restore(st, snap)
    print(f'best iterate {snap["it"]} of {iters} float gain {best_g:.10f}', flush=True)  # nearest-ok: diagnostic
    n = exact_scheme(L, st, snap['ids'], D, snap['hv'], out)
    print(f'exact closure points {n} total {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
