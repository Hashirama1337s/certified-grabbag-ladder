"""reh.py - SEARCH side: recompute the bias hint h of ANY cert.py scheme (points and num unchanged) by a float
Poisson solve on the scheme's own exact-integer chain (sc1gen.successors), and write a new scheme file.
cert.py accepts any finite h; a better h only tightens the Poisson minimum toward the chain's gain.
Why: rsdp/rsdp2 exact_scheme() gives h = 0 to points of the exact closure that its float store did not contain
(rsdp2.py:279-282, hmap.get(p, 0.0)), which can wreck the certificate (dev: M=10 R=10, float gain 0.1953 but
certified 0.0190 before re-h).
usage: reh.py in_scheme.json out_scheme.json
"""
import sys, json, time
import numpy as np
import scipy.sparse as sp
sys.path.insert(0, '<LAB>/ladder/sc1')
from sc1gen import successors, h2, poisson


def main():
    src, dst = sys.argv[1], sys.argv[2]
    t0 = time.time()
    d = json.load(open(src))
    M, R, D = d['M'], d['R'], d['D']; S = M + 1; Q = R * D * (M + 1)
    P = np.array(d['points'], np.int64); N = np.array(d['num'], np.int64); n = len(P)
    W1 = R + 1
    pw = np.array([W1 ** (M - 1 - k) for k in range(M)], np.int64)
    keys = np.cumsum(P, 1)[:, :-1] @ pw
    o = np.argsort(keys, kind='stable'); sk = keys[o]
    rows, cols, vals = [], [], []
    T1 = np.zeros(n, np.int64)
    CH = 200000
    for i0 in range(0, n, CH):
        Pi, Ni = P[i0:i0 + CH], N[i0:i0 + CH]
        succ, t1 = successors(Pi, Ni, M, R, D); T1[i0:i0 + CH] = t1
        for V, W in succ:
            m = W > 0
            k = V[m] @ pw
            j = np.minimum(np.searchsorted(sk, k), n - 1)
            hit = sk[j] == k
            if not np.all(hit):
                sys.exit('scheme not closed: a successor vertex is not listed (cert.py would REJECT)')
            rows.append(np.broadcast_to(np.arange(i0, i0 + len(Pi))[:, None], W.shape)[m]); cols.append(o[j]); vals.append(W[m] / Q)
    Pm = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    b = P / R; u = N / D; s = np.arange(S)
    r = h2(T1 / Q) - (b * (u * h2((s + 1) / (M + 1))[None, :] + (1 - u) * h2(s / (M + 1))[None, :])).sum(1)
    # the reference point (h = 0) must be recurrent-reachable; use the delta_0 point if listed first, else index 0
    g, h, lo, hi = poisson(Pm, r)
    print(f'reh: M={M} R={R} points {n} float gain {g:.12f} resid min {lo:.12f} max {hi:.12f} span {hi - lo:.3e} bicgstab_info {getattr(poisson, "last_info", None)} t={time.time() - t0:.1f}s', flush=True)  # nearest-ok: float diagnostic
    old_h = d.get('h')
    d['h'] = [float(x) for x in h]
    d['h_source'] = 'reh.py float Poisson on the exact chain'
    json.dump(d, open(dst, 'w'))
    if old_h is not None:
        print(f'reh: replaced h (old h had {sum(1 for x in old_h if x == 0.0)} exact zeros)', flush=True)


if __name__ == '__main__':
    main()
