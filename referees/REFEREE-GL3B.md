# REFEREE-GL3B: hostile referee of the DRAFT BAR-GL3B (before sealing)

Referee seat, 2026-12-19. UNSEALED-OK (sealed-test step 1). Nothing in seal/ was edited. My outputs are in
<LAB>/ladder/gl3b/referee/ (cmp_certs.py, margins.py/.out, indep_k3.py/.out, va_*.out, fk_*.out,
verdict_selftest.out). Every Python run was under memcap 4 GB and took under 5 min. I read BAR-GL3B.md last.

## In plain words

The table holds up. Every floor and ceiling I re-ran came out digit for digit, every separation has a positive
margin, and an independent float re-implementation of the K=3 floor agrees with floor_exact_K to about 1e-13. The
weak spots are about what the paperwork says, not the numbers. First, the sealed ceiling theorem is written for
K=2 only, so the K=3 rows need a short K-general note. Second, floor_exact_K has no positive control. Third, the
published kernel files are listed as instruments but not hashed by the run. Fourth, one cross-check step uses 59%
of its timeout on a loaded machine. None of these is a math error. All are cheap to fix before sealing.

## Verdicts

**1. Floors: CORRECT WITH FIXES.**
- K=2 (floor_cert.py): ERROR-LEMMA2 (OPENED, Secs. 3-5) needs these hypotheses:
  - at most two terms per (h,y) row: checked with `need`;
  - sum_y A_y stochastic, so beta <= 1 and sum_w beta_w = 1: checked exactly in exact_pi;
  - binary output, used in Lemma 2(a) as H_m <= m: structural for K=2;
  - amin^N/2 > 2^-1000 and 1+eps_N < 2: checked;
  - at most N additions per term: nb + (N-nb).
- I traced the kernel's column order: the first symbol applied sits at the lowest bit, so Bl[:,0::2]+Bl[:,1::2] marginalises Y_N. L = H(Y^N|H_0) - H(Y^{N-1}|H_0) = a_N, as Lemma B1 needs. EH_up >= E_pi H(W), and the subtraction goes the safe way.
- Worst initial state: Lemma WS (PROOF-GL2 B) uses only a deterministic input automaton (nxt[x][u]), so it does carry over to the RL inputs.
- Chen-Sakai (102), OPENED, src/arxiv-2611.24700.txt splitlines 1802-1809: "Consequently, for every s ∈ S_{M,K}, C_{M,K} = lim (1/n) max I(X^n;Y^n|S_0=s), where the limit exists and does not depend on s". It is stated for every M and K. The Gallager theorems behind it remain NOT OPENED.
- Penalty: GL3B scores no finite-n item, so no constant enters any number. But |H| is not 2(M+1):
  - K=2: |H| = nq(M+1) = 576/384/480/576/672;
  - K=3: |H| = K·C(M+2,2) = 9/18/30, and the (N-1) term becomes (N-1)log2 K.
  Any finite-n statement must use B_n = [(n-N+1)L_N - (N-1)log2 K - 2log2|H|]/n, or remark (ii)'s penalty-free route.
- K=3 (floor_exact_K.py): "exact" means exact rational word weights and pi, with logs as 256-bit arb balls (radius ~1e-21). It is a rigorous enclosure, not exact.
  - Independent check (indep_k3.out), L_N against floor_exact_K: M=1,N=6 0.9756265874571 vs 0.97562658745704; M=2,N=5 0.7009873304213 vs 0.70098733042132; M=3,N=4 0.5143498239619 vs 0.51434982396191.
  - At K=2 it reproduces GL2's exact value: a=11/14, M=2, N=10 encloses 0.41683949949375568 vs target 0.416839499493755 (fk_K2_M2_a11_14_N10.out).
- Fixes:
  - (a) Change "exact" to "rigorous arb enclosure".
  - (b) Add that K=2 run as scored control PC PF_EK. floor_exact_K currently has no positive control (#22).
  - (c) Add a wrong-input null for K=3 (a = 1/K) at N=12. K=3 rows have only the +1e-10 null.
  - (d) State the correct |H| and the log2 K term in BAR Sec. 3.

**2. Ceilings: CORRECT WITH FIXES.**
- Code path: the "general" format handles any K. S1/S3 ran at K=3, and S4 (ball-path enumeration) passed on U_K3M1 and U_K3M3. It was skipped on U_K3M2 (4374 state-actions).
- The theorem: PROOF-GL2 Sec. 0 defines "C_M := C_{M,2}", and Steps 4-5 use {0,1}, 2^k and a in {0,1}. So BAR Sec. 3's "The theorem ... stated for any K" is false as written. The proof does generalise: unifilarity z' = z+e_x-e_y, (M+1)W is an integer, T sits in the open K-simplex, and nothing else uses binary.
- Re-runs by me, sealed verifier unchanged:
  - Us_M2: rho_up 0.440025345619 (15 dp 0.440025345618026). It is identical to the engine original eng_M2_k2.json.
  - Us_M4: 0.309551747684 (15 dp 0.309551747683742).
  - U_K3M1: 0.991796966299 ACCEPTED, S4 PASS.
- Re-encoding: all 13 seal certs are numerically equal to their plan sources. The only extra key is `reencoded_from` (cmp_certs.py).
- Rounding: ceilings are ROUND_CEILING with an exact need-check, and the upper endpoint is snapped to the 2^-64 grid upward. There are no bare asserts in the GL3B or GL2 instruments.
- Fixes:
  - (a) Add a sealed one-paragraph K-general restatement of Theorem A (an amendment note, not an edit to PROOF-GL2) and correct the BAR line.
  - (b) For SEP C(2,3)<C(1,3), use or add c_M2K3_k4.json. I verified it: rho_up 0.765368898786 with S4 PASS. The margin stays 0.214, and that ceiling has the path cross-check.

**3. Monotonicity and cross-K: CORRECT WITH FIXES.**
- Recomputed margins, exact (margins.out): 0.134906621796, 0.056189105795, 0.035989255542, 0.021736310192, 0.008185934030, 0.218289092144, 0.085999983987, 0.404258113704, 0.312379012164, 0.254491422477. All are positive.
- Widths (computed from the printed decimals) match the BAR: 0.000542999776 ... 0.052122082542.
- The weak-form argument for C_{M,3} >= C_{M,2} via (102) is correct.
- Fixes:
  - (a) The (102) locator in formula_ref is ":1780", a grep number. The other locators and GL2 use splitlines numbers, so use 1802-1809.
  - (b) The heading "Monotonicity answer. Yes" reads wider than the evidence, since Chen-Sakai say at :1707 "it is open whether both capacities are nonincreasing in M". Retitle it "Answer for the listed pairs".
  - (c) C2<C1 rests on a cited floor that is not re-run. PF_LB1 is re-run in-bar (0.57412923475555) and also separates, with margin 0.1341. Use it as the floor.
  - (d) Doctrine #23: state that C3<C2 and C4<C3 repeat GL2 (a4af418dcf), and that C2<C1 repeats the lead's TD2C result (54848262bc; I know this from the lead's index only, NOT CHECKED). The new content is C5<C4, C6<C5, all K=3 items and the widths.

**4. The BAR: CORRECT WITH FIXES.**
- Most of it is in order:
  - the 68 items are numbered and have thresholds;
  - nulls N1/N5 are strict catches on every row;
  - the verdict selftest PASSES (good set 68/68, 9 bad sets fail exactly their items);
  - the widths MISSED are stated;
  - no "first" or "new" claims.
- The PC window change is justified. The old two-sided 1e-13 could never pass, because the proven kernel term E printed 2.956e-13 (PF_LB1) and 1.745e-13 (PF_GL2), which is above 1e-13. That is a #20 mirror fault, and it is disclosed (Disclosure 1b). The regex fix is also disclosed and real: ref_ceil printed "0.1440025345616246" for 1.44 bits.
- Fixes:
  - (a) Tighten the PC upper window from 1e-12 to E_printed + 2e-14. 1e-12 lets a drift of ~7e-13 pass.
  - (b) N2 content nulls cover only the five Us rows. Say so; the table ceilings carry only N1.
  - (c) N4 changes both the input and N (12 vs 21/22). Run it at the planned N so that only one thing is perturbed.
  - (d) Sec. 7 promises fresh end-to-end runs. Fill them in from dev/fresh1 (running now) before sealing.
  - (e) "576-state recipe": the automaton has 192 states; 576 is the hidden chain.
  - (f) The HSP Thm 7 citation has no locator: cite it or drop it.

**5. Process: CORRECT WITH FIXES.**
- run_gl3b.sh passes bash -n, has 0 CR characters, and catches errors per step. Nothing aborts the queue.
- Pins: BAR "instruments" lists cert_backward2.py and trapcommon.py, but the sha256sum line in run_gl3b.sh omits both, and the verdict never checks the "published kernel sha256 a7a0ae2477ec8807, trapcommon 0146463961db72fa" line. Add both files to hashes.txt and add a verdict check of that line.
- Timeout risk: bx_XB_M4 took 346 s of its 590 s in dev, and two heavy jobs share the machine. A timeout would FAIL the bar on a cross-check. Give that step `timeout 1200`, or use N=7.

**6. Pattern log2((K+1)/2): CORRECT (no leak).**
It appears only at BAR:104, labelled UNTESTED, and in the descriptive cost table. It is in no plan or verdict item.

## What blocks sealing

- 2(a): the K-general Theorem A note.
- 5: the kernel hash pins and the bx_XB_M4 timeout.
- 1(b): a positive control for floor_exact_K.
- 4(d): the fresh-run record.

No numeric claim is wrong.

## Single next strike

Write the K-general Theorem A note and add PC PF_EK, the K=2 run of floor_exact_K (a=11/14, M=2, N=10, target 0.416839499493755). Then regenerate run_gl3b.sh with the kernel hashes and the longer bx timeout, and do the fresh dry run before sealing.
