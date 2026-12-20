"""search side: float npz (nxt, p, h) -> integer certificate JSON with the tight rho rounded UP (12 dp).
usage: mkcert.py M in.npz out.json [QB HB]   (re-runs RVI on the quantised Q so h matches it)"""
import sys, json, time, numpy as np, qg, qcert
from fractions import Fraction as Fr
M, fin, fout = int(sys.argv[1]), sys.argv[2], sys.argv[3]
QB = int(sys.argv[4]) if len(sys.argv) > 4 else 32
HB = int(sys.argv[5]) if len(sys.argv) > 5 else 44
t0 = time.time()
d = np.load(fin)
nxt, p = d['nxt'], d['p']
pa = np.clip(np.rint(p * 2 ** QB).astype(np.int64), 1, 2 ** QB - 1)
G = qg.build(M, nxt)
h, lo, hi, pol, it = qg.rvi(G, pa / 2 ** QB, h=d['h'] if 'h' in d.files else None, tol=1e-14)
C = G['C']
hi_int = np.rint(h * 2 ** HB).astype(np.int64)
cert = dict(M=M, QB=QB, HB=HB, next=nxt.tolist(), pa=pa.tolist(),
            h=[hi_int[s * C:(s + 1) * C].tolist() for s in range(M + 1)], rho="0")
r = qcert.tight(cert)
cert["rho"] = qcert.ceil_str(r, 12)
v, info = qcert.check(cert)
info.update(float_rvi_hi=float(hi), seconds=round(time.time() - t0, 1), source=fin)  # nearest-ok: float_rvi_hi is diagnostic; rho is the outward ceil_str value
json.dump(cert, open(fout, 'w'))
json.dump(info, open(fout.replace('.json', '.info.json'), 'w'), indent=1)
print(v, json.dumps(info), flush=True)
