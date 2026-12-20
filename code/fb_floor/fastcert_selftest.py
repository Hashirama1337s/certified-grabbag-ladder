"""selftest.py - positive controls for dd.py (every claimed enclosure is checked against exact Fractions / arb).
usage: selftest.py [n=20000]    exit 0 = all checks pass, exit 1 = a violation (printed)."""
import sys, os
from fractions import Fraction as Fr
import numpy as np
import flint

if not __debug__:
    sys.exit('refuses -O')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dd
import fastcert as fc

flint.ctx.prec = 300
n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
rng = np.random.default_rng(7)
fails = []


def F(x):
    return Fr(float(x))


def val(D, i):
    return F(D[0][i]) + F(D[1][i]), F(D[2][i])


def check(name, D, exact_list):
    worst = 0.0; slack = None
    for i, ex in enumerate(exact_list):
        v, e = val(D, i)
        if not (abs(ex - v) <= e):
            fails.append((name, i, float(ex), float(v), float(e)))
        else:
            if e > 0:
                r = float(abs(ex - v) / e)
                worst = max(worst, r)
    print(f'{name}: {len(exact_list)} cases, max |err|/bound = {worst:.3g}')


# 1. error-free transformations
a = rng.standard_normal(n) * np.exp2(rng.integers(-300, 300, n)); b = rng.standard_normal(n) * np.exp2(rng.integers(-300, 300, n))
s, e = dd.two_sum(a, b)
bad = sum(F(s[i]) + F(e[i]) != F(a[i]) + F(b[i]) for i in range(n))
print('two_sum exact failures:', bad); bad and fails.append(('two_sum', bad))
a2 = rng.standard_normal(n) * np.exp2(rng.integers(-200, 200, n)); b2 = rng.standard_normal(n) * np.exp2(rng.integers(-200, 200, n))
p, e = dd.two_prod(a2, b2)
bad = sum(F(p[i]) + F(e[i]) != F(a2[i]) * F(b2[i]) for i in range(n))
print('two_prod exact failures (|ab| >= 2^-400):', bad); bad and fails.append(('two_prod', bad))

# 2. dd op chains with input errors
def rnd_dd(k, scale=1.0):
    hi = rng.standard_normal(k) * scale
    lo = hi * rng.standard_normal(k) * 2.0 ** -60
    hi, lo = dd.two_sum(hi, lo)
    er = np.abs(hi) * rng.random(k) * 2.0 ** -100
    return (hi, lo, er)

k = 4000
X = rnd_dd(k); Y = rnd_dd(k, 1e3); Z = rnd_dd(k, 1e-5)
# the 'true' values: perturb represented values by a random fraction of err (inside the claimed ball)
def truth(D):
    out = []
    for i in range(len(D[0])):
        t = Fr(int(rng.integers(-1000, 1001)), 1000)
        out.append(F(D[0][i]) + F(D[1][i]) + t * F(D[2][i]))
    return out
tx, ty, tz = truth(X), truth(Y), truth(Z)
R1 = dd.add(dd.mul(X, Y), Z)
check('add(mul(X,Y),Z)', R1, [tx[i] * ty[i] + tz[i] for i in range(k)])
c = np.float64(3.0 * 1073741824 * 10)
R2 = dd.div_exact(dd.sub(R1, X), c)
check('div(sub(.,X), Q)', R2, [(tx[i] * ty[i] + tz[i] - tx[i]) / Fr(c) for i in range(k)])
R3 = dd.mul(R2, R2)
check('mul(R2,R2)', R3, [((tx[i] * ty[i] + tz[i] - tx[i]) / Fr(c)) ** 2 for i in range(k)])

# 3. REM constant
T = Fr(1, 256)
rem_true = T ** 14 / (14 * (1 - T))
print('REM >= T_MAX^14/(14(1-T_MAX)):', Fr(dd.REM) >= rem_true); (Fr(dd.REM) >= rem_true) or fails.append(('REM',))

# 4. ln and H2 against 300-bit arb
fc.flint.ctx.prec = 160
class C: pass
cc = C(); cc.M = 7; cc.n = 8
fc.tables(cc)
flint.ctx.prec = 300
for Q in [24 * 1073741824 * 8, 16 * 1073741824 * 10, 2 ** 52 - 1, 1000, 7]:
    m = np.unique(np.concatenate([rng.integers(1, Q, 3000), np.array([1, 2, Q - 1, Q - 2, Q // 2, Q // 3]).clip(1, Q - 1)]))
    xd = dd.div_exact(dd.exact(m.astype(float)), float(Q))
    L, badl = dd.ln(xd)
    if badl.any():
        fails.append(('ln reduction bad', Q, int(badl.sum())))
    worst = 0.0
    for i in range(len(m)):
        ar = flint.arb(flint.fmpq(int(m[i]), Q)).log()
        mid = fc._fr(ar.mid().man_exp()); rad = fc._fr(ar.rad().man_exp())
        v, e = val(L, i)
        if not (abs(mid - v) <= e - rad):
            fails.append(('ln', Q, int(m[i]), float(mid - v), float(e)))
        elif e > 0:
            worst = max(worst, float(abs(mid - v) / e))
    print(f'ln(m/Q) Q={Q}: {len(m)} cases, max |err|/bound = {worst:.3g}, max bound = {float(L[2].max()):.3g}')

# 5. directed float conversion
Dz = rnd_dd(k)
ref = float(Dz[0][0])
lo = dd.lower_rel(Dz, ref); hi = dd.upper_rel(Dz, ref)
badc = 0
for i in range(k):
    v, e = val(Dz, i)
    if not (Fr(ref) + F(lo[i]) <= v - e and v + e <= Fr(ref) + F(hi[i])):
        badc += 1
print('lower_rel/upper_rel directed failures:', badc); badc and fails.append(('directed', badc))

if fails:
    print('FAIL', fails[:10]); sys.exit(1)
print('SELFTEST PASS')
