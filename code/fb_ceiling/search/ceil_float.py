"""search driver: ceil_float.py M kind args...  kind = db k | bw R k npz
prints float primal and hard RVI gain (an upper estimate of the certifiable rho); saves p,h,nxt to npz."""
import sys, time, numpy as np, qg, primal, graphs
M, kind = int(sys.argv[1]), sys.argv[2]
t0 = time.time()
if kind == 'db':
    k = int(sys.argv[3]); nxt = qg.debruijn(k); tag = f"db{k}"
else:
    R, k, npz = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    nxt, nodes = graphs.belief_window(M, R, k, graphs.dp_policy(npz)); tag = f"bw{R}_{k}"
G = qg.build(M, nxt)
print(f"M={M} {tag}: nodes {G['C']} build {time.time()-t0:.1f}s", flush=True)
val, N1, D, m = primal.solve(G)
p = np.clip(np.where(D > 1e-14, N1 / np.maximum(D, 1e-300), 0.5), 1e-12, 1 - 1e-12)
h, lo, hi, pol, it = qg.rvi(G, p, tol=1e-13)
print(f"M={M} {tag}: nodes {G['C']} primal {val:.12f} rvi [{lo:.12f},{hi:.12f}] t={time.time()-t0:.1f}s", flush=True)  # nearest-ok: diagnostic, not a certified bound
np.savez(f"flt_M{M}_{tag}.npz", nxt=nxt, p=p, h=h, primal=val, hi=hi, D=D, N1=N1)
