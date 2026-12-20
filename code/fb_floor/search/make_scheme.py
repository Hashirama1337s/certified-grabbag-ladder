"""Search side (no rigour needed): turn a DP policy on the simplex lattice (resolution R) into a
finite 'lattice-snapped belief' scheme file for cert.py.

Scheme: the encoder tracks V_t, a point of the lattice K_R = {v : R v integer} on the simplex.
Given V=v and its own state s it sends x=1 w.p. u_v(s) = num_v[s]/D.  After output y it forms
beta = filter(v, u_v, y) and draws V' = vertex i of the Kuhn simplex containing beta with
probability lambda_i * v_i(s')/beta(s')  (s' = true new state)  -> P(V'=v_i) = lambda_i and
P(S'|V'=v_i, past) = v_i.  The closed set of reachable lattice points is written out with exact
integer policy numerators, plus float relative values h~ (only used to tighten the certificate).

usage: make_scheme.py M R dpfile D out.json [policy=dp|half|det]
"""
import sys, json, itertools
from fractions import Fraction as F
import numpy as np

M, R = int(sys.argv[1]), int(sys.argv[2])
dpfile, D, out = sys.argv[3], int(sys.argv[4]), sys.argv[5]
mode = sys.argv[6] if len(sys.argv) > 6 else 'dp'
n = M + 1
d = np.load(dpfile)
ipts = np.rint(d['pts'] * R).astype(np.int64)
if not np.all(ipts.sum(1) == R):
    sys.exit('dp grid must be the lattice R')
Udp = {tuple(int(a) for a in p): u for p, u in zip(ipts, d['U'])}


def policy(v):
    if mode == 'half':
        return [D // 2] * n
    if mode == 'det':           # a deliberately poor deterministic-ish policy: x = 1 iff s < M/2
        return [D if s < M / 2 else 0 for s in range(n)]
    return [int(round(float(np.clip(x, 0, 1)) * D)) for x in Udp[v]]


def kuhn(beta):
    """exact Kuhn split of beta (Fractions, sums to 1) on lattice R -> list of (vertex tuple, weight)."""
    cum = list(itertools.accumulate(beta))[:-1]
    t = [c * R for c in cum]
    fl = [int(x.numerator // x.denominator) for x in t]
    fr = [x - f for x, f in zip(t, fl)]
    order = sorted(range(M), key=lambda i: (-fr[i], -i))
    out = []
    w0 = 1 - fr[order[0]] if M else F(1)
    verts = []
    cur = list(fl)
    verts.append((list(cur), w0))
    for j in range(M):
        cur = list(cur); cur[order[j]] += 1
        w = fr[order[j]] - (fr[order[j + 1]] if j + 1 < M else 0)
        verts.append((cur, w))
    res = []
    for cu, w in verts:
        if w == 0: continue
        comp = [cu[0]] + [cu[i] - cu[i - 1] for i in range(1, M)] + [R - cu[-1]] if M else [R]
        res.append((tuple(comp), w))
    return res


def trans(v, num):
    """exact transitions from lattice point v (int tuple) with policy numerators -> list of (v', prob), reward pieces."""
    b = [F(a, R) for a in v]
    u = [F(k, D) for k in num]
    outs = []
    for y in (0, 1):
        nb = [F(0)] * n
        for s in range(n):
            for x in (0, 1):
                px = u[s] if x else 1 - u[s]
                w = F(s + x, M + 1); py = w if y else 1 - w
                if s + x - y < 0 or s + x - y > M: continue
                nb[s + x - y] += b[s] * px * py
        tot = sum(nb)
        if tot == 0: continue
        beta = [z / tot for z in nb]
        for vv, lam in kuhn(beta):
            outs.append((vv, tot * lam))
    return outs


starts = [tuple(R if i == s else 0 for i in range(n)) for s in range(n)]
pts, idx, pol, T = [], {}, [], []
stack = list(starts)
for s0 in starts:
    idx[s0] = len(pts); pts.append(s0)
i = 0
while i < len(pts):
    v = pts[i]
    num = policy(v)
    pol.append(num)
    tr = trans(v, num)
    T.append(tr)
    for vv, p in tr:
        if vv not in idx:
            idx[vv] = len(pts); pts.append(vv)
    i += 1
# float gain / bias (for h~); reward in float
def h2(p):
    return 0.0 if p <= 0 or p >= 1 else -(p * np.log2(p) + (1 - p) * np.log2(1 - p))
Np = len(pts)
rew = np.zeros(Np)
for k, v in enumerate(pts):
    b = np.array(v) / R; u = np.array(pol[k]) / D; s = np.arange(n)
    p1 = float((b * (s + u)).sum() / (M + 1))
    c = float((b * (u * np.vectorize(h2)((s + 1) / (M + 1)) + (1 - u) * np.vectorize(h2)(s / (M + 1)))).sum())
    rew[k] = h2(p1) - c
from scipy.sparse import lil_matrix, csr_matrix, identity
from scipy.sparse.linalg import spsolve
P = lil_matrix((Np, Np))
for k, tr in enumerate(T):
    for vv, p in tr:
        P[k, idx[vv]] += float(p)
P = csr_matrix(P)
# gain via stationary distribution from start 0 (power iteration on Cesaro), then Poisson equation
A = (identity(Np) - P).tolil()
# unknowns: h (with h[0]=0) and rho -> replace column 0 by ones (rho)
A[:, 0] = np.ones((Np, 1))
sol = spsolve(csr_matrix(A), rew)
rho = sol[0]; h = sol.copy(); h[0] = 0.0
res = rew + P @ h - h
print(f"M={M} R={R} D={D} policy={mode}: points {Np}; float gain {rho:.12f}; residual span [{res.min():.12f},{res.max():.12f}]")  # nearest-ok: float search diagnostic, not a bound (cert.py prints the bound)
json.dump(dict(M=M, R=R, D=D, policy=mode, points=[list(v) for v in pts], num=pol,
               h=[float(x) for x in h], claimed_float_gain=float(rho)), open(out, 'w'))
