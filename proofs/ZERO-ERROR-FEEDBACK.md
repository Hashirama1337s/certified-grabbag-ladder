# Zero-error capacity of the two-colour bag with feedback

Moki & Julio, 2026. Release version of the proof. The lab note it was assembled from (with its referee-fix log) is
kept unchanged in `proofs/lab-notes/ZERO-ERROR-FEEDBACK-lab-v2.md`. Referee reports:
`referees/REFEREE-ZERO-ERROR-FEEDBACK.md` and `referees/REFEREE-ZERO-ERROR-FIRST-ROUND.md`; Lean report:
`referees/LEAN-REPORT.md`, statement match `referees/LEAN-STATEMENT-MATCH.md`.

## What is whose

**Ahlswede, Ye and Zhang (1990).** R. Ahlswede, J.-P. Ye and Z. Zhang, "Creating order in sequence spaces with simple
machines", Information and Computation 89:47-94 (DOI 10.1016/0890-5401(90)90020-i), studied an "organizer" problem
(a clerk who tidies a sequence through a box of limited size). The following are theirs:
- the min-sum recursion that defines N* below (their eq. (3.11), with N(T) = C_AYZ(T - M, M + 1); their box size is
  M + 1);
- the stretch-and-cut construction behind it (their Prop. 3);
- the rate equation lambda^-a + lambda^-b = 1 and the rate log2 lambda (their Prop. 3 and Thm 3; v(oo, M+1, 0) in
  their notation). They also note that for the clerk "knowledge of the future is more valuable than knowledge of the
  past".

They give no table of the recursion and determine only its growth rate (p. 60).

**Ours.** The identity of their organizer rate with the zero-error feedback capacity of the M-ball bag:
- the channel identity: the reduction of zero-error feedback coding on the bag to a chip game on a row of M+1 cells
  (Lemmas 0 and 1);
- the sender step (Lemma 3): a lift that keeps both children inside the window set, found by a shortest-path
  computation;
- the adversary step (Lemma 4);
- the window law (Theorem A): a position is winnable exactly when every window of neighbouring cells satisfies one
  inequality, so N(T) = N*(T) from every known start.

At one ball (M = 1) the value log2 of the golden ratio is Permuter, Cuff, Van Roy and Weissman's (ISIT 2007, IEEE
Trans. Inf. Theory 2008). The no-feedback zero-error value 1/(M+1) for a known start is Ahlswede and Kaspi's (1987,
Thm 1).

## In plain words

- **The question.** With feedback, how many messages can you deliver *with certainty* in T uses of the bag (two
  colours, known starting bag)? Call this N(T). The rate is (log2 N(T))/T for large T.
- **The picture.** Put every still-possible message as a chip on a row of M+1 cells; cell j means "this message's
  bag now holds j balls of colour 1". One use is a two-move game:
  1. **The sender stretches the row.** Each chip stays in its cell or steps one cell right; the row is now M+2 long.
  2. **The adversary cuts off one end.** Output 0 cuts the right end, output 1 the left end. Chips on the cut cell
     are dead (those messages could not have produced that output). The row is back to M+1 cells.

  The sender wins if at most one chip is left after T rounds.
- **The window law.** A spread of chips can be won in T rounds exactly when every block of d+1 neighbouring cells
  holds at most N(T+d) chips: one cell of spread is worth exactly one channel use.
- **The count and the rate.** N(T) follows the Ahlswede-Ye-Zhang min-sum recursion, and the zero-error feedback
  capacity is log2 lambda_M, their organizer rate. For an even number of balls it is exactly 2/(M+2) bits per use.
  It is larger than the no-feedback value 1/(M+1) for every M.

## 0. Definitions

K = 2, bag size M >= 1, known initial state j0 in {0..M}, where j is the number of colour-1 balls in the bag. A
feedback code of length T with N messages has encoders x_t = f_t(m, y_1..y_{t-1}) and a decoder g(y_1..y_T). It is
zero-error if g(y) = m for every m and every output string y that is possible under (m, j0). N(T) is the largest
such N, and C0F = lim (1/T) log2 N(T) (the limit exists by Theorem B).

**Transitions.** With state j and input x, the bag holds j+x ones and M+1-j-x zeros. Output y is possible iff that
colour is present, and then the new state is j + x - y:
- input 1, output 1: stay at j;
- input 1, output 0: go to j+1 (impossible if j = M);
- input 0, output 0: stay at j;
- input 0, output 1: go to j-1 (impossible if j = 0).

## 1. The game and the window law

**Lemma 0 (chip game).** Given an output history, each message has a determined current state, because the channel
is unifilar and the start is known. A message is *alive* if the history is possible under it. Zero-error means: for
every y, at most one message is alive at time T. Messages in the same state with the same number of rounds left are
interchangeable, so a position is the count vector n = (n_0..n_M) of alive messages per state, and N(T) is the
largest pile n_{j0} that the sender wins in T rounds. Reflection j -> M - j (swap colours) maps winning positions to
winning positions.

**Lemma 1 (stretch-and-cut form).** Let L_j and R_j be the numbers of chips at cell j given input 0 and input 1, and
put v_p = L_p + R_{p-1} for p = 0..M+1 (a row of M+2 cells). Output 0 leads to (v_0..v_M); output 1 leads to
(v_1..v_{M+1}). The possible v are exactly those whose prefix sums V(p) = v_0 + ... + v_p satisfy
S(p-1) <= V(p) <= S(p), where S(p) = n_0 + ... + n_p.

*Proof.* Output 0: input-0 chips stay at p, input-1 chips move from p-1 to p, and input-1 chips at M die (that is
v_{M+1}). Output 1: input-1 chips stay at j, input-0 chips move from j+1 to j, and input-0 chips at 0 die (that is
v_0); so child-1 cell j holds R_j + L_{j+1} = v_{j+1}. The prefix-sum statement describes "each chip goes to j or
j+1". ∎

**Definition (Ahlswede-Ye-Zhang recursion).** N*(u) = 1 for 0 <= u <= M; for u >= M+1,
N*(u) = min over a+b = M+2, a, b >= 1, of N*(u-a) + N*(u-b).
A position n is in **W_T** if every window [i,k], 0 <= i <= k <= M, satisfies S(i,k) := n_i + ... + n_k <= N*(T+k-i).

**Lemma 2 (properties of N*).** (i) N* is nondecreasing and >= 1. (ii) Property (P): N*(u) <= N*(u-a') + N*(u-b')
whenever a', b' >= 1, a'+b' <= M+2 and u-a', u-b' >= 0.

*Proof.* (i) N*(M+1) = 2. For u >= M+1, N*(u+1) = min_a [N*(u+1-a) + N*(u+1-b)] >= min_a [N*(u-a) + N*(u-b)] = N*(u),
by induction. (ii) If u <= M the left side is 1 and the right side is >= 2. If u >= M+1, put a'' = M+2-b' >= a';
then u - a'' >= b' - 1 >= 0 and N*(u) <= N*(u-a'') + N*(u-b') <= N*(u-a') + N*(u-b'), by the definition and (i). ∎

**Lemma 3 (sender step).** If n is in W_T and T >= 1, there is a lift v with both children (v_0..v_M) and
(v_1..v_{M+1}) in W_{T-1}. The sender finds it by Bellman-Ford on a graph with M+3 nodes.

*Proof.* A window [i,k] of v other than the full row [0,M+1] lies inside child 0 (if k <= M) or inside child 1 (if
i >= 1, shifted by one), with width k-i in both cases. So both children are in W_{T-1} iff
- V(k) - V(j) <= D(k-j) for all -1 <= j < k <= M+1 with (j,k) != (-1,M+1), where D(d) := N*(T-2+d) and V(-1) = 0;
- together with the lift bounds Lo(p) := S(p-1) <= V(p) <= S(p) =: Up(p), V(-1) = 0, V(M+1) = total.

This is a system of difference constraints; it has an integer solution iff the constraint graph has no negative
cycle. The graph has a source node and forward edges j -> k of weight D(k-j). Every cycle runs
source -> j -> (forward path) -> k -> source, with weight Up(j) + w(path) - Lo(k); this includes the cycle with k = j
(weight Up(j) - Lo(j) = n_j >= 0).
- By (P), D is subadditive for total length <= M+2, so any forward path from j to k has weight >= D(k-j) if
  (j,k) != (-1,M+1). For (j,k) = (-1,M+1) its weight is >= min_m [N*(T-1+m) + N*(T-1+M-m)] >= N*(T+M), by the
  definition of N* (u = T+M >= M+1).
- Up(j) - Lo(k) = -S(j+1, k-1). So the cycle condition is S(j+1,k-1) <= N*(T + (k-1) - (j+1)), which is a window
  condition of W_T (trivial if k = j+1). For the excluded pair it is total <= N*(T+M), again a condition of W_T.

So there is no negative cycle. ∎

**Lemma 4 (adversary step).** If n is not in W_T and T >= 1, then for every lift v at least one child is not in
W_{T-1}.

*Proof.* Take a violated window [i,k], S(i,k) > N*(T+k-i); its chips land in v[i..k+1].
- If k < M, child 0 contains v[i..k+1] as the window [i,k+1], with the same chips and bound
  N*((T-1)+(k+1-i)) = N*(T+k-i), so it is violated (output 0).
- If i > 0, child 1 contains it as [i-1,k], with the same conclusion (output 1).
- If [i,k] = [0,M], suppose both children are in W_{T-1}. For every m, total = (v_0+...+v_m) + (v_{m+1}+...+v_{M+1});
  the first sum is child-0 window [0,m], at most N*(T-1+m), and the second is child-1 window [m,M], at most
  N*(T-1+M-m). So total <= N*(T+M), a contradiction. ∎

**Theorem A (window law).** For K = 2, known start, with feedback: a position n is winnable in T rounds iff n is in
W_T. In particular N(T) = N*(T) for every start state j0.

*Proof.* Induction on T. For T = 0, W_0 = {total <= 1}, the winning set. The step is Lemma 3 (sender) and Lemma 4
(adversary). A pile of n at any cell is in W_T iff n <= N*(T), by monotonicity. ∎

**Theorem B (rate).** Let a0 = floor(M/2)+1, b0 = ceil(M/2)+1, and let lambda = lambda_M > 1 solve
lambda^-a0 + lambda^-b0 = 1. Then lambda^(T-M) <= N(T) <= lambda^T for all T >= 0, hence C0F(M) = log2 lambda_M (the
organizer rate of Ahlswede, Ye and Zhang). For even M this is 2/(M+2); for M = 1 it is log2 of the golden ratio,
0.694242 (Permuter et al.); for M = 3 it is log2 of the plastic number, 0.405685.

*Proof.* Upper: N*(u) <= N*(u-a0) + N*(u-b0) <= lambda^(u-a0) + lambda^(u-b0) = lambda^u, by induction from
N* = 1 <= lambda^u on [0,M]. Lower: f(a) = lambda^-a + lambda^-(M+2-a) is convex and symmetric about (M+2)/2, so its
integer minimum is at a0, where it equals 1; then N*(u) = min_a [N*(u-a) + N*(u-b)] >= lambda^(u-M) min_a f(a) =
lambda^(u-M), by induction from 1 >= lambda^(u-M) on [0,M]. With Theorem A this bounds N(T). ∎

**Lemma 5 (feedback beats no feedback).** log2 lambda_M > 1/(M+1) for every M >= 1.

*Proof.* g(lambda) = lambda^-a0 + lambda^-b0 is strictly decreasing with g(lambda_M) = 1, so it suffices that
g(mu) > 1 for mu := 2^(1/(M+1)). With s = a0/(M+1), t = b0/(M+1), s + t = (M+2)/(M+1), convexity of x -> 2^-x gives
g(mu) = 2^-s + 2^-t >= 2 * 2^-((s+t)/2) = 2^(M/(2(M+1))) > 1. ∎

Since the no-feedback zero-error capacity with a known start is 1/(M+1) (Ahlswede-Kaspi 1987, Thm 1), feedback
strictly raises the zero-error capacity of the two-colour bag for every M >= 1. Ratio C0F/C0 = (M+1) log2 lambda_M:
1.388 (M=1), 1.5 (M=2), 1.622 (M=3), 5/3 (M=4); it tends to 2.

**Theorem C (chaining).** With the start known to both ends, the decoder knows the message, hence the inputs, hence
the end state, and N(T) does not depend on the start (Theorem A). So blocks chain: N(T1+T2) >= N(T1) N(T2), and
C0F >= log2 N(T)/T for every T. From the exact tables: M=2 log2(96)/15 = 0.4390 > 1/3; M=3 log2(49)/16 = 0.3509 > 1/4;
M=4 log2(27)/18 = 0.2642 > 1/5; M=5 4/18 = 0.2222 > 1/6; M=6 log2(12)/20 = 0.1792 > 1/7.

**How to play.**
- *Sender:* solve the difference constraints of Lemma 3 with Bellman-Ford, O(M^3) per round, to get the counts v;
  chips that stay get input 0 and chips that step right get input 1, filling cells left to right.
- *Adversary:* push any violated window outward, choosing the output that keeps all its chips; once the violated
  window is the whole row, cut the end where the split inequality fails.

**Remark (which split is the minimiser; NUMERICAL).** The balanced split (a0, b0) is not always the minimiser of the
recursion. For M = 4 the split (2,4) strictly wins 498 times for u <= 1500 (also M = 8: 595, M = 10: 496, M = 12:
635); for M = 2, 5, 6, 7, 9, 11 the last strict win is at u = 5, 10, 17, 13, 21, 33. These are counts up to
u = 1500, not proved statements. The rate is unaffected (Theorem B). At M = 4, N(20) = 43 is attained only by the
(2,4) split (N(18) + N(16) = 27 + 16, while 2N(17) = 44), and the splits tie at T = 21 (54).

## 2. Checks

| Check | Result |
|---|---|
| Lean 4 + Mathlib (`code/lean/NstarRecursion.lean`): the recursion facts only, i.e. Lemma 2, the Theorem B bounds lambda^(T-M) <= N*(T) <= lambda^T and the rate limit, the even-M value, Lemma 5, the Theorem C arithmetic, and the N* tables | PROVED as written in Lean (`referees/LEAN-REPORT.md`). Theorems A and B as statements about the channel (N = N*) are hand proofs, not Lean. |
| `code/zero_error/nstar.py`: N* against every exact game table (M = 1..6, up to T = 14..20) | 0 mismatches |
| `code/zero_error/verify_c2.py`: an exact solver written from Lemma 1 only, against the window law, exhaustively at M=1 T<=9, M=2 T<=10, M=3 T<=11, M=4 T<=12, M=5 T<=12 | 31,468 positions, 0 mismatches |
| Same script: the Bellman-Ford lift of Lemma 3, legality and both children in W_{T-1} | 15,100 positions, 0 failures |
| Negative control: N*(7)+1 at M = 2 | 35 mismatches (the test can fail) |
| `code/zero_error/wl_check.py`: the window law at M = 4, T = 18, 19, 20, counted exactly against the exhaustively computed set of winnable positions | exact match at all three T; verified computationally (exact count), after the fact, not Lean |
| Referee seat (own solvers from eq. (12), no stretch-and-cut): pile N(T) = N*(T) for every start j0 at M=1 T<=9, M=2 T<=9, M=3 T<=10; random window tests | 0 mismatches |
| Sealed predictions at M = 4: N(19..24) = 32, 43, 54, 64, 86, 107 from Theorem A, sealed before the values existed; the last four computed by `code/zero_error/ze5.c`, an independent exhaustive solver that shares no code with the recursion | all six confirmed (tests ZE4, ZE5 in the scorecard) |

## 3. Unknown starting bag, with feedback

**Lemma U1.** The sender does not know the state, so all candidate states of one message get the same input. The
set of initial states still consistent, pushed forward to current states, is always an interval [lo, hi]. In
stretch-and-cut form the interval stays or steps together, and each cut trims an end; the message is dead when the
interval is empty. (`code/zero_error/unknown_game.py`; the referee seat's set-based solver confirms that only
interval types occur: 3 for M = 1, 6 for M = 2.)

**Theorem U (bracket).** N*_{2M}(T) <= N_unk(M,T) <= N*_M(T). Hence 1/(M+1) <= C0F_unk(M) <= log2 lambda_M.
- *Upper bound:* a strategy that works for every unknown bag also works when the bag is known.
- *Lower bound:* give each interval a pair of "lives", l = hi+1 (cuts from the left needed to kill it) and
  r = M+1-lo. A step changes (l, r) by (-1, +1) or (+1, -1), or leaves it unchanged; l and r are capped at M+1.
  Simulate each message by an uncapped chip at cell M of the 2M-row, which has (l, r) = (M+1, M+1). The invariant
  "real lives <= simulated lives, in both coordinates" is preserved by all three kinds of step, so whenever the real
  message is alive its simulation is alive. The 2M-strategy therefore wins the unknown game, at rate
  2/(2M+2) = 1/(M+1).
- *Supermultiplicativity:* N_unk(T1+T2) >= N_unk(T1) N_unk(T2), since each block works from any unknown bag.

**Exact values** (`data/zero_error/unknown_unk_M*.txt`):

| M | N_unk(T), T = 1, 2, ... | proved lower bound | note |
|---|---|---|---|
| 1 | 1 1 2 2 4 6 11 17 28 46 | log2(46)/10 = 0.5524 | above 1/2, the no-feedback known-start value; re-derived by the referee seat |
| 2 | 1 1 1 1 2 2 2 4 5 7 10 14 | | T <= 10 re-derived by the referee seat; T = 11, 12 one seat only |
| 3 | 1 1 1 1 1 1 2 2 2 2 4 4 6 | | one seat only |

**Conjecture C3.** C0F_unk(M) = C0F(M): an unknown bag costs only a bounded number of uses. Evidence only: N_unk/N
is 0.50, 0.51, 0.52 for M = 1 (T = 8..10) and 0.44, 0.42, 0.44 for M = 2 (T = 10..12). (Corrected 23 December 2026: the
M = 1 ratios were printed as 0.81, 0.82, 0.84, taken against N(T-1) by mistake; the tables were right.) The guess
"N_unk(T) >= N(T-M-1)" fails at M = 3, T = 13 (6 < 7; one seat only), and rigid intervals break Lemma 3's freedom to
split a cell, so the known-bag proof does not extend directly.

## 4. K colours

**Stretch-and-cut for K colours.** Chips sit on the simplex Delta_M = {s : |s| = M}. Input x lifts s to s + e_x in
Delta_{M+1}; output y deletes the facet {v_y = 0} and moves the rest to v - e_y. For K = 2 the simplex is the row.

**Theorem K (upper bound).** Let V(T) be the largest winnable number of chips over all positions, with V(t <= 0) = 1.
Then V(T) <= min over covers of Delta_{M+1} by corner simplices {v >= c}, c != 0, of sum_i V(T - |c_i|) (the
"corner-cover bound").
*Proof.* Chips inside {s >= c} can be kept alive for |c| rounds by always cutting a facet with c_y >= 1, so such a
block holds at most V(T - |c|) chips. Lift, cover, and apply this to each piece in the child that keeps it. For K = 2
the bound equals N*(T+M) (checked for M = 1..5, T <= 30). ∎

| (M,K) | proved upper bound on C0F | proved lower bound (chaining, exact N(T), min over starts) | no-feedback lower bound log2 K/(M+1) (Ahlswede-Kaspi Prop. 1) |
|---|---|---|---|
| (1,3) | log2((1+sqrt 13)/2) = 1.2034 | log2(61)/6 = 0.9885 (N(6) = 61 one seat only) | 0.7925 |
| (2,3) | log2(1.879385) = 0.9103 | log2(13)/6 = 0.6167 (both start orbits give 13) | 0.5283 |
| (1,4) | log2 3 = 1.5850 | log2(10)/3 = 1.1073 | 1.0000 |

**The corner-cover bound is not tight.** For (M,K) = (1,3) the exact V(3) = 13 < 15, the corner-cover value; pile
values N(T) = 1, 3, 6, 13, 28 for T = 1..5, the same from every start (referee seat's own solver). So the natural
K-colour window law in its corner-simplex form, "n(Q) <= V(T+d) for every corner simplex Q = {s >= c}, |c| = d",
does not hold with corner-cover values; whether a window law holds over a richer family of regions is open
(Conjecture K). Observation, not tested beyond T = 3: at (1,3) the exact V(T) equals N(T+1) for T = 1..3.

## 5. Ahlswede and Kaspi's unknown-start channel, without feedback

R. Ahlswede and A. Kaspi, "Optimal coding strategies for certain permuting channels", IEEE Trans. Inf. Theory
33(3):310-314, 1987 (DOI 10.1109/TIT.1987.1057313). Their alpha is our K and their beta our M; the jammer channel
(situation J) is the no-feedback zero-error problem.
- Thm 1 (p. 311): C_J(2, beta, S0) = 1/(beta+1) for a known start S0.
- Prop. 1 (p. 311): C_J(alpha, beta, S0) >= log alpha/(beta+1).
- Sec. IV, item 2 (p. 314): with the initial state unknown to all participants and varying from message to message,
  they write "We guess, for instance, that C_J(2,1) = 1/3."
- Sec. IV, item 6 (p. 314) names feedback as a direction for further study.

An explicit 16-word code of length 11 (`code/zero_error/lead_check.py`; Lean `code/lean/ConcatFekete.lean`, theorems
`code_ZE`, `code_card`, `CJ21_ge_4_11`) gives C_J(2,1) >= 4/11 > 1/3, so the guessed value is not the true one; the
limit defining the rate exists by Fekete's lemma (`proofs/CONCATENATION-NOTE.md`). To our knowledge no later work
states or bounds this quantity; the reading floor is listed in the README (Limits) and corrections are welcome.

## Files

- `code/zero_error/nstar.py`: the N* recursion, checked against all game tables.
- `code/zero_error/verify_c2.py`: independent stretch-and-cut solver, window-law check, constructive sender,
  negative control.
- `code/zero_error/wl_check.py`: exact-count check of the window law at M = 4, T = 18..20.
- `code/zero_error/ze5.c`: independent exhaustive solver for the sealed M = 4 counts.
- `code/zero_error/unknown_game.py`: interval-chip solver for the unknown bag.
- `code/zero_error/lead_check.py`: the length-11 code for C_J(2,1).
