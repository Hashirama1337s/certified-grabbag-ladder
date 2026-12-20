"""Float Poisson-equation solver for large chains (no LU fill-in): relative value iteration on the
lazy chain P' = (I+P)/2 (aperiodic, same h). Any h is admissible for the certificates in
cert2/cert3 (they are rigorous for every h); a better h only gives a tighter certificate."""
import numpy as np
import scipy.sparse as sp

def poisson_float(rows, cols, vals, r, tol=1e-15, maxit=20000):
    n = len(r)
    P = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
    r = np.asarray(r, float)
    h = np.zeros(n); g = 0.0
    for it in range(maxit):
        v = 0.5 * r + 0.5 * h + 0.5 * (P @ h)
        d = v - h
        lo, hi = d.min(), d.max()
        h = v - v[0]
        if hi - lo < tol:
            break
    g = (lo + hi)  # r + P h - h = 2 * (v - h) in the lazy form
    print('  poisson_iter: iterations', it + 1, 'span', hi - lo, flush=True)
    return h, float(g)
