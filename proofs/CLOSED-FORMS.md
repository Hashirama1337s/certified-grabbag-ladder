# Closed forms of the Ahlswede-Ye-Zhang recursion for M = 4, 5, 6, and the lock-in lemma

Release version (2026-12-20). The lab note it was written from is kept unchanged in
`proofs/lab-notes/CLOSED-FORMS-lab.md`; this file states the same mathematics for a reader outside the lab.

## What is whose

- The recursion N* below is Ahlswede, Ye and Zhang's (1990, eqs. (3.11)-(3.12), the organizer problem), up to the base
  case. They determine its growth rate (Prop. 3) and give no table; they write that an exact formula "seems to be
  somewhat tricky for even beta" (AYZ 1990, p. 61, page images opened). The link between N* and the zero-error game
  value is our Theorem A (`proofs/ZERO-ERROR-FEEDBACK.md`), a separate refereed hand proof.
- The lock-in lemma and the closed forms below are, to our knowledge, not stated elsewhere. Hollmann and Vanroose
  (1995, DOI 10.1109/ISIT.1995.550314) was not read; corrections welcome.

## Status

| Statement | Status |
|---|---|
| Lock-in lemma (L1-L3) | hand proof, refereed CORRECT (`referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md`) |
| Theorem M5 (M = 5) and Theorem M6 (M = 6) | lock-in lemma plus a finite exact check; refereed CORRECT |
| Theorem M4 (M = 4), every k >= 1 | hand proof, refereed CORRECT, and Lean-checked (`code/lean/ClosedFormM4.lean`, lab Lean run 1149863684, PASS; teeth control `code/lean/ClosedFormM4Teeth.lean`, run 871e7f045e, FAILS as required) |
| Which split attains the minimum at M = 4 (attainer table, Sec. 3) | hand proof plus an exact check to T = 3000; not in Lean |

The Lean file proves the integer and ceiling forms of Theorem M4 for every k >= 1, for any N satisfying the M = 4
recursion, and ties them to N* by `nstar_isM4`. Its definition of N* is copied verbatim from
`code/lean/NstarRecursion.lean` (that file is not a Lake package, so it cannot be imported). Theorem A (N* equals the
game value) is not in Lean. Transcripts: `code/lean/ClosedFormM4.lab.txt`, `code/lean/ClosedFormM4Teeth.lab.txt`.

Every step that rests on a computation is marked **[COMP]**. All such steps are exact integer or exact-rational checks
in `code/zero_error/closedform/closedform_check.py` (saved output `closedform_check.out`). No floating point enters any
claim here.

## The object

For an integer M >= 1 put S = M + 2. The recursion (`IsNstar`, `Nstar` in `code/lean/NstarRecursion.lean`):

    N(u) = 1                                                     for 0 <= u <= M,
    N(u) = min over a in {1, ..., M+1} of  N(u-a) + N(u-(S-a))   for u >= M+1.

Write N for N*. A split (a, b) has a + b = S and a, b >= 1; (a, b) and (b, a) give the same sum, so it is enough to look
at a <= b. The balanced split is a0 = floor(S/2), b0 = S - a0 (so a0 <= b0, b0 - a0 in {0, 1}, and
1 <= a0, b0 <= M + 1). Put bal(u) := N(u-a0) + N(u-b0) and d(u) := N(u) - N(u-1) for u >= 1.

AYZ's (3.11)-(3.12) is the same minimisation with l0 + l1 <= beta + 1, i.e. S = beta + 1, beta = M + 1, but with base
C(0, beta) = 1 (ours: N = 1 on [0, M]).

## 1. The lock-in lemma

### L1 (exchange identity; exact, no hypothesis)

For u >= M + 1 and a split (a, b) with a <= b, put j = a0 - a = b - b0 >= 0. Then

    [N(u-a) + N(u-b)] - bal(u) = sum_{i=1..j} d(u - a0 + i)  -  sum_{i=1..j} d(u - b + i).      (1)

Proof. N(u-a) - N(u-a0) telescopes over the j increments d(u-a0+1), ..., d(u-a). N(u-b0) - N(u-b) telescopes over the
j increments d(u-b+1), ..., d(u-b0). Subtract. (a <= b and a + b = a0 + b0 give a <= a0 and b >= b0, and the two
differences a0 - a and b - b0 are equal.) All indices are >= 1 because u - b >= u - (M+1) >= 0. QED

So the balanced split is a minimiser at u iff, for every j, the j increments just above u - a0 sum to at least the j
increments ending at u - b0.

### L2 (one window gives one minimiser)

If u >= M + 1 and d is nondecreasing on [u - M, u - 1], then N(u) = bal(u).

Proof. Take any split with a <= b and j >= 1 in (1). The "up" indices lie in [u - a0 + 1, u - a] with a >= 1, so in
[u - a0 + 1, u - 1]; the lower end u - a0 + 1 is >= u - M because a0 <= M + 1. The "down" indices lie in
[u - b + 1, u - b0] with b <= M + 1, so in [u - M, u - b0]. Since b0 >= a0, every down index is
<= u - b0 < u - a0 + 1 <= every up index. Both sets lie in [u - M, u - 1], where d is nondecreasing, so each up term is
>= each down term. Pair them off: (1) is >= 0. So bal(u) is at most every split's sum, and it is itself a split's sum.
Hence N(u) = bal(u). QED

### L3 (lock-in lemma)

**Theorem.** Let U0 >= M + 3 and suppose d(U0 - M - 2) <= d(U0 - M - 1) <= ... <= d(U0 - 1) (a window of M + 2
consecutive increments). Then
(i) N(u) = N(u - a0) + N(u - b0) for every u >= U0 - 2, and
(ii) d is nondecreasing on [U0 - M - 2, infinity).

Proof. Induction on u >= U0 of the statement
Q(u): d is nondecreasing on [U0 - M - 2, u - 1], and N(u-1) = bal(u-1), N(u-2) = bal(u-2).

Base u = U0. The first clause is the hypothesis. U0 - 1 and U0 - 2 are >= M + 1, and their L2 windows
[U0 - 1 - M, U0 - 2] and [U0 - 2 - M, U0 - 3] lie inside the hypothesis window, so L2 gives both equalities.

Step. Assume Q(u), u >= U0.
- L2 at u: the window [u - M, u - 1] lies in [U0 - M - 2, u - 1], so N(u) = bal(u).
- Increments. From N(u) = bal(u) and N(u-1) = bal(u-1): d(u) = d(u - a0) + d(u - b0). From N(u-1) = bal(u-1) and
  N(u-2) = bal(u-2): d(u-1) = d(u-1-a0) + d(u-1-b0).
- So d(u) - d(u-1) = [d(u-a0) - d(u-a0-1)] + [d(u-b0) - d(u-b0-1)]. All four indices lie in
  [u - b0 - 1, u - a0], which is inside [u - M - 2, u - 1] and so inside [U0 - M - 2, u - 1] (using 1 <= a0 and
  b0 <= M + 1), where d is nondecreasing. Both brackets are >= 0, so d(u) >= d(u-1).
- Hence d is nondecreasing on [U0 - M - 2, u], and N(u) = bal(u), N(u-1) = bal(u-1): this is Q(u+1).
(i) and (ii) follow (u = U0 - 2, U0 - 1 come from the base). QED

**Remarks.**
1. The step needs the balanced split at three consecutive places, u - 2, u - 1 and u. A window of M + 1 increments is
   not enough: the proof never uses the base N = 1, and with M = 2, base N(0..2) = 1, 5, 6 and U0 = 5, the increments
   d(2..4) = 1, 1, 5 are nondecreasing, yet the balanced split (2,2) fails at u = 6 (2N(4) = 24 > 21 = N(5) + N(3))
   **[COMP]**.
2. The lemma is sufficient, not necessary: lock-in can start before the first monotone window (M = 5 locks in at
   u = 11, but its first window ends at u = 16; Sec. 2).

**Corollary L4 (contrapositive).** If the balanced split fails to be a minimiser at infinitely many u, no window of
M + 2 nondecreasing increments ever occurs. Sec. 3 proves this for M = 4. For M = 8, 10, 12 there is no window up to
u = 3000 **[COMP]**; that is data, not a proof that none appears.

## 2. M = 5 and M = 6 (lock-in lemma plus a finite exact check)

`closedform_check.py` Part A finds the first U0 >= M + 3 with a nondecreasing window of M + 2 increments, then checks
every u in [M+1, U0-3] directly **[COMP]**:

| M | (a0, b0) | first U0 | window of d | d on window | last u where balanced is NOT a minimiser | lock-in from u |
|---|---|---|---|---|---|---|
| 1 | (1,2) | 4 | [1,3] | 0,1,1 | none | 2 |
| 2 | (2,2) | 8 | [4,7] | 0,1,1,2 | 5 | 6 |
| 3 | (2,3) | 10 | [5,9] | 0,1,1,1,2 | none | 4 |
| 4 | (3,3) | none to 3000 | | | infinitely many (Sec. 3) | never |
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

As a control (not used in any proof), the script re-checks the lemma's conclusion directly up to u = 3000 for every
listed M: all true.

**Theorem M5.** For M = 5, N(u) = N(u-3) + N(u-4) for every u >= 11; for u >= 6 the only failure is u = 10.
Proof. d(10..16) = 0,1,1,1,1,2,2 is nondecreasing **[COMP]**, so L3 with U0 = 17 gives the recurrence for all u >= 15.
For u = 11..14 it is checked directly, and N(10) = 3 < 4 = N(7) + N(6) **[COMP]**. QED
Consequence: from u = 7 on, N(u) is a fixed linear combination of the u-th powers of the four roots of x^4 = x + 1
(largest root 1.2207440846...), fixed by N(7..10) = 2, 2, 3, 3.

**Theorem M6.** For M = 6, N(u) = 2 N(u-4) for every u >= 18, and this fails at u = 17 (N(17) = 7 < 8 = 2 N(13)).
Consequently, exactly:

| class | closed form | holds for | first failure below |
|---|---|---|---|
| u = 4k | N = 3 * 2^(k-3) | k >= 3 (u >= 12) | u = 8 |
| u = 4k+1 | N = 7 * 2^(k-4) | k >= 4 (u >= 17) | u = 13 |
| u = 4k+2 | N = 2^(k-1) | k >= 1 (u >= 6) | u = 2 |
| u = 4k+3 | N = 5 * 2^(k-3) | k >= 3 (u >= 15) | u = 11 |

Proof. d(14..21) = 0,1,1,1,1,2,2,2 is nondecreasing **[COMP]**, so L3 with U0 = 22 gives N(u) = 2N(u-4) for all
u >= 20; u = 18, 19 are checked directly and u = 17 fails **[COMP]**. Each form F satisfies F(u) = 2F(u-4), so once
N = F at one u >= 14 of a class, it holds for all later u of that class. The values at u = 14..17 (4, 5, 6, 7) match
the forms, and the starts and first failures below are checked directly **[COMP]**. QED

## 3. M = 4: the period-6 induction (no lock-in)

S = 6. The splits are (1,5), (2,4), (3,3), with sums
s1(T) = N(T-1) + N(T-5),  s2(T) = N(T-2) + N(T-4),  s3(T) = 2 N(T-3).

**Theorem M4.** For every T >= 3, with k = floor(T/3):

    N(3k) = ceil(5 * 2^k / 12),   N(3k+1) = 2^(k-1),   N(3k+2) = ceil(2^(k+1) / 3).

Lean-checked as `nstar_M4_ceil` and `nstar_M4_integer` in `code/lean/ClosedFormM4.lean`, with the six residue classes
mod 6 as `nstar_M4_mod6`.

Write A(k) = N(3k), B(k) = N(3k+1), C(k) = N(3k+2) for the claimed values.

**Step 1: remove the ceilings.** For j >= 2, 2^j is 0 mod 4, and 2^j is 1 mod 3 (j even) or 2 mod 3 (j odd). So 2^j
is 4 mod 12 (j even) or 8 mod 12 (j odd), and 5 * 2^j is 8 or 4 mod 12. Also 2^(j+1) is 2 mod 3 (j even) or 1 mod 3
(j odd). Hence, with q = 2^j:

| | j even | j odd |
|---|---|---|
| A(j) = ceil(5q/12) (j >= 2) | (5q + 4)/12 | (5q + 8)/12 |
| B(j) = q/2 (j >= 1) | q/2 | q/2 |
| C(j) = ceil(2q/3) (j >= 0) | (2q + 1)/3 | (2q + 2)/3 |

(A(1) = 1 fits neither A-formula; it is never used in Step 3.)

**Step 2: base cases.** T = 3..8: N = 1, 1, 2, 2, 2, 3, and the closed forms give the same **[COMP]**.

**Step 3: induction step.** Let T >= 9, so k = floor(T/3) >= 3, and assume the closed forms for every T' in [3, T-1].
The indices used below are A(k-1), A(k) with k-1 >= 2, B(k-2), B(k-1), B(k) with k-2 >= 1, and C(k-2), C(k-1) with
k-2 >= 1, so Step 1 applies to all of them. Put q = 2^k and write everything over 48.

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

Worked line (T = 3k, k even): C(k-1) has odd index, so it is (2 * q/2 + 2)/3 = (16q+32)/48; B(k-2) = q/8 = 6q/48; sum
(22q+32)/48. B(k-1) = 12q/48; C(k-2) has even index, so (2 * q/4 + 1)/3 = (8q+16)/48; sum (20q+16)/48. A(k-1) has odd
index, so (5q/2 + 8)/12, and twice that is (20q+64)/48. The script recomputes all eighteen entries as exact affine
functions of q **[COMP]**.

Every candidate minus the target is c*q + e with c in {0, 2, 4} and, when c = 0, e in {0, 48}. The only candidates with
a negative constant are the two s1 entries (22q+16 against 20q+32, and 34q+16 against 32q+32), whose difference
(2q - 16)/48 is >= 0 for q >= 8, i.e. k >= 3. So min(s1, s2, s3) = target in every case, and the closed form holds at
T. By induction it holds for all T >= 3. QED

**Which split attains the minimum** (all k >= 3; the extra tie only at k = 3). Hand proof from the tables above,
checked against the recursion for T = 9..3000 **[COMP]**, 0 mismatches. Not in Lean.

| T mod 6 | attaining splits | strictly worse |
|---|---|---|
| 0 (T = 3k, k even) | (2,4) only | (3,3) by 1; (1,5) by (2q+16)/48 |
| 3 (T = 3k, k odd) | (2,4) and (3,3); also (1,5) at k = 3 | (1,5) by (2q-16)/48 for k >= 5 |
| 1, 4 (T = 3k+1) | (3,3) only | (2,4) by (2q+64)/48 or (2q+32)/48; (1,5) by (4q+32)/48 or (4q+64)/48 |
| 2 (T = 3k+2, k even) | (2,4) only | (3,3) by 1 |
| 5 (T = 3k+2, k odd) | (2,4) and (3,3); also (1,5) at k = 3 | (1,5) by (2q-16)/48 for k >= 5 |

Consequences.
- The balanced split (3,3) loses by exactly 1 iff T = 0 or 2 mod 6 (T >= 9). Equivalently, N(T'+3) - 2N(T') is -1 if
  T'+3 = 0 or 2 mod 6 and 0 otherwise, for every T' >= 6; smaller T' are a finite check (exact table, `data/atlas.json`).
  This is the "doubling" observation of earlier drafts, now a consequence of Theorem M4.
- By Corollary L4, M = 4 never has a window of 6 nondecreasing increments: lock-in is impossible, not just unobserved.
- Growth: each class grows by a factor tending to 2 per step of k (exactly 2 in the class 3k+1), so log2 N(T)/T -> 1/3,
  consistent with AYZ Prop. 3 (lambda^6 = 2 lambda^3 gives lambda = 2^(1/3)).

## 4. Finite checks

Run from the repository root: `python code/zero_error/closedform/closedform_check.py` (exact integers and Fractions,
seconds, a few MB). The quick tier of `tools/reproduce.py` runs it and requires "ALL CHECKS PASS".

Controls: P0 reproduces the Lean tables M = 1..6; a negative control (a dipping increment list) is rejected by the
window test, and a positive control (a monotone list) is accepted at U0 = M + 3.

Steps that rest on computation, all exact integers:
- [COMP-1] M = 5: d(10..16) monotone; recurrence at u = 11..14 checked directly; failure at u = 10.
- [COMP-2] M = 6: d(14..21) monotone; u = 18, 19 checked directly; failure at u = 17; class starts and first failures.
- [COMP-3] M = 4: base T = 3..8.
- [COMP-4] M = 4: the eighteen affine entries of Step 3, re-derived by the script.
Everything else (L1-L3, Step 1, the sign analysis of Step 3) is by hand, and Theorem M4 as a whole is also Lean-checked.

Key output lines (full file `code/zero_error/closedform/closedform_check.out`):

    M=5: U0=17, theorem gives N(u)=N(u-3)+N(u-4) for u>=15; direct check covers u<15; lock-in from u=11; u=10: N=3, N(7)+N(6)=4
    M=6: U0=22, theorem gives N(u)=2N(u-4) for u>=20; lock-in from u=18, last failure u=17: N=7, 2N(u-4)=8
    C1 base T=3..8 (T, N*, closed form): [(3, 1, 1), (4, 1, 1), (5, 2, 2), (6, 2, 2), (7, 2, 2), (8, 3, 3)]
    C4 closed forms vs recursion, T=3..3000: mismatches [] (count 0)
    C5 attainer sets vs proof's table, T=9..3000: mismatches [] (count 0)
    ALL CHECKS PASS

## In plain words

The recursion asks: to make a budget of u last, split it into two smaller budgets whose sizes add to M + 2, and pick
the cheapest split. Usually the fair split (half and half) is cheapest. The lock-in lemma says that once the
step-to-step growth of N stops shrinking over one stretch of M + 2 steps, the fair split wins forever, and N obeys one
fixed recurrence from then on, like a snowball that, once it rolls evenly for a full turn, never stalls again. For
M = 5 and M = 6 a computer finds that stretch early, and a short exact check covers the rest. M = 4 is different: the
fair split keeps losing by exactly one, on a beat of 6, so the snowball argument cannot apply. Instead we write down
the exact value in each of the six positions of the beat, as rounded multiples of a power of 2, and check that the
cheapest split always reproduces them; Lean's kernel checked that argument too.
