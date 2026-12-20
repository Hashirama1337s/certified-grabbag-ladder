# REFEREE: PROOF-C1-2026-12-19.md (hostile referee seat, 2026-12-19)

Checks: <LAB>/zeroerror/referee_c1/ (rc1_game.py, rc1_nstar.py, rc1_kcol.py, rc1_unk.py; out_*.txt). All solvers are my own and built straight from the eq. (12) transition rule. They do not use stretch-and-cut and import no seat code. M=4 was not computed as a game (only the N* recursion).

## In plain words
The main result holds. With feedback and a known bag, the number of messages that can be delivered with certainty follows the min-over-splits recursion. The rate is log2 of the balanced root. I re-derived every step of the sender, adversary and growth-rate arguments and found no gap. My own game solver agrees with the recursion everywhere I could compute it. What needs fixing is wording: one sentence about the sealed M=4 test is wrong in detail, the "K-colour law is false" passage mixes up a bound with an exact value, and two remarks are numerical but are not labelled as such. I found no prior art for M >= 2. That search is a floor, not a clean gate.

## Verdicts

**1. Lemma 1 (stretch-and-cut): CORRECT.**
The source (arxiv-2611.24700.txt L398-401, eq. (12)) gives W(i|z,x) = (z_i + 1{i}(x))/(M+1), with next state z + e_x - e_i. So for K=2, output y is possible iff that colour is present among the j+x ones and M+1-j-x zeros. With p = j+x, output 0 needs p <= M, so it cuts the right end (cell M+1). Output 1 needs p >= 1, so it cuts the left end, then everything shifts down by one. Zero error means at most one message is still alive at time T. A chip on a cut cell is a message under which that output has probability 0, so it is correctly treated as dead. The prefix-sum bijection is exact: with r_p = S(p) - V(p) in [0, n_p], V(M+1) = total.

**2. Theorem A (window law): CORRECT.**
- (P) is proved for every M and u, not just checked. Put a'' = M+2-b' >= a'. Then u - a'' >= b'-1 >= 0, and the definition plus monotonicity finish it.
- Lemma 3: a window [i,k] of v gives the constraint V(k) - V(i-1) <= N*(T-1+k-i) = D(k-(i-1)), with no off-by-one. Subadditivity of D along a path of length <= M+2 is (P) with u - a' = T-2+d1 >= T-1 >= 0. The excluded pair (-1, M+1) gives min_m [N*(T-1+m) + N*(T-1+M-m)] = N*(T+M), because u = T+M >= M+1. Each cycle reduces to the window [j+1, k-1] of n.
- Lemma 4: a violated window maps to [i, k+1] in child 0 or [i-1, k] in child 1. The bound index is unchanged, N*(T+k-i). The whole-row case is correct. Base W_0 = {total <= 1} is correct.
- Fix (cosmetic): also list the cycle with k = j (source -> j -> source), whose weight is n_j >= 0.
- Evidence (out_M1/M2/M3.txt): pile N(T) equals N*(T) for every start j0, with 0 mismatches. That covers M=1 T<=9 (55), M=2 T<=9 (12) and M=3 T<=10 (9). The random window test found 0 mismatches in 2700, 2700 and 1500 cases. The exhaustive test at T<=7 found 0 mismatches in 1170, 1031 and 1972 cases. Negative control (N*[M+3]+1): 7, 3 and 2 mismatches, so the test can fail.
- Limit check: M=0 gives a=b=1, N=2^T, which is 1 bit, as expected for a noiseless channel.

**3. Theorem B (rate): CORRECT.**
- Upper bound: the min is <= the balanced term, and lambda^(u-a0) + lambda^(u-b0) = lambda^u.
- Lower bound: f(a) >= 1 for every integer split, because the function is convex and symmetric with minimum f(a0) = 1. So every split, not only the balanced one, satisfies the induction lambda^(u-M). That is why the winning split does not matter.
- rc1_nstar.py confirms the bounds and (P) for u < 300 at M=1..12, and log2 lambda = 0.694242, 0.5, 0.405685, 0.333333, ...
- The corollary ratios 1.389, 1.5, 1.623 and 5/3 recompute.

**4. C3 bracket: CORRECT WITH FIXES.**
- U1: transitions shift every state by x-y and trim only the ends, so the sets stay intervals. My set-based solver asserts this and found only interval types (3 for M=1, 6 for M=2).
- Simulation lower bound: correct. Note that (l, r) can also stay unchanged (inputs 0/0 and 1/1); the text says a step always moves by (-1,+1) or (+1,-1). The cap keeps the real lives <= the simulated lives. Death means l <= 0 or r <= 0, through the hi = -1 / lo = M+1 representation. The start is a pile at cell M of the 2M-row, which Theorem A covers for every j0.
- Supermultiplicativity: correct.
- My values: N_unk(M=1, T=1..10) = 1 1 2 2 4 6 11 17 28 46, and N_unk(M=2, T=1..10) = 1 1 1 1 2 2 2 4 5 7. Both match the seat. log2(46)/10 = 0.5523562.
- Fixes: (a) add the zero-change step to U1's description. (b) The "1/2 no-feedback" comparison rests on Ahlswede-Kaspi, which is cited through Chen-Sakai L1535-1537 (ABSTRACT-level secondary source, not opened). Label it that way.
- NOT CHECKED: M=3 values and the counterexample "6 < 7 at T=13".

**5. K colours: CORRECT WITH FIXES.**
- Theorem K: correct. Inside {v >= c}, an output y with c_y >= 1 keeps every chip there and shrinks c by e_y, whatever the sender does. The cover is of all of Delta_{M+1}, so it does not depend on the lift. For (1,3), a hand calculation of the covers (3,0), (2,1), (1,3), (0,6) gives bound values 3, 6, 15, 33, 78. The roots recompute: log2((1+sqrt13)/2) = 1.2033739 and log2 3. The lower bounds recompute: 0.9884562, 0.6167400 and 1.1073093.
- Supermultiplicativity needs the minimum over start states. (1,3) and (1,4) are symmetric. For (2,3), the seat's table gives 13 for both orbits, (2,0,0) and (1,1,0). State this.
- Counterexample: my solver (out_kcol_13.txt) gives pile N(T) = 1, 3, 6, 13, 28 for T=1..5, the same from every start. So N(4)=13 and N(5)=28 are confirmed. N(6)=61 is NOT CHECKED.
- **Fix:** "V(3) = 15" is the recursion bound, not the exact value. The exact V(3) (maximum over all positions) is **13**. Reword to: "the corner-cover bound is not tight: exact V(3) = 13 < 15, and pile N(4) = 13." Also, the claimed "K-colour window law" is never written down as a formula. Write it down before calling it false.
- POST HOC, UNTESTED curiosity: at (1,3) the exact V(T) equals N(T+1) for T=1..3 (3, 6, 13 against 3, 6, 13). So "one cell of spread is worth one use" may survive for K=3. This supports Conjecture K.

**6. Prior art: NOT FOUND (floor only).**
- Zhao-Permuter 0907.1956 (OPENED, abs): "the zero-error capacity in this case can be obtained through the solution of a dynamic programming problem". The abstract gives no bag family and no closed form.
- PCVW cs/0610047 (OPENED, abs): "the feedback capacity of the trapdoor channel is the logarithm of the golden ratio". Its ISIT 2007 zero-error paper: title only (Crossref, no abstract).
- Chen-Sakai L1646-1647 (OPENED, local): "Non-uniform drawing probabilities have been studied for a single retained ball under the name chemical channel [31]". So the chemical-channel zero-error result covers M=1 only.
- One search on liar and chip games (SNIPPET): Spencer-Winkler liar machine; Dumitriu-Spencer liar game over a channel (memoryless). No window law for a two-ended bounded walk.
- Stretch-and-cut resembles a liar game where the lie count is a walk confined to [0, M] and the adversary removes chips from both ends. I did not find this theorem anywhere. The gate is still owed: Zenodo full text, the citers of PCVW 2007, and the Spencer and Berlekamp chip-game literature ("liar game" with bounded or two-sided lies, "Ulam game with memory").

**7. Sealed ZE4 linkage: CORRECT WITH FIXES (no goalpost moved).** BAR-ZE4 seals 32, 43, 54, 64, 86, 107. My N* gives N*(17..24) = 22, 27, 32, 43, 54, 64, 86, 107, which matches. Two wording errors:
- (a) PROOF section 2 says N(20) = 43 because "the minimum is achieved by both splits". That is false at T=20: 2N(17) = 44, so only (2,4) reaches 43. At T=21 the two splits tie (54 = 54).
- (b) BAR-ZE4's parameters field says M=4 is "the only bag size where the min ... switches ... infinitely often". That is false as an observation. For u <= 1500, the non-balanced split strictly wins 498 times for M=4, 595 for M=8, 496 for M=10 and 635 for M=12, still happening at u ~ 1500. For M = 2, 5, 6, 7, 9, 11 the last strict win is at u = 5, 10, 17, 13, 21, 33.

The 131 wins for u <= 400 (M=4) recompute. Both "infinitely often" and "finitely many" are NUMERICAL and must be labelled so. Fix (b) by disclosure in an amend file. It is not a scored item, so the verdict is unaffected.

## Blocks release
Nothing in the mathematics. Before any "new" claim:
1. The fixes in items 4, 5 and 7.
2. The full prior-art gate (Zenodo, citers of PCVW 2007, the liar-game literature).
3. ZE4 settling.

## Next strike
Prove the window law's K-colour analogue at (M,K) = (1,3), or kill it. Use the exact data that V(T) = N(T+M). First compute the exact winnable region on Delta_1 for T <= 4, then fit and seal the family of regions before T=6.
