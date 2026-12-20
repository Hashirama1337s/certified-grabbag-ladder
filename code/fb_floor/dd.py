"""dd.py - vectorised double-double numbers WITH a rigorous running error bound (fastcert).

A value is a triple (hi, lo, err) of float64 numpy arrays.  The represented real is hi + lo (an exact real sum of
two floats) and the guarantee carried along is

        | true_value - (hi + lo) |  <=  err            (err is a float, already rounded upward).

Only three facts about IEEE-754 binary64 with round-to-nearest are used (numpy +, -, *, / are single correctly
rounded ufuncs; no FMA contraction, no x87 extended precision on x86-64):
  F1  TwoSum (Knuth) is error-free for finite inputs: a + b = s + e exactly.
  F2  Dekker's TwoProd with Veltkamp splitting (C = 2^27 + 1) is error-free when nothing overflows and the
      product is far from underflow (we demand |a*b| >= 2^-600 or a*b == 0, else we charge the whole magnitude).
  F3  a single rounded op z = fl(x op y) satisfies |z - (x op y)| <= u*|z| + eta_sub with u = 2^-53 and
      eta_sub <= 2^-1075 (subnormal granularity; additions are exact there).
Every rounded op is charged u*|result| (2^-53 * |z|), plus a flat ETA = 2^-1000 per dd operation (covers F3's
subnormal term for any handful of ops).  Error sums are formed from non-negative terms and then multiplied by
UP = 1 + 2^-40 (covers the at-most-a-few relative-u roundings made while adding the bound itself).
Non-finite intermediates (overflow) propagate to a non-finite result, which callers treat as "no bound".
"""
import numpy as np
from fractions import Fraction as Fr

U = 2.0 ** -53
UP = 1.0 + 2.0 ** -40
ETA = 2.0 ** -1000
TINY = 2.0 ** -600
SPLIT = 134217729.0  # 2^27 + 1


def _up(x):
    return x * UP + ETA


def two_sum(a, b):
    s = a + b
    bb = s - a
    e = (a - (s - bb)) + (b - bb)
    return s, e


def _split(a):
    c = SPLIT * a
    ah = c - (c - a)
    return ah, a - ah


def two_prod(a, b):
    p = a * b
    ah, al = _split(a)
    bh, bl = _split(b)
    e = ((ah * bh - p) + ah * bl + al * bh) + al * bl
    return p, e


def const(q, extra=Fr(0)):
    """dd scalar from an exact rational q (Fraction) with an extra exact error radius `extra` (Fraction)."""
    q = Fr(q)
    hi = float(q)                    # CPython int/int true division: correctly rounded
    lo = float(q - Fr(hi))
    r = abs(q - Fr(hi) - Fr(lo)) + Fr(extra)
    e = float(r)
    if Fr(e) < r:
        e = float(np.nextafter(e, np.inf))
    return (np.float64(hi), np.float64(lo), np.float64(e))


def exact(x):
    """dd from float64 array known to be exact."""
    x = np.asarray(x, np.float64)
    return (x, np.zeros_like(x), np.zeros_like(x))


def neg(A):
    return (-A[0], -A[1], A[2])


def add(A, B):
    ah, al, ea = A
    bh, bl, eb = B
    s, e1 = two_sum(ah, bh)
    t, e2 = two_sum(al, bl)
    c = e1 + t
    c2 = c + e2
    hi, lo = two_sum(s, c2)
    err = _up(ea + eb + U * (np.abs(c) + np.abs(c2)))
    return hi, lo, err


def sub(A, B):
    return add(A, neg(B))


def mul(A, B):
    ah, al, ea = A
    bh, bl, eb = B
    p, e = two_prod(ah, bh)
    x1 = ah * bl
    x2 = al * bh
    x3 = x1 + x2
    x4 = e + x3
    hi, lo = two_sum(p, x4)
    aa = np.abs(ah) + np.abs(al)
    bb = np.abs(bh) + np.abs(bl)
    rnd = U * (np.abs(x1) + np.abs(x2) + np.abs(x3) + np.abs(x4)) + np.abs(al) * np.abs(bl) * UP
    err = rnd + aa * eb + bb * ea + ea * eb
    tiny = (np.abs(ah) * np.abs(bh) < TINY) & (ah != 0) & (bh != 0)
    if np.any(tiny):   # Dekker exactness not guaranteed: charge the whole magnitude (all < 2^-590 here)
        err = err + np.where(tiny, 4.0 * (aa + ea) * (bb + eb), 0.0)
    return hi, lo, _up(err)


def div_exact(A, c):
    """A / c with c an exact positive float64 (scalar or array)."""
    ah, al, ea = A
    q1 = ah / c
    P, Pe = two_prod(q1, c)
    d1 = ah - P
    d2 = d1 - Pe
    d3 = d2 + al
    q2 = d3 / c
    hi, lo = two_sum(q1, q2)
    err = ea / c + U * (np.abs(d1) + np.abs(d2) + np.abs(d3)) / c + U * np.abs(q2)
    tiny = (np.abs(q1) * c < TINY) & (q1 != 0)
    if np.any(tiny):
        err = err + np.where(tiny, 4.0 * (np.abs(ah) + np.abs(al) + ea) / c, 0.0)
    return hi, lo, _up(err)


def scale2(A, k):
    """exact multiplication by 2**k (k integer array >= 0, values far from overflow)."""
    return np.ldexp(A[0], k), np.ldexp(A[1], k), _up(np.ldexp(A[2], k))


def take(A, idx):
    return tuple(np.asarray(x)[idx] for x in A)


def where(m, A, B):
    return tuple(np.where(m, a, b) for a, b in zip(A, B))


def lower_rel(A, ref):
    """float64 array L with L <= true - ref for every element (ref: exact float scalar)."""
    hi, lo, err = A
    a, b = two_sum(hi, -ref)            # hi - ref = a + b exactly
    t1 = b + lo
    t2 = t1 - err
    L = a + t2
    margin = (np.abs(t1) + np.abs(t2) + np.abs(L)) * (2.0 ** -51) + ETA
    return np.nextafter(L - margin, -np.inf)


def upper_rel(A, ref):
    hi, lo, err = A
    a, b = two_sum(hi, -ref)
    t1 = b + lo
    t2 = t1 + err
    Uu = a + t2
    margin = (np.abs(t1) + np.abs(t2) + np.abs(Uu)) * (2.0 ** -51) + ETA
    return np.nextafter(Uu + margin, np.inf)


# ---------------- natural log of a dd x in (0, 1] ----------------
K_SERIES = 13            # ln(1+t) = sum_{k=1}^{13} (-1)^(k+1) t^k / k  + rem,  |t| <= 2^-8
T_MAX = 2.0 ** -8
REM = 2.0 ** -115        # >= T_MAX^14 / (14 (1 - T_MAX)) = 2^-112 / 13.945...  (checked in selftest)
_COEF = None
_LTAB = None
_LN2 = None


def set_tables(ln_table, ln2):
    """ln_table: list of 257 dd scalars ln(1 + j/256); ln2: dd scalar.  Built from arb balls by the caller."""
    global _COEF, _LTAB, _LN2
    _COEF = [const(Fr((-1) ** (k + 1), k)) for k in range(1, K_SERIES + 1)]
    _LTAB = tuple(np.array([t[i] for t in ln_table], np.float64) for i in range(3))
    _LN2 = ln2


def ln(X):
    """rigorous dd ln of X (all elements of X in [2^-62, 1]).  Returns (dd, bad) where bad flags elements whose
    reduction left |t| > 2^-8 (then the bound is not claimed; caller must route them to the exact path)."""
    xh = X[0]
    mant, e = np.frexp(xh)                      # xh = mant * 2^e, mant in [0.5, 1)
    j = np.rint((2.0 * mant - 1.0) * 256.0).astype(np.int64)
    j = np.clip(j, 0, 256)
    # x / a with a = 2^(e-1) * (256 + j) / 256  ->  t = (x * 2^(9-e) - (256 + j)) / (256 + j)
    k = (9 - e).astype(np.int64)
    Y = scale2(X, k)
    cj = (256 + j).astype(np.float64)
    Z = add(Y, exact(-cj))
    T = div_exact(Z, cj)
    tb = np.abs(T[0]) + np.abs(T[1]) + T[2]
    bad = ~(tb <= T_MAX)
    th = np.where(bad, 0.0, T[0]); tl = np.where(bad, 0.0, T[1]); te = np.where(bad, 0.0, T[2])
    T = (th, tl, te)
    P = tuple(np.broadcast_to(c, th.shape).copy() for c in _COEF[-1])
    for c in reversed(_COEF[:-1]):
        P = add(mul(P, T), tuple(np.broadcast_to(x, th.shape) for x in c))
    L1 = mul(P, T)
    L1 = (L1[0], L1[1], _up(L1[2] + REM))
    em1 = (e - 1).astype(np.float64)
    LA = add(mul(exact(em1), tuple(np.broadcast_to(x, th.shape) for x in _LN2)),
             tuple(a[j] for a in _LTAB))
    return add(LA, L1), bad
