"""fastcert.py (v3; v2 = fastcert_v2.py 3d433af2, v1 = fastcert_v1.py 54b33bd3) - vectorised rigorous certifier, equivalent in what it proves to gl3a/floor/cert.py (sha ec57adf7...).

usage: fastcert.py scheme.json [exact_pi_limit=400] [out.json] [--chunk N] [--cap N] [--selfcheck N]

Same input and same output fields as cert.py.  What is checked (every failure is an explicit REJECT, no asserts):
 (1) identical parsing checks to cert.py: field presence/types, every point a composition of R into M+1 parts,
     every numerator an integer in [0, D], every h a finite int/float, lengths, no duplicates, delta_s present.
 (2) for EVERY point (vectorised, exact int64): the two output branches y = 0, 1 with integer numerators
     B_y[t] over Q = R*D*(M+1) (P(Y=y, next belief component t | v) = B_y[t] / Q), the Kuhn split of the
     lattice R with integer weights W over T_y = sum_t B_y[t]: weights >= 0, sum W = T_y, every vertex a
     composition of R, barycentre sum_j W_j vert_j[k] == R * B_y[k] exactly; T_0 + T_1 == Q (outgoing
     probabilities sum to 1); successor lookup in the point list.  The transition probability to vertex j is
     exactly W_j / Q (cert.py's tot * lam).  Failures are REJECTs for the points reachable from the delta_s
     (breadth-first search over the same edges), exactly as in cert.py.
 (3)+(4) per reachable point a rigorous double-double enclosure [lo_v, hi_v] of
         res(v) = r(v) - h(v) + sum_j (W_j/Q) h(j)        (dd.py; error bound carried with every operation),
     stored relative to a float reference.  Every point whose lower end is <= min_v hi_v + 2^-100 is a
     CANDIDATE; for every candidate the residual is recomputed by cert.py's own code (copied verbatim below:
     Fraction split + 160-bit arb), and rho_cert = min over candidates of the exact arb lower endpoint.
     Soundness: the true minimiser v* has lo_{v*} <= res(v*) <= hi_w for every w, so v* is a candidate and
     rho_cert <= arb_lower(v*) <= res(v*).  If the candidate set exceeds --cap, the dd bound min_v lo_v is used
     instead (still a rigorous lower bound; flagged exact_replica = false).
 (5) exact stationary law exactly as cert.py when reachable <= exact_pi_limit (all reachable points then go
     through the copied exact code).
Printing/rounding identical to cert.py (floor at 12 decimals; nats floor; residual_max_upper ceiling).
"""
import sys, json, math, itertools, time, hashlib, os
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, getcontext, InvalidOperation
import numpy as np
import flint

if not __debug__:
    sys.exit('fastcert refuses to run under python -O')

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dd

flint.ctx.cap = 10
flint.ctx.prec = 160
getcontext().prec = 200
T0 = time.time()


def log(msg):
    print(f'[fastcert {time.strftime("%H:%M:%S")} +{time.time() - T0:7.1f}s] {msg}', file=sys.stderr, flush=True)


# ===================== verbatim from cert.py (exact path) =====================
class Reject(Exception):
    pass


class Unsupported(Exception):
    pass


def need(cond, reason):
    if not cond:
        raise Reject(reason)


def dec(x, digits, mode):
    x = Fr(x)
    d = Decimal(x.numerator) / Decimal(x.denominator)
    return str(d.quantize(Decimal(1).scaleb(-digits), rounding=mode))


def floor_str(x, digits):
    return dec(x, digits, ROUND_FLOOR)


def ceil_str(x, digits):
    return dec(x, digits, ROUND_CEILING)


def _fr(me):
    m, e = me
    return Fr(int(m)) * (Fr(2) ** int(e))


def lower_exact(x):
    return _fr(x.mid().man_exp()) - _fr(x.rad().man_exp())


def upper_exact(x):
    return _fr(x.mid().man_exp()) + _fr(x.rad().man_exp())


def A(q):
    q = Fr(q)
    return flint.arb(flint.fmpq(q.numerator, q.denominator))


def H2(p):
    p = Fr(p)
    if p <= 0 or p >= 1:
        return flint.arb(0)
    a = A(p); b = A(1 - p)
    return -(a * a.log() + b * b.log()) / flint.arb(2).log()


def split(beta, R, M):
    need(len(beta) == M + 1 and all(b >= 0 for b in beta) and sum(beta) == 1, 'beta not a distribution')
    t = [R * c for c in itertools.accumulate(beta[:-1])]
    fl = [x.numerator // x.denominator for x in t]
    fr = [x - f for x, f in zip(t, fl)]
    order = sorted(range(M), key=lambda i: fr[i], reverse=True)
    cur = list(fl)
    seq = [(list(cur), 1 - (fr[order[0]] if M else 0))]
    for j in range(M):
        cur = list(cur); cur[order[j]] += 1
        seq.append((cur, fr[order[j]] - (fr[order[j + 1]] if j + 1 < M else 0)))
    res = []
    for c, w in seq:
        need(w >= 0, 'negative barycentric weight')
        if w == 0:
            continue
        comp = tuple([c[0]] + [c[i] - c[i - 1] for i in range(1, M)] + [R - c[-1]]) if M else (R,)
        need(min(comp) >= 0 and sum(comp) == R, 'vertex off the simplex')
        res.append((comp, w))
    need(sum(w for _, w in res) == 1, 'weights do not sum to 1')
    for k in range(M + 1):
        need(sum(w * Fr(v[k], R) for v, w in res) == beta[k], 'barycentre identity fails')
    return res
# ===================== end verbatim =====================


def arb_to_dd(x):
    mid = _fr(x.mid().man_exp()); rad = _fr(x.rad().man_exp())
    return dd.const(mid, rad)


class Ctx:
    pass


def parse(sch):
    """cert.py's parsing checks, same order, vectorised where safe."""
    need(isinstance(sch, dict), 'scheme is not an object')
    for key in ('M', 'R', 'D', 'points', 'num'):
        need(key in sch, f'missing field {key}')
    M, R, D = sch['M'], sch['R'], sch['D']
    need(all(isinstance(z, int) and not isinstance(z, bool) for z in (M, R, D)), 'M, R, D must be integers')
    need(M >= 1 and R >= 1 and D >= 1, 'M, R, D must be positive')
    n = M + 1
    need(isinstance(sch['points'], list) and isinstance(sch['num'], list), 'points/num must be lists')
    pts_l, num_l = sch['points'], sch['num']
    # element types: list of lists of int (bool excluded); C-speed scans
    need(all(type(v) is list for v in pts_l), 'non-integer point')
    need(set(map(type, itertools.chain.from_iterable(pts_l))) <= {int}, 'non-integer point')
    need(all(type(u) is list for u in num_l), 'non-integer numerator')
    need(set(map(type, itertools.chain.from_iterable(num_l))) <= {int}, 'non-integer numerator')
    hv = sch.get('h') or [0.0] * len(pts_l)
    need(isinstance(hv, list), 'h must be a list')
    need(len(pts_l) == len(num_l) == len(hv), 'length mismatch')
    for x in hv:
        need(isinstance(x, (int, float)) and not isinstance(x, bool), 'h must be finite numbers')
        try:
            fin = math.isfinite(x)
        except OverflowError:       # int beyond float range: cert.py crashes here (no certificate); we REJECT
            fin = False
        need(fin, 'h must be finite numbers')
    need(all(len(v) == n for v in pts_l), 'bad point (length)')
    need(all(len(u) == n for u in num_l), 'bad policy (length)')
    npts = len(pts_l)
    if npts == 0:
        raise Reject(f'start {[R] + [0] * M} missing')
    try:
        P = np.array(pts_l, dtype=np.int64)
    except OverflowError:
        raise Reject('bad point (integer out of int64 range, so not a composition of R)')
    try:
        N = np.array(num_l, dtype=np.int64)
    except OverflowError:
        raise Reject('bad policy (integer out of int64 range, so not in [0, D])')
    need(P.shape == (npts, n) and N.shape == (npts, n), 'bad shape')
    # entries in [0, R] first (then the int64 row sum cannot wrap), then sum == R: same set as cert.py's test
    badp = (P.min(1) < 0) | (P.max(1) > R)
    badp |= np.where(badp[:, None], 0, P).sum(1) != R
    if badp.any():
        i = int(np.argmax(badp)); raise Reject(f'bad point {pts_l[i]}')
    badu = (N.min(1) < 0) | (N.max(1) > D)
    if badu.any():
        i = int(np.argmax(badu)); raise Reject(f'bad policy at {pts_l[i]}')
    c = Ctx()
    c.M, c.R, c.D, c.n, c.P, c.N, c.hv = M, R, D, n, P, N, hv
    return c


def supported(c):
    M, R, D = c.M, c.R, c.D
    Q = R * D * (M + 1)
    ok = (Q < 2 ** 53 and R * Q * (M + 2) < 2 ** 62 and (R + 1) ** M < 2 ** 62 and R * D < 2 ** 53
          and M <= 64 and len(c.P) < 2 ** 31 - 1)
    if not ok:
        raise Unsupported(f'size outside the int64-safe range (Q={Q}); use cert.py')
    c.Q = Q


def build_index(c):
    M, R = c.M, c.R
    pw = np.array([(R + 1) ** (M - 1 - k) for k in range(M)], np.int64)
    keys = np.cumsum(c.P, 1)[:, :-1] @ pw
    o = np.argsort(keys, kind='stable'); sk = keys[o]
    if len(sk) > 1 and np.any(sk[1:] == sk[:-1]):
        raise Reject('duplicate points')
    c.pw, c.sk, c.so = pw, sk, o
    st = np.zeros((M + 1, M), np.int64)
    for s in range(M + 1):
        st[s] = np.cumsum([R if i == s else 0 for i in range(M + 1)])[:-1]
    sid = lookup(c, st @ pw)
    for s in range(M + 1):
        if sid[s] < 0:
            raise Reject(f'start {[R if i == s else 0 for i in range(M + 1)]} missing')
    c.starts = sid


def lookup(c, k):
    j = np.minimum(np.searchsorted(c.sk, k), len(c.sk) - 1)
    hit = c.sk[j] == k
    return np.where(hit, c.so[j], -1)


def h_arrays(c):
    """h as exact float64 plus a per-entry error (nonzero only for ints not exactly representable)."""
    hv = c.hv
    if all(type(x) is float for x in hv):
        c.hf = np.array(hv, np.float64); c.he = np.zeros(len(hv)); return
    hf = np.zeros(len(hv)); he = np.zeros(len(hv))
    for i, x in enumerate(hv):
        if isinstance(x, float):
            hf[i] = x
        else:
            try:
                f = float(x)
            except OverflowError:
                hf[i] = 0.0; he[i] = np.inf; continue
            hf[i] = f
            r = abs(Fr(x) - Fr(f))
            e = float(r)
            if Fr(e) < r:
                e = float(np.nextafter(e, np.inf))
            he[i] = e
    c.hf, c.he = hf, he


def tables(c):
    M = c.M
    c.hW1 = [H2(Fr(s + 1, M + 1)) for s in range(c.n)]
    c.hW0 = [H2(Fr(s, M + 1)) for s in range(c.n)]
    c.dW1 = [arb_to_dd(x) for x in c.hW1]
    c.dW0 = [arb_to_dd(x) for x in c.hW0]
    ln2 = flint.arb(2).log()
    lt = [arb_to_dd(A(Fr(256 + j, 256)).log()) for j in range(257)]
    dd.set_tables(lt, arb_to_dd(ln2))
    c.dINVLN2 = arb_to_dd(1 / ln2)


def chunk_pass(c, i0, i1):
    """exact integer successors + checks + dd residual enclosure for points i0..i1-1."""
    M, R, D, S, Q = c.M, c.R, c.D, c.n, c.Q
    P = c.P[i0:i1]; N = c.N[i0:i1]; m = len(P)
    s = np.arange(S, dtype=np.int64)
    pn = P * N
    pq = P * (D - N)
    z = np.zeros((m, 1), np.int64)
    B1 = (s + 1)[None, :] * (pn + np.concatenate([pq[:, 1:], z], 1))
    B0 = (M + 1 - s)[None, :] * (np.concatenate([z, pn[:, :-1]], 1) + pq)
    bad = np.zeros(m, bool)
    T0, T1 = B0.sum(1), B1.sum(1)
    bad |= (T0 + T1) != Q
    bad |= (B0.min(1) < 0) | (B1.min(1) < 0)
    succ = np.full((m, 2 * S), -2, np.int64)
    Wall = np.zeros((m, 2 * S), np.int64)
    rr = np.arange(m)
    for y, B in enumerate((B0, B1)):
        T = B.sum(1)
        pos = T > 0
        Tz = np.where(pos, T, 1)
        X = R * np.cumsum(B[:, :-1], 1)
        base = X // Tz[:, None]
        rem = X - base * Tz[:, None]
        order = np.argsort(-rem, 1, kind='stable')
        rs = np.take_along_axis(rem, order, 1)
        V = np.empty((m, S, M), np.int64)
        W = np.empty((m, S), np.int64)
        cur = base.copy(); V[:, 0] = cur; W[:, 0] = Tz - rs[:, 0]
        for j in range(M):
            cur = cur.copy(); cur[rr, order[:, j]] += 1
            V[:, j + 1] = cur
            W[:, j + 1] = rs[:, j] - (rs[:, j + 1] if j + 1 < M else 0)
        W[~pos] = 0
        comp = np.diff(np.concatenate([np.zeros((m, S, 1), np.int64), V, np.full((m, S, 1), R, np.int64)], 2), axis=2)
        act = W > 0
        bad |= (W < 0).any(1)
        bad |= ((comp.min(2) < 0) & act).any(1)
        bad |= pos & (W.sum(1) != T)
        bary = np.einsum('ij,ijk->ik', W, comp)
        bad |= pos & (bary != R * B).any(1)
        keys = V.reshape(-1, M) @ c.pw
        idx = lookup(c, keys).reshape(m, S)
        succ[:, y * S:(y + 1) * S] = np.where(act, idx, -2)
        Wall[:, y * S:(y + 1) * S] = W
    # ---------- dd residual enclosure ----------
    m1 = T1                                     # P(Y=1|v) = T1 / Q exactly (cert.py's p1)
    Qf = float(Q)
    inner = (m1 > 0) & (m1 < Q)
    Hd = (np.zeros(m), np.zeros(m), np.zeros(m))
    lnbad = np.zeros(m, bool)
    if inner.any():
        mi = m1[inner]
        pd = dd.div_exact(dd.exact(mi.astype(np.float64)), Qf)
        qd = dd.div_exact(dd.exact((Q - mi).astype(np.float64)), Qf)
        lp, b1 = dd.ln(pd)
        lq, b2 = dd.ln(qd)
        t = dd.add(dd.mul(pd, lp), dd.mul(qd, lq))
        hh = dd.neg(dd.mul(t, tuple(np.broadcast_to(x, mi.shape) for x in c.dINVLN2)))
        for a in range(3):
            Hd[a][inner] = hh[a]
        lnbad[inner] = b1 | b2
    acc = None
    for si in range(S):
        al = (P[:, si] * N[:, si]).astype(np.float64)
        be = (P[:, si] * (D - N[:, si])).astype(np.float64)
        w1 = tuple(np.broadcast_to(x, (m,)) for x in c.dW1[si])
        w0 = tuple(np.broadcast_to(x, (m,)) for x in c.dW0[si])
        term = dd.add(dd.mul(dd.exact(al), w1), dd.mul(dd.exact(be), w0))
        acc = term if acc is None else dd.add(acc, term)
    Cd = dd.div_exact(acc, float(R * D))
    sacc = None
    miss = np.zeros(m, bool)
    for col in range(2 * S):
        j = succ[:, col]
        valid = j >= 0
        miss |= j == -1
        jj = np.where(valid, j, 0)
        hj = np.where(valid, c.hf[jj], 0.0); ej = np.where(valid, c.he[jj], 0.0)
        wf = np.where(valid, Wall[:, col], 0).astype(np.float64)
        term = dd.mul(dd.exact(wf), (hj, np.zeros(m), ej))
        sacc = term if sacc is None else dd.add(sacc, term)
    Sd = dd.div_exact(sacc, Qf)
    hvd = (c.hf[i0:i1], np.zeros(m), c.he[i0:i1])
    Rd = dd.add(dd.sub(dd.sub(Hd, Cd), hvd), Sd)
    nf = ~(np.isfinite(Rd[0]) & np.isfinite(Rd[1]) & np.isfinite(Rd[2])) | lnbad | miss
    return succ.astype(np.int32), bad, Rd, nf


def bfs(c, succ, bad):
    n = len(c.P)
    reached = np.zeros(n, bool)
    front = np.unique(c.starts)
    reached[front] = True
    while front.size:
        if bad[front].any():
            i = int(front[np.argmax(bad[front])])
            raise Reject(f'transition identities fail at {c.P[i].tolist()}')
        nb = succ[front]
        if (nb == -1).any():
            r, col = np.argwhere(nb == -1)[0]
            raise Reject(f'closure fails: successor not listed, from {c.P[front[r]].tolist()} (column {col})')
        nb = nb[nb >= 0]
        nb = np.unique(nb)
        new = nb[~reached[nb]]
        reached[new] = True
        front = new
    return np.flatnonzero(reached)


class Exact:
    """cert.py's per-point exact computation (Fractions + arb), point lookup by the sorted key index."""

    def __init__(self, c):
        self.c = c

    def idx(self, comp):
        c = self.c
        k = int(np.cumsum(np.array(comp[:-1], np.int64)) @ c.pw) if c.M else 0
        j = int(lookup(c, np.array([k], np.int64))[0])
        if j < 0 or tuple(c.P[j].tolist()) != tuple(comp):
            return None
        return j

    def trans(self, i):
        c = self.c
        M, R, D, n = c.M, c.R, c.D, c.n
        v = tuple(c.P[i].tolist()); b = [Fr(a, R) for a in v]; u = [Fr(k, D) for k in c.N[i].tolist()]
        out = []
        for y in (0, 1):
            nb = [Fr(0)] * n
            for s in range(n):
                if b[s] == 0: continue
                for x in (0, 1):
                    px = u[s] if x else 1 - u[s]
                    if px == 0: continue
                    w = Fr(s + x, M + 1); py = w if y else 1 - w
                    if py == 0: continue
                    nb[s + x - y] += b[s] * px * py
            tot = sum(nb)
            if tot == 0: continue
            beta = [z / tot for z in nb]
            for vv, lam in split(beta, R, M):
                j = self.idx(vv)
                need(j is not None, f'closure fails: {list(vv)} from {list(v)}')
                out.append((j, tot * lam))
        need(sum(p for _, p in out) == 1, f'outgoing probabilities at {list(v)} do not sum to 1')
        return out

    def residual_hp(self, i, out, prec):
        """self-check only: the same residual at a higher arb precision (constants recomputed at that precision),
        used when the 160-bit arb ball is not narrow enough to test containment in the dd enclosure."""
        old = flint.ctx.prec
        flint.ctx.prec = prec
        try:
            c = self.c
            n, M, R, D = c.n, c.M, c.R, c.D
            hv = c.hv
            hW1 = [H2(Fr(s + 1, M + 1)) for s in range(n)]
            hW0 = [H2(Fr(s, M + 1)) for s in range(n)]
            b = [Fr(a, R) for a in c.P[i].tolist()]; u = [Fr(k, D) for k in c.N[i].tolist()]
            p1 = sum(b[s] * (s + u[s]) for s in range(n)) / (M + 1)
            cc = flint.arb(0)
            for s in range(n):
                if b[s] == 0: continue
                cc += A(b[s]) * (A(u[s]) * hW1[s] + A(1 - u[s]) * hW0[s])
            res = H2(p1) - cc - flint.arb(hv[i])
            for j, pj in out:
                res += A(pj) * flint.arb(hv[j])
            return lower_exact(res), upper_exact(res)
        finally:
            flint.ctx.prec = old

    def residual(self, i, out):
        c = self.c
        n, M, R, D = c.n, c.M, c.R, c.D
        hv = c.hv
        b = [Fr(a, R) for a in c.P[i].tolist()]; u = [Fr(k, D) for k in c.N[i].tolist()]
        p1 = sum(b[s] * (s + u[s]) for s in range(n)) / (M + 1)
        cc = flint.arb(0)
        for s in range(n):
            if b[s] == 0: continue
            cc += A(b[s]) * (A(u[s]) * c.hW1[s] + A(1 - u[s]) * c.hW0[s])
        r = H2(p1) - cc
        res = r - flint.arb(hv[i])
        for j, p in out:
            res += A(p) * flint.arb(hv[j])
        return r, res


def probe(n_ops=1000, n_ln=200):
    """startup platform probe (referee F4): error-free transformations and dd.ln against exact Fractions / arb.
    Deterministic; any failure raises RuntimeError (verdict FAULT).  Needs dd tables (call after tables())."""
    rng = np.random.default_rng(20261220)
    a = rng.standard_normal(n_ops) * np.exp2(rng.integers(-200, 200, n_ops))
    b = rng.standard_normal(n_ops) * np.exp2(rng.integers(-200, 200, n_ops))
    s, e = dd.two_sum(a, b)
    p, f = dd.two_prod(a, b)
    bad = 0
    for i in range(n_ops):
        fa, fb = Fr(float(a[i])), Fr(float(b[i]))
        if Fr(float(s[i])) + Fr(float(e[i])) != fa + fb: bad += 1
        if Fr(float(p[i])) + Fr(float(f[i])) != fa * fb: bad += 1
    Q = 24 * 1073741824 * 8
    per_bucket = np.array([(Q * (256 + j)) // 512 for j in range(256)] + [Q - 1], np.int64)   # x in [1/2, 1): one m per j
    m = np.unique(np.concatenate([rng.integers(1, Q, n_ln), np.array([1, 2, Q // 2, Q - 2, Q - 1]), per_bucket]))
    xd = dd.div_exact(dd.exact(m.astype(np.float64)), float(Q))
    mant, _ = np.frexp(xd[0])
    buckets = set(np.clip(np.rint((2.0 * mant - 1.0) * 256.0).astype(np.int64), 0, 256).tolist())
    if len(buckets) != 257:
        raise RuntimeError(f'INSTRUMENT FAULT: startup probe covers only {len(buckets)} of 257 ln buckets')
    L, lb = dd.ln(xd)
    bad += int(lb.sum())
    for i in range(len(m)):
        ar = A(Fr(int(m[i]), Q)).log()
        mid = _fr(ar.mid().man_exp()); rad = _fr(ar.rad().man_exp())
        v = Fr(float(L[0][i])) + Fr(float(L[1][i]))
        if not (abs(mid - v) + rad <= Fr(float(L[2][i]))): bad += 1
    if bad:
        raise RuntimeError(f'INSTRUMENT FAULT: startup platform probe failed in {bad} cases')
    return dict(probe='pass', probe_eft_cases=2 * n_ops, probe_ln_cases=int(len(m)), probe_ln_buckets=len(buckets))


def check_options(exact_pi_limit, chunk, cap, selfcheck, sabotage):
    for k, v in (('exact_pi_limit', exact_pi_limit), ('chunk', chunk), ('cap', cap), ('selfcheck', selfcheck),
                 ('sabotage', sabotage)):
        if not (isinstance(v, int) and not isinstance(v, bool)):
            raise RuntimeError(f'INVALID OPTION {k}={v!r}: must be an integer')
    if chunk < 1:
        raise RuntimeError(f'INVALID OPTION chunk={chunk}: must be >= 1')
    if cap < 0:
        raise RuntimeError(f'INVALID OPTION cap={cap}: must be >= 0')
    if selfcheck < 1:
        raise RuntimeError(f'INVALID OPTION selfcheck={selfcheck}: must be >= 1 (a VALID needs a non-empty self-check)')


def certify(sch, exact_pi_limit=400, chunk=100000, cap=20000, selfcheck=64, sabotage=0):
    check_options(exact_pi_limit, chunk, cap, selfcheck, sabotage)
    c = parse(sch)
    sch.pop('points', None); sch.pop('num', None)      # free the JSON lists (P, N hold the data now)
    log(f'parsed M={c.M} R={c.R} D={c.D} points={len(c.P)}')
    supported(c)
    build_index(c)
    h_arrays(c)
    tables(c)
    pr = probe()
    n = len(c.P)
    S2 = 2 * c.n
    succ = np.empty((n, S2), np.int32)
    bad = np.zeros(n, bool)
    Rhi = np.empty(n); Rlo = np.empty(n); Rer = np.empty(n); nf = np.zeros(n, bool)
    for i0 in range(0, n, chunk):
        i1 = min(n, i0 + chunk)
        sc, bd, Rd, f = chunk_pass(c, i0, i1)
        succ[i0:i1] = sc; bad[i0:i1] = bd; Rhi[i0:i1], Rlo[i0:i1], Rer[i0:i1] = Rd; nf[i0:i1] = f
        log(f'chunk {i0}..{i1} of {n} done')
    reach = bfs(c, succ, bad)
    if sabotage:     # positive control for the self-check: corrupt the dd values by 1e-9 (must end in FAULT)
        Rhi += 1e-9
    del succ
    log(f'closure + transition identities OK on {len(reach)} reachable points')
    ex = Exact(c)
    Rd = (Rhi[reach], Rlo[reach], Rer[reach]); nfr = nf[reach]
    ok = ~nfr
    if not ok.any():
        raise Unsupported('no reachable point has a finite dd bound; use cert.py')
    ref = float(np.min(Rhi[reach][ok]))
    lo = np.where(ok, dd.lower_rel(Rd, ref), -np.inf)
    hi = np.where(ok, dd.upper_rel(Rd, ref), np.inf)
    small = len(reach) <= exact_pi_limit
    Ustar = float(np.min(hi))
    Lstar = float(np.max(lo))
    if small:
        cmin = np.ones(len(reach), bool); cmax = cmin
    else:
        cmin = lo <= Ustar + 2.0 ** -100
        cmax = hi >= Lstar - 2.0 ** -100
    diag = dict(engine='fastcert', candidates_min=int(cmin.sum()), candidates_max=int(cmax.sum()),
                dd_fallback_points=int(nfr.sum()), ref=repr(ref),
                dd_min_lower_rel=repr(float(np.min(lo[ok]))), dd_min_upper_rel=repr(float(np.min(hi[ok]))),
                dd_max_upper_rel=repr(float(np.max(hi[ok]))))
    diag.update(pr)
    hmax = float(np.max(np.abs(c.hf))) if len(c.hf) else 0.0
    # referee claim 2: bit-identity with cert.py needs cert's arb radius (~2^-160 |h|) below the candidate margin
    diag['identity_guaranteed'] = bool(hmax < 2.0 ** 40 and np.all(c.he == 0))
    diag['max_abs_h'] = repr(hmax)
    log(f'dd enclosure done: candidates(min)={int(cmin.sum())} candidates(max)={int(cmax.sum())} fallback={int(nfr.sum())}')
    cache = {}

    def exact_of(a):
        if a not in cache:
            i = int(reach[a]); out = ex.trans(i); r, res = ex.residual(i, out)
            cache[a] = (out, r, res, lower_exact(res), upper_exact(res))
        return cache[a]

    # rho: exact replica over candidates, or the dd bound if too many
    exact_min = int(cmin.sum()) <= cap
    if exact_min:
        best = None
        for a in np.flatnonzero(cmin):
            lo_e = exact_of(int(a))[3]
            if best is None or lo_e < best[0]:
                best = (lo_e, int(reach[a]))
        rho = best[0]; argmin = c.P[best[1]].tolist()
    else:
        if nfr.any():
            raise Unsupported(f'{int(nfr.sum())} points without a finite dd bound and too many candidates; use cert.py')
        a = int(np.argmin(lo))
        rho = Fr(ref) + Fr(float(lo[a]))       # rigorous (both exact floats; lo is a lower bound of res - ref)
        argmin = c.P[int(reach[a])].tolist()
    exact_max = int(cmax.sum()) <= cap
    if exact_max:
        worst = None
        for a in np.flatnonzero(cmax):
            hi_e = exact_of(int(a))[4]
            if worst is None or hi_e > worst[0]:
                worst = (hi_e, int(reach[a]))
        wv = worst[0]
    else:
        if nfr.any():
            raise Unsupported('points without a finite dd bound and too many max-candidates; use cert.py')
        wv = Fr(ref) + Fr(float(np.max(hi)))
    # ---- runtime enclosure self-check: exact arb values of sampled points must lie inside the dd enclosure
    rng = np.random.default_rng(12345)
    samp = set(rng.choice(len(reach), size=min(selfcheck, len(reach)), replace=False).tolist())
    samp |= set(cache.keys())
    viol = 0; midout = 0; worst_gap = None; nchk = 0; nrefine = 0
    for a in sorted(samp):
        if nfr[a]:
            continue
        out_a, _, res, le, ue = exact_of(int(a))
        mid = (le + ue) / 2
        lo_a = Fr(ref) + Fr(float(lo[a])); hi_a = Fr(ref) + Fr(float(hi[a]))
        nchk += 1
        # containment of the exact arb ball in the dd enclosure (referee F2).  If the 160-bit ball is too wide to
        # decide (huge |h|), refine the ball at higher precision; undecided after 2560 bits counts as a violation.
        prec = 160
        while not (lo_a <= le and ue <= hi_a):
            if ue < lo_a or hi_a < le or prec >= 2560:
                viol += 1
                break
            prec *= 2
            le, ue = ex.residual_hp(int(reach[a]), out_a, prec)
            nrefine += 1
        if not (lo_a <= mid <= hi_a):
            midout += 1
        g = float(hi_a - lo_a)
        worst_gap = g if worst_gap is None else max(worst_gap, g)
    diag['selfcheck_points'] = nchk; diag['selfcheck_violations'] = viol
    diag['selfcheck_arb_mid_outside_dd'] = midout; diag['max_dd_width'] = worst_gap
    diag['selfcheck_highprec_refinements'] = nrefine
    if viol:
        raise RuntimeError(f'INSTRUMENT FAULT: dd enclosure does not contain the exact arb ball at {viol} points')
    if nchk == 0:
        raise RuntimeError('INSTRUMENT FAULT: empty self-check set; no VALID without a self-check')
    # consistency: exact rho cannot be below the rigorous dd lower bound by more than arb rounding
    dd_floor = Fr(ref) + Fr(float(np.min(lo[ok])))
    diag['exact_replica'] = bool(exact_min and exact_max)
    diag['rho_minus_dd_lower'] = float(rho - dd_floor)
    # an arb lower endpoint far below the dd bound would mean an unusually wide arb ball; still a valid (lower)
    # bound and exactly what cert.py reports, so it is only flagged
    diag['rho_below_dd_floor'] = bool(exact_min and rho < dd_floor - Fr(1, 2 ** 120))
    rho12 = Fr(math.floor(rho * 10 ** 12), 10 ** 12)
    ln2 = flint.arb(2).log()
    nats_lo = lower_exact(A(rho) * ln2)
    out = dict(verdict='VALID', M=c.M, R=c.R, D=c.D, points=n, reachable=len(reach),
               certified_lower=floor_str(rho12, 12), certified_lower_exact=str(rho12),
               certified_lower_nats=floor_str(nats_lo, 12),
               residual_max_upper=ceil_str(wv, 15), argmin_point=argmin)
    if small:
        k = len(reach); pos = {int(i): a for a, i in enumerate(reach)}
        Mx = flint.fmpq_mat(k, k)
        for a in range(k):
            for j, p in exact_of(a)[0]:
                Mx[pos[j], a] = Mx[pos[j], a] + flint.fmpq(p.numerator, p.denominator)
        for a in range(k):
            Mx[a, a] = Mx[a, a] - 1
        for a in range(k):
            Mx[k - 1, a] = 1
        rhs = flint.fmpq_mat(k, 1); rhs[k - 1, 0] = 1
        try:
            pi = Mx.solve(rhs)
        except (ZeroDivisionError, ValueError) as e:
            out['exact_pi'] = dict(ok=False, note=f'not solved: {type(e).__name__}')
            out['fastcert'] = diag
            return out
        val = flint.arb(0); okp = True
        for a in range(k):
            q = pi[a, 0]
            if q < 0: okp = False
            val += flint.arb(q) * exact_of(a)[1]
        lo_, hi_ = lower_exact(val), upper_exact(val)
        out['exact_pi'] = dict(ok=okp, rate_lo=floor_str(lo_, 15), rate_hi=ceil_str(hi_, 15),
                               rate_lo_exact=str(lo_), rate_hi_exact=str(hi_), consistent=bool(hi_ >= rho))
    out['fastcert'] = diag
    if sabotage:     # a sabotaged run can never be VALID, whatever the other options (referee B1)
        raise RuntimeError('SABOTAGE CONTROL ACTIVE: verdict forced to FAULT')
    return out


def run(sch, **kw):
    try:
        v = certify(sch, **kw)
    except Reject as e:
        v = dict(verdict='REJECT', reason=str(e))
    except RuntimeError as e:
        v = dict(verdict='FAULT', reason=str(e))
    except Unsupported as e:
        v = dict(verdict='UNSUPPORTED', reason=str(e))
    except InvalidOperation as e:     # cert.py's own Decimal printing (prec 200) overflows at |values| > ~1e188
        v = dict(verdict='UNSUPPORTED', reason=f'value beyond the Decimal printing range of cert.py ({type(e).__name__}); use cert.py')
    if kw.get('sabotage') and v.get('verdict') != 'FAULT':   # referee N1: no path may return VALID under sabotage
        v = dict(verdict='FAULT', reason='SABOTAGE CONTROL ACTIVE: verdict forced to FAULT', fastcert=v.get('fastcert', {}))
    v.setdefault('fastcert', {})['options'] = dict(kw)      # every option is recorded (referee B1)
    return v


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    opts = {}
    known = {'chunk', 'cap', 'selfcheck', 'sabotage'}
    for a in argv[1:]:
        if a.startswith('--'):
            k, _, v = a[2:].partition('=')
            try:
                opts[k] = int(v)
            except ValueError:
                opts[k] = v
            if k not in known:
                opts.setdefault('_unknown', []).append(k)
    try:
        sch = json.load(open(args[0]))
    except (OSError, ValueError, IndexError):
        sch = None
    lim = 400
    if len(args) > 1:
        try:
            lim = int(args[1])
        except ValueError:
            lim = args[1]          # check_options turns this into a FAULT verdict (referee N2)
    log('loaded')
    if sch is None:
        v = dict(verdict='REJECT', reason='unreadable scheme file')
    elif '_unknown' in opts:
        v = dict(verdict='FAULT', reason=f'INVALID OPTION(S) {opts["_unknown"]}', fastcert=dict(options=opts))
    else:
        v = run(sch, exact_pi_limit=lim, chunk=opts.get('chunk', 100000), cap=opts.get('cap', 20000),
                selfcheck=opts.get('selfcheck', 64), sabotage=opts.get('sabotage', 0))
    v.setdefault('fastcert', {})
    v['fastcert']['instrument_sha256'] = hashlib.sha256(open(__file__, 'rb').read()).hexdigest()
    v['fastcert']['dd_sha256'] = hashlib.sha256(open(os.path.join(HERE, 'dd.py'), 'rb').read()).hexdigest()
    v['fastcert']['wall_s'] = round(time.time() - T0, 2)
    print(json.dumps(v, indent=1))
    if len(args) > 2:
        json.dump(v, open(args[2], 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv)
