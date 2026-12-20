# REFEREE: PROOF-CLOSEDFORM and PROOF-SLOTCOUPLING (hostile referee seat, 2026-12-20)

Seen from the memory index: lane names and statuses only (TRAPDOOR2 lead, C_2 < C_1 HOLD); no value under test.
Evidence: `<LAB>/referee/closedform-slot-2026-12-20/` (ref_closedform.py/.out, ref_slot.py/.out, my own code, memcap 3, exit 0, peak 0.01 GB).

## In plain words
Both hand proofs hold up. The lock-in lemma, the M = 5 and M = 6 starting points and the M = 4 closed forms are right
as stated. My own independent exact check agrees to T = 2000, and the lemma also survives 144,494 windows on random
starting values. The slot-coupling lemmas S1-S3 are right. The transfer T1 is right, but only on the assumption that
the unopened textbook theorem (G) says what the proof needs. The fixes are about wording: one false "exactly 2"
sentence, a credit sentence that claims something Chen-Sakai already wrote, and the finite-n numbers from the old route.

## Re-runs
- `closedform_check.py` and `slotcoupling_check.py` re-run under memcap 3: exit 0, output **byte-identical** to the saved .out files (diff empty).
- My own check of the closed forms (splits a <= b only, closed forms tested by integer inequalities, not by ceiling division) gives ALL PASS: the M = 4 forms hold for T = 3..2000, with 0 mismatches.
  - The 24 table entries I typed in from the .md (target plus s1, s2, s3, in 6 rows) equal 48·N exactly for T = 9..2000.
  - The only negative constants are `[((0,1),2,-16), ((2,1),2,-16)]`.
  - M = 5: the only failure for u >= 6 is `[10]`.
  - M = 6: the last failure is u = 17. The class starts are 12, 17, 6, 15, and each fails at 8, 13, 2, 11.
  - M = 4 has no monotone window of 6 increments up to 2000.
- My own exact slot check, all ALL PASS:
  - R1 (exhaustive S2, 770 cases): max(#diff - d) = 0. The bound is attained in 546 of the 640 pairs with d > 0.
  - R2: the slot law equals Q·∏W exactly (Fractions), for a non-product Q and a shuffled filling.
  - R3: pairwise |I(s)-I(s')| <= d·log2(1+n(K-1)) and H(Y|Y') <= log2(count), with 0 violations; the largest gap/bound is 0.1228.
- PREDICTION.md sha256 = 6999db2a...890b, which matches the REPORT. P3: 11 of the 16 even positions in 30..60 are defects, giving 0.6875 (I recomputed this). P5 "non-periodic" was a guess without a FAILED line, and the REPORT scores it WRONG. That is honest.

## Part 1: PROOF-CLOSEDFORM.md

**L1 (eq. 1): CORRECT.** Both telescopes have j = a0-a = b-b0 terms, and the lowest index is u-b+1 >= 1. Checked on every u and every split in 1,500 random-base runs: 0 failures.

**L2: CORRECT.** "Down max u-b0 < up min u-a0+1" is exactly b0 >= a0, which is where floor(S/2) matters. The proof does not say that the up set lies inside the window, which needs a0 <= M+1. That is true, and one clause should say so. Checked on 150,107 monotone windows: 0 failures.

**L3: CORRECT.**
- The containment [u-b0-1, u-a0] ⊆ [u-M-2, u-1] holds for every M >= 1. At M = 1 (a0 = 1, b0 = 2 = M+1) it holds with equality at both ends, and N is the Fibonacci sequence (checked to 60).
- The base step needs U0-2 >= M+1, which U0 >= M+3 gives.
- The proof never uses the base N = 1. I checked that it holds for arbitrary positive bases: 144,494 windows, 0 failures.
- Fix (Sec. 1, remark 1): "a window of length only M + 1 (what L2 needs at one point)". L2 needs M increments, [u-M, u-1], not M + 1. Also, a window of M + 1 is not merely unproven, it is insufficient: M = 2, base [1,5,6], U0 = 5 does not lock in. Reword to say this.

**L4: CORRECT.** It is the exact contrapositive, read as "no window with first index >= 1".

**Theorem M5: CORRECT.** The recurrence also holds at u = 6..9. Say "the only failure for u >= 6 is u = 10". The bracket for the root, 1.2207440846 < λ < 1.2207440847, is exact.

**Theorem M6 and its class table: CORRECT.** The single start u = 14 covers all four classes. That makes the gate's wording "(from u = 14)" correct.

**Theorem M4 (all T >= 3): CORRECT.**
- The residues of Step 1 are right.
- Domain: the first step, T = 9, uses A(2), B(1), **B(2)**, C(1) and C(2). The list in Sec. 5, item 3 leaves out B(2), which is harmless. All indices are inside the valid ranges (A needs j >= 2, B j >= 1, C j >= 0).
- Every split is compared: a = 1..5 reduce to s1, s2, s3 by symmetry.
- The sign condition 2q-16 >= 0 needs q >= 8, which holds for T >= 9. At T = 9 and 11 all three candidates tie (4,4,4 and 6,6,6).
- Strong induction is valid: T-5 >= 4 >= 3.

**Corollary "M = 4 never locks in": CORRECT.** It already follows from the infinitely many (3,3) losses (balanced loses by exactly 1 iff T ≡ 0, 2 mod 6, 0 exceptions for T = 9..2000). L4 then adds that no monotone window exists.

**WRONG sentence (Sec. 3, Consequences, bullet 3):** "every class grows by exactly 2 per step of k". This is false. At T ≡ 0, 2 mod 6, N(T) = 2N(T-3) - 1. For example, N(12) = 7 = 2·N(9) - 1. Replace with: "each class grows by a factor tending to 2 per step of k (exactly 2 in the class 3k+1); rate log2 N(T)/T -> 1/3". The AYZ check is consistent: λ^6 = 2λ^3 gives λ = 2^(1/3). Source: the lab gate's quote of AYZ Prop. 3, so SNIPPET via GATE-RELEASE2.md l.229. I did not open AYZ.

**Notation fix:** Sec. 3 quotes the REPORT's "d(T) = -1 iff T+3 = 0, 2 mod 6", but there d means N(T+3) - 2N(T), while in this file d is the increment. Write "REPORT's defect D(T') := N(T'+3) - 2N(T') = -1 iff T'+3 ≡ 0, 2 mod 6, i.e. (3,3) loses at u = T'+3".

## Part 2: PROOF-SLOTCOUPLING.md

**S1: CORRECT.** κ^n must be independent of the whole of X^n, and the statement assumes exactly that. R2 confirms the law exactly, including with an unmatched filling.

**S2: CORRECT.** The invariant and the "first selection of a mismatched slot" argument are right. Sharpness also follows by hand: select each mismatched slot once.
- Control defect: `s_a` starts `worst = 0` and includes the pairs s = s'. So its "max(diff - d) = 0" cannot show the bound is attained.
- Cite R1 (546 of 640 attained) or the hand argument instead.

**S3: CORRECT.** Y^n = f(Y'^n, E, Y_E), so H(Y|Y') <= H(E, Y_E | Y') <= log2(support size). This is valid even though E is random. The other steps check: C(n,j) <= n^j <= C(d,j)n^j, the binomial theorem, and 1+n(K-1) <= (n+1)K. In the limit d = 0 the bound gives equality of the I values, as it should. **Corollary: CORRECT.**

**T1: CORRECT WITH FIXES, conditional on (G). Gallager 1968 NOT OPENED by me either.** For T1 to hold, (G) must state, for Gallager's finite-state channel with A states and no indecomposability assumption, both of the following:
- (G1) C̲ := lim_N C̲_N exists, with C̲_N = (1/N) max_Q min_{s0} I(X^N;Y^N|s0). Equivalently, C̲ = sup_N [C̲_N - log2 A / N]. The sup form alone is enough for the proof.
- (G2) For every R < C̲ and every large N there are non-feedback codes with at least 2^{NR} messages whose error tends to 0, uniformly over messages and initial states. This is at least criterion (14) (Chen-Sakai splitlines l.435 eq. (14) and l.441: "criterion (14) takes the worst initial state for the error averaged over equiprobable messages").
- If Gallager's uniform R < C̲ statement sits in a different numbered result of Sec. 5.9, cite the section and not "Thm 5.9.2".

Does the channel fit Gallager's model? Yes. The kernel is P(y,s'|x,s) = W(y|s,x)·1[s' = s+e_x-e_y], with finite alphabets and A = C(M+K-1, K-1). Chen-Sakai cite the same theorems for this channel. SNIPPET from the lab's text copy, splitlines l.1795-1796: "[12, Theorems 4.6.1, 4.6.2, 4.6.4 and 5.9.2]". They also flag that Blackwell-Breiman-Thomasian need the state (S_t, Y_t). That would only change log A to log(AK), which is harmless.

**Plug-in of the lab floor: CORRECT.**
- Lemma WS steps 1-5 (ladder/gl2/seal/PROOF-GL2.md l.139-154) give a fixed pair per n. Step 1's pair h* = (u0, z0) with law P(.|u0) is non-feedback and does not depend on z0, and an average >= B_n forces some h* >= B_n. The attained max over a compact set also works.
- Fix 1: step 5 uses E H(W) <= 1, which holds only for K = 2. Scope the plug-in to K = 2, or use log2 K.
- Fix 2: PROOF-GL2 Remark (i) gives n0 = 358 and 790. Those finite-n numbers belong to the (102) route. Do not print them next to T1 without recomputing them with the extra M·log2(1+n(K-1))/n + log2 A/n.

**Credit: CORRECT WITH FIXES.** The lab's copy of Chen-Sakai already says, splitlines l.1797-1798: "for the grabbag channel they apply to the state (St, Yt), since the coupling above makes Yt and St agree in the two copies on the event Et-1". So agreement of outputs is theirs. Cut "the observation that ... output strings differ" back to "the count bound #{t: Y_t ≠ Y'_t} <= d(s,s') on every path (matched filling, first-selection argument) and the resulting entropy bound". I did not search for prior art on S3 or T1, so keep "to our knowledge".

## Safe release wording
- **Closed forms:** "For the AYZ-type recursion N*, a lock-in lemma proves that a nondecreasing run of M+2 increments forces the balanced split forever. Consequences: N*(u) = N*(u-3)+N*(u-4) for u >= 11 (M = 5); N*(u) = 2N*(u-4) for u >= 18, giving period-4 forms from u = 14 (M = 6); and for M = 4, N*(3k) = ceil(5·2^k/12), N*(3k+1) = 2^(k-1), N*(3k+2) = ceil(2^(k+1)/3) for all T >= 3, with the balanced split losing by exactly 1 iff T ≡ 0, 2 mod 6, so M = 4 never locks in. Hand proofs, with exact finite checks. AYZ determine only the growth rate; to our knowledge these forms are not stated elsewhere (Hollmann-Vanroose 1995 not read)." Do not say "first".
- **Slot coupling:** "Using Chen-Sakai's slot coupling with a matched filling, two starts produce output strings differing in at most d(s,s') places on every path (no feedback). Hence |I_Q(s) - I_Q(s')| <= d(s,s')·log2(1+n(K-1)), and our no-feedback floors transfer to the worst start, citing only Gallager's finite-state coding theorem (Sec. 4.6, 5.9; not re-read by us) in place of eq. (102)."

## Release blockers
None in the mathematics. Before printing, the three text fixes (the "exactly 2" sentence, the credit sentence, the n0 caveat) must be applied. T1 must be labelled CITED (G), not "proved". That leaves it no worse off than the current (102) route, which rests on the same unopened book.

## Next strike
The owner fetches Gallager, *Information Theory and Reliable Communication* (Wiley, 1968), Secs. 4.6 and 5.9, so a seat can check (G1) and (G2) word for word. That turns T1 from CITED into OPENED.
