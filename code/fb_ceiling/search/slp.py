"""search side: sequential-LP polish of the test law Q on a fixed graph (no rigour needed).
Bellman dual LP:  min rho  s.t.  rho + h(s,z) - sum_y W h(s',z') >= r(s,z,x; Q)  for all s,z,x,
with r linearised in q = Q(1|z) inside a trust region.  -log q and -log(1-q) are convex, so the LP is a
relaxation; every accepted step is re-scored by exact (float) RVI.  usage: slp.py M in.npz out.npz [iters]"""
import sys, time, numpy as np, scipy.sparse as sp, qg
from scipy.optimize import linprog

LN2 = np.log(2.0)


def lp_step(G, q, tr):
    n, C, M = G['n'], G['C'], G['M']
    W, NX, c = G['W'], G['NX'], G['c']
    r = qg.rewards(G, q)                          # r[x, state]
    nv = 1 + n + C                                # rho, h, delta
    rows, cols, vals, b = [], [], [], []
    k = 0
    st = np.arange(n)
    for x in (0, 1):
        # -(rho + h - sum W h' + g*delta) <= -r   where g = (W1/q - W0/(1-q))/ln2
        g = (W[x, 1] / q[c] - W[x, 0] / (1 - q[c])) / LN2
        ri = k + st
        rows += [ri, ri]; cols += [np.zeros(n, int), 1 + st]; vals += [-np.ones(n), -np.ones(n)]
        for y in (0, 1):
            m = W[x, y] > 0
            rows.append(ri[m]); cols.append(1 + NX[x, y][m]); vals.append(W[x, y][m])
        rows.append(ri); cols.append(1 + n + c); vals.append(-g)
        b.append(-r[x])
        k += n
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(k, nv))
    obj = np.zeros(nv); obj[0] = 1.0
    bounds = [(None, None)] + [(0, 0)] + [(None, None)] * (n - 1) + [(-t, t) for t in tr]
    res = linprog(obj, A_ub=A, b_ub=np.concatenate(b), bounds=bounds, method=__import__('os').environ.get('LPM', 'highs'))
    if res.status != 0:
        return None, None
    return res.x[0], res.x[1 + n:]


def main():
    M, fin, fout = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    iters = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    d = np.load(fin)
    nxt, q = d['nxt'], d['p'].copy()
    G = qg.build(M, nxt)
    h, lo, hi, pol, it = qg.rvi(G, q, h=d['h'] if 'h' in d.files else None, tol=1e-13)
    print(f"start hard {hi:.12f}  primal {float(d['primal']):.12f}", flush=True)  # nearest-ok: diagnostic, not a certified bound
    rad = float(d['rad']) if 'rad' in d.files else 1e-3
    t0 = time.time()
    for i in range(iters):
        tr = np.minimum(rad, 0.2 * np.minimum(q, 1 - q))
        val, dl = lp_step(G, q, tr)
        if val is None:
            print("LP failed"); break
        qn = np.clip(q + dl, 1e-12, 1 - 1e-12)
        hn, lo2, hi2, pol2, it2 = qg.rvi(G, qn, h=h, tol=1e-13)
        acc = hi2 < hi
        print(f"  it {i} rad {rad:.1e} lp {val:.12f} hard {hi2:.12f} {'ACCEPT' if acc else 'reject'} t={time.time()-t0:.0f}s", flush=True)  # nearest-ok: diagnostic, not a certified bound
        if acc:
            q, h, hi = qn, hn, hi2
            rad *= 1.5
            np.savez(fout, nxt=nxt, p=q, h=h, primal=d['primal'], hi=hi, rad=rad)
        else:
            rad /= 4
        if rad < 1e-9:
            break
    np.savez(fout, nxt=nxt, p=q, h=h, primal=d['primal'], hi=hi)
    print(f"final hard {hi:.12f}")  # nearest-ok: diagnostic, not a certified bound


if __name__ == '__main__':
    main()
