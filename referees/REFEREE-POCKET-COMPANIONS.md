> Release note (2026-12-20): the figure "1.342e+08" below used Chen-Sakai eq. (21) without its factor gamma = 0.50285, which the text extraction dropped; with gamma the crossing is near 1.49e9 (see proofs/POCKET-LEMMA.md, Corollary G1, and the release gate GATE-RELEASE2, claim 10). The referee text is otherwise unchanged.

# REFEREE-COUNCIL-FG 2026-12-19: hostile referee of COUNCIL-STRICT section 2 (Lemma F, Lemma G, G1, H, Remark K, Prop. N)

Seat: referee. Read: DOCTRINE sections 1-5, COUNCIL-STRICT (all), PROOF-ALLM v2, REFEREE-POCKET, BAR-GL1, TOOLS-MAP, LOG.md rows 83-90. Paper: <LAB>/src/arxiv-2611.24700.txt (splitlines, latin-1), OPENED at l.392-447, 493-547, 1660-1707, 1795-1892. Refs [5], [48], [31], [32] NOT OPENED. Saw every bracket in TOOLS-MAP (nothing here is blind). All Python under memcap 4, peak 0.02 GB.
Scripts: council/referee_fg/ref_lemmaF_exact.py (sha256 7430b565f85a110f...), ref_propN_outward.py (sha256 53bd746b3b68577a...), outputs *.out beside them.

## In plain words
Lemma F holds: with feedback too, the bigger bag costs exactly what the sender's message leaks about the pocket's swap times, and my exact-law check (written separately from the council's float check) agrees to 1e-80 with a negative control that fails every time. It moves to the paper's worst-state feedback capacity once you start from a one-colour bag, which a flush argument reaches. Lemma G and the tower picture are right. The numbers in Proposition N are right in every conclusion, but they were printed by rounding to nearest, not outward. Two printed thresholds point the wrong way, and the "about 10^9" in G1 should be about 1.3 x 10^8.

## Verdicts

**Lemma F: CORRECT WITH FIXES.**
- (a) Step 2 holds for ANY law of Q, uniform or not. Paper l.1889-1892: "each term of the sum in (104) equals I(Q ; Yt | Y t-1, S0 = s), and the sum equals I(Q ; Y n | S0 = s) by the chain rule". That needs only that X_t and S_{t-1} are functions of (Q, Y'^{t-1}), which holds for C_u with s known. So I(Q;Y'^n|U=u) is the (104) sum at the induced causal law, which is <= the max V_n. The inequality runs the right way; no equality to the max is used. Theorem 1 itself allows "every probability law of the message Q" (l.494). Whichever way (104)'s garbled conditioning reads, P(x_t|s^{t-1},y^{t-1}) or P(x_t|s_{t-1},y^{t-1}), it does not matter: the reduced law reproduces every per-t joint of (X_t,S_{t-1},Y^t) exactly (check L5 below), so both classes have the same max.
- Steps 3-4 check out by hand: U is independent of Q; Prop. T gives a bijection; theta = I(Q;h_n|Y,U) lies in [0, log K]. limsup is right because (1/n)I_{M+1} converges by hypothesis.
- (b) Transfer to the paper's C^fb (worst state, unknown). The flush argument is right and needs no Dabora-Goldsmith or state independence. Feed T = o(n) copies of colour c. The count of non-c balls never rises, and while it is positive it falls with probability >= 1/(M+1) per use. So P(S_T != M e_c) <= P(Bin(T,1/(M+1)) <= M-1), uniformly in s0, for any K. Hence C^fb_M >= C^{fb,known}_M(M e_c), and l.1879 gives <=. So **C^fb_M = C^{fb,known}_M(M e_c)**.
  - Fix: state the paper-C^fb corollary at s = M e_c, h = c (so s + e_h = (M+1) e_c). Then both sides are the paper's capacities.
  - Fix: BAR-GL1 item 6 locators are stale. DG is described at l.1848-1854, not l.1823-1828, and the reverse inequality is at l.1879, not l.1853.
- Fix: say that I(Q;U^n|Y^n) is taken in the composite started at (s, h). It is not a property of the (M+1)-bag strategy alone.
- Exact check (ref_lemmaF_exact.out): "positive cases: 40 failures: none"; "max |I(Q;Y'|U) - (I_{M+1}(Q;Y) + I(Q;U|Y) + theta)| ... 5.0603e-80 nats". Setup: M in {1,2}, n in {4,5}, every s and h, uniform and non-uniform rational Q, laws in Fractions, logs at 80 digits.
  - L1: the law of (Q,Y) is equal EXACTLY.
  - L2: the bijection holds on the support.
  - L4: 960 per-u identities hold.
  - L5: the reduced-law joints are equal exactly.
  - NEG coin 1/(M+1): "L1 law mismatch detected 40, L3 miss >1e-6 detected 40, min miss 2.90515e-5 nats".
  - Planted bug (S_{t-1} dropped from the (104) term): detected 948 of 960.

**Lemma G: CORRECT.** I(X;Y'|U) = I(X;Y') needs U independent of (X,Y'), which holds without feedback only. That is exactly why the feedback version is a GAP. The bound I(X;U,h_n|Y) <= n h_b + log K is right, and so is the use of (102) at s and at s + e_1: (102) says the limit "does not depend on s" (l.1808). Units are consistent. Limit case M = 0 (outside the definition): 1 - 0.57497 <= h_b(1/2) = 1.

**Corollary G1: CORRECT WITH FIXES.** The proof is right: h_b(p) <= p ln(e/p), (21) read from the extraction as (log K/18)(M+1)^{-2/3}, valid for M >= 2^16 (Remark 1, l.542; "216" is 2^16, per REFEREE-POCKET 5a), so the relative step is O(M^{-1/3} log M). Fix: "about 10^9" should be "about 1.3 x 10^8". The computed crossing, where h_b(1/(M+2)) first falls below (ln 2/18)(M+1)^{-2/3}, is "M ~ 1.342e+08". The h_b values 0.9183 ... 0.4395 are confirmed.

**Corollary H: CORRECT WITH FIXES.** Add the induction sentence. With feedback, the outer pocket turns the encoder into an inner encoder whose message is (Q, U). The induction hypothesis (tower_m equals the m-bag for every encoder and message law) then gives the law of (Q,U,Y'), and Lemma 1 finishes. Exact check, M = 2, n in {3,4}, every (h1,h2): 8 of 8 equal. Swapped coins were detected 4 of 4 when h1 != h2.
- POST HOC, UNTESTED beyond n <= 5, K = 2: from a one-colour start (h1 = h2), the swapped order (1/3 inside, 1/2 outside) ALSO gives the 2-bag law, 4 of 4 here and n = 3..5 in diag_tower.py. So the law does not pin down the order of the coins from such starts. That matters for S2's "coin dial" frame.

**Remark K: CORRECT WITH FIXES.** I checked the derivative formula by hand (chain rule for relative entropy; dI = D(W_x||P0W) - I).
- Fix 1: "costs second order" inside the support needs P0 optimal for A (KKT equality on the support). Say so.
- Fix 2: the off-support condition is necessary, not sufficient. The net first-order change of A + B = I(X;Y,U) is D(W_x^{YU}||P0 W^{YU}) - I(X;Y,U)(P0), and that must be > 0.
- Fix 3: it covers only B(P0) = 0 exactly at fixed n. Near-optimal sequences with B_n/n -> 0 are untouched; the council already says so.

**Proposition N and the tensions: CORRECT WITH FIXES.** I re-ran council_table.py; the output is IDENTICAL to council_table.out. Its printer `f()` rounds to NEAREST (`"%.5f" % float(x.a)`), not outward. Outward recomputation (ref_propN_outward.out):
- kappa^fb: [0.61151, 0.61152], [0.65579, 0.65585], [0.67751, 0.68129], [0.67730, 0.69295], [0.68021, 0.74940]. kappa^nofb: [0.85006, 0.85014], [0.76942, 0.77241], [0.74664, 0.76669], [0.72315, 0.78625], [0.66592, 0.83421]. Gain: [1.20744, 1.20753], [1.26900, 1.27065], [1.29617, 1.30401], [1.31321, 1.32969].
- Every conclusion survives:
  - kappa^fb_{2,3,4} > 2/3, and the universal k <= 0.65585.
  - The k <= 2/3 argument (product ~ M^{-k} against Theorem 2) is right.
  - The gain rises from M = 1 to 4. It still rises with the sealed-HOLD M = 4 floor: [1.31252, 1.32969] > 1.30401.
  - The hump: M = 3 floor 1.13414, against ceilings 1.13192 at M = 8 and 1.13005 at M = 9. It uses only the sealed M = 3 floor and the CE8/CE9 ceilings, not the M = 8 floor. That floor is settled HOLD anyway (f4b83a4224, LOG.md:90).
- Fix 1: print outward. Label the inputs that are item-PASS inside FAILED runs (fb M = 4 and 6 floors RC4/RC6, fb M = 6, 7, 8, 9 ceilings; TOOLS-MAP H2) and the CITED nofb M = 1 floor.
- Fix 2 (wrong direction): Conjecture R's nofb thresholds. Exact values are U5 < 0.2591451881 and L4 > 0.2937824300. So "U5 < 0.25915" should read "U5 < 0.259145", and "L4 > 0.29378" should read "L4 > 0.293783". The fb threshold U7 < 0.27972 is safe (exact 0.2797243967).

## What blocks release
Nothing here is sealed or published. Before any of it enters PROOF-ALLM v3 or a release, apply the fixes above:
- Lemma F at s = M e_c;
- the stale BAR-GL1 locators;
- outward printing in Prop. N;
- the two nofb thresholds;
- 1.3 x 10^8 in G1.

Lemma F and Lemma G stay "no outside statement found". The gate was ABSTRACT/SNIPPET level, so novelty is not established.

## Single next strike
Fold Lemma F, transferred at M e_c, into PROOF-ALLM v3 in place of "Feedback: GAP". Then seal S1 (certified coin rate) with the M = 0 positive control. It is the cheapest step that turns the identity into a number.

> CORRECTION 2026-12-20 (gate claim 10, gate/GATE-RELEASE2.md): Chen-Sakai eq. (21) is (gamma/18)(log K)(M+1)^(-2/3) nats with gamma = 11/12 - H_b(1/12)/ln 2 = 0.502849816363; the PDF text extraction dropped gamma. At K=2 this is 0.027936 bit x (M+1)^(-2/3), not 1/18 bit. Order-only uses stand; any numeric threshold from the gamma-less form is wrong (reversal C_M > C0F(M) certified by published bounds only for M >= 162,700 via eq. (20)). Cross-check equations against the arXiv HTML, never the PDF extraction alone.
