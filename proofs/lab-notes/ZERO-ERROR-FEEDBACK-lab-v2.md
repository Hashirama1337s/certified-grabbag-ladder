# PROOF seat v2: feedback zero-error capacity of the binary grabbag (C1, C2), plus unknown bag (C3) and K colours (2026-12-19)

v1 is PROOF-C1-2026-12-19.md (unedited). v2 = v1 plus referee fixes. Wording and labels only; no new mathematics except the one-line inequality in Fix F below.

## Changes from v1 (referee fixes)

Referee = REFEREE-PROOF-C1.md (items 1-7); "ZE ref" = REFEREE-ZERO-ERROR.md (earlier referee). Items 1 and 3 were CORRECT and are unchanged.

- **Item 2 (cosmetic), Lemma 3.** The cycle list now includes the k = j cycle (source -> j -> source, weight n_j >= 0).
- **Item 4, Lemma U1.** The step description now includes the zero-change step (inputs 0/0 and 1/1 leave (l, r) unchanged). The "1/2 no-feedback" comparison now cites Ahlswede-Kaspi Theorem 1 as OPENED (page 311, scan p2.png); the earlier "secondary source, not opened" label is dropped. The M=3 unknown values and the "6 < 7 at T=13" counterexample are marked NOT CHECKED by referee (referee checked M=1 and M=2 only).
- **Item 5, K colours.**
  - Supermultiplicativity for (2,3) needs a minimum over start states; stated, both orbits give 13.
  - Counterexample reworded: "the corner-cover bound is not tight: exact V(3) = 13 < 15, and pile N(4) = 13". The K-colour window law is now written as an explicit formula before it is called false (and named "the corner-cover bound" in the table and text).
  - N(6) = 61 is marked NOT CHECKED by referee; the 28 (T=5) value is referee-confirmed.
  - Added the referee's POST HOC, UNTESTED curiosity: exact V(T) = N(T+1) at (1,3) for T = 1..3.
- **Item 7, sealed M=4 linkage.** N(20) = 43 is attained only by the (2,4) split (2N(17) = 44); the tie is at T = 21 (54 = 54). "Infinitely often / finitely many" switching is labelled NUMERICAL with the referee's counts for u <= 1500.
- **ZE ref item 5 (missed theorem).** Chaining gives PROVED C0F >= log2 N(T)/T, so feedback strictly beats no feedback for M = 1..6 from exact tables, and for every M >= 1 by Theorem B plus Fix F: log2 lambda_M > 1/(M+1). One-line proof given; also CHECKED numerically for M <= 50 (min of (M+1) log2 lambda_M = 1.3885, at M = 1).
- **ZE ref items 5-7 wording.** AK is now opened, so the "not opened" labels are removed; the "Fibonacci-type for every bag size" magic-line wording is replaced; the no-feedback value 1/(M+1) is Theorem 1 for K=2 and known start only.
- **Prior-art status line** (Section 5): NOT FOUND for M >= 2 (floor only); liar/chip-game literature check owed.
- **New source facts (AK 1987 opened by the lead, scans <LAB>/src/ak/img/p1..p5.png).** Section 6 below.

## In plain words

- **The question.** With feedback, how many messages can you deliver *with certainty* in T uses of the bag? Call this N(T). The rate is (log2 N(T))/T for large T.
- **The picture that cracks it.** Think of every still-possible message as a chip on a row of M+1 cells. Cell j means "this message's bag now holds j balls of colour 1". One use of the channel is a two-move game:
  1. **The sender stretches the row.** Each chip either stays in its cell or steps one cell right, so the row becomes M+2 cells long.
  2. **The adversary cuts off one end.** Output 0 cuts the right end, output 1 cuts the left end. Chips on the cut cell are dead, because those messages could not have produced that output. The row is back to M+1 cells.

  The sender wins if at most one chip is left after T rounds.
- **What we proved (PROVED, full proofs below).**
  1. **The window law (was conjecture C2).** A spread of chips can be won in T rounds **exactly when** every block of d+1 neighbouring cells holds at most N(T+d) chips. Spread really is worth time: one cell of spread is worth exactly one channel use.
  2. **The exact count.** N(T) = 1 for T <= M. After that, N(T) is the smallest value of N(T-a) + N(T-b) over all ways to write a + b = M + 2. For M = 1 this is Fibonacci (the known trapdoor result). For M = 2 it doubles every 2 uses (from T=6), and for M = 3 it follows the Padovan/plastic recursion. It reproduces **every** computed game table, for M = 1..6 up to T = 14..20.
  3. **The rate (was conjecture C1).** C0F(M) = log2 lambda_M, where lambda_M is the root of lambda^-a + lambda^-b = 1 with a, b as equal as possible (a = floor(M/2)+1, b = ceil(M/2)+1). For even M this is exactly 2/(M+2) bits per use. Without feedback, for a known bag, the value is 1/(M+1) (Ahlswede-Kaspi Theorem 1, OPENED, page 311). So feedback multiplies the certain-delivery rate by (M+1) log2 lambda_M, which is > 1 for every M >= 1 (Fix F) and tends to 2.
  4. **Feedback strictly beats no feedback, every M >= 1 (known bag, K=2).** By chaining feedback codes C0F >= log2 N(T)/T (PROVED), and by Theorem B C0F = log2 lambda_M > 1/(M+1).
- **Magic-trick line.** The whole feedback problem collapses to a ruler: the sender lengthens the ruler by one notch, and the adversary saws off one end. One shortest-path computation tells the sender how to stretch the row, and one subtraction tells the adversary where to cut. Out of that drops a min-over-splits recursion for every bag size (Fibonacci for M = 1; a two-term min-sum law in general, with no single closed form).
- **Ceiling line.** The proof covers two colours with the bag known at the start. With an unknown starting bag we prove only a bracket, 1/(M+1) <= rate <= log2 lambda_M. The data are not inconsistent with the same rate as for a known bag, but that is not proved. For K >= 3 colours we prove only an upper bound, and we show that the corner-cover bound is not tight. The proofs are hand proofs, checked by exhaustive computation; a hostile referee seat has now re-derived Sections 1-2 and found no gap (REFEREE-PROOF-C1.md); no Lean formalisation yet.

## 0. Definitions

K = 2, bag size M >= 1, known initial state j0 in {0..M}. Here j is the number of colour-1 balls in the bag. A feedback code of length T with N messages has encoders x_t = f_t(m, y_1..y_{t-1}) and a decoder g(y_1..y_T). It is zero-error if g(y) = m for every m and every output string y that is possible under (m, j0). N(T) is the largest such N. C0F = lim (1/T) log2 N(T); the limit exists by Theorem B.

**Transition (from P1 / eq. (12) support).** With state j and input x, the bag holds j+x ones and M+1-j-x zeros. Output y is possible iff that colour is present, and then the new state is j + x - y. So:
- input 1, output 1: stay at j;
- input 1, output 0: go to j+1, which is impossible if j = M;
- input 0, output 0: stay at j;
- input 0, output 1: go to j-1, which is impossible if j = 0.

## 1. The game and its reduction (PROVED)

**Lemma 0 (chip game).** Given an output history, each message m has a determined current state, because the channel is unifilar and the state is known initially. A message is *alive* if the history is possible under it. Zero-error is equivalent to this: for every y, at most one message is alive at time T. Messages in the same state with the same number of rounds left are interchangeable. So the game position is the count vector n = (n_0..n_M) of alive messages per state. N(T) is the largest pile n_{j0} that the sender wins in T rounds. Symmetry: reflection j -> M - j (swap colours) maps winning positions to winning positions.

**Lemma 1 (stretch-and-cut form).** Let L_j and R_j be the numbers of chips at cell j given input 0 and input 1. Put v_p = L_p + R_{p-1} for p = 0..M+1 (a row of M+2 cells). Then:
- output 0 leads to the position (v_0..v_M);
- output 1 leads to the position (v_1..v_{M+1}).

The possible v are exactly those whose prefix sums V(p) = v_0 + ... + v_p satisfy S(p-1) <= V(p) <= S(p), where S(p) = n_0 + ... + n_p.
*Proof.* Output 0: the input-0 chips stay at p, the input-1 chips move from p-1 to p, and the input-1 chips at M die (that is v_{M+1}). Output 1: the input-1 chips stay at j, the input-0 chips move from j+1 to j, and the input-0 chips at 0 die (that is v_0). So child-1 cell j holds R_j + L_{j+1} = v_{j+1}. The prefix-sum statement is the usual description of "each chip goes to j or j+1". ∎

**Definition.** Let N*(u) = 1 for 0 <= u <= M. For u >= M+1, let N*(u) = min over a+b = M+2, a,b >= 1, of N*(u-a) + N*(u-b).
A position n is in **W_T** if every window [i,k], 0 <= i <= k <= M, satisfies S(i,k) := n_i + ... + n_k <= N*(T + k - i).

**Lemma 2 (properties of N*).** (i) N* is nondecreasing and >= 1. (ii) Property (P): N*(u) <= N*(u-a') + N*(u-b') whenever a', b' >= 1, a'+b' <= M+2, and u-a', u-b' >= 0.
*Proof.* (i) N*(M+1) = 2 >= 1. For u >= M+1, N*(u+1) = min_a [N*(u+1-a) + N*(u+1-b)] >= min_a [N*(u-a) + N*(u-b)] = N*(u), by induction on monotonicity below u+1.
(ii) If u <= M, the left side is 1 and the right side is >= 2. If u >= M+1, put a'' = M+2-b' >= a'. Then u - a'' >= b' - 1 >= 0, and N*(u) <= N*(u-a'') + N*(u-b') <= N*(u-a') + N*(u-b'), using the definition and then monotonicity. ∎

**Lemma 3 (sender step).** If n is in W_T and T >= 1, there is a lift v with both children (v_0..v_M) and (v_1..v_{M+1}) in W_{T-1}. The sender finds it by Bellman-Ford on a graph with M+3 nodes.
*Proof.* A window [i,k] of v other than the full row [0,M+1] lies inside child 0 (if k <= M) or inside child 1 (if i >= 1, shifted by one). In both cases its width is k-i. So both children are in W_{T-1} iff:
- V(k) - V(j) <= D(k-j) for all -1 <= j < k <= M+1 with (j,k) != (-1,M+1), where D(d) := N*(T-2+d) and V(-1) = 0;
- together with the lift bounds Lo(p) := S(p-1) <= V(p) <= S(p) =: Up(p), where V(-1) = 0 and V(M+1) = total.

This is a system of difference constraints, so it has an integer solution iff the constraint graph has no negative cycle. The graph has a source node and forward edges j -> k of weight D(k-j). Every cycle runs source -> j -> (forward path) -> k -> source, with weight Up(j) + w(path) - Lo(k). This includes the degenerate cycle k = j (source -> j -> source, empty path, weight Up(j) - Lo(j) = n_j >= 0, so never negative).
- By (P), D is subadditive for total length <= M+2. So any forward path from j to k has weight >= D(k-j) if (j,k) != (-1,M+1). For (j,k) = (-1,M+1) its weight is >= min_m [D(m+1) + D(M+1-m)] = min_m [N*(T-1+m) + N*(T-1+M-m)] >= N*(T+M), by the definition of N* (u = T+M >= M+1).
- Up(j) - Lo(k) = -S(j+1, k-1). So the cycle condition is S(j+1,k-1) <= N*(T + (k-1) - (j+1)). That is exactly a window condition of W_T (or trivial if k = j+1). For the excluded pair it is total <= N*(T+M), again a condition of W_T.

So there is no negative cycle. ∎

**Lemma 4 (adversary step).** If n is not in W_T and T >= 1, then for **every** lift v at least one child is not in W_{T-1}.
*Proof.* Take a violated window [i,k], so S(i,k) > N*(T+k-i). Its chips land in v[i..k+1].
- If k < M, child 0 contains v[i..k+1] as the window [i,k+1]. It has the same number of chips and the bound N*((T-1)+(k+1-i)) = N*(T+k-i), so it is violated. The adversary outputs 0.
- If i > 0, child 1 contains it as [i-1,k], with the same conclusion. The adversary outputs 1.
- If [i,k] = [0,M], suppose both children are in W_{T-1}. For every m, total = (v_0+...+v_m) + (v_{m+1}+...+v_{M+1}). The first sum is child-0 window [0,m], at most N*(T-1+m). The second is child-1 window [m,M], at most N*(T-1+M-m). So total <= min_m [...] = N*(T+M), a contradiction. ∎

**Theorem A (window law = former C2).** For K = 2, known start, with feedback: a position n is winnable in T rounds iff n is in W_T. In particular N(T) = N*(T) for **every** start state j0.
*Proof.* Induction on T. For T = 0: N*(w) = 1 for w <= M, so W_0 = {total <= 1} = the winning set. For the step, use Lemma 3 (sender) and Lemma 4 (adversary). A pile of n at any cell is in W_T iff n <= N*(T), by monotonicity. ∎

**Theorem B (rate = former C1).** Let a0 = floor(M/2)+1, b0 = ceil(M/2)+1, and let lambda = lambda_M > 1 solve lambda^-a0 + lambda^-b0 = 1. Then lambda^(T-M) <= N(T) <= lambda^T for all T >= 0. Hence **C0F(M) = log2 lambda_M**. For even M this is 2/(M+2). For M = 1 it is log2 phi = 0.694242 (reproduces Permuter-Cuff-Van Roy-Weissman). For M = 3 it is log2(plastic number) = 0.405685.
*Proof.*
- Upper bound: N*(u) <= N*(u-a0) + N*(u-b0) <= lambda^(u-a0) + lambda^(u-b0) = lambda^u, by induction from N* = 1 <= lambda^u on [0,M].
- Lower bound: f(a) = lambda^-a + lambda^-(M+2-a) is convex and symmetric about (M+2)/2, so over integers its minimum is at a0, where it equals 1. Then N*(u) = min_a [N*(u-a) + N*(u-b)] >= lambda^(u-M) min_a f(a) = lambda^(u-M), by induction from 1 >= lambda^(u-M) on [0,M]. ∎

**Corollary.** C0F/C0 = (M+1) log2 lambda_M: 1.389 (M=1), 1.5 (M=2), 1.623 (M=3), 5/3 (M=4). It tends to 2 as M grows.

**Fix F (feedback beats no feedback for every M >= 1; label: PROVED, one-line proof; CHECKED numerically for M <= 50).** Claim: log2 lambda_M > 1/(M+1), i.e. lambda_M > mu := 2^(1/(M+1)).
*Proof.* g(lambda) = lambda^-a0 + lambda^-b0 is strictly decreasing with g(lambda_M) = 1, so lambda_M > mu iff g(mu) > 1. With s = a0/(M+1), t = b0/(M+1), s + t = (M+2)/(M+1), convexity of x -> 2^-x (Jensen) gives g(mu) = 2^-s + 2^-t >= 2 * 2^-((s+t)/2) = 2^(1 - (M+2)/(2(M+1))) = 2^(M/(2(M+1))) > 1 for M >= 1. ∎
Numerical check: log2 lambda_M > 1/(M+1) for every M = 1..50, and min over M of (M+1) log2 lambda_M = 1.3885 (at M = 1).

**Theorem C (chaining; PROVED, from ZE ref item 5).** With the start state known to both ends, the decoder knows the message, hence the inputs, hence the end state, and N(T) does not depend on the start state (Theorem A). So blocks chain: N(T1 + T2) >= N(T1) N(T2), and C0F >= log2 N(T)/T for every T. Exact-table values: M=2 log2(96)/15 = 0.4390 > 1/3; M=3 log2(49)/16 = 0.3509 > 1/4; M=4 log2(27)/18 = 0.2642 > 1/5; M=5 4/18 = 0.2222 > 1/6; M=6 log2(12)/20 = 0.1792 > 1/7; M=1 gives log2 phi > 1/2 by Theorem B. Combined with Ahlswede-Kaspi Theorem 1 (C0 = 1/(M+1), K=2, known start, no feedback), **feedback strictly raises the zero-error capacity for M = 1..6 from exact tables, and for every M >= 1 via Theorem B and Fix F.** (The no-feedback value is taken from the opened source; this seat did not re-prove it.)

**How to play (explicit).**
- *Sender:* solve the difference constraints of Lemma 3 with Bellman-Ford. That takes O(M^3) per round and gives the counts v. Then assign inputs: chips that "stay" get input 0 and chips that "step right" get input 1, filling cells left to right.
- *Adversary:* push any violated window outward, choosing the output that keeps all its chips. Once the violated window is the whole row, cut the end where the split inequality fails.

**Remark (no single closed form; NUMERICAL counts).** The balanced split a0, b0 is *not* always the minimiser. For M = 4 the (2,4) split strictly wins many times: 131 times for u <= 400 (seat), and 498 times for u <= 1500 (referee), still happening near u ~ 1500. Referee counts for u <= 1500 of strict non-balanced wins: M=4: 498, M=8: 595, M=10: 496, M=12: 635. For M = 2, 5, 6, 7, 9, 11 the last strict win is at u = 5, 10, 17, 13, 21, 33. So "infinitely often" (M = 4, 8, 10, 12) and "finitely many transients" (M = 2, 5, 6, 7, 9, 11) are **NUMERICAL observations (u <= 1500), not proved**. The earlier statement that M = 4 is the only bag size that switches infinitely often is false as an observation. The rate is unaffected (Theorem B). This is why the earlier note saw M = 4 "transients" such as 27 vs 28 at T = 18.

## 2. Checks (all PASS; code in zeroerror/proof/; referee reproduction in zeroerror/referee_c1/)

| Check | Result |
|---|---|
| nstar.py: N* against every game table (fast_M1..M6, M=4 to T=18, M=6 to T=20) | 0 mismatches; monotone, (P), and the Theorem B bounds hold for u <= 400 (300 for the bounds) |
| verify_c2.py: a new exact solver written from Lemma 1 only (it does not import the earlier seat's code) against the window law with N*, exhaustively at small T: M=1 T<=9, M=2 T<=10, M=3 T<=11, M=4 T<=12, M=5 T<=12 | 31,468 positions, **0 mismatches** |
| Same script: the constructive Bellman-Ford lift of Lemma 3, checked for legality and for both children in W_{T-1} | 15,100 positions, **0 failures** |
| Negative control: N*(7)+1 at M=2 | 35 mismatches (the test can fail) |
| kcolour.py, K=2: the corner-cover bound of Section 4 equals N*(T+M) for M=1..5, T<=30 | True |
| Referee (own solvers built from eq. (12), no stretch-and-cut): pile N(T) = N*(T) for every start j0, M=1 T<=9, M=2 T<=9, M=3 T<=10; random window tests 2700/2700/1500; exhaustive T<=7; negative control fails as it should | 0 mismatches |
| Referee: Theorem B bounds and (P) for u < 300 at M=1..12 | PASS |
| Fix F numerical check (M <= 50) | PASS (this v2) |

The M = 4 game was **not** computed beyond T = 18 (verify_c2 stops at T = 12; referee did not compute M=4 as a game). Theorem A predicts the reserved sealed test exactly:

- **M=4: N(19..24) = 32, 43, 54, 64, 86, 107** (referee N*(17..24) = 22, 27, 32, 43, 54, 64, 86, 107; matches BAR-ZE4's sealed values).
- The seal proposed in ZERO-ERROR-2026-12-19.md has a second clause: "never matches the (2,4) recursion for two consecutive T". Theorem A says that clause **fails**, but v1 gave the wrong reason. Correct statement: **N(20) = 43 is attained only by the (2,4) split** (N(20) = N(18) + N(16) = 27 + 16 = 43, while 2N(17) = 44). The two splits **tie at T = 21** (N(21) = 54 = N(19) + N(17) = 2N(18)). Re-seal with the exact values above. The first clause (N(T)/N(T-3) in [1.9, 2.1]) holds for all six.

## 3. Unknown initial bag with feedback (C3)

**Lemma U1 (PROVED).** The sender does not know the state, so all candidate states of one message get the same input. The set of initial states that are still consistent, pushed forward to current states, is therefore always an interval [lo, hi]. In stretch-and-cut form the whole interval stays (inputs 0/0 or 1/1 against the output, shift by x - y = 0) or steps together, and each cut trims an end. The message is dead when the interval is empty. (unknown_game.py implements this. It reproduces the earlier seat's values M=1 T<=9 and M=2 T<=11. Referee set-based solver confirms only interval types occur: 3 for M=1, 6 for M=2.)

**Theorem U (PROVED bracket).** N*_{2M}(T) <= N_unk(M,T) <= N*_M(T). Hence 1/(M+1) <= C0F_unk(M) <= log2 lambda_M.
- *Upper bound:* a strategy that works for every unknown bag also works when the bag is known.
- *Lower bound:* give each interval a "lives" pair: l = hi+1 (cuts from the left needed to kill it) and r = M+1-lo. A step changes (l, r) by (-1, +1) or (+1, -1), and a zero-change step (inputs 0/0 or 1/1) leaves (l, r) unchanged; l and r are capped at M+1. Simulate each message by an uncapped chip at cell M of the 2M-row, which has (l, r) = (M+1, M+1). The invariant "real lives <= simulated lives, in both coordinates" is preserved by all three kinds of step, so whenever the real message is alive its simulation is alive. The 2M strategy therefore wins the unknown game, and its rate is 2/(2M+2) = 1/(M+1).
- *Supermultiplicativity:* N_unk(T1+T2) >= N_unk(T1) N_unk(T2), because each block works from any unknown bag. So C0F_unk >= log2 N_unk(T)/T for every T.

**Exact values** (unk_M*.txt, this seat; M=1 and M=2 T<=10 re-derived by the referee, matching):

| M | N_unk(T) | T range | proved lower bound | compare |
|---|---|---|---|---|
| 1 | 1 1 2 2 4 6 11 17 28 46 | T=1..10 | log2(46)/10 = **0.5524** (referee: 0.5523562) | above 1/2, which is the *no-feedback, known-bag* value (Ahlswede-Kaspi Theorem 1, OPENED, p. 311, C_J(2,1,S0) = 1/2). So for M=1 feedback with an unknown bag beats no feedback with a known bag. |
| 2 | 1 1 1 1 2 2 2 4 5 7 10 14 | T=1..12 | | T=1..10 re-derived by referee; T=11, 12 (10, 14) seat only. From T=10: N_unk(T) = 2 N_unk(T-2) at T=11, 12 (seat) |
| 3 | 1 (x6) 2 2 2 2 4 4 6 | T=1..13 | | **NOT CHECKED by referee** |

**C3 (CONJECTURE, not proved).** C0F_unk(M) = C0F(M): an unknown bag costs only a constant number of uses. Evidence (growth ratios not inconsistent with no loss): N_unk/N_known is flat, at 0.81, 0.82, 0.84 for M=1 (T=8..10) and 0.44, 0.42, 0.44 for M=2 (T=10..12).

The shift is about M+0.4 uses for M=1 and 2, but the guess "N_unk(T) >= N(T-M-1)" **fails** at M=3, T=13 (6 < 7) (**NOT CHECKED by referee**: both the M=3 unknown values and this counterexample rest on the seat's run only). The winnable region for M = 1 with mixed known and unknown chips is not a polytope with a simple window rule (map printed by proof/m1region.py). So the known-bag proof does **not** extend directly: rigid intervals break Lemma 3's freedom to split a cell.

## 4. K colours (CONJECTURE plus PROVED upper bound)

**Stretch-and-cut for K colours (PROVED, same proof as Lemma 1).** Chips sit on the simplex Delta_M = {s : |s| = M}. Input x lifts s to s + e_x in Delta_{M+1}. Output y deletes the facet {v_y = 0} and moves the rest to v - e_y. For K = 2 the simplex is the row.

**Theorem K (PROVED upper bound).** Let V(T) be the largest winnable number of chips over all positions, with V(t <= 0) = 1. Then
V(T) <= min over covers of Delta_{M+1} by corner simplices {v >= c}, c != 0, of sum_i V(T - |c_i|). Call the right-hand side **the corner-cover bound**.
*Proof.* Chips inside {s >= c} can be kept alive for |c| rounds by always cutting a facet with c_y >= 1. So such a block holds at most V(T - |c|) chips. Lift, cover, and apply this to each piece in the child that keeps it. For K = 2 the bound is exactly N*(T+M) (checked). Referee confirmed the proof and, for (1,3), hand-computed covers (3,0), (2,1), (1,3), (0,6) giving bound values 3, 6, 15, 33, 78. ∎

| (M,K) | proved upper bound on C0F | proved lower bound (supermultiplicative, exact N(T), min over start states) | no-feedback lower bound log K/(M+1) (Ahlswede-Kaspi Prop. 1, OPENED, p. 311) |
|---|---|---|---|
| (1,3) | log2((1+sqrt13)/2) = **1.2034** | log2(61)/6 = **0.9885** (N(6)=61 NOT CHECKED by referee; the arithmetic 0.9884562 recomputes) | 0.7925 |
| (2,3) | log2(1.879385) = 0.9103 | log2(13)/6 = 0.6167 (both start orbits (2,0,0) and (1,1,0) give 13; the lower bound needs the minimum over start states) | 0.5283 |
| (1,4) | log2 3 = 1.5850 | log2(10)/3 = 1.1073 | 1.0000 |

(For (1,3) and (1,4) all start states are symmetric.)

**The corner-cover bound is not tight.** For (M,K) = (1,3): the exact V(3) = 13 < 15 (the corner-cover bound value at T=3), and the pile value N(4) = 13. Pile values from the referee's own solver, the same from every start: N(T) = 1, 3, 6, 13, 28 for T = 1..5 (N(4) = 13 and N(5) = 28 confirmed). The seat further reports N(6) = 61 against corner-cover bound 78 (**NOT CHECKED by referee**).

**The "K-colour window law" written explicitly (and shown false in its corner-simplex form).** The natural K-colour analogue of Theorem A: a position n on Delta_M is winnable in T rounds iff, for every corner simplex Q = {s >= c} (c in Z_>=0^K, |c| = d >= 0), the chip count n(Q) <= V(T + d) where V is the exact maximum pile value. At K = 2 this reduces to W_T of Section 1 (with V = N*). For (1,3) the formula needs V(3) = 15 to be consistent with the corner-cover recursion, but the exact V(3) = 13 (and N(4) = 13), so this corner-simplex form of the law does **not** hold with corner-cover values; whether it holds with the exact V is open (see POST HOC below).

**POST HOC, UNTESTED (referee curiosity).** At (1,3) the exact V(T) equals N(T+1) for T = 1..3 (3, 6, 13 against 3, 6, 13). So "one cell of spread is worth one use" may survive for K = 3. Supports Conjecture K; no test beyond T=3.

**CONJECTURE K.** For K >= 3 the game is still governed by a window law on Delta_M, but over a richer family of regions than corner simplices. The (1,3) ratios 2.17, 2.15, 2.18 suggest a growth constant near 2.18 (about 1.12 bits). This is NUMERICAL only.

## 5. Gaps and status

- **PROVED:** Lemmas 0-4, Theorem A (C2 with the exact N*), Theorem B (C1 for all M), Theorem C (chaining), Fix F (log2 lambda_M > 1/(M+1)), strict feedback gain for every M >= 1 (K=2, known start; the no-feedback value from AK Thm 1), Theorem U bracket, Lemma U1, Theorem K, and that the corner-cover bound is not tight at (1,3).
- **Referee status:** REFEREE-PROOF-C1.md found Sections 1-3 of the proof CORRECT (items 1, 2, 3) and the rest correct with the wording fixes above; no mathematical blocker.
- **CONJECTURE:** C3 (unknown bag, same rate) and Conjecture K.
- **NUMERICAL only:** switching counts for the min-sum split (u <= 1500); (1,3) growth constant 2.18; unknown-bag M=3 values.
- **Prior-art status: NOT FOUND for M >= 2 (floor only).** Sources seen: Zhao-Permuter 0907.1956 abstract (zero-error capacity of finite-state channels with feedback "through the solution of a dynamic programming problem"; known-state assumption, examples unseen); Permuter-Cuff-Van Roy-Weissman cs/0610047 (M=1 trapdoor, golden ratio; its ISIT 2007 zero-error paper seen by title only); Chen-Sakai L1646-1647 ("chemical channel" covers a single retained ball, i.e. M=1 only); Ahlswede-Kaspi 1987 (OPENED, Section 6; feedback named only as a direction, item 6, p. 314). **Owed:** liar-game / chip-game literature check (Spencer-Winkler, Berlekamp, "Ulam game with memory", bounded or two-sided lies), Zenodo full text, citers of PCVW 2007, and a queue / bounded-delay recursion check (e.g. Kovacevic-Popovski 1311.1339). No "new" or "first" claim until that gate is done.
- **Not done:** Lean for the finite inequalities (Lemma 2, the min-sum recursion, and Fix F are good Lean targets); K >= 3 exact law; unknown-bag exact rate.

## 6. New source facts: Ahlswede-Kaspi 1987 (OPENED by the lead; scans <LAB>/src/ak/img/p1.png..p5.png)

Ahlswede-Kaspi, "Optimal coding strategies for certain permuting channels", IEEE TIT 33(3):310-314, 1987. Their alpha = number of colours (our K), beta = balls in the box (our M); the jammer channel (situation J) is the no-feedback zero-error problem; S0 is the initial state.
- **Theorem 1 (p. 311, p2.png):** for alpha = 2, beta >= 1 and all S0, C_J(2, beta, S0) = (beta+1)^-1. Known start state, no feedback. This is the no-feedback value 1/(M+1) used above (K=2, known start).
- **Proposition 1 (p. 311):** for all alpha >= 2, beta >= 1, S0: C_J(alpha, beta, S0) >= (beta+1)^-1 log alpha. This is the K-colour no-feedback lower bound in the Section 4 table.
- **Section IV item 1 (p. 314, p5.png):** "What are the general solutions?" (open for general alpha, beta).
- **Section IV item 6 (p. 314):** "Feedback: All channels mentioned so far can also be studied if feedback links are present." Feedback is named as a direction, not solved.
- **Section IV item 2 (p. 314):** unknown initial state (none of the participants knows S0, S0 varies arbitrarily from message to message). They note C_J(2,1,S0) (respectively C_J(2,1)) is the zero-error capacity of the classical trapdoor channel for a known (respectively unknown) initial state, and write: "We guess, for instance, that C_J(2,1) = 1/3."
- **The 1987 guess is false (lead-verified; gate pending).** The lead verified a 16-word code of length 11 for the trapdoor (M=1, K=2) with unknown start (<LAB>/zeroerror/lead_ak/lead_check.py; 0 confusable pairs over all start-state pairs, 2-fold concatenation of length 22 also 0, with positive controls), giving C_J(2,1) >= log2(16)/11 = 4/11 > 1/3. A prior-art gate on whether this was refuted since 1987 is RUNNING; no "new" or "first" claim until it returns. (This is a no-feedback result, separate from the feedback theory above; ZE ref item 4 independently re-derived a 172-word code at length 22, lifted to M=1 and M=2, with 0 confusable pairs.)

## Files (zeroerror/proof/)
- nstar.py: N* recursion, checked against all tables, property checks, lambda.
- verify_c2.py: independent stretch-and-cut solver, window-law check, constructive Bellman-Ford sender, negative control.
- unknown_game.py: interval-chip unknown-bag solver.
- unk_M1.txt, unk_M2.txt, unk_M3.txt: its outputs.
- kcolour.py: K-colour corner-cover bound and comparison.
- zeroerror/referee_c1/: referee's own solvers (rc1_game.py, rc1_nstar.py, rc1_kcol.py, rc1_unk.py) and outputs.

Run with `python <MEMCAP> 4 py -3.11 <script>`. Peak memory was 0.03 GB, and every script runs in under 3 minutes except unknown M=1 T=10 (86 s) and M=2 T=12 (75 s).
