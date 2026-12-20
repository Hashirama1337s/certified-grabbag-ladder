# REFEREE: NOTE-CONCAT (4/11 at all lengths) and LIMIT-L (slope-capped channel), 2026-12-20

Seat: hostile referee. Light compute only, under memcap (peak 0.81 GB). Scratch checks are in
[a scratch folder on the lab machine, redacted] (chkA.py, chkA.out, lead.out).

## In plain words
The concatenation note is right. Gluing the 11-symbol code end to end keeps it error-free, because each block's
outputs depend only on that block's inputs and on a starting bag the code already beat in every case. I checked this
three independent ways and found zero failures. The limit-channel report's two upper bounds hold up: I re-derived the
feedback cap 2^(-1/3) and the no-feedback water-filling cap 0.53366 nats. Its lower bounds and its "best policy"
are simulation estimates, extrapolated in dt. They are honestly labelled, but a few words promise more than the
data shows: "floor", "best", "sharp optimum", "190 sigma", and some scan numbers have no saved output.

## (A) NOTE-CONCAT-2026-12-20.md

**A1. Confusability definition: CORRECT.** lead_check.py:8-20 runs the product automaton over all 4 start pairs and
follows only equal outputs. That is exactly "Y(s,x) and Y(s',x') meet for some s, s'". My independent rebuild
(chkA.py) compared brute-force output sets, the range criterion range(D) <= 2M (ZERO-ERROR P2) and the automaton
on all 2016 pairs of length-6 words: 1547 confusable, **0 mismatches**. The negative control (range <= 1) gave
882 mismatches, so the check can fail.

**A2. Code, rerun: CORRECT.** The 16 words match alpha_unk_M1_n11.txt exactly. Brute force finds 0 confusable
pairs, the range criterion finds 0, and the minimum pairwise range(D) is 3 (> 2M = 2). lead_check.py reruns to 0 / 0,
and both of its controls return True.

**A3. Concatenation with carried-over state: CORRECT.** Take two sequences that first differ at block k. The block-k
outputs lie in Y(s_k, x_k) and Y(s'_k, x'_k) for some reachable s_k and s'_k, and these are disjoint for all pairs.
Causality (step 1) holds because y_t depends only on the state and inputs up to t. Adversarial boundary test:
every pair u+w_i, u+w_j (same first block, so the boundary state is arbitrary) gives 0 confusable. Random samples
of 20,000 differing pairs at m = 3, 4 and 6 blocks also give 0.
Fix: this is a second proof of ZERO-ERROR-2026-12-19.md:81 (P5b, "D restarts from 0 ... products of codes are
codes"). Say so, so the release does not present it as new.

**A4. Padding and the limit: CORRECT, and stronger than stated.** Appending any tail keeps the code zero-error:
outputs are causal, so the prefixes are already disjoint (checked: 0 confusable even with different tails). So
alpha_n >= 16^floor(n/11). Supermultiplicativity plus monotonicity gives, by Fekete, lim (log alpha_n)/n =
sup >= 4/11. Padding is not even needed. 4m/(11m + r) -> 4/11 is correct, and log2(16)/11 = 0.36363636.

**A5. Labelling: CORRECT WITH FIXES.**
(i) NOTE:30-31 calls the 256-word 2-fold check a "positive control". It is a consistency check of the claim. The
positive controls are lead_check.py:27-28 ({00,11} and 0 vs 1 must be confusable). Relabel.
(ii) The prior-art sentence (NOTE:5-7, 33-35) is supported at ABSTRACT level only. arXiv 2606.26905 abs says:
"The criterion replaces the global all-length confusability problem by finitely many local checks between blocks."
arXiv 2607.19566 abs says: "introduce extinction depth, which tracks unresolved first-block pairs through later
block extensions" and "at one common finite horizon certifies correction at every length". Tag both ABSTRACT.
Soften "build their whole method around this trap" to "address this issue".
(iii) The AK IV.2 setting ("none of the participants knows S0 and that S0 can vary arbitrarily", from
gate/PRIOR-ART-AK, OPENED by the lead, not by me) is covered, because the check spans all start states.

## (B) LIMIT-L-2026-12-19.md

**B1. Variance identity (1a): CORRECT WITH FIXES.** I re-derived the noise coefficient of dV. It is
E th^3 - 3m E th^2 + 2m^3 = mu3, as stated.
Fix at line 31: with feedback, theta depends on past W, so the bias and noise terms of the windowed estimator are
correlated. Use MSE <= 2(tau^2/4) + 2/tau. The conclusion is unchanged.
Fix: label "PROVED (sketch): Kushner-Stratonovich with feedback drift and integrability of mu3 dnu assumed".

**B2. FB cap 2^(-1/3) = 0.79370 nats = 1.14507 bits: CORRECT WITH FIXES.** The chain Cov <= E|th-m| <= sqrt V,
then Jensen twice, gives <EV>^(3/2) <= 2 and so rate <= 2^(-1/3). The converse runs through KZZ plus Fano. The
arithmetic is confirmed (theory.py: 0.7937005260, 1.145068 bits). The fix is only the regularity label from B1.

**B3. No-FB cap (3pi/2)^(1/3)/pi = 0.53366 nats = 0.76991 bits: CORRECT WITH FIXES.** I re-derived it:
the constraint 2W^3/(3pi) = 1 gives W^3 = 3pi/2, and the rate is (1/pi) W int_0^1 (-log u) du = W/pi.
Quadrature 0.5336589998 matches.
Fix at line 63: "the standard result" is uncited. Gaussian optimality and the spectral formula for a
non-stationary integrated input need a named theorem (finite-T eigenvalue / Szego argument). Until then, write
"PROVED modulo the cited Gaussian-channel theorem". The non-attainment argument (subadditive d(tau), and
3 j1(x)/x = 1 - x^2/10) is correct.

**B4. OU surrogate "exactly 0.5 nats" (line 68): CORRECT (now proved).** Let a = P11 of the 2-D Riccati
equation. The equation reduces to 2 beta - beta a^2 (beta + a) - a^4/4 = 0. At beta = 1/2, a = 1 solves it, and
dF/dbeta = 2 - a^2(beta + a) - beta a^2 = 0 there, so it is the maximum. Rate = 1/2 exactly. A telegraph
surrogate at lambda = 8 of 0.174866 confirms 0.17487.

**B5. Static kappa <= 1 and the median D-identity (1c): CORRECT.** I re-derived the drift
-D^2/(4 p(med)). The key step is E[sign(th - med)(th - m)] = D at the median. The 0.3% Lyapunov figure (1.5826) is
**UNVERIFIABLE**: lyap.py saved no output. It is labelled HEURISTIC, which is fine.

**B6. FB lower end 0.6486 nats / 0.9357 bits, "floor" 0.9339: CORRECT WITH FIXES.** Rerunning analyze.py
reproduces 0.64856 +- 0.00064 (stat), sys 0.00015, 0.93568 bits.
(i) The 2-sigma floor at line 10 drops sys. With sys it is 0.6471 nats = 0.9336 bits. The NOFB floor does
include sys (0.46318 = 0.668 bits), so apply the same rule to both.
(ii) "Reliable floor" is the wrong word. The finite-dt values are <V>dt/2, which is at least the per-step
discrete MI (the ladder falls with dt: 0.65108, 0.64967, 0.64948, 0.64872). The discrete model also drops the
in-step v dt^2/2 term. Call it "estimate - 2 sigma (NUMERICAL)", never a bound.
(iii) Positive control at line 87: "+- 0.00001" hides the analysis's own sys of 0.00123. Report it, or fix the
|lin - finest| rule.

**B7. "Best feedback policy = median split": CORRECT WITH FIXES (overclaim).** Only 6 families were
laddered. qclip a = 8 gives 0.64679 +- 0.00128 +- 0.00331, which ties with the median within 1 sigma.
The quantile scan (q = 0.40/0.45/0.50) and the alpha-mix scan come from dt = 0.02 probes with no saved output, so
they are **UNVERIFIABLE** (doctrine #54). The same goes for the "0.6506 vs 0.6495 two code paths" check. Those two
paths also share one filter file, so they are not independent.
Fix: write "best found among those tested". Drop "sharp local optimum" unless the probe output is saved.

**B8. Sign(theta - mean) trap: CORRECT (NUMERICAL), with fixes.** The rerun gives 0.28853, 0.24579 and 0.21266
(still falling), with linear extrapolation 0.19124 and quadratic 0.17170. At dt = 0.01 it is already about 0.44
below the median split, so the trap is real in the discrete model. Fixes: the clump-pinning mechanism (line 117)
is HEURISTIC, so label it. T = 5000 with a burn-in of 20 is short for a metastable policy.

**B9. "Feedback strictly increases capacity ... about 190 standard errors" (line 15): CORRECT WITH FIXES.**
(0.64856 - 0.533659)/0.00064 = **179.5**, not 190. The margin of 0.115 nats is about 75 times the sys term, so
NUMERICAL-robust, but it is not proved.

**B10. NOFB lower end 0.4660 / 0.668 bits: CORRECT WITH FIXES.** The nofb_run filter is exact for the
(state, position) chain, the Erlang chain is right, and the numbers reproduce. Concerns:
(i) The ladder for ('erl',1,2.4) kinks at dt = 0.005 (0.46198 -> 0.45764, a step twice the previous one), so the
linear Richardson fit is not clean for every row.
(ii) "k = 4, 5 are lower" (line 134) is an overclaim. nofb_sweep.jsonl has k = 5 only at means 1.0 and 1.5, and
k = 4 only at 4.0, never near the peak at 3-3.5.
(iii) There is no two-sided positive control for the NOFB filter. The lambda = 8 case only tests "below surrogate".
Other numbers check: Erlang-2 0.471-0.473, birth-death <= 0.421, mixed <= 0.450.

**B11. Ratio window [1.213, 1.714], 1.392, 1.487: CORRECT** (recomputed: 1.2129, 1.7143, 1.3918, 1.4873).
These ratios mix PROVED and NUMERICAL ends, as labelled.

## What blocks release
- (A) Nothing blocks it. Add the P5b cross-reference, relabel the control, and tag the prior-art sentence ABSTRACT.
- (B) Nothing is wrong, but these must not go out as worded: "reliable floor", "best feedback policy",
  "sharp local optimum", "190 sigma", and unsaved scan numbers presented as data. No numerical lower end may be
  phrased as a bound on c_fb or c.

## Single next strike
Make the FB lower end a genuine achievable rate at a fixed dt. Include the v dt^2/2 term in the likelihood, so the
discrete model is an integrate-and-dump restriction of channel L. Estimate the per-step mutual information by the
log-likelihood-ratio average, not <V>/2, at dt = 0.02 for the median split. If that estimate minus 3 sigma beats
0.53366, then "feedback strictly increases capacity" stops depending on Richardson extrapolation and holds up to
Monte Carlo error alone.
