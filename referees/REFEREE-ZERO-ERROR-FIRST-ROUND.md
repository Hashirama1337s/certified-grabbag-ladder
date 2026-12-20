# REFEREE: ZERO-ERROR-2026-12-19 (grabbag zero-error, with and without feedback)

Referee seat, hostile but fair. Checks in <LAB>/zeroerror/referee/ (ref_conf.py, ref_fb.py, ref_c2.py, ref_codes.py, *.out). All runs under memcap 4 GB, peak 1.03 GB. The M=4 feedback game was not run.

## In plain words
The maths holds up. I proved the "possible output" rule and both confusability rules by hand. My own brute force (a different method: tracking pairs of bags) agrees with them in every case, for K = 2, 3, 4 and for both ball orders. I recomputed the feedback game in my own code and got Fibonacci for M = 1 and 1, 1, 2, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64 for M = 2. The seat's "frontier law" (C2) also passed an exhaustive M = 2 test. What needs fixing is wording. Three sentences state conjectures as facts. The M = 4 data do not support C1's formula. One gate cell rests on a paper nobody opened. The seat also missed its strongest proved result: feedback strictly beats no feedback for every M from 1 to 6.

## Verdicts

**1. P1 (reachability): CORRECT.** Necessity holds because the bag never holds more colour-c balls than s_c + I_c(t). For sufficiency, after the insertion at use t the bag holds s_c + I_c(t) - O_c(t-1) >= O_c(t) - O_c(t-1) = 1 ball of colour c = y_t. The convention matches eq. (12): insert, then draw from M+1 balls. Brute force: ref_conf.out shows 9,377 (x, s, y) triples for (M,K,n) = (1,2,5), (2,2,4), (1,3,3), (2,3,3), with 0 mismatches.

**2. P2 (confusability): CORRECT.** The greedy path exists iff sum_c A_c(t) >= t: some colour always has room, and the cap A is nondecreasing.
- Known state: the sum is M + t - (1/2)||I - I'||_1, with no dependence on s. Correct.
- Unknown state, K=2: with a = s_1 - s'_1, the sum is M + t - |a + D(t)|. An integer a in [-M, M] with |a + D(t)| <= M for every t exists iff range(D), with D(0) = 0 included, is <= 2M. Correct.

The referee's own product-automaton check covers ITD at (1,2,8), (2,2,8), (3,2,8), (1,3,5), (2,3,5), (3,3,4), (1,4,4), and DBI at the same sizes. The DBI criterion is the same with the last prefix dropped and b = M+1. Result: 0 mismatches for known state (every state) and for unknown state. Two caveats: K=3 unknown was compared against the exists-s,s' form, and DBI with K>=3 unknown had no closed form to test. The mutants miss as they should: M-1 gives 2,987 mismatches and range 2M-1 gives 560.

Fix: the seat cites L1535-1537. Python splitlines (latin-1) puts the remark at L1556-1558, while grep and `\n` numbering put it at L1536. State which numbering is used.

**3a. P3: CORRECT.** A simpler proof: at the end of the first differing block, I - I' = (M+1)(e_c - e_d), so the half-L1 distance is M+1 > M.

**3b. P4: CORRECT.** Within a block, two strings at offset j <= M have half-L1 prefix difference <= j <= M, and the difference is 0 at block ends. So each group is a clique under P2 known. Covering the length-n graph itself (memory included, no product structure needed) by cliques gives alpha_n <= #cliques. The limit M=0 gives log K. Note that for K=2 the bound reads log(M+2)/(M+1), weaker than AK. Say so.

**4. P5: CORRECT WITH FIXES.**
- (b) Gluing is valid. Confusability of the glued words is exactly range(D) over the whole word, which already covers every unknown junction state (P2 is an iff over all s, s'). If u ≠ u', the prefix range already exceeds 2M. If u = u', D on the suffix restarts at 0.
- (c) The lift is valid: (M+1) range(W) >= 2M+1 iff range(W) >= 2.
- Rechecks: the referee's own edge-formulation MILP gives range-2 alpha = 2 2 4 6 10 16 30 52 94 172 for n = 2..11 (dual = primal, ref_codes11.out). The referee's own 172-word code, lifted to M=1 (length 22) and M=2 (length 33), has 0 confusable pairs on the channel automaton under every initial state. The seat's 16-word code also has 0 confusable pairs.
- Fixes:
  - (i) P5(a) is "PROVED given AK 1987", and AK was not opened. It is only quoted via Chen-Sakai.
  - (ii) "Exact optimum" of 16 at n=11 is a floating-point MILP optimum from the seat's solver, not a certificate. The referee did not re-derive it.
  - (iii) No saved output exists for the seat's range-2 run (172), and none for known M=1 K=2 alpha. Save them.

**5. Feedback game: CORRECT WITH FIXES.**
- The definition (sender sees outputs and knows the state; decoder must be certain against every possible removal) is correctly coded. The transitions check out, and the colour-swap symmetry and the pruning rules are valid.
- Independent frontier-array solver (ref_fb_M1.out, ref_fb_M2.out, ref_c2_M2.out):
  - M=1: 1 2 3 5 8 13 21 34 55 89 144 233 (T=1..12).
  - M=2: 1 1 2 2 3 4 6 8 12 16 24 32 48 64 (T=1..14), the same for every start state.
  - C2 at M=2, exhaustive for T=1..12: 67,443 configs, 0 mismatches.
- Errors:
  - (i) The report says "N(T) = 2N(T-2) from T=5" for M=2, but N(5) = 3 while 2N(3) = 4. It holds from T=6.
  - (ii) M=1 K=3 has T=6: 61 (chipK_M1K3_T6.txt), which the report omits.
- PCVW: the M=1 match is fine as a positive control, but the source is SNIPPET only. Chen-Sakai (OPENED, L1646-1647 grep numbering): "Non-uniform drawing probabilities have been studied for a single retained ball under the name chemical channel [31]." So PCVW covers M=1 only.
- **Missed theorem.** With known state, concatenation is valid: the decoder knows the message, hence the inputs, hence the state, and N(T) does not depend on the start state. So C0F >= log2 N(T)/T rigorously:
  - M=2: log2 96/15 = 0.4390 > 1/3
  - M=3: log2 49/16 = 0.3509 > 1/4
  - M=4: log2 27/18 = 0.2642 > 1/5
  - M=5: 4/18 = 0.2222 > 1/6
  - M=6: log2 12/20 = 0.1792 > 1/7

  Feedback strictly raises zero-error capacity for M = 1..6. This is computer-assisted, given AK's upper bound for no feedback. Promote it to the headline.

**6. Conjectures: C1 CORRECT WITH FIXES; C2, C3, C4 CORRECT AS LABELLED (C3 wording fix).**
- C1 fits M=1, 2, 3 and M=5 (T=11..18) exactly.
- M=4: 2N(T-3) fails at T=12 (7 vs 8), T=14 (11 vs 12) and T=18 (27 vs 28). The (2,4) recursion fails at T=13 (8 vs 10) and T=16 (16 vs 18). Growth over the last 6 steps is (27/7)^(1/6) = 1.2523, against 1.2599 for C1 and 1.2720 for (2,4). The data support neither.
- M=6 (C1 says 2N(T-4)) also fails at T=15 and T=17.
- So "M=4..6 consistent" must become "M=4, 6 not exact; asymptotics undecided". The magic-trick line "a Fibonacci-type sequence for every bag size" is WRONG as stated.
- "Ratio tends to 2" is fine as a conjecture that follows from C1.
- C3 "seems to cost nothing": the M=1 data run 11, 17, 28 against the known-state 21, 34, 55. The rate is undecided from 9 terms. Say "growth ratios not inconsistent with no loss".
- C4 rests on n <= 6 only, and alpha_5 = 13 > 9. Label it weak.

**7. Gate: CORRECT WITH FIXES.**
- AK (SNIPPET, catalog abstract): "We give optimal coding strategies for nonprobabilistic permuting (especially, 'trapdoor') channels". The alphabet size and the initial-state assumption are unknown.
- Required wording: "K >= 3 and unknown initial state: no value in any source we opened; Ahlswede-Kaspi (1987), not opened, treats permuting channels in general and may cover these."
- Feedback M >= 2: Zhao-Permuter (abs OPENED, paraphrase) assume the state is known to both ends. The grabbag decoder does not know it, so the DP does not apply directly. Their examples are unseen. PCVW is M=1 only (Chen-Sakai L1646). Say: "not found in PCVW (M=1 only) or the Zhao-Permuter abstract; their full examples not checked."
- Plain-words fixes: "For M = 2 the rate is exactly 1/2 bit" must become "conjectured 1/2 bit (lower bound 0.439 proved)".

## Blocks release
1. Fix the three conjecture-as-fact sentences (M=2/M=3 "exactly", "for every bag size", "costs nothing").
2. Open Ahlswede-Kaspi 1987 (IEEE TIT 33(3):310-314) before claiming anything for K >= 3 or for an unknown state. A PDF may be at math.uni-bielefeld.de/ahlswede/homepage/public/29.pdf (SNIPPET, not opened per brief).
3. Save the missing outputs (range-2 run; known M=1 alpha).

## Single next strike
Prove C2 for M=2. It is exhaustively true for T <= 12, and it would turn C1 at M=2 (C0F = 1/2 exactly) into a theorem. Alongside it, add a matching upper bound argument (interval-sum adversary). Without it, every feedback "value" stays a lower bound.
