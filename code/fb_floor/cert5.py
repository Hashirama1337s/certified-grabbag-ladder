"""cert5.py (GL3A floor instrument) = seat B's cert4.py (seatB_gl1/cert4.py, sha256 944181dfeaf20d7dde465a41db8599678e1e1967a097e874f6420541950ba8db)
with every assert turned into an explicit reject(), per REFEREE-SEATB-GL1 (the l.69 check 0 <= u <= 1 carried
weight: under python -O a u slightly above 1 gave a negative H(Y|X,S) bound).  Added: explicit input-shape checks,
nxt index range check (a negative index would wrap silently), and w > 0 checks on every transition weight.
Mathematics unchanged.  Original docstring follows.
RIGOROUS lower bound, memory-lean version of cert3.py (same mathematics; global uniform mesh).
Theorem chain (see cert.py docstring): Permuter-Cuff-Van Roy-Weissman eq. (5) policy class;
genie-split decoder (conditioning reduces entropy) => H(Y_t|Y^{t-1}) >= E L1(mesh chain);
Poisson certificates for the long-run averages (valid from any start).
Differences from cert3: integer state keys, flat int64 arrays for the transition numerators,
and the entropy reward L1 stored as a float ROUNDED DOWN from its arb enclosure (L1_lo <= L1,
which keeps the entropy certificate a valid lower bound). Certificate sums use arb.

Usage: cert4.py scheme.json N out.json
"""
import sys, json, time, hashlib, os, math
from array import array
from math import gcd
from flint import fmpq, arb, ctx
ctx.prec = int(os.environ.get("CERT_PREC", "128"))
ctx.cap = 64  # no series used; set at module top per lab rule
import numpy as np
import scipy.sparse as sp
from fractions import Fraction
sys.path.insert(0, "<LAB>/seatB_gl1")
from poisson_iter import poisson_float

LOG2 = arb(2).log()

class Reject(Exception):
    pass

def reject(msg):
    raise Reject(msg)

def h2_ratio(num, den):
    if num == 0 or num == den:
        return arb(0)
    a = arb(fmpq(num, den)); b = arb(fmpq(den - num, den))
    return -(a * a.log() + b * b.log()) / LOG2

def float_down(x):
    """largest-or-smaller float <= lower(x)."""
    lo = x.lower()
    f = float(lo.mid())
    while arb(f) > lo or not (arb(f) <= lo):
        f = math.nextafter(f, -math.inf)
    return f

def trunc12(x):
    y = (x.lower() * arb(10) ** 12).lower()
    k = int(y.floor().unique_fmpz())
    if k < 0:
        k = -k; return '-' + str(k // 10 ** 12) + '.' + str(k % 10 ** 12).zfill(12) + ' (negative)'
    return str(k // 10 ** 12) + '.' + str(k % 10 ** 12).zfill(12)

def certify_csr(indptr, indices, nums, den, r_float_exact, r_arb_fn, sense, n):
    """min (sense lower) / max (upper) over states of r + (1/den) sum nums*h - h."""
    rows = np.repeat(np.arange(n), np.diff(indptr))
    h, g = poisson_float(rows, indices, nums.astype(float) / den, r_float_exact)
    aden = arb(den); best = None
    for a in range(n):
        acc = arb(0)
        for k in range(indptr[a], indptr[a + 1]):
            acc += arb(float(h[indices[k]])) * int(nums[k])
        val = r_arb_fn(a) - arb(float(h[a])) + acc / aden
        e = val.lower() if sense == 'lower' else val.upper()
        if best is None or (e < best if sense == 'lower' else e > best):
            best = e
    return best, g, float(np.max(np.abs(h)))

def main(scheme_fn, N, out_fn):
    t0 = time.time()
    js = json.load(open(scheme_fn)); N = int(N)
    M = js['M']; S = M + 1; nxt = js['nxt']; nQ = len(nxt); K = M + 1
    if not (isinstance(M, int) and not isinstance(M, bool) and M in (1, 2)): reject('M must be 1 or 2')
    if not (N >= 1): reject('N must be positive')
    if not (isinstance(nxt, list) and nQ >= 1 and all(isinstance(e, list) and len(e) == 2 for e in nxt)): reject('nxt malformed')
    if not all(isinstance(a, int) and not isinstance(a, bool) and 0 <= a < nQ for e in nxt for a in e): reject('nxt index out of range')
    if not (isinstance(js['u'], list) and len(js['u']) == nQ and all(isinstance(r, list) and len(r) == S for r in js['u'])): reject('u has wrong shape')
    U = [[Fraction(v) for v in row] for row in js['u']]
    D = 1
    for row in U:
        for v in row:
            if not (0 <= v <= 1): reject('input law outside [0,1]')
            D = D * v.denominator // gcd(D, v.denominator)
    Ua = [[int(v * D) for v in row] for row in U]
    if not all(Fraction(Ua[q][s], D) == U[q][s] for q in range(nQ) for s in range(S)): reject('policy not exact over D')
    # ---------- Z chain
    Dz = D * K
    idx = {(0, 0): 0}; order = [(0, 0)]; zptr = [0]; zind = []; znum = []; cz = []; p = 0
    while p < len(order):
        q, s = order[p]; p += 1; a1 = Ua[q][s]; row = {}
        for x in (0, 1):
            ax = a1 if x else D - a1
            for y in (0, 1):
                w = ax * ((s + x) if y else K - (s + x))
                if w == 0: continue
                if not (w > 0): reject('negative Z-chain weight')
                k = (nxt[q][y], s + x - y)
                if k not in idx: idx[k] = len(order); order.append(k)
                row[idx[k]] = row.get(idx[k], 0) + w
        if not (sum(row.values()) == Dz): reject('Z row does not sum to Dz')
        for b, w in row.items(): zind.append(b); znum.append(w)
        zptr.append(len(zind))
        cz.append(arb(fmpq(D - a1, D)) * h2_ratio(s, K) + arb(fmpq(a1, D)) * h2_ratio(s + 1, K))
    nz = len(order)
    gX, gXf, hZmax = certify_csr(np.array(zptr), np.array(zind), np.array(znum, dtype=np.int64), Dz,
                                 [float(c.mid()) for c in cz], lambda a: cz[a], 'upper', nz)
    print('Z states', nz, 'float avg', gXf, 'cert upper', gX.str(20), flush=True)
    # ---------- mesh chain, integer keys
    Den = N * D * K
    if not (Den < 2 ** 62): reject('Den overflow')
    W = N + 1
    def enc(q, i, j=0): return (q * W + i) * W + j
    def dec(k):
        k, j = divmod(k, W); q, i = divmod(k, W); return q, i, j
    k0 = enc(0, N, 0) if M == 2 else enc(0, 0)
    idx = {k0: 0}; order = array('q', [k0])
    ptr = array('q', [0]); ind = array('q'); num = array('q'); L1lo = array('d')
    p = 0
    while p < len(order):
        q, i, j = dec(order[p]); p += 1
        b = (i, j, N - i - j) if M == 2 else (N - i, i)
        A0 = [0] * S; A1 = [0] * S
        uq = Ua[q]
        for s in range(S):
            bs = b[s]
            if bs == 0: continue
            a1 = uq[s]
            for x in (0, 1):
                ax = a1 if x else D - a1
                if ax == 0: continue
                if s + x < S: A0[s + x] += bs * ax * (K - s - x)
                if s + x >= 1: A1[s + x - 1] += bs * ax * (s + x)
        T0 = sum(A0); T1 = sum(A1)
        if not (T0 + T1 == Den): reject('mesh row mass mismatch')
        L1lo.append(float_down(h2_ratio(T1, Den)))
        row = {}
        for y, A, T in ((0, A0, T0), (1, A1, T1)):
            if T == 0: continue
            q2 = nxt[q][y]
            if M == 1:
                ii, ra = divmod(N * A[1], T)
                parts = [(enc(q2, N), T)] if ii == N else [(enc(q2, ii), T - ra)] + ([(enc(q2, ii + 1), ra)] if ra else [])
            else:
                ii, ra = divmod(N * A[0], T); jj, rc = divmod(N * A[1], T)
                if ii + jj == N:
                    if not (ra == 0 and rc == 0): reject('boundary split inexact')
                    parts = [(enc(q2, ii, jj), T)]
                elif ra + rc <= T:
                    parts = [(enc(q2, ii, jj), T - ra - rc), (enc(q2, ii + 1, jj), ra), (enc(q2, ii, jj + 1), rc)]
                else:
                    parts = [(enc(q2, ii + 1, jj + 1), ra + rc - T), (enc(q2, ii + 1, jj), T - rc), (enc(q2, ii, jj + 1), T - ra)]
            tot = 0
            for k2, w in parts:
                if w == 0: continue
                if not (w > 0): reject('negative mesh weight')
                tot += w
                t = idx.get(k2)
                if t is None:
                    t = len(order); idx[k2] = t; order.append(k2)
                row[t] = row.get(t, 0) + w
            if not (tot == T): reject('mesh split does not sum')
        for t, w in row.items(): ind.append(t); num.append(w)
        ptr.append(len(ind))
        if p % 500000 == 0:
            print('  built', p, 'queued', len(order), round(time.time() - t0, 1), 's', flush=True)
    n = len(order)
    del idx
    print('mesh states', n, 'build', round(time.time() - t0, 1), 's', flush=True)
    indptr = np.frombuffer(ptr, dtype=np.int64); indices = np.frombuffer(ind, dtype=np.int64)
    nums = np.frombuffer(num, dtype=np.int64); L1a = np.frombuffer(L1lo, dtype=np.float64)
    if not np.all(np.diff(indptr) > 0): reject('state with no outgoing mass')
    gH, gHf, hMmax = certify_csr(indptr, indices, nums, Den, L1a, lambda a: arb(float(L1a[a])), 'lower', n)
    R = gH - gX
    res = {
        'M': M, 'nQ': nQ, 'z_states': nz, 'mesh_states': n, 'Nglobal': N, 'D': str(D),
        'H_rate_lower_bits': gH.str(30, radius=True),
        'HYXS_upper_bits': gX.str(30, radius=True),
        'rate_lower_bits_arb': R.str(30, radius=True),
        'rate_lower_bits_12': trunc12(R),
        'rate_lower_nats_12': trunc12(R.lower() * LOG2),
        'float_rate_estimate_bits': repr(gHf - gXf),
        'poisson_h_max_abs': [hZmax, hMmax],
        'prec_bits': ctx.prec,
        'scheme_sha256': hashlib.sha256(open(scheme_fn, 'rb').read()).hexdigest(),
        'cert_sha256': hashlib.sha256(open(__file__, 'rb').read()).hexdigest(),
        'seconds': round(time.time() - t0, 1),
    }
    json.dump(res, open(out_fn, 'w'), indent=1)
    for k, v in res.items(): print(k, v)

if __name__ == '__main__':
    try:
        main(*sys.argv[1:4])
    except Reject as e:
        print('REJECT', e)
        json.dump({'verdict': 'REJECT', 'reason': str(e)}, open(sys.argv[3], 'w'))
        sys.exit(1)
