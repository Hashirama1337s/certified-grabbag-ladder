# PROOF-ALLM v3, 2026-12-19: grabbag capacity in the bag size M

Seat: PROOF (Moki & Julio). v3 adds the refereed council items to v2:
- from COUNCIL-STRICT-2026-12-19.md section 2,
- with every fix from REFEREE-COUNCIL-FG.md.

v1 and v2 are kept unchanged for the record.

Source: Chen-Sakai arXiv 2611.24700v1, text at <LAB>/src/arxiv-2611.24700.txt.

**Line convention: Python `splitlines()` on latin-1, 1-based.** Anchors:

| item | line |
|---|---|
| "Fix integers" | 392 |
| (12) | 404 |
| Def. 1 | 411 |
| (13) | 420 |
| (14) | 435 |
| Def. 2 | 443 |
| Thm 1 | 493 |
| "every probability law of the message" | 494 |
| (19) | 528 |
| Thm 2 | 533 |
| Remark 1 | 542-547 |
| (25) | 573-577 |
| chemical channel / Wu-Anastasopoulos | 1669-1673 |
| open question | 1707 |
| Lemma 4 slot proof | 1762-1769 |
| (102) | 1805 |
| (102) "does not depend on s" | 1808 |
| Dabora-Goldsmith (DG) | 1848-1854 |
| (104) | 1872 |
| C^fb <= C^{fb,known} | 1879 |
| (104) sum = I(Q;Y^n) | 1889-1892 |
| Prop. 1 proof | 1381 |

**Wording follows gate/PRIOR-ART-POCKET-2026-12-19.md.**
- The method is a channel-simulation argument in the spirit of Chen-Sakai Prop. 1 (merging colours).
- It belongs to the same composition-of-data-blind-stages family as Aghajan-Duman (arXiv 2611.36585, Lemma 1, Cor. 2) and Rahmati-Duman (2015).
- We found no earlier proof (search floor 2026-12-19).
- No priority or originality is claimed for any item here.

## In plain words

**Answered.** A bag of M+1 balls is a bag of M balls plus a one-ball pocket that swaps on a coin with heads chance 1/(M+2). So the bigger bag never carries more. This answers, for every M, the question Chen and Sakai posed as open (l.1707). It holds with and without feedback, for every number of colours.

**What the pocket loses.** The ball swapped in comes out at the next heads, so no colour is lost, only the timing of the swaps. v3 shows this exactly with feedback too, once the sender's message is put next to the clock. It also holds for the paper's own worst-start feedback capacity: start from a one-colour bag, which a short run of one colour reaches from any start.

**Two side results.**
- Without feedback, one step can never cost more than the pocket coin's entropy, so the capacity curve has no cliffs.
- Seen as a tower, the bag is a stack of one-ball pockets with coins 1/2, 1/3, ..., 1/(M+1).

**What is still open.** Whether every step is a strict drop. It would be strict if good codes for the bigger bag leak the swap clock at a positive rate. Nobody has shown that. A nearby one-ball model has a proved flat stretch (l.1671-1672), so strictness is a real question.

**Magic-trick line:** the bag is a tower of one-ball pockets, and each added pocket forgets nothing except when it swapped. That one lost clock is the whole price of a bigger bag, with or without feedback.

**Ceiling line:** proved are monotonicity, an identity, a one-sided step bound and an obstruction. Strict decrease for all M is not proved. The ratio-rule statements are arithmetic on certified brackets at M <= 9 and say nothing rigorous about large M.

## Status table

| item | status | where checked |
|---|---|---|
| Pocket Lemma (Lemma 1); C_{M+1,K} <= C_{M,K}, C^fb_{M+1,K} <= C^fb_{M,K}, all M >= 1, K >= 2; known-state version | PROVED (refereed) | REFEREE-POCKET 1-4; check_pocket_v2.py; referee ref_pocket_derand.py |
| C_M, C^fb_M > 0 for all M >= 1 (via M' = max(M, 65536)) | PROVED (refereed) | REFEREE-POCKET 5a |
| Proposition T (Y'^n <-> (Y^n, U^n, h_n), timing only) | PROVED (refereed) | REFEREE-COUNCIL-FG Lemma F check L2; check_pocket_v2 C |
| nofb gap identity: C_M - C_{M+1} >= limsup (1/n) I(X;U|Y) | PROVED (refereed in substance: same identity checked inside Lemma G) | REFEREE-COUNCIL-FG Lemma G |
| Lemma F (feedback timing identity), known state | PROVED (refereed, with fixes applied) | REFEREE-COUNCIL-FG; ref_lemmaF_exact.py |
| Flush: C^fb_M = C^{fb,known}_M(M e_c), any K | PROVED (refereed) | REFEREE-COUNCIL-FG Lemma F (b) |
| Lemma F at the paper's C^fb (s = M e_c, h = c) | PROVED (refereed) | same |
| Lemma G (nofb step <= h_b(1/(M+2))) | PROVED (refereed, CORRECT) | REFEREE-COUNCIL-FG |
| Corollary G1 (C_{M+1}/C_M -> 1; crossing ~1.3 x 10^8) | PROVED (refereed, fixed) | same |
| Lemma G with feedback | GAP | |
| Corollary H (tower of pockets) | PROVED (refereed, induction sentence added) | same; exact M = 2 check |
| Coin order not pinned by the law from a one-colour start | POST HOC (n <= 5, K = 2 only) | ref_lemmaF_exact.out, diag_tower.py |
| Remark K (no first-order dither inside the support at fixed n) | PROVED (refereed, three fixes applied) | same |
| Proposition N (k <= 2/3; kappa windows, outward) | PROVED from paper bounds + certified brackets (refereed); bracket provenance labelled below | ref_propN_outward.out |
| Feedback gain C^fb/C rises M = 1..4; (M+1)^{2/3} C^fb hump | POST HOC arithmetic on certified brackets | ref_propN_outward.out |
| Conjecture R (ratio rules with M+2 fb, M+1 nofb) | CONJECTURE (fitted after seeing nine points) | |
| strict decrease, all M (nofb and fb) | GAP | |
| convexity in M, all M | CONJECTURE | lab certified fb centres 2..5, nofb 2..4 |
| dither lemma (off-support form) | CONJECTURE | |

## 1. Pocket Lemma and monotonicity (unchanged from v2; refereed CORRECT)

**Setup** (l.392-447). The state s lies in S_{M,K}. Each use, insert the input x, draw uniformly from the M+1 balls, output the drawn colour y, and move to state s + e_x - e_y. The initial state is fixed, unknown to both ends, and the worst case is taken; the error is averaged over messages (Def. 1-2).

**Composite.**
- Run the M-bag with output Y'.
- The pocket holds h_t, starting from h_0.
- Coins B_t are i.i.d. Bernoulli(1/(M+2)).
- B = 0: output Y = Y'.
- B = 1: output Y = h, then set h := Y'.

**Lemma 1.** For any feedback encoder, (Q, Y^n) has the (M+1)-bag law started at s + e_{h_0}. The proof is in v2: the output law follows (12), and the state T = S + e_h updates like the (M+1)-bag.

**Theorem.**
- C_{M+1,K} <= C_{M,K} and C^fb_{M+1,K} <= C^fb_{M,K}.
- C^{fb,known}_{M+1}(s + e_h) <= C^{fb,known}_M(s).

**Proof sketch.**
- The pocket's starting ball is fixed at h_0 = 1.
- The feedback encoder computes the simulated (M+1)-outputs from the M-bag feedback with a shared, fixed coin string u.
- Fixing the coins costs at most a factor binom(M+K-1, K-1), which does not depend on n.

**Kinship.**
- Chen-Sakai's Lemma 4 slot proof (l.1762-1769) already writes the bag as slots with a uniform index; the pocket is one more slot.
- Prop. 1 (l.1381) is the same simulation template in the colour count K.

**Remark (M = 0, outside the paper's definition, l.392).** The noiseless channel plus a fair-coin pocket is Blackwell's trapdoor channel.

**Positivity.** C_M > 0 follows by taking M' = max(M, 2^16) in Thm 2 (Remark 1, l.542; the "216" in the text file is 2^16).

**R4.** An asymptotic hybrid is DEAD: the paper's constants differ by about 613 (l.577). U from (19) = 4*12^{1/3} + 2^{8/3} = 15.507318148.

**Sparse strict drops (PROVED):**
- C^fb_{M'} < C_M if M >= 65536 and M'+1 > 15174.84 (M+1).
- C^fb_{M'} < C_8 for M' >= 768, using the nofb floor L8 = 0.18486606894760.
- C^fb_{M'} < C^fb_8 for M' >= 513, using the fb floor L8 = 0.241763765600.

Checks: check_pocket_v2.py (sha256 prefix 353eb02ae5570c78), ALL PASS, output in check_pocket_v2.out.

## 2. Timing identity

**Proposition T (PROVED).** With h_0 fixed:
- Y^n = G_U(Y'^n);
- Y'^n = R(Y^n, U^n, h_n), where at each heads time Y'_t is the output at the next heads time, or h_n if there is none.

So (Y'^n, U^n) and (Y^n, U^n, h_n) determine each other.

**nofb identity (PROVED).** Take any input law P without feedback and any s. U is independent of (X, Y'), so

I_M(X;Y'|s) = I(X; Y', U) = I(X;Y,U,h_n) = I_{M+1}(X;Y|s+e_{h_0}) + I(X;U^n|Y^n) + theta_n, with theta_n in [0, log K].

With (102) (l.1805, limit independent of s by l.1808):

C_M - C_{M+1} >= limsup (1/n) I(X;U^n|Y^n) along any input sequence with (1/n) I_{M+1} -> C_{M+1}.

### Lemma F (feedback timing identity) - PROVED (refereed, fixes applied)

**Statement (known state).** Take K >= 2, M >= 1, s in S_{M,K} and a colour h. Take any sequence of (M+1)-bag feedback strategies (Q, f_t) with known initial state s + e_h, where Q may have any law and (1/n) I(Q;Y^n) -> C^{fb,known}_{M+1}(s + e_h). Then

C^{fb,known}_M(s) - C^{fb,known}_{M+1}(s + e_h) >= limsup (1/n) I(Q; U^n | Y^n),

where **I(Q;U^n|Y^n) is taken in the composite started at (s, h)**. It is a property of the strategy run through the composite, not of the (M+1)-bag strategy alone.

**Proof.**
1. Run the composite from (s, h). By Lemma 1, (Q, Y^n) has the (M+1)-bag law from s + e_h.
2. Fix u. The map q -> (x_t = f_t(q, G_u(y'^{t-1}))) is an M-bag feedback strategy with message Q. Each X_t and S_{t-1} is a function of (Q, Y'^{t-1}).
   - By l.1889-1892, the (104) sum at the induced causal law equals I(Q;Y'^n|U=u, S_0=s). This holds for any law of Q (Thm 1 allows "every probability law of the message", l.494).
   - That sum is <= V_n, the maximum in (104) at M (l.1872). Only the inequality is used.
   - Either reading of (104)'s conditioning gives the same maximum: the induced law reproduces every per-t joint of (X_t, S_{t-1}, Y^t); this is the referee's check L5.
3. U is independent of Q, so I(Q;Y'^n|U) = I(Q;Y'^n,U^n). By Proposition T this equals I(Q;Y^n,U^n,h_n) = I(Q;Y^n) + I(Q;U^n|Y^n) + theta_n, with theta_n = I(Q;h_n|Y^n,U^n) in [0, log K].
4. Average step 2 over u: V_n >= I(Q;Y^n) + I(Q;U^n|Y^n). Divide by n, then use (104) at M and the hypothesis at M+1. The limsup is valid because (1/n) I_{M+1} converges by hypothesis. QED.

**Flush lemma (PROVED, refereed).** For every K >= 2, M >= 1 and colour c: C^fb_M = C^{fb,known}_M(M e_c).
- "<=" is l.1879.
- ">=": start with T = T_n = o(n), T_n -> infinity, uses of input c, then run a known-state code for M e_c of error epsilon.
- During the prefix the number of non-c balls never rises. While it is positive it falls with probability >= 1/(M+1) per use, whatever has happened before.
- So, uniformly in the unknown s_0, P(S_T != M e_c) <= P(Bin(T, 1/(M+1)) <= M-1) -> 0.
- On the event S_T = M e_c, the code runs exactly as from the known state, so the worst-state error is <= epsilon + P(Bin(T,1/(M+1)) <= M-1). The rate loss is a factor n/(n+T) -> 1.
- No Dabora-Goldsmith argument and no state-independence result is needed. The same prefix works for nonfeedback codes.

**Corollary F1 (paper's C^fb, PROVED).** Take s = M e_c and h = c, so s + e_h = (M+1) e_c. Then both sides are the paper's capacities:

C^fb_M - C^fb_{M+1} >= limsup (1/n) I(Q;U^n|Y^n),

where the composite starts at (M e_c, c), along any sequence of (M+1)-bag strategies at known state (M+1)e_c whose rates tend to C^fb_{M+1}.

**Locator fix.** BAR-GL1 item 6 cites DG and the reverse inequality with stale line numbers. The correct ones are DG l.1848-1854 and the reverse inequality l.1879. BAR-GL1 is sealed and is not edited; this file records the correction.

**Exact check (referee).** council/referee_fg/ref_lemmaF_exact.py (sha256 prefix 7430b565f85a110f), output ref_lemmaF_exact.out.
- Scope: K = 2, M in {1,2}, n in {4,5}, every s and h, uniform and non-uniform rational Q, laws in Fractions, logs at 80 digits.
- Positive cases: 40, no failures.
- max |I(Q;Y'|U) - (I_{M+1}(Q;Y) + I(Q;U|Y) + theta)| = 5.0603e-80 nats.
- Negative control, coin 1/(M+1): the law mismatch is detected 40 of 40, and the identity miss is > 1e-6 in 40 of 40 (min 2.9e-5 nats).
- Planted bug (S_{t-1} dropped from the (104) term): detected 948 of 960 per-u cases.
- The council's float check (council_coin.py, 60 cases, 0 violations) agrees.

Magic-trick line: with feedback too, the only thing the bigger bag hides is a clock.
Ceiling line: this is an identity, not positivity. Feedback strictness still needs I(Q;U|Y) to grow linearly for near-optimal strategies.

## 3. Lemma G and Corollary G1 (no feedback) - PROVED (refereed)

**Lemma G.** For K >= 2 and M >= 1: 0 <= C_M - C_{M+1} <= h_b(1/(M+2)), in the same log base as the capacities.

Proof.
- I_M(X;Y'|s) = I(X;Y,U,h_n) <= I_{M+1}(X;Y|s+e_1) + H(U^n) + log K = I_{M+1} + n h_b(1/(M+2)) + log K.
- The first step needs U independent of (X,Y'), which holds without feedback only.
- Maximise, divide by n, and apply (102) at M and M+1 (limit independent of s, l.1808). QED.

With feedback this is a GAP: an M-optimal feedback strategy cannot simply be fed the (M+1)-bag outputs.

**Corollary G1.** For fixed K, C_{M+1}/C_M -> 1 as M -> infinity.
- h_b(p) <= p ln(e/p) nats.
- C_M >= (log K/18)(M+1)^{-2/3} for M >= 2^16 (Thm 2, (21), Remark 1 l.542).
- So the relative step is O(M^{-1/3} log M).

**Size.**
- h_b(1/(M+2)) = 0.9183, 0.8113, 0.7219, 0.6500, 0.5917, 0.5436, 0.5033, 0.4690, 0.4395 bits for M = 1..9.
- The bound first falls below the paper's lower bound (ln 2/18)(M+1)^{-2/3} at **M ~ 1.3 x 10^8** (computed 1.342e+08).
- So it is a regularity statement, not a numerical tool.

## 4. Corollary H (tower of pockets) - PROVED (refereed)

**Statement.** Write Pi_p for the one-ball pocket with coin p. Then Bag_M = Pi_{1/(M+1)} o ... o Pi_{1/3} o Pi_{1/2} applied to the input stream, with the noiseless channel as Bag_0. Matching starting states: inner pockets fill the bag, and the composite starts at the sum of the stage states.

**Induction.**
- Lemma 1 at M = 0 gives the base case: Pi_{1/2} on the identity is the 1-bag.
- Suppose tower_m equals the m-bag for every encoder and every message law.
- Add the outer pocket Pi_{1/(m+2)} with feedback. The encoder, which reads the outer outputs, is an inner encoder whose message is (Q, U), the U being the outer coins.
- The induction hypothesis then gives the law of (Q, U, Y'), and Lemma 1 at m finishes.

**Exact check (referee).** M = 2, n in {3,4}, every (h1, h2): 8 of 8 equal. Swapped coins are detected 4 of 4 when h1 != h2.

**Single stage.** A one-ball store with a biased draw is what Chen-Sakai call the chemical channel (l.1669-1670). Refs [31], [32] were NOT OPENED, so the match of parametrisation is UNVERIFIED.

**POST HOC note (referee, UNTESTED beyond n <= 5, K = 2).** From a one-colour start (h1 = h2), the swapped order also gives the 2-bag law: 4 of 4 cases, and n = 3..5 in diag_tower.py. So from such starts the law does not pin down the order of the coins. Any "coin dial" frame (council S2) must allow for this.

## 5. Remark K (dither obstruction) - PROVED at fixed n (refereed, fixes applied)

**Definitions.** Fix n and s. Let A(P) = I_{M+1}(X;Y) and B(P) = I(X;U|Y) >= 0, both smooth on the open face of laws with a fixed support. Let P0 be optimal for A and suppose B(P0) = 0.

**Inside the support.** P0 minimises B, so every two-sided derivative of B at P0 is 0. Because P0 is optimal for A, the KKT conditions hold with equality on the support, so A's derivative along those directions is also 0. A dither inside the support therefore gains and costs only to second order.

**Towards an unused string x.**
- dB = E_{y~W_x}[ D(P(u|y,x) || P0(u|y)) ] >= 0.
- dA = D(W_x^Y || P0 W^Y) - A(P0) <= 0, by KKT.
- The off-support condition (the coin posterior under x differs from the code's) is necessary, not sufficient. What decides a first-order gain is the net first-order change of A + B = I(X;Y,U), which is D(W_x^{YU} || P0 W^{YU}) - I(X;Y,U)(P0). It must be > 0.

**Scope.** Fixed n and B(P0) = 0 exactly. Near-optimal sequences with B_n/n -> 0 are untouched.

**Dither conjecture, restated (CONJECTURE).** For each M, there is an unused input string, or a family of them, with D(W_x^{YU} || P0 W^{YU}) > I(X;Y,U)(P0) by a margin uniform in n.

## 6. Proposition N and the bracket tensions (outward intervals)

**Definition.** kappa_M := (M+2)(1 - C_{M+1}/C_M), the fraction of one use's information destroyed per pocket visit.

**Proposition N (PROVED).** If C_{M+1} <= (1 - k/(M+2)) C_M for all large M, then k <= 2/3. Otherwise C_M = O(M^{-k}), which contradicts Thm 2.

**Certified windows.** All intervals are printed OUTWARD, from council/referee_fg/ref_propN_outward.out (script sha256 prefix 53bd746b3b68577a).
- kappa^fb, M = 0..4: [0.61151, 0.61152], [0.65579, 0.65585], [0.67751, 0.68129], [0.67730, 0.69295], [0.68021, 0.74940].
  - A universal k for feedback must be <= 0.65585 (M >= 1).
  - kappa^fb > 2/3 at M = 2, 3, 4, though it cannot stay above 2/3 + eps for ever.
- kappa^nofb, M = 0..4: [0.85006, 0.85014], [0.76942, 0.77241], [0.74664, 0.76669], [0.72315, 0.78625], [0.66592, 0.83421].
- Feedback gain C^fb/C, M = 1..5 (POST HOC): [1.20744, 1.20753], [1.26900, 1.27065], [1.29617, 1.30401], [1.31321, 1.32969], [1.30887, 1.35237].
  - The gain rises from M = 1 to 4.
  - With the sealed-HOLD M = 4 floor 0.387935272976 it is still [1.31252, 1.32969] > 1.30401.
- (M+1)^{2/3} C^fb hump (POST HOC): the M = 3 floor 1.13414 lies above the ceilings 1.13192 (M = 8) and 1.13005 (M = 9). This uses only the sealed M = 3 floor and the CE8/CE9 ceilings.

**Provenance of inputs (referee fix 1).**
- Sealed HOLD: all brackets not listed below.
- Item-PASS inside FAILED runs:
  - fb M = 4 floor (RC4) and fb M = 6 floor (RC6), from GL5 39a67c221a;
  - fb M = 6, 7 ceilings (GL4 db05975881);
  - fb M = 8, 9 ceilings (CE8, CE9 in GL5 39a67c221a).
  - Each item passed its own scored check, but the run's overall verdict was FAILED.
- CITED, not lab-certified: the nofb M = 1 floor.
- The fb M = 8 floor is settled HOLD (f4b83a4224).

**Conjecture R (CONJECTURE, fitted after seeing nine points).**
- Statement:
  - (M+2)^{2/3} C^fb_M is nonincreasing (fb);
  - (M+1)^{2/3} C_M is nonincreasing (nofb).
- Either would imply strict decrease for all M and convergence of M^{2/3} C_M.
- Status against brackets: fb certified at every step 0 -> 6; nofb at steps 0 -> 4; nothing contradicts it.
- Corrected thresholds:
  - fb step 6 -> 7 certifies iff **U7 < 0.27972** (exact 0.2797243967);
  - nofb step 4 -> 5 certifies iff **U5 < 0.259145** (exact 0.2591451881) **or L4 > 0.293783** (exact 0.2937824300).
- These steps would score as COVERAGE only: a theory-free extrapolation also passes them.

## 7. Flat stretches and what strictness needs

**Why strictness is not a formality.** With the initial state known, Wu and Anastasopoulos prove the binary chemical channel's feedback capacity is "constant on an interval of drawing probabilities" (l.1671-1672). By Corollary H the bag is a tower of such stages.

**Unified criterion.**
- nofb: C_M > C_{M+1} if some capacity-approaching (M+1)-input sequence leaks the coin times at a positive rate.
- fb: the same, by Corollary F1, with the message Q and the composite started at (M e_c, c).

**Known obstruction.** Remark K: no first-order dither inside the support.

## 8. Next strikes

1. **S1, certified coin rate with an M = 0 positive control (sealable).**
   - Object: the stationary first-order Markov input with stay probability 0.8, known state.
   - Bars from the council: coin rate >= 0.08, 0.04, 0.02 bits per use at M = 1, 2, 3.
   - Consistency: I_{M+1}(P) + coin(P) <= the certified ceiling of C_M.
   - Payoff: turns the identity into numbers and into floors on C_M. It does not prove strictness.
2. **S2, coin dial at the second rung.**
   - Design check first: allow for the POST HOC coin-order non-identifiability from one-colour starts.
   - Owner fetch: Wu-Anastasopoulos ISIT 2016, for the flat interval.
3. **Lemma G with feedback, and the dither conjecture in the net form of Remark K.** Analytic, no compute.

## Files
- <LAB>/proof-allM/PROOF-ALLM-2026-12-19-v3.md (this file); v1, v2, check_pocket.py and check_pocket_v2.py(.out) unchanged
- <LAB>/proof-allM/REFEREE-POCKET.md; <LAB>/council/COUNCIL-STRICT-2026-12-19.md; <LAB>/council/REFEREE-COUNCIL-FG.md
- <LAB>/council/referee_fg/ref_lemmaF_exact.py(.out), ref_propN_outward.py(.out), diag_tower.py
- <LAB>/gate/PRIOR-ART-POCKET-2026-12-19.md (wording rule)

> CORRECTION 2026-12-20 (gate claim 10, gate/GATE-RELEASE2.md): Chen-Sakai eq. (21) is (gamma/18)(log K)(M+1)^(-2/3) nats with gamma = 11/12 - H_b(1/12)/ln 2 = 0.502849816363; the PDF text extraction dropped gamma. At K=2 this is 0.027936 bit x (M+1)^(-2/3), not 1/18 bit. Order-only uses stand; any numeric threshold from the gamma-less form is wrong (reversal C_M > C0F(M) certified by published bounds only for M >= 162,700 via eq. (20)). Cross-check equations against the arXiv HTML, never the PDF extraction alone.
