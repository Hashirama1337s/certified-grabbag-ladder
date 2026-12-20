# PROOF-CLOSEDFORM: lock-in lemma and the closed forms of N* for M = 4, 5, 6 (proof seat, 2026-12-20)

**Referee 2026-12-20: fixes applied** (referee/REFEREE-CLOSEDFORM-SLOT-2026-12-20.md: mathematics CORRECT, no blockers; L2 a0 <= M+1 clause, remark 1 reworded with counterexample, M5 failure wording, B(2) in Sec. 5 item 3, growth sentence corrected, REPORT defect renamed D).

Status: **PROVED (refereed 2026-12-20, CORRECT).** Hand proof plus finite exact checks. Every step that rests on a computation is
marked **[COMP]**; all such steps are exact integer or exact-rational checks in `closedform_check.py` (output
`closedform_check.out`, run under memcap, exit 0). No floating point is used anywhere in this file's claims.

Object. For an integer M >= 1 put S = M + 2. The recursion (zeroerror/lean/NstarRecursion.lean, `IsNstar`, `Nstar`):

    N(u) = 1                                         for 0 <= u <= M,
    N(u) = min over a in {1, ..., M+1} of  N(u-a) + N(u-(S-a))   for u >= M+1.

Write N for N* throughout. This file is about the recursion value only; its link to the game value is Theorem A
(separate, refereed). Split (a, b) means a + b = S, a, b >= 1; (a, b) and (b, a) give the same sum, so it is enough to
look at a <= b. The **balanced split** is a0 = floor(S/2), b0 = S - a0 (so a0 <= b0, b0 - a0 in {0, 1}, and
1 <= a0, b0 <= M + 1). Put bal(u) := N(u-a0) + N(u-b0) and d(u) := N(u) - N(u-1) for u >= 1.

Source check (AYZ 1990, pp. 60-61, images opened): AYZ's (3.11)-(3.12) is the same minimisation with
l0 + l1 <= beta + 1, i.e. our S = beta + 1, beta = M + 1, but with base C(0, beta) = 1 (ours: N = 1 on [0, M]). They
prove only the growth rate (Prop. 3: log lambda* = 2/(beta+1) for odd beta) and say an exact formula "seems to be
somewhat tricky for even beta". Nothing below is in AYZ; Hollmann-Vanroose 1995 is unread (see the gate).

---

## 1. The Lock-in Lemma

### L1 (exchange identity; exact, no hypothesis)

For u >= M + 1 and a split (a, b) with a <= b, put j = a0 - a = b - b0 >= 0. Then

    [N(u-a) + N(u-b)] - bal(u) = sum_{i=1..j} d(u - a0 + i)  -  sum_{i=1..j} d(u - b + i).      (1)

Proof. N(u-a) - N(u-a0) telescopes over the j increments d(u-a0+1), ..., d(u-a). N(u-b0) - N(u-b) telescopes over
the j increments d(u-b+1), ..., d(u-b0). Subtract. (a <= b and a + b = a0 + b0 give a <= a0 and b >= b0, and the
two differences are a0 - a and b - b0, which are equal.) All indices are >= 1 because u - b >= u - (M+1) >= 0. QED

In words: the balanced split is a minimiser at u **iff** for every j the j increments just above u - a0 sum to at least
the j increments ending at u - b0. (The review's sketch says exactly this; it is correct.)

### L2 (one window gives one minimiser)

If u >= M + 1 and d is nondecreasing on [u - M, u - 1], then N(u) = bal(u).

Proof. Take any split with a <= b and j >= 1 in (1). The "up" indices lie in [u - a0 + 1, u - a] with a >= 1, so in
[u - a0 + 1, u - 1]; its lower end u - a0 + 1 is >= u - M because a0 <= M + 1. The "down" indices lie in [u - b + 1, u - b0] with b <= M + 1, so in [u - M, u - b0]. Since
b0 >= a0, every down index is <= u - b0 < u - a0 + 1 <= every up index. Both sets lie in [u - M, u - 1], where d is
nondecreasing, so each up term is >= each down term. Pair them off: (1) is >= 0. So bal(u) <= every split's sum, and
bal(u) is itself a split's sum. Hence N(u) = bal(u). QED

### L3 (Lock-in Lemma, exact hypotheses)

**Theorem.** Let U0 >= M + 3 and suppose d(U0 - M - 2) <= d(U0 - M - 1) <= ... <= d(U0 - 1) (a window of M + 2
consecutive increments). Then
(i) N(u) = N(u - a0) + N(u - b0) for every u >= U0 - 2, and
(ii) d is nondecreasing on [U0 - M - 2, infinity).

Proof. Induction on u >= U0 of the statement
Q(u): d is nondecreasing on [U0 - M - 2, u - 1], and N(u-1) = bal(u-1), N(u-2) = bal(u-2).

Base u = U0. The first clause is the hypothesis. U0 - 1 and U0 - 2 are >= M + 1, and their L2 windows
[U0 - 1 - M, U0 - 2] and [U0 - 2 - M, U0 - 3] lie inside the hypothesis window, so L2 gives both equalities.

Step. Assume Q(u), u >= U0.
- L2 at u: the window [u - M, u - 1] lies in [U0 - M - 2, u - 1] (as u >= U0), so N(u) = bal(u).
- Increments. From N(u) = bal(u) and N(u-1) = bal(u-1):
  d(u) = d(u - a0) + d(u - b0). From N(u-1) = bal(u-1) and N(u-2) = bal(u-2): d(u-1) = d(u-1-a0) + d(u-1-b0).
- So d(u) - d(u-1) = [d(u-a0) - d(u-a0-1)] + [d(u-b0) - d(u-b0-1)]. All four indices lie in
  [u - b0 - 1, u - a0] ⊆ [u - M - 2, u - 1] ⊆ [U0 - M - 2, u - 1] (using 1 <= a0 and b0 <= M + 1), where d is
  nondecreasing. So both brackets are >= 0 and d(u) >= d(u-1).
- Hence d is nondecreasing on [U0 - M - 2, u], and N(u) = bal(u), N(u-1) = bal(u-1): this is Q(u+1).
(i) and (ii) follow (u = U0 - 2, U0 - 1 come from the base). QED

**What was wrong or loose in the review's sketch (COMPLETENESS-REVIEW 3b).** The idea is right; two points needed fixing.
1. The propagation step needs the balanced split at **three** consecutive places, u - 2, u - 1, u, not two.
   d(u) = d(u-a0) + d(u-b0) uses u and u - 1. Comparing with d(u-1) uses u - 1 and u - 2. With a window of length
   M + 2 the two earlier places come free from L2. (L2 itself needs only the M increments d(u-M..u-1) at one point.)
   A window of M + 1 increments is not merely unproven but **insufficient**: the theorem's proof never uses the base
   N = 1, and with M = 2, base N(0..2) = 1, 5, 6, U0 = 5, the increments d(2..4) = 1, 1, 5 are nondecreasing, yet the
   balanced split (2,2) fails at u = 6 (2N(4) = 24 > 21 = N(5) + N(3)) **[COMP, referee + this seat]**.
2. The phrase "if d is nondecreasing on a window and the balanced split minimises there" over-states the hypotheses.
   Monotonicity of M + 2 consecutive increments ending at U0 - 1, with U0 >= M + 3, is enough. "Balanced minimises"
   is a consequence (L2), not an extra assumption.
The lemma is **sufficient, not necessary**: lock-in can start before the first monotone window (M = 5 locks in at
u = 11, but its first window ends at u = 16; see Sec. 2).

**Corollary L4 (contrapositive).** If the balanced split fails to be a minimiser at infinitely many u, then no window of
M + 2 nondecreasing increments ever occurs. Sec. 3 proves this for M = 4. For M = 8, 10, 12 there is no window up to
u = 3000 **[COMP]**, but that is data, not a proof that one never appears.

---

## 2. M = 5 and M = 6 (Lock-in Lemma + finite exact check)

`closedform_check.py` Part A searches for the first U0 >= M + 3 with a nondecreasing window of M + 2 increments, then
checks every u in [M+1, U0-3] directly **[COMP]**. Exact output:

| M | (a0, b0) | first U0 | window of d | d on window | last u where balanced is NOT a minimiser | lock-in from u |
|---|---|---|---|---|---|---|
| 1 | (1,2) | 4 | [1,3] | 0,1,1 | none | 2 |
| 2 | (2,2) | 8 | [4,7] | 0,1,1,2 | 5 | 6 |
| 3 | (2,3) | 10 | [5,9] | 0,1,1,1,2 | none | 4 |
| 4 | (3,3) | none to 3000 | | | (infinitely many, Sec. 3) | never |
| **5** | **(3,4)** | **17** | **[10,16]** | **0,1,1,1,1,2,2** | **10** | **11** |
| **6** | **(4,4)** | **22** | **[14,21]** | **0,1,1,1,1,2,2,2** | **17** | **18** |
| 7 | (4,5) | 24 | [15,23] | 0,1,1,1,1,1,2,2,2 | 13 | 14 |
| 8 | (5,5) | none to 3000 | | | | |
| 9 | (5,6) | 32 | [21,31] | | 21 | 22 |
| 10 | (6,6) | none to 3000 | | | | |
| 11 | (6,7) | 48 | [35,47] | | 33 | 34 |
| 12 | (7,7) | none to 3000 | | | | |
| 13 | (7,8) | 48 | [33,47] | | 33 | 34 |
| 14 | (8,8) | 54 | [38,53] | | 45 | 46 |

The last-failure column matches the review's probe (none, 5, none, 10, 17, 13, 21, 33, 33, 45). As an extra control
(not used in the proof), the script re-checks the theorem's conclusion directly up to u = 3000 for every listed M: all
True.

**Theorem M5.** For M = 5, N(u) = N(u-3) + N(u-4) for every u >= 11; the only failure for u >= 6 is u = 10 (it also
holds at u = 6..9).
Proof. d(10..16) = 0,1,1,1,1,2,2 is nondecreasing **[COMP]**, so L3 with U0 = 17 gives the recurrence for all
u >= 15. For u = 11..14 it is checked directly, and at u = 10 N(10) = 3 < 4 = N(7) + N(6) **[COMP]**. QED
Consequence: from u = 7 on, N(u) is a fixed linear combination (algebraic coefficients) of the u-th powers of the four
roots of x^4 = x + 1 (largest root 1.2207440846...), determined by N(7..10) = 2, 2, 3, 3. No ceilings, no residue
dependence.

**Theorem M6.** For M = 6, N(u) = 2 N(u-4) for every u >= 18, and this fails at u = 17 (N(17) = 7 < 8 = 2 N(13)).
Consequently, exactly:

| class | closed form | holds for | first failure below |
|---|---|---|---|
| u = 4k | N = 3 * 2^(k-3) | k >= 3 (u >= 12) | u = 8 |
| u = 4k+1 | N = 7 * 2^(k-4) | k >= 4 (u >= 17) | u = 13 |
| u = 4k+2 | N = 2^(k-1) | k >= 1 (u >= 6) | u = 2 |
| u = 4k+3 | N = 5 * 2^(k-3) | k >= 3 (u >= 15) | u = 11 |

Proof. d(14..21) = 0,1,1,1,1,2,2,2 is nondecreasing **[COMP]**, so L3 with U0 = 22 gives N(u) = 2N(u-4) for all
u >= 20. u = 18, 19 are checked directly and u = 17 fails **[COMP]**. For the table: each form F satisfies
F(u) = 2F(u-4), and N(u) = 2N(u-4) for u >= 18, so if N = F at one u >= 14 of a class, it holds for all later u of
that class. The values at u = 14, 15, 16, 17 (4, 5, 6, 7) match the forms, and below that the table's starts and first
failures are checked directly **[COMP]**. The two classes 4k+1 and 4k+3 start late because N(13) = 4 and N(11) = 3 sit
above the forms' 3.5 and 2.5. QED
(So the REPORT's "k large enough" is: k >= 3, 4, 1, 3 for the four classes.)

---

## 3. M = 4: the period-6 induction (no lock-in)

S = 6. The splits are (1,5), (2,4), (3,3), with sums
s1(T) = N(T-1) + N(T-5),  s2(T) = N(T-2) + N(T-4),  s3(T) = 2 N(T-3)   (splits (5,1), (4,2) repeat s1, s2).

**Theorem M4.** For every T >= 3, with k = floor(T/3):

    N(3k) = ceil(5 * 2^k / 12),   N(3k+1) = 2^(k-1),   N(3k+2) = ceil(2^(k+1) / 3).

Write A(k) = N(3k), B(k) = N(3k+1), C(k) = N(3k+2) for the claimed values.

**Step 1: remove the ceilings (exact, by residues).** For j >= 2, 2^j is 0 mod 4, and 2^j is 1 mod 3 (j even) or 2 mod 3
(j odd). So 2^j is 4 mod 12 (j even) or 8 mod 12 (j odd), and 5 * 2^j is 8 or 4 mod 12. Also 2^(j+1) is 2 mod 3 (j even)
or 1 mod 3 (j odd). Hence, with q = 2^j:

| | j even | j odd |
|---|---|---|
| A(j) = ceil(5q/12) (j >= 2) | (5q + 4)/12 | (5q + 8)/12 |
| B(j) = q/2 (j >= 1) | q/2 | q/2 |
| C(j) = ceil(2q/3) (j >= 0) | (2q + 1)/3 | (2q + 2)/3 |

(A(1) = 1 is the one value that fits neither A-formula; it is never used in Step 3. The script re-checks these parity
forms for j up to 60 as a control.)

**Step 2: base cases.** T = 3..8: N = 1, 1, 2, 2, 2, 3 and the closed forms give 1, 1, 2, 2, 2, 3 **[COMP]**
(also readable from the Lean table M = 4: 1,1,1,1,1,2,2,2,3,...).

**Step 3: induction step.** Let T >= 9, so k = floor(T/3) >= 3, and assume the closed forms for every T' in [3, T-1].
All arguments T-1, ..., T-5 are >= 4, and the indices used below are A(k-1), A(k) with k-1 >= 2, B(k-2), B(k-1), B(k)
with k-2 >= 1, and C(k-2), C(k-1) with k-2 >= 1. So Step 1 applies to all of them. Put q = 2^k and write everything
over 48. Each value at index k - s is the Step-1 formula with 2^(k-s) = q / 2^s and the parity of k - s.

Case T = 3k (target A(k)). s1 = C(k-1) + B(k-2), s2 = B(k-1) + C(k-2), s3 = 2A(k-1).

| k | target | s1 | s2 | s3 |
|---|---|---|---|---|
| even | (20q+16)/48 | (22q+32)/48 | **(20q+16)/48** | (20q+64)/48 |
| odd | (20q+32)/48 | (22q+16)/48 | **(20q+32)/48** | **(20q+32)/48** |

Case T = 3k+1 (target B(k) = 24q/48). s1 = A(k) + C(k-2), s2 = C(k-1) + A(k-1), s3 = 2B(k-1).

| k | target | s1 | s2 | s3 |
|---|---|---|---|---|
| even | 24q/48 | (28q+32)/48 | (26q+64)/48 | **24q/48** |
| odd | 24q/48 | (28q+64)/48 | (26q+32)/48 | **24q/48** |

Case T = 3k+2 (target C(k)). s1 = B(k) + A(k-1), s2 = A(k) + B(k-1), s3 = 2C(k-1).

| k | target | s1 | s2 | s3 |
|---|---|---|---|---|
| even | (32q+16)/48 | (34q+32)/48 | **(32q+16)/48** | (32q+64)/48 |
| odd | (32q+32)/48 | (34q+16)/48 | **(32q+32)/48** | **(32q+32)/48** |

Worked line (T = 3k, k even): C(k-1) has odd index, so it is (2 * q/2 + 2)/3 = (q+2)/3 = (16q+32)/48; B(k-2) = q/8 = 6q/48;
sum (22q+32)/48. B(k-1) = q/4 = 12q/48; C(k-2) has even index, so (2 * q/4 + 1)/3 = (8q+16)/48; sum (20q+16)/48. A(k-1)
has odd index, so (5q/2 + 8)/12, and twice that is (20q+64)/48. The other five rows are the same bookkeeping; the
script recomputes all eighteen entries as exact affine functions of q (Fractions) **[COMP]** and agrees with the tables
(C3 in the output).

Every candidate minus the target is c*q + e with c in {0, 2, 4} and, when c = 0, e in {0, 48}; the only candidates with
a negative constant are the two s1 entries (22q+16 vs 20q+32 and 34q+16 vs 32q+32), whose difference is (2q - 16)/48,
which is >= 0 for q >= 8, i.e. k >= 3. So in every case min(s1, s2, s3) = target, and N(T) = target: the closed form
holds at T. By induction it holds for all T >= 3. QED

**Which split attains the minimum** (exact for all k >= 3; with the extra tie only at k = 3):

| T mod 6 | residue, parity | attaining splits | strictly worse |
|---|---|---|---|
| T = 3k, k even (T = 0 mod 6) | r=0, even | (2,4) only | (3,3) by 1; (1,5) by (2q+16)/48 |
| T = 3k, k odd (T = 3 mod 6) | r=0, odd | (2,4) and (3,3); also (1,5) at k = 3 | (1,5) by (2q-16)/48 for k >= 5 |
| T = 3k+1 (T = 1, 4 mod 6) | r=1 | (3,3) only | (2,4) by (2q+64)/48 or (2q+32)/48; (1,5) by (4q+32)/48 or (4q+64)/48 |
| T = 3k+2, k even (T = 2 mod 6) | r=2, even | (2,4) only | (3,3) by 1 |
| T = 3k+2, k odd (T = 5 mod 6) | r=2, odd | (2,4) and (3,3); also (1,5) at k = 3 | (1,5) by (2q-16)/48 for k >= 5 |

The script checks this attainer table against the recursion for T = 9..3000 **[COMP, control only]**: 0 mismatches.

Consequences.
- The balanced split (3,3) loses by exactly 1 iff T = 0 or 2 mod 6 (T >= 9; the early cases are in the REPORT). This is
  the REPORT's defect rule, renamed here to avoid a clash with the increment d: D(T') := N(T'+3) - 2N(T') = -1 iff
  T'+3 = 0, 2 mod 6, i.e. (3,3) loses at u = T'+3. Now proved for every T'+3 >= 9.
- By Corollary L4, M = 4 never has a window of 6 nondecreasing increments: lock-in is impossible, not just unobserved.
- Growth: each class grows by a factor tending to 2 per step of k (exactly 2 in the class 3k+1; at T = 0, 2 mod 6,
  N(T) = 2N(T-3) - 1, e.g. N(12) = 7 = 2N(9) - 1); rate log2 N(T)/T -> 1/3, consistent with AYZ Prop. 3 for beta = 5
  (lambda^6 = 2 lambda^3 gives lambda = 2^(1/3)).

---

## 4. Finite checks: script and output

Script: `<LAB>/zeroerror/defects/closedform_check.py` (imports `nstar` and the Lean-table `CONTROLS` from
`nstar.py`). Run: `py -3.11 <MEMCAP> 3 py -3.11 closedform_check.py`. Output saved
verbatim to `closedform_check.out`; memcap exit 0, peak 0.01 GB.

Controls: P0 reproduces the Lean tables M = 1..6. A negative control (a dipping increment list) is rejected by the window
test, and a positive control (a monotone list) is accepted at U0 = M + 3.

Steps that rely on computation, all exact integers:
- [COMP-1] M = 5: d(10..16) monotone; balanced recurrence at u = 11..14 checked directly; failure at u = 10.
- [COMP-2] M = 6: d(14..21) monotone; u = 18, 19 checked directly; failure at u = 17; class starts and first failures.
- [COMP-3] M = 4: base T = 3..8.
- [COMP-4] M = 4: the eighteen affine entries of Step 3. These are hand-derived; the script re-derives them.
Everything else (L1-L3, Step 1, the sign analysis of Step 3) is by hand.

Key output lines (full file in closedform_check.out):

    M=5: U0=17, theorem gives N(u)=N(u-3)+N(u-4) for u>=15; direct check covers u<15; lock-in from u=11; u=10: N=3, N(7)+N(6)=4
    M=6: U0=22, theorem gives N(u)=2N(u-4) for u>=20; lock-in from u=18, last failure u=17: N=7, 2N(u-4)=8
    C1 base T=3..8 (T, N*, closed form): [(3, 1, 1), (4, 1, 1), (5, 2, 2), (6, 2, 2), (7, 2, 2), (8, 3, 3)]
    C4 closed forms vs recursion, T=3..3000: mismatches [] (count 0)
    C5 attainer sets vs proof's table, T=9..3000: mismatches [] (count 0)
    ALL CHECKS PASS

---

## 5. What a hostile referee should attack

1. L3 index bookkeeping: the containment [u - b0 - 1, u - a0] ⊆ [u - M - 2, u - 1] uses b0 <= M + 1 and a0 >= 1. Check
   the edge case M = 1 (b0 = M + 1).
2. L2 needs every up index above every down index. That uses b0 >= a0, i.e. a0 = floor(S/2), not ceil.
3. Step 3 domain: are the parity formulas used only where valid (A needs index >= 2)? T = 9 is the first induction step
   and uses A(2), B(1), B(2), C(1), C(2).
4. The one place a sign depends on k: the (2q - 16)/48 entries. They need k >= 3, which T >= 9 gives.
5. The [COMP] items are exact but small. Re-run them independently: 20 lines in any language.
6. Attribution: AYZ give the recurrence and the rate, not these forms. Hollmann-Vanroose 1995 is unread, so "first exact
   solution" is not allowed (gate wording).
7. Lean: the whole of Sec. 3 is a finite case split plus linear arithmetic in q = 2^k. It is a natural target on top of
   `IsNstar` (omega/linarith after `Nat.pow` residue lemmas). Not done here.

## In plain words

The recursion asks: to make a budget of u last, split it into two smaller budgets whose sizes add to M + 2, and pick the
cheapest split. Usually the fairest split (half and half) is cheapest. The Lock-in Lemma says that once the step-to-step
growth of N stops ever shrinking over one stretch of M + 2 steps, the fair split wins forever, and N obeys one fixed
recurrence from then on. It is like a snowball that, once it rolls downhill evenly for a full turn, can never stall
again. For M = 5 and M = 6 a computer finds that stretch early (by u = 16 and u = 21), and a short exact check covers
the rest. So M = 5 follows N(u) = N(u-3) + N(u-4) from u = 11 on, and M = 6 doubles every 4 steps from u = 18 on. M = 4
is different: the fair split keeps losing by exactly one, on a beat of 6. Its growth never settles, so the snowball
argument cannot apply. Instead we write down its exact value in each of the six positions of the beat, as rounded
multiples of a power of 2. We then check by hand that the cheapest split always reproduces those same values.
