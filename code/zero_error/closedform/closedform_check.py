"""Finite exact checks for PROOF-CLOSEDFORM.md (2026-12-20). Exact Python ints / Fractions only.

Part 0  controls: nstar() against the Lean tables (nstar.py CONTROLS), and a negative control for the
        lock-in certificate (a sequence with a decreasing increment must be rejected).
Part A  lock-in certificates (Lemma L2 + Theorem L3 of the proof): for M = 1..14 find the first U0 >= M+3
        with d(U0-M-2) <= ... <= d(U0-1); then the balanced recurrence holds for all u >= U0-2 by the
        theorem; the gap below U0-2 is checked directly, giving the exact first u of lock-in.
Part B  M = 5 and M = 6 statements (start u, last failure, M = 6 period-4 forms with exact starts).
Part C  M = 4: base cases T = 3..8; the twelve affine identities of the induction step, checked as exact
        affine functions of q = 2^k (coefficients in Fractions); direct cross-check to T = TMAX.
"""
from fractions import Fraction as F
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nstar import nstar, CONTROLS

TMAX = 3000

def d_seq(N):
    return [None] + [N[i] - N[i-1] for i in range(1, len(N))]

def bal(M, N, u):
    S = M + 2; a0 = S // 2; b0 = S - a0
    return N[u-a0] + N[u-b0]

def first_U0(M, d, Ulim):
    """first U0 >= M+3 with d nondecreasing on [U0-M-2, U0-1]; None if none <= Ulim."""
    for U0 in range(M + 3, Ulim + 1):
        w = d[U0-M-2:U0]
        if all(w[i] <= w[i+1] for i in range(len(w)-1)):
            return U0
    return None

def lockin(M, Ulim=TMAX):
    N = nstar(M, Ulim); d = d_seq(N)
    U0 = first_U0(M, d, Ulim)
    if U0 is None:
        return None
    # direct check below U0-2: last u in [M+1, U0-3] where balanced is NOT a minimiser
    fails = [u for u in range(M+1, U0-2) if bal(M, N, u) != N[u]]
    start = (max(fails) + 1) if fails else M + 1
    # control: theorem's conclusion checked directly to Ulim (must hold; not part of the proof)
    ctrl = all(bal(M, N, u) == N[u] for u in range(U0-2, Ulim+1))
    ctrl_d = all(d[i] <= d[i+1] for i in range(U0-M-2, Ulim))
    return dict(U0=U0, window=(U0-M-2, U0-1), d_window=d[U0-M-2:U0], start=start,
                last_fail=(max(fails) if fails else None), ctrl=ctrl and ctrl_d)

def part0():
    for M, L in CONTROLS.items():
        assert nstar(M, len(L)-1) == L, M
    print("P0 Lean-table controls M=1..6: PASS")
    # negative control: a fake increment list with a dip inside every window must give no U0
    fake = [None] + [1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2]
    assert first_U0(3, fake, len(fake)-1) is None
    fake2 = [None] + [0, 0, 1, 1, 1, 2, 2]  # monotone: U0 = M+3 = 6 must be found
    assert first_U0(3, fake2, len(fake2)-1) == 6
    print("P0 negative/positive controls of the window test: PASS")

def partA():
    print("\nPart A: lock-in certificates (exact, window test to u=%d)" % TMAX)
    print(" M  a0 b0   U0  window[d]        d on window                   last balanced failure  lock-in from u  control(to %d)" % TMAX)
    res = {}
    for M in range(1, 15):
        S = M + 2; a0 = S // 2; b0 = S - a0
        r = lockin(M)
        res[M] = r
        if r is None:
            print(f"{M:2d}  {a0:2d} {b0:2d}  none  (no nondecreasing window of length M+2 up to u={TMAX})")
        else:
            print(f"{M:2d}  {a0:2d} {b0:2d} {r['U0']:4d}  {str(r['window']):14s} {str(r['d_window']):30s}"
                  f" {str(r['last_fail']):>8s}  {r['start']:12d}   {r['ctrl']}")
    return res

def partB(res):
    print("\nPart B")
    N5 = nstar(5, 60)
    r5 = res[5]
    print(f"M=5: U0={r5['U0']}, theorem gives N(u)=N(u-3)+N(u-4) for u>={r5['U0']-2}; "
          f"direct check covers u<{r5['U0']-2}; lock-in from u={r5['start']}; "
          f"u=10: N={N5[10]}, N(7)+N(6)={N5[7]+N5[6]}")
    assert r5['start'] == 11 and r5['last_fail'] == 10
    N6 = nstar(6, 200)
    r6 = res[6]
    print(f"M=6: U0={r6['U0']}, theorem gives N(u)=2N(u-4) for u>={r6['U0']-2}; lock-in from u={r6['start']}, "
          f"last failure u={r6['last_fail']}: N={N6[r6['last_fail']]}, 2N(u-4)={2*N6[r6['last_fail']-4]}")
    assert r6['start'] == 18
    # period-4 forms: N(4k+r) = c_r * 2^(k - e_r) as exact rationals
    forms = {0: (F(3), 3), 1: (F(7), 4), 2: (F(1), 1), 3: (F(5), 3)}
    for rr, (c, e) in forms.items():
        def Fm(u): k = (u - rr) // 4; return c * F(2) ** (k - e)
        us = [u for u in range(0, 201) if u % 4 == rr]
        ok = [u for u in us if Fm(u) == N6[u]]
        # earliest u0 such that the form holds for all u >= u0 in the class (checked to 200)
        u0 = None
        for u in reversed(us):
            if Fm(u) == N6[u]: u0 = u
            else: break
        held_before = sorted(set(ok) - set(x for x in us if x >= u0))
        print(f"   class u = 4k+{rr}: N = {c}*2^(k-{e}); holds for every u >= {u0} in class "
              f"(to 200); also holds at isolated earlier u: {held_before}; first failure below: "
              f"{max([u for u in us if u < u0]) if u0 > rr else None}")

def partC():
    print("\nPart C: M = 4")
    N = nstar(4, TMAX)
    def cdiv(a, b): return -((-a) // b)
    def A(k): return cdiv(5 * 2**k, 12)
    def B(k): return 2**(k-1)
    def C(k): return cdiv(2**(k+1), 3)
    def form(T):
        k, r = divmod(T, 3)
        return (A, B, C)[r](k)
    base = [(T, N[T], form(T)) for T in range(3, 9)]
    print("C1 base T=3..8 (T, N*, closed form):", base)
    assert all(x == y for _, x, y in base)
    # parity forms used in the proof, as exact affine functions of q = 2^k: value = alpha*q + beta
    # valid for: A: j>=2 ; B: j>=1 ; C: j>=1
    def Aaff(j):  # in terms of 2^j
        return (F(5, 12), F(4, 12)) if j % 2 == 0 else (F(5, 12), F(8, 12))
    def Baff(j): return (F(1, 2), F(0))
    def Caff(j): return (F(2, 3), F(1, 3)) if j % 2 == 0 else (F(2, 3), F(2, 3))
    # check the parity forms equal the ceilings for j up to 60
    for j in range(2, 61):
        a, b = Aaff(j); assert a * 2**j + b == A(j)
    for j in range(1, 61):
        a, b = Caff(j); assert a * 2**j + b == C(j)
        a, b = Baff(j); assert a * 2**j + b == B(j)
    print("C2 parity forms of the ceilings: A(j) j=2..60, B(j), C(j) j=1..60 exact: PASS")
    # shift: value at index k-s, as affine function of q = 2^k
    def at(fn, k, s):
        a, b = fn(k - s); return (a / 2**s, b)
    def add(x, y): return (x[0] + y[0], x[1] + y[1])
    def dbl(x): return (2 * x[0], 2 * x[1])
    # candidates for each residue r and parity of k (k = 4 or 3 is enough to fix parity; coefficients
    # do not depend on k beyond parity)
    print("C3 induction step, T = 3k + r, k >= 3; candidates s1 = N(T-1)+N(T-5), s2 = N(T-2)+N(T-4), "
          "s3 = 2N(T-3), in units of 1/48: (coef of q, const), q = 2^k")
    table = []
    for r in range(3):
        for kpar, k in (("even", 4), ("odd", 3)):
            if r == 0:
                s1 = add(at(Caff, k, 1), at(Baff, k, 2)); s2 = add(at(Baff, k, 1), at(Caff, k, 2))
                s3 = dbl(at(Aaff, k, 1)); tgt = at(Aaff, k, 0)
            elif r == 1:
                s1 = add(at(Aaff, k, 0), at(Caff, k, 2)); s2 = add(at(Caff, k, 1), at(Aaff, k, 1))
                s3 = dbl(at(Baff, k, 1)); tgt = at(Baff, k, 0)
            else:
                s1 = add(at(Baff, k, 0), at(Aaff, k, 1)); s2 = add(at(Aaff, k, 0), at(Baff, k, 1))
                s3 = dbl(at(Caff, k, 1)); tgt = at(Caff, k, 0)
            def u48(x): return (x[0] * 48, x[1] * 48)
            diffs = [(s[0] - tgt[0], s[1] - tgt[1]) for s in (s1, s2, s3)]
            # each difference is affine in q: c*q + e; need >= 0 for all q >= 8 (k >= 3), and = 0 for some split
            nonneg = all(c > 0 or (c == 0 and e >= 0) for c, e in diffs) and \
                     all(c * 8 + e >= 0 for c, e in diffs)
            zero = [i + 1 for i, (c, e) in enumerate(diffs) if c == 0 and e == 0]
            tie8 = [i + 1 for i, (c, e) in enumerate(diffs) if c * 8 + e == 0 and not (c == 0 and e == 0)]
            line = (f"   r={r} k {kpar:4s}: target {u48(tgt)}  s1 {u48(s1)}  s2 {u48(s2)}  s3 {u48(s3)}"
                    f"  -> min attained by s{zero} for all k>=3; extra tie at q=8 (k=3) by s{tie8}; all diffs>=0: {nonneg}")
            print(line)
            assert nonneg and zero
            table.append((r, kpar, zero, tie8))
    # direct cross-check to TMAX: closed forms and the attainer sets
    bad = [T for T in range(3, TMAX + 1) if N[T] != form(T)]
    print(f"C4 closed forms vs recursion, T=3..{TMAX}: mismatches {bad[:5]} (count {len(bad)})")
    assert not bad
    att_bad = []
    expect = {(r, p): (z, t) for r, p, z, t in table}
    for T in range(9, TMAX + 1):
        k, r = divmod(T, 3)
        cands = [N[T-1] + N[T-5], N[T-2] + N[T-4], 2 * N[T-3]]
        attain = [i + 1 for i, v in enumerate(cands) if v == N[T]]
        z, t = expect[(r, "even" if k % 2 == 0 else "odd")]
        want = sorted(z + (t if k == 3 else []))
        if attain != want: att_bad.append((T, attain, want))
    print(f"C5 attainer sets vs proof's table, T=9..{TMAX}: mismatches {att_bad[:5]} (count {len(att_bad)})")
    assert not att_bad

if __name__ == "__main__":
    part0()
    res = partA()
    partB(res)
    partC()
    print("\nALL CHECKS PASS")
