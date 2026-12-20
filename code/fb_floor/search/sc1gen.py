"""sc1gen.py - SEARCH/BUILD side for SC1 (untrusted; a bug here can only lower the certified floor or make cert.py
REJECT, because the sealed checker ladder/gl3a/floor/cert.py re-derives closure, transitions, reward and the Poisson
minimum itself from {M, R, D, points, num, h}).

Policies (positional arg a): "median" = median split / Horstein bisection (the SC1 policy, median_num, q = 1/2);
"antimedian" = D - median num (planted wrong code); "q45" = 0.45-quantile split (near-honest plant);
a float a = the smooth "run-away-from-the-guess" feedback code (the dev-twin comparison policy) of scaling/SCALING-2026-12-19.md:184-189, in the exact
form simulated by scaling/finite_smooth.py:2-6 and scaling/referee/rb_check.py:6 (r = 1 pull term included):
    v = clip( a * 2 (s - m)/(M+1)^{2/3} + r (M/2 - m)/M , -1, 1 ),   u_v(s) = P(X=1 | S=s, V=v) = (1 + v)/2,
where m = sum_s s v_s is the mean of S under the (snapped) lattice belief v.  Here v is the cert.py lattice point
(a composition of R divided by R), i.e. the receiver's belief AFTER the Kuhn/genie snap, which both ends know.
Numerators: num = rint(u * D).

Closure: EXACT integer BFS from the M+1 point masses (no floats in the closure).  With p = point (integers summing
to R) and n = num, all weights are integers over Q = R*D*(M+1) (same algebra as blindC/seatC/gbcheck.py:6-13,
derived independently here):
    B1[s'] = (s'+1)   * ( p_s' n_s' + p_{s'+1} (D - n_{s'+1}) )      (y = 1)
    B0[s'] = (M+1-s') * ( p_{s'-1} n_{s'-1} + p_s' (D - n_s') )      (y = 0)
    T_y = sum B_y;  Kuhn split in cumulative coordinates c_j = R * (B_0+..+B_j)/T_y (j < M), as cert.py split();
    vertex weights are integer remainder differences w with P(v -> vertex) = w / Q exactly.
Bias h: float Poisson solve (bicgstab, h[0] = 0) on the exact chain; any h is admissible for cert.py.

usage: sc1gen.py M R a out.json [--r 1.0] [--D 1073741824] [--noh] [--countonly] [--maxpts N] [--info info.json]
Prints the float gain g (diagnostic, NOT a bound) and the float Poisson residual span.
"""
import sys, json, time, hashlib, os
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


def median_num(P, M, R, D, qn=1, qd=2):
    """Quantile split at q = qn/qd; q = 1/2 is the median split (Horstein bisection; limitL/LIMIT-L-2026-12-19.md:98,118):
    x = 1 iff S is above the posterior q-quantile cell s* of the lattice belief; at s* a fresh coin with
    u* = (F(s*) - q)/p(s*), so that exactly a 1 - q share of the belief mass sends colour 1.
    Integer arithmetic: F(s*) = C/R (C = cumulative count), u* = (qd C - qn R)/(qd P_s*), rounded to nearest over D.
    For q = 1/2 this is (2 (2C - R) D + 2P) // (4P), byte-identical to the median generator used for the dev twins."""
    C = np.cumsum(P, 1)
    sstar = np.argmax(qd * C >= qn * R, axis=1)     # first s with F(s) >= q
    rr = np.arange(len(P))
    Cs = C[rr, sstar]; Ps = P[rr, sstar]
    s = np.arange(M + 1)
    N = np.where(s[None, :] > sstar[:, None], D, 0).astype(np.int64)
    # Ps > 0 because F jumps across q at s*
    N[rr, sstar] = (2 * (qd * Cs - qn * R) * D + qd * Ps) // (2 * qd * Ps)
    return N


def policy_num(P, M, R, a, rpull, D):
    if a == 'median':
        return median_num(P, M, R, D)
    if a == 'antimedian':                            # planted wrong policy: run TOWARD the guess
        return D - median_num(P, M, R, D)
    if a == 'q45':                                   # near-honest plant: split at the 0.45 quantile (LIMIT-L q-scan)
        return median_num(P, M, R, D, 9, 20)
    s = np.arange(M + 1, dtype=float)
    m = (P @ s) / R
    sc = (M + 1) ** (2.0 / 3.0)
    v = np.clip(a * 2.0 * (s[None, :] - m[:, None]) / sc + rpull * (M / 2.0 - m[:, None]) / M, -1.0, 1.0)
    return np.rint((1.0 + v) / 2.0 * D).astype(np.int64)


def successors(P, N, M, R, D):
    """P (n, M+1) int64 compositions of R, N (n, M+1) numerators.  Returns list over y of (rowmask, cum vertices
    (n, M+1, M), integer weights (n, M+1)) with weights summing to T_y per row; plus T1 (n,)."""
    S = M + 1
    s = np.arange(S, dtype=np.int64)
    pn = P * N
    pq = P * (D - N)
    z = np.zeros((len(P), 1), np.int64)
    B1 = (s + 1)[None, :] * (pn + np.concatenate([pq[:, 1:], z], 1))
    B0 = (M + 1 - s)[None, :] * (np.concatenate([z, pn[:, :-1]], 1) + pq)
    res = []
    for B in (B0, B1):
        T = B.sum(1)
        X = R * np.cumsum(B[:, :-1], 1)
        Tz = np.where(T > 0, T, 1)
        base = X // Tz[:, None]
        rem = X - base * Tz[:, None]
        order = np.argsort(-rem, 1, kind='stable')
        rs = np.take_along_axis(rem, order, 1)
        V = np.empty((len(P), S, M), np.int64)
        W = np.empty((len(P), S), np.int64)
        cur = base.copy(); V[:, 0] = cur; W[:, 0] = Tz - rs[:, 0]
        rr = np.arange(len(P))
        for j in range(M):
            cur = cur.copy(); cur[rr, order[:, j]] += 1
            V[:, j + 1] = cur
            W[:, j + 1] = rs[:, j] - (rs[:, j + 1] if j + 1 < M else 0)
        W[T == 0] = 0
        res.append((V, W))
    return res, B1.sum(1)


def h2(w):
    w = np.asarray(w, float)
    out = np.zeros_like(w)
    k = (w > 0) & (w < 1)
    x = w[k]
    out[k] = -(x * np.log2(x) + (1 - x) * np.log2(1 - x))
    return out


def build(M, R, a, rpull, D, maxpts=None, quiet=False):
    S = M + 1
    W1 = R + 1
    pw = np.array([W1 ** (M - 1 - k) for k in range(M)], np.int64)
    if float(W1) ** M > 9e18:
        sys.exit('key overflow: (R+1)^M too large')
    if R * R * D * (M + 1) * 2 > 9e18:
        sys.exit('int64 overflow risk')
    starts = np.array([[R if i == k else 0 for i in range(S)] for k in range(S)], np.int64)
    def cum_of(P): return np.cumsum(P, 1)[:, :-1]
    def comp_of(C):
        n = len(C)
        return np.diff(np.concatenate([np.zeros((n, 1), np.int64), C, np.full((n, 1), R, np.int64)], 1), axis=1)
    keys = [cum_of(starts) @ pw]
    sk = np.sort(keys[0]); so = np.argsort(keys[0], kind='stable')
    n_known = S
    front = np.arange(S); frontP = starts
    esrc, edst, ew = [], [], []
    nums = []; rews = []; order_ids = []
    t0 = time.time(); rnd = 0
    Q = R * D * (M + 1)
    while len(front):
        N = policy_num(frontP, M, R, a, rpull, D)
        succ, T1 = successors(frontP, N, M, R, D)
        # float reward
        b = frontP / R; u = N / D
        sv = np.arange(S)
        r = h2(T1 / Q) - (b * (u * h2((sv + 1) / (M + 1))[None, :] + (1 - u) * h2(sv / (M + 1))[None, :])).sum(1)
        nums.append(N); rews.append(r); order_ids.append(front)
        ck, cs, cw = [], [], []
        for V, W in succ:
            m = W > 0
            ck.append(V[m] @ pw); cs.append(np.broadcast_to(front[:, None], W.shape)[m]); cw.append(W[m])
        ck = np.concatenate(ck); cs = np.concatenate(cs); cw = np.concatenate(cw)
        uk = np.unique(ck)
        p = np.searchsorted(sk, uk); p = np.minimum(p, len(sk) - 1)
        new = uk[sk[p] != uk]
        if len(new):
            newid = np.arange(n_known, n_known + len(new))
            n_known += len(new)
            keys.append(new)
            allk = np.concatenate([sk, new]); allo = np.concatenate([so, newid])
            o = np.argsort(allk, kind='stable'); sk = allk[o]; so = allo[o]
            C = np.empty((len(new), M), np.int64); rem = new.copy()
            for k in range(M - 1, -1, -1):
                C[:, k] = rem % W1; rem //= W1
            frontP = comp_of(C); front = newid
        else:
            front = np.zeros(0, np.int64); frontP = np.zeros((0, S), np.int64)
        dst = so[np.searchsorted(sk, ck)]
        esrc.append(cs.astype(np.int64)); edst.append(dst); ew.append(cw)
        rnd += 1
        if not quiet and rnd % 20 == 0:
            print(f'  round {rnd} known {n_known} t={time.time() - t0:.0f}s', flush=True)
        if maxpts and n_known > maxpts:
            sys.exit(f'maxpts exceeded: {n_known} > {maxpts}')
    allkeys = np.concatenate(keys)
    C = np.empty((len(allkeys), M), np.int64); rem = allkeys.copy()
    for k in range(M - 1, -1, -1):
        C[:, k] = rem % W1; rem //= W1
    PTS = comp_of(C)
    ids = np.concatenate(order_ids)
    NUM = np.empty((n_known, S), np.int64); NUM[ids] = np.concatenate(nums)
    RW = np.empty(n_known); RW[ids] = np.concatenate(rews)
    esrc = np.concatenate(esrc); edst = np.concatenate(edst); ew = np.concatenate(ew)
    # exactness self-check: integer outgoing weights sum to Q at every point
    tot = np.bincount(esrc, weights=None, minlength=n_known)  # count only
    wsum = np.zeros(n_known, dtype=object) if False else None
    sums = np.zeros(n_known, np.int64); np.add.at(sums, esrc, ew)
    if not np.all(sums == Q):
        sys.exit('internal: outgoing integer weights do not sum to Q')
    Pm = sp.csr_matrix((ew / Q, (esrc, edst)), shape=(n_known, n_known))
    return dict(M=M, R=R, D=D, PTS=PTS, NUM=NUM, r=RW, P=Pm, rounds=rnd, t_closure=time.time() - t0,
                edges=int(len(ew)), deg_mean=float(tot.mean()))


def poisson(P, r, tol=1e-14, refine=3):
    n = len(r)
    def mv(z):
        hh = np.array(z, float).ravel().copy(); g = hh[0]; hh[0] = 0.0
        return hh - P @ hh + g
    A = spla.LinearOperator((n, n), matvec=mv, dtype=float)
    x = np.zeros(n); infos = []
    for it in range(refine):
        res = r - A.matvec(x)
        dx, info = spla.bicgstab(A, res, rtol=tol, atol=0.0, maxiter=50000); infos.append(int(info))
        x = x + dx
    g = x[0]; h = x.copy(); h[0] = 0.0
    d = r + P @ h - h
    poisson.last_info = infos          # N3: bicgstab info per refinement pass (0 = converged); logged by callers
    return g, h, float(d.min()), float(d.max())


def main():
    a_ = sys.argv[1:]
    def opt(name, default, cast):
        if name in a_:
            i = a_.index(name); v = cast(a_[i + 1]); del a_[i:i + 2]; return v
        return default
    rpull = opt('--r', 1.0, float); D = opt('--D', 2 ** 30, int); maxpts = opt('--maxpts', None, int)
    info = opt('--info', None, str)
    noh = '--noh' in a_
    if noh: a_.remove('--noh')
    countonly = '--countonly' in a_          # closure size only: no reward/value printed, nothing written
    if countonly: a_.remove('--countonly')
    M, R, a, out = int(a_[0]), int(a_[1]), (a_[2] if a_[2] in ('median', 'antimedian', 'q45') else float(a_[2])), a_[3]
    t0 = time.time()
    B = build(M, R, a, rpull, D, maxpts)
    n = len(B['r'])
    print(f'closure: M={M} R={R} a={a} r={rpull} points {n} edges {B["edges"]} rounds {B["rounds"]} t={B["t_closure"]:.1f}s', flush=True)
    if countonly:
        return
    if noh:
        g = lo = hi = float('nan'); h = np.zeros(n)
    else:
        t1 = time.time()
        g, h, lo, hi = poisson(B['P'], B['r'])
        print(f'poisson: float gain {g:.12f} resid min {lo:.12f} max {hi:.12f} t={time.time() - t1:.1f}s', flush=True)  # nearest-ok: float diagnostic, not a bound
    sha = hashlib.sha256(open(__file__, 'rb').read()).hexdigest()
    with open(out, 'w') as f:
        json.dump(dict(M=M, R=R, D=D, policy=({'median': 'median-split', 'antimedian': 'anti-median', 'q45': 'quantile-0.45-split'}.get(a, 'smooth-runaway') if isinstance(a, str) else 'smooth-runaway'), a=a, r_pull=rpull, search_sha256=sha,
                       points=B['PTS'].tolist(), num=B['NUM'].tolist(), h=[float(x) for x in h]), f)
    meta = dict(M=M, R=R, a=a, r_pull=rpull, D=D, points=n, edges=B['edges'], rounds=B['rounds'],
                float_gain=g, resid_min=lo, resid_max=hi, resid_span=(hi - lo) if not noh else None, bicgstab_info=getattr(poisson, "last_info", None), t_total=time.time() - t0, search_sha256=sha)
    if info:
        json.dump(meta, open(info, 'w'), indent=1)
    print(f'wrote {out} total {time.time() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    main()
