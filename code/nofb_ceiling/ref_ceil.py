"""Referee's independent checker for collapsed feedforward certificates, grabbag K=2, any M.
Formulation differs from exact_probe.py / verify_collapsed.py:
  - kernel from the closed formula W(y|z,x) = (z_y + [x=y])/(M+1), z = #colour-1 balls (no ball enumeration);
  - g by forward propagation of the exact joint law of (Z, output window) (no path list, no operator recursion);
  - D(W||T) enclosed as a whole arb ball; residuals are arb balls; rho_up = max of exact upper endpoints.
usage: ref_ceil.py cert.json [M]   (format auto: probecert T1_num/h by z*2^k+w, or published T0_num/h by s*2^k+w)
"""
import sys, json
from fractions import Fraction as Fr
from flint import arb, fmpq, ctx
ctx.prec = 256
try:
    ctx.cap = 64
except Exception:
    pass

C = json.load(open(sys.argv[1]))
k = int(C["k"]); nq = 2 ** k
if "T1_num" in C:
    M = int(C["M"]); den = int(C["T_den"])
    T = [(Fr(den - v, den), Fr(v, den)) for v in C["T1_num"]]
else:
    M = int(sys.argv[2]) if len(sys.argv) > 2 else 1; den = int(C["T_den"])
    T = [(Fr(v, den), Fr(den - v, den)) for v in C["T0_num"]]
assert all(0 < t[0] < 1 and 0 < t[1] < 1 for t in T)
hden = int(C["h_den"]); h = [Fr(int(v), hden) for v in C["h_num"]]
assert len(h) == (M + 1) * nq and len(T) == nq


def W(z, x):
    """dict y -> (prob, z_next)"""
    out = {}
    for y in (0, 1):
        zy = z if y == 1 else M - z
        p = Fr(zy + (1 if x == y else 0), M + 1)
        if p > 0:
            out[y] = (p, z + x - y)
    return out


def q2(a):
    return arb(fmpq(a.numerator, a.denominator))


ln2 = arb(2).log()
Dball = {}
for z in range(M + 1):
    for a in (0, 1):
        for q in range(nq):
            s = arb(0)
            for y, (p, _) in W(z, a).items():
                s += q2(p) * (q2(p).log() - q2(T[q][y]).log())
            Dball[(z, a, q)] = s / ln2


def G(z, xs, a):
    dist = {(z, 0): Fr(1)}
    for x in xs:
        nd = {}
        for (zz, q), p in dist.items():
            for y, (py, zn) in W(zz, x).items():
                key = (zn, ((q << 1) | y) & (nq - 1))
                nd[key] = nd.get(key, 0) + p * py
        dist = nd
    s = arb(0)
    for (zz, q), p in dist.items():
        s += q2(p) * Dball[(zz, a, q)]
    return s


def exact_up(b):
    m, e = b.upper().man_exp(); m, e = int(m), int(e)
    return Fr(m * 2 ** e) if e >= 0 else Fr(m, 2 ** (-e))


best = None; arg = None; maxrad = 0
for z in range(M + 1):
    for w in range(nq):
        xs = [(w >> (k - 1 - i)) & 1 for i in range(k)]
        for a in (0, 1):
            nxt = ((w << 1) | a) & (nq - 1)
            Ph = sum(p * h[zn * nq + nxt] for y, (p, zn) in W(z, xs[0]).items())
            res = G(z, xs, a) + q2(Ph - h[z * nq + w])
            maxrad = max(maxrad, float(res.rad()))
            u = exact_up(res)
            if best is None or u > best:
                best, arg = u, (z, format(w, f"0{k}b"), a)
dec = -((-best.numerator * 10 ** 15) // best.denominator)
print(f"{sys.argv[1]}: M={M} k={k} rho_up(ref, rounded up 15dp) = 0.{dec:015d}  argmax={arg}  max ball rad {maxrad:.1e}")
print(f"  span h = {float(max(h) - min(h)):.6f}")
