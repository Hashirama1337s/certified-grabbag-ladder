# REFEREE-TD2C: hostile referee on PROOF-TD2C.md + verify_fb_dual.py (draft, unsealed)

Referee seat, 2026-12-18. Files under review were not edited. Verdict: **FIXES THEN SEAL**.

## In plain words
The main argument is sound. If a single number U satisfies the Bellman inequality at every (state, context, input),
then no feedback code can do better than U, whatever the starting state and whether or not it is known. The M = 2
certificates do satisfy it. I re-checked them with my own code, and they sit well below the trapdoor floor. One real
error: the draft says the published trapdoor floor is 0.5749320. The certified floor is 0.57493196741521, and
0.5749320 is that value rounded UP. The verdict script hard-codes the rounded-up value. The conclusion survives,
because the margin is 8.7e-4 even at k = 1, but the stated chain "0.5749320 <= C_1" is not proved and has to be
corrected before sealing. The method itself is standard prior art (the duality upper bound with an output-context test
law). The new part is applying it at M = 2 and comparing the result with our trapdoor floor.

## Claim 1: Step 3 (chain rule + cross-entropy, feedback, initial state): CORRECT WITH FIXES (notation only)
- Fix s. Given (message, Y^{t-1}) the input X_t = f_t(message, Y^{t-1}) is fixed. By eq. (13) (src line 414, OPENED),
  Z_{t-1} is then a deterministic function of (s, X^{t-1}, Y^{t-1}), so Y_t ~ W(.|Z_{t-1},X_t). The context Q_{t-1}
  is a function of Y^{t-1} once the start word q_0 is a fixed constant. So H(Y_t|Y^{t-1}) <= H(Y_t|Q_{t-1})
  <= E[-log2 T(Y_t|Q_{t-1})] (conditioning, then Gibbs). Subtracting gives E r(sigma_{t-1},X_t). Valid.
- Step 4: (B) is required for BOTH x, so any message- or output-dependent rule is covered. The telescoping gives
  nU + h(sigma_0) - E h(sigma_n) <= nU + span(h). Valid. (B) is checked on all states, reachable or not (stronger).
- Steps 1, 2, 5: Fano log2 J(1-P_e(s)) - 1 <= I(.|s) is correct. Codes under the worst-state criterion (14) have
  P_e(s) <= P_e -> 0 for every s, and known-state codes are bounded state by state. So C <= C^fb <= max_s C^fb,known(s) <= U holds.
- Fixes: (a) Q is used both for the message and for the context. Rename the context c_t. (b) State that q_0 is a
  fixed constant. (c) Note that Definition 1 encoders are deterministic, so "X_t fixed" is literal.
- Prior art (method): the converse is the dual-capacity / duality upper bound with a Markov output test law on a
  de Bruijn Q-graph. Chen-Sakai say so themselves. OPENED, src/arxiv-2611.24700.txt:1620-1622: "the single-letter
  upper bound of Sabag, Permuter, and Pfister [43] and the duality upper bound [44] apply to its feedback capacity
  with an initial state known to both terminals, and therefore to Cfb M,K." The proof must cite [44] (and
  arXiv:1911.02113, OPENED title "Computable Upper Bounds on the Capacity of Finite-State Channels") as the method.
  It must not present the bound as new.

## Claim 2: kernel matches Chen-Sakai: CORRECT
OPENED, src line ~398, eq. (12): "W(i | z, x) := (z_i + 1{i}(x)) / (M+1)". Next lines: "the next state is z + e_x - e_i".
For K = 2 with z = number of colour-1 balls and x = 1 meaning colour 1, this is W(1|z,x) = (z+x)/(M+1), z' = z+x-y,
which is `verify_fb_dual.py:34-41`. M = 1 is the trapdoor (Example 1). My own check enumerates the balls one by one
(a different formulation) and reproduces the transitions.

## Claim 3: checker: CORRECT
- Completeness: z in 0..M, q in 0..2^k-1, x in {0,1}. For M=2,k=1 that is 12 state-actions, and all 12 are printed.
  The context update `((q<<1)|y)&mask` is consistent with the indexing of T and h. Zero-probability outputs are dropped.
- Rounding: Arb upper endpoint, then ceil to 2^-64 for both log2 W and -log2 T, multiplied by W >= 0, exact
  Fractions after that. This is the safe direction. `ceil_dec` prints rounded up. T is checked to lie strictly in (0,1).
- Re-run (memcap 6), with the TRUE floor as the claim (`--claim 0.57493196741 --null`):
  M2_k1 U_up <= 0.574062957915, ACCEPTED, 3 nulls REJECTED; M2_k2 U_up <= 0.554394152747, ACCEPTED;
  M2_k8 U_up <= 0.543264360099, ACCEPTED, nulls REJECTED (1032 / 407 violated); VERDICT PASS on all three.
- Independent code (scratch folder ref_td2c/indep_check.py: ball enumeration, mpmath 60 digits, tuple contexts):
  M2_k1 U = 0.57406295791484255318; M2_k2 U = 0.55439415274621847124; M2_k8 U = 0.54326436009870882068;
  M1_k8 U = 0.69475073414452542993. These agree with the checker to every printed digit.
- Hand check, M2_k1 row z=1, c=0, x=1: bag {1,0,1}, so y=1 w.p. 2/3 (to z=1, c=1) and y=0 w.p. 1/3 (to z=2, c=0).
  T(1|0) = 0.328242, h = [0, 1.03315, 0.344389, 0.344416, 1.03310, 6.1e-7]. Then r = 0.34449,
  E h' = 0.573977, and r + E h' - h = 0.57408 by hand, against 0.5740630 exact (hand rounding).
- Binding is genuine: the per-state best-action values agree across all 6 states to 7.4e-13 (Bellman equality, no
  slack state). For k=8 the spread is 1.8e-12.
- Sanity floor (POST HOC, non-rigorous Monte Carlo, i.i.d. uniform input): M=1 0.50215, M=2 0.31415 bits. Both are
  below their ceilings. Positive control P3/P3b: M=1 k=8 gives 0.694750734 >= log2 phi, 5.1e-4 above it.

## Claim 4: link C_1 >= 0.5749320: WRONG AS WRITTEN, true with the corrected number
- The certified floor is 0.57493196741521 (BAR-PUSH1.md:1, RESULT-PUSH1 P1, published README "0.5749319 <= C").
  0.5749320 is 3.3e-8 ABOVE it. PROOF-TD2C §3, BAR-TD2C (claim line 12, P1, P2, P2b) and
  `verdict_td2c.py:9 FLOOR_C1 = Fraction("0.5749320")` all use the rounded-up value, and the verdict script
  also passes `--claim 0.5749320` at line 19. That is an instrument bug: it is in the unsafe direction for a floor.
- Capacity notion: PROOF-LB1 Lemmas 0 and 3 bound lim_n (1/n) I(X^n;Y^n|S_0=s) for the 1911.02113 convention
  (y = x or the retained ball, each w.p. 1/2), which is the same channel as Chen-Sakai M=1. Eq. (102) (OPENED,
  src ~1790: "C_{M,K} = lim 1/n max I(X^n;Y^n|S0=s) ... does not depend on s") equates that limit with the
  worst-state operational C of (14). So the notion matches. Gallager's theorems are CITED via Chen-Sakai App. A and
  were not opened. PUSH1's own chain (LB3 kernel) is inherited and NOT CHECKED here.
- Fix: replace 0.5749320 with 0.57493196741 (or 0.5749319) everywhere above, then re-run. The margins become
  8.690e-4 (k=1), 2.054e-2 (k=2) and 3.167e-2 (k=8), so P2's ">= 0.030" still passes. POTHOLE in the published
  release too: PAPER.md:109 ("certified floor 0.5749320") and the lab memory line "0.5749320 <= C" round a floor up.
  Note it plainly and do not re-issue a DOI for it.

## Claim 5: scope: CORRECT WITH FIXES
OPENED, src line ~1684: "Finally, it is open whether both capacities are nonincreasing in M." The result gives strict
C_{2,2} < C_{1,2} and C^fb_{2,2} < C^fb_{1,2} (the latter is also immediate from 0.5433 < log2 phi). That is the
M = 1 to 2 step for K = 2 only. Fix: say "K = 2, M = 1 to 2" every time. Do not say "settles the first case of the
question", which ranges over all M (and K). Do not call the converse method new. NOT CHECKED: whether any earlier
paper already printed an M=2 grabbag or chemical-channel bound below 0.575. Run a quick prior-art gate
(Chen-Sakai refs [32], [33], [44]; Zenodo) before any release wording.

## Blocks release
Release is blocked only by the floor value. FLOOR_C1 and the `--claim` in verdict_td2c.py, and the 0.5749320 in
PROOF §3 and in BAR claim/P1/P2/P2b, must become 0.57493196741 before sealing. The method-prior-art citation ([44],
1911.02113) and the "K = 2" scope are required wording fixes.

## Single next strike
Correct FLOOR_C1, seal the BAR with fresh hashes, then have a blind replicator certify M=2 from the written spec.
Separately, try the M = 2 to 3 step: certify the M = 3 dual (cert_M3_k8 exists) against a certified C_2 floor.
