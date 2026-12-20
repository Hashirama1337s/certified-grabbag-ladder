# REFEREE-POCKET 2026-12-19: hostile referee of PROOF-ALLM (pocket lemma)

Seat: referee. Proof file read in full; paper text read at its setup (Defs 1-2, eqs. (12)-(14)), Thms 1-2, Remark 1, (19), (25), Prop. 1 proof, Sec. V-D/E and the Conclusion. All paper quotes are OPENED from <LAB>/src/arxiv-2611.24700.txt. "l." = Python splitlines numbering (latin-1) unless marked "Read-l.".

## In plain words

The pocket trick is right. A bag of M balls plus a one-ball pocket and a coin that comes up heads with chance 1/(M+2) gives exactly the (M+1)-ball bag. That holds for the whole output sequence, for every sender, feedback senders included, and for every starting state. I re-derived it by hand and checked it with my own exact code, written differently from the lab's. The capacity transfer matches the paper's definitions exactly, so "both capacities are nonincreasing in M", which the paper calls open, follows. There is one real error in the corollaries: "M >= 216" in the paper's text is a lost superscript, 2^16 = 65536. The sparse-strict-drop claim that rests on it must be restated. It does not touch the main theorem.

## Verdicts

**1. Pocket Lemma (joint law of (Q, Y^n), feedback included): CORRECT.**
- Output law: (M+1)/(M+2) * z_i/(M+1) + 1/(M+2) * 1{h=i} = (S_i + 1{x=i} + 1{h=i})/(M+2) = (T_i + 1{x=i})/(M+2). This is (12) at M+1, l.404: "W (i | z, x) := zi + 1{i}(x) . (12) ... M+1".
- State update: both coin branches give T_t = T_{t-1} + e_x - e_{Y_t}. Checked by hand.
- Why it holds for the whole sequence: T_{t-1} is a fixed function of (T_0, x^{t-1}, y^{t-1}). The step law given (Q, Y^{t-1}, hidden S_{t-1}, h_{t-1}) depends only on T_{t-1}. So the hidden split averages out, and by the chain rule the joint law of (Q, Y^n) equals (13) at M+1, started at s + e_{h0}.
- Limit case M = 0: the noiseless channel plus a fair-coin pocket is exactly Blackwell's trapdoor channel (the paper's Example 1). That is consistent.
- Fix (cosmetic): the paper defines the channel only for M >= 1 (l.~392, "Fix integers K >= 2 and M >= 1"). Label the M = 0 case as outside the paper's definition (trivially C = log K).

**2. Transfer under the paper's definitions: CORRECT.**
- The paper's capacity definition is operational, not a formula. Quote: "The initial state is fixed but unknown to the encoder and the decoder: the criterion (14) takes the worst initial state for the error averaged over equiprobable messages" (Def. 1, just after (14)). Capacity is the supremum of rates with Pe -> 0 and liminf n^{-1} log J_n >= R (Def. 2).
- The lead's mapping matches this:
  - Each M-state s goes to s + e_1, which is a valid (M+1)-state.
  - The worst-state error of the (M+1) code bounds the error from that covered state.
  - In C_u, the encoder computes y^{t-1} = G_u(y'^{t-1}) causally, so it is a legal feedback encoder.
  - A non-feedback code stays non-feedback.
  - n and J are unchanged, and the decoder is phi composed with G_u.
- Appendix A formulas: "The main results do not use them" (Appendix A, opening). No formula-based definition is in play.
- Known-state variant (defined only with feedback, Def. 2): C^{fb,known}_{M+1}(s+e_h) <= C^{fb,known}_M(s) is correct. Every (M+1)-state has the form s + e_h, and a single state needs no factor.

**3. Derandomisation: CORRECT.**
- E_U[sum_s Pe_M(s; C_U)] = sum_s Pe_{M+1}(s+e_1) <= |S_{M,K}| eps. So some u has max_s Pe_M(s; C_u) <= binom(M+K-1, K-1) eps. That factor is (11), independent of n.
- Error is averaged over messages, so linearity is all the argument needs. Under maximal error it would need an extra expurgation step, but the paper does not use maximal error.

**4. Conventions: CORRECT.** Nothing in Defs 1-2 breaks the argument: the initial state is fixed, unknown to both ends, and the worst case is taken; there is no initial-state prior. As an alternative, data processing also works, since Q -> (Y'^n, U) -> Y^n with U independent of Q, but it is not needed.

**5. Corollaries: CORRECT WITH FIXES.**
- (a) **Threshold misread (real error).** The proof file says Thm 2 is "valid M >= 216 by Remark 1". The paper's "216" is 2^16 with the superscript lost in the text extraction. Remark 1 (l.542) derives the condition from "(M + 1)^{1/3} >= 36", i.e. M+1 >= 46656. Recomputed: at M = 216, 9(M+1)^{2/3} = 325.00 > (M+1)/4 = 54.25, so the condition FAILS. At M = 65536 it is 14629.6 <= 16384.25, so it holds. The 8.001 constant in (25) also needs (M+1)^{2/3} >= 1000, i.e. M+1 >= 31623. Fix: replace "M >= 216" by "M >= 2^16 = 65536" in the corollary line, in R4 ("coarse strict decrease ... whenever M >= 216") and in the table row "ratio > 15175 for M >= 216". The positivity corollary C_M > 0 survives with M' >= max(M, 65536).
- (b) Constants recomputed (referee run):
  - upper constant 4*12^{1/3} + 2^{8/3} = 15.507318148
  - lower (log 2 - Hb(1/12))/(2*8.001) = 0.025391276 (the paper prints 0.0253)
  - ratio U/0.0253 = 612.937; its 3/2 power = 15174.84
  - the R4 "no M0" claim is correct: it would need ((M+1)/(M+2))^{2/3} >= 612.9, which is impossible.
- (c) Floor-based drops:
  - The thresholds 768.28 and 513.71 are what the exact constant U gives. With the printed 15.51 they are 768.48 and 513.84. Fix: say "U = 15.5073 from (19)".
  - These drops rely only on the upper bound (19), which holds "for every M >= 1", so they stand. Integer reading: M' >= 768 for nofb and M' >= 513 for fb.
  - The lab floors L8 themselves: NOT CHECKED.
- (d) Strict steps nofb 1->9 and fb 1->8 (lab GL runs): NOT CHECKED here.
- (e) Locators mix conventions. l.404 and l.1707 are splitlines numbers. l.1362-1381, 520, 525-540 and 567 are Read-tool numbers (splitlines: Prop. 1 proof starts at l.1381, Remark 1 is at l.542). Fix: use one convention.

**6. check_pocket.py (sha256 bc4b2cfc74f3...): CORRECT WITH FIXES.**
- Re-run under memcap 4: "PASS exact equality of output laws, cases: 320" and "NEGATIVE CONTROL (coin 1/(M+1)) differs: True". memcap exit 0, peak 0.01 GB. The case count recomputes: K=2 gives 20 x 4 = 80, K=3 gives 60 x 4 = 240.
- Gaps:
  - The checks are bare `assert`s (doctrine #57: under `python -O` they pass trivially).
  - Only one message.
  - It does not exercise the actual derandomised code C_u, where the encoder sees Y' and recomputes Y.
  - The negative control is one case, coin only.
- Fix: use `if not ...: sys.exit(1)` and cite the referee check below.
- Referee independent check: <LAB>/proof-allM/referee/ref_pocket_derand.py (sha256 0d82f02864ed0bf5a9aa0648b9ded93864aa2a4a11234740f56bf523c2c09f65), output in ref_pocket_derand.out. It differs from the lab's script in three ways:
  - It uses a forward table instead of recursion.
  - For every u in {0,1}^4 it builds C_u literally (the encoder sees y' and computes G_u causally), takes the exact joint law of (Q, Y'^n), pushes it through G_u and mixes over U ~ Ber(1/(M+2))^n.
  - It uses J = 3 messages, a random feedback encoder and a random decoder.
- Result: "PASS joint law (Q,Y^n) equal via derandomised codes C_u, cases: 28" for K in {2,3}, M in {1,2}, n = 4, every initial state. The exact error identity E_U Pe_M(s;C_U) = Pe_{M+1}(s+e_h0) holds in all cases.
- Negative controls: "{'coin': 28, 'state': 28, 'raw': 28}" of 28 each. The three controls were the coin 1/(M+1), the wrong target s + e_{h'}, and the encoder fed raw Y'; all three were detected.
- Caveat: the derandomisation-bound check is vacuous with random codes, since the bound exceeds 1. The exact identity is the informative check.

**7. Is it already in the paper? No. "Open" means exactly this statement: CORRECT.**
- The open question at l.1707: "Finally, it is open whether both capacities are nonincreasing in M." "Both capacities" means C_{M,K} and C^fb_{M,K} of Def. 2. The question is non-strict and posed under the worst-state criterion, which is what the lemma proves.
- Prop. 1 (proof at l.1381ff) merges colours by a relabelling: "every output y is replaced by (y), for the decoder and, with feedback, for the encoder". It contains no ball-removal or extra-randomness device.
- No remark in the paper addresses monotonicity in M. Text search for "monoton|nonincreas|degrad|simulat" found only the K-monotonicity statements (l.~304, 542).
- Prior art: two standard web searches (SNIPPET level) found nothing beyond the paper itself. Not searched: Zenodo, Scholar cited-by, and the unpublished Berger-Zhang notes ([8]-[10]; the 2002 draft is cited via [9]). Status: no prior art found. That is not proof of novelty.
- Context worth a line: the paper notes (Sec. V-E) that Wu-Anastasopoulos [32] found the chemical-channel feedback capacity "constant on an interval of drawing probabilities". Flat stretches do occur in nearby models, which is a reason not to presume strictness.

**Scope / overclaim check.** The "Ceiling line" is honest: the result is non-strict only. "PROVED" is fair for the lemma and the theorem. Nothing here is sealed, so there are no goalposts to check.

## What blocks release

1. Fix the 216 -> 2^16 misread everywhere it appears (5a).
2. Use one locator convention.
3. Replace the bare asserts in check_pocket.py.
4. A strongest-tier prior-art gate (Zenodo, Scholar cited-by on 2611.24700 and on Giles-Hajek [9]) before any "new" claim.

The theorem itself is not blocked.

## Single next strike

Run the prior-art gate in the owner's browser (Scholar cited-by for arXiv 2611.24700, plus a Zenodo query for "grabbag channel"). Then take the Lean check of the two finite identities (a)-(b) as the sealable certificate.
