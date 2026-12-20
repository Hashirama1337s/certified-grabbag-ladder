# BAR-GL5 (DRAFT, NOT SEALED): certified strict decrease 7->8, convexity centres, and one unseen step 8->9, grabbag K = 2 feedback (rung 5)

Design seat, 2026-12-19. UNSEALED: the lead seals. Nothing published. No sealed file was edited. Units: bits per use.
Labels: **CERTIFICATION** = a value the lead already saw in dev, re-made under seal (it can still fail, but it is not
a prediction); **PREDICTION** = a value nobody has seen; **DESCRIPTIVE** = reported, never scored; **UNTESTED** = my
reading, not checked.

## In plain words

A bag holds M balls. Each use you drop a ball in, a random ball comes out, and its colour is the output. The more
balls the bag keeps, the less of what you put in comes back out, so the capacity C_M should fall as M grows. Chen and
Sakai say nobody knows if it always falls (<LAB>/src/arxiv-2611.24700.txt:1707). Our ladder pins C_M
between a certified floor L_M (a real coding scheme, checked in exact arithmetic by the sealed cert.py) and a
certified ceiling U_M (a dual certificate, checked by the sealed qcert.py). A strict decrease C_M > C_{M+1} is
certified when L_M > U_{M+1}. This rung does three things.
A. It re-makes under seal the brackets the lead already saw in dev (three pinned floor schemes, two rebuilt ceilings)
and scores what they certify: the decrease 7 -> 8, and the convexity "each extra ball costs less than the one
before" (C_{M-1} - 2 C_M + C_{M+1} > 0, from L_{M-1} - 2 U_M + L_{M+1} > 0) at centres 2, 3, 4, 5 with feedback and
2, 3, 4 without; and, without feedback, the decrease 8 -> 9 (a finer order-10 ceiling at M = 9, seen in dev,
under the re-made rung-4 floor at M = 8). These are certifications, not predictions: the numbers were seen.
B. It runs one unseen REACH / COVERAGE test: a new floor at M = 8 on a finer lattice (R = 20; nobody has seen its
value) must clear the M = 9 ceiling 0.243461463557, i.e. certify C_8 > C_9. The seen R = 16 floor is 1.70e-3 short.
My model of how floors creep with R predicts a floor in [0.244574, 0.247720] (point 0.246618), a margin of +1.1e-3
to +4.3e-3, but a naive straight extrapolation through the two M = 8 floors already seen (R = 8 and R = 16) predicts
the same pass. So the test can only rule out "no creep": a pass does not favour my model over naive extrapolation.
C. Controls that can fail: closed forms through the same checker (M = 1, log2 phi; half policy at M = 3; R = 1 policy
at the new M = 8, 9), a deleted point and a mutated checker that must be rejected, ceiling claims lowered by 1e-12
that must be rejected, scorer controls (a concave / linear / adaptively planted bracket set the convexity scorer must
refuse; the strict comparison must refuse ties), a
byte-identical checker re-run, and a planted missing file the driver must survive.

## 0. Disclosures (read before scoring)

1. SEEN before this bar (all DEV, unsealed): rs_M4_R130 floor 0.388140462302 (scheme sha 299f8fe6...);
   rs_M6_R32 floor 0.302574293220 (be8b4927...); rs_M8_R16 floor 0.241763765600 (7e4f908f...); db11 ceilings
   U_8 0.261608372434, U_9 0.243461463557 (gl5dev/fb_ceil_M8.json 5df8bcb0..., fb_ceil_M9.json a3b6e3fc...);
   db11 ceilings at M = 4, 5 (gl5dev/ceil45, looser than GL3A, not used). Also seen, in the design seat's DEV and
   PLANTED dry runs (runs/GL5-20261219-143651-DEV, -145447-DEV-PLANTED, and the DEV pass with determinism of Sec. 7):
   L_8 at R = 8 with 2 iterations 0.220915306562; db7 ceilings U_8 0.264668425059, U_9 0.246726410720; no-feedback
   k = 6 ceiling at M = 9 0.189707835379; no-feedback floor at M = 8, N = 12, 0.17321277674129; the dev k = 10
   no-feedback ceiling 0.184020773009 (dev/nofb); and every control value printed in those VERDICT.json files
   (C2 0.694232979408, C3 0.219360937770, N4 enclosures). Every A item is therefore CERTIFICATION.
2. NOT SEEN: any floor at M = 8 with R > 16. The design seat's cost probe (dev/cost/cost_probe_M8.log) ran rsdp at
   R = 17, 18, 20, 22 for at most 90 s each and printed only point counts (--quiet; no value is printed by rsdp in
   quiet mode). The reach twin (dev/twin_M8_R20, Sec. 6) ran the exact main command at M = 8, R = 20 with 4 of 12
   iterations; its certificate went to dev/twin_M8_R20/blind/ and only verdict, points, time and memory were
   extracted (dev/twin_M8_R20/twin_cost.txt). Nobody opened blind/. The lead must not open it before settling B.
3. The prediction for B (pred_gl5.py sha256 644c9ad033f0f95d8a894d85a5e0ae20ca7f6bae3d203640cd9c39518da55c8e, output
   pred_gl5.out f5633cc07f23ef0a1f82f4999ec2852e74175cf613fe0806c64438557e4d5b99) was written before the twin
   produced any certificate: twin.sh 13:36:27, twin launched 13:36:31, pred_gl5.py 13:44:55, pred_gl5.out 13:44:58,
   twin cert.py 14:22:52 to 14:36:14 into blind/ (rsdp --quiet prints only point counts). It uses only the seen
   values above (the R = 8 DEV floor came later and is not an input). The predicted band is DESCRIPTIVE; the scored item is the step itself.
4. GL4 (db05975881) settled FAILED on coverage; its passing items (fb U_6, U_7; nofb brackets M = 4..9) are used
   only in DESCRIPTIVE items here. Every scored bracket comes from a HOLD seal (GL3A eece89e8b1, GL3B af12da87d9,
   GL4B 51dd50b2c2) or from this run. GL4's verdict printed its U column rounded to nearest (verdict_gl4.py `dec`,
   "nearest-ok"); e.g. nofb U_9 printed 0.185829924858 while the 12-dp upward rounding of 0.185829924858301 is
   0.185829924859. Its comparisons were exact, so no GL4 verdict moves; the GL5 descriptive items add 1e-12 to every
   GL4 U to stay outward.
5. Convention (BAR-GL1 items 5-6, <LAB>/ladder/gl1/BAR-GL1.md:27-37; lead CHECK ITEM 12:18): floors of
   the lattice-snapped scheme hold for the worst-initial-state C^fb (prefix of x = 0); ceilings hold for every initial
   state; the argument is M-generic. The M = 1 floor used at centre 2 is the route-2 cert.py floor (GL4B C2,
   0.694232979408), not the GL3A M = 1 floor, so the M = 1 caveat in the LOG does not touch any scored item.
   No feedback: C_M is GL3B's worst-initial-state capacity, criterion (14) of BAR-GL3B
   (<LAB>/ladder/gl3b/seal/BAR-GL3B.md:56, 89-90), which equals the capacity for every initial state by
   Chen-Sakai (102); MONO_nofb_8to9 and the no-feedback centres use that convention (Instrument A ceilings and
   floor_cert floors are the GL3B / GL4 instruments of that criterion).

## 1. Object and question

- Channel: Chen-Sakai grabbag, K = 2 (:404-409, eq. (12)); C^fb_M with noiseless feedback, worst initial state;
  C_M without feedback. Proved: C^fb_M < 15.51 (M+1)^(-2/3) (:528-530). Open: whether both are nonincreasing in M
  (:1707). Convexity in M is not stated anywhere in the paper (own question, WHERE-ELSE.md GL4B-1).
- Question A: do the sealed and re-made brackets certify C^fb_7 > C^fb_8, and second differences > 0 at feedback
  centres 2..5 and no-feedback centres 2..4? Question B: does a floor at M = 8, R = 20 certify C^fb_8 > C^fb_9?
- Scope of any answer: finitely many K = 2 instances; never "monotonicity proved" or "convexity proved" (gate MONO
  wording, <LAB>/gate/PRIOR-ART-MONO-2026-12-19.md). A missed step is a reach failure, not evidence of an
  increase (doctrine #21: only L_{M+1} > U_M would be).

## 2. Instruments and pins (sha256; checked by PIN, verdict_gl5.py PINS)

- Floor search (search side only): <LAB>/ladder/gl4b/rsdp.py 98935670958c92e5...; design_gl4b.py bf054bdf....
- Floor checker (the ONLY code that certifies a floor): <LAB>/ladder/gl3a/floor/cert.py
  ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972 (= gl1/cert.py, byte-identical, also pinned).
- Ceiling search: gl3a/ceil_float.py 39238474..., mkcert.py ee89e6a8..., qg.py 16c5e35d..., primal.py 06f32776...,
  graphs.py 515d9ec5.... Ceiling checker (the ONLY code that certifies a ceiling; re-run inside the verdict):
  gl3a/qcert.py bf07c602e3f7b5322c9eb3307827c20baa722fa07abe0009615660984cfd0128.
- Controls: gl3a/null_r1.py b17737a9..., gl3a/floor/make_scheme.py 0c9bc8f0..., gl4b/seal/gl4butil.py 5cc6e94b...
  (sealed GL4B helper, reused unchanged), seeds gl1/dp_M1_N120_L21.npz 09995413..., gl3a/floor/dp_M3_N48_L5.npz
  c01687dd..., gl1/dp_M3_N36_L6.npz 2ff17f60....
- A inputs: gl4b/dev/r130/rs_M4_R130.json 299f8fe6286dbf02014fe67652070e980604b3f7b0e772a94c4d3731db3218da;
  gl5dev/m6r32/rs_M6_R32.json be8b492782c079aa8fc95ecbb028fc640d8e92f22d65950293a39e146f22de76;
  gl5dev/rs_M8_R16.json 7e4f908f14ec59fb4feb921cc2437a3f1930ce9659fd0ff3ec10c6a75a7c4616; dev ceiling certificates
  gl5dev/fb_ceil_M8.json 5df8bcb0f8fecae6c63ecc4483db1a57fdeabeafc7e93399cbbedd30b981465f, gl5dev/fb_ceil_M9.json
  a3b6e3fc024239d259bbc644b175f6c64a9dc01281bf84cc84c4e6a9d002922e.
- B seed: gl5dev/dp_M8_N10_L2.npz c660f0cb329ff0ef5d2a3d780f2897cd32b7cb69785388a11107ad27596ec728 (gl1 dp.py
  M = 8, N = 10, levels 2; the R = 16 dev floor used the same seed).
- Sealed sources: gl3a/pred_gl3a.json 9bf52cd2...; gl3b/seal/plan_gl3b.json 1d22f563...; GL4B run
  gl4b/seal/runs/GL4B-20261219-091453/ VERDICT.json ccef1754..., c1.cert.json a537c9b8..., c2.cert.json d03aac5a...,
  m5.cert.json 975c1229..., m6.cert.json 116bee05..., m7.cert.json e0146c90...; GL4 run VERDICT.json 9b02075c...
  (descriptive only).
- Driver ladder/gl5/run_gl5.sh (sha in verdict PINS) and verdict ladder/gl5/verdict_gl5.py (sealed with this BAR).

## 3. Brackets used (best certified; every source named; exact rationals of these decimals)

Feedback (L ROUND_FLOOR, U ROUND_CEILING, 12 dp):

| M | floor L_M (source) | ceiling U_M (source) |
|---|---|---|
| 1 | 0.694232979408 (GL4B c2.cert, route 2, R = 1000, sealed 51dd50b2c2) | - |
| 2 | 0.542469330153 (GL3A pred_gl3a.json, sealed eece89e8b1) | 0.542481386712 (GL3A) |
| 3 | 0.450084610960 (GL3A) | 0.450586845460 (GL3A) |
| 4 | max(0.384976321823 GL3A, 0.387935272976 GL4B c1.cert R = 80, **RC4** R = 130 expected 0.388140462302) | 0.389115410535 (GL3A) |
| 5 | max(0.335408556844 GL3A, 0.340514948076 GL4B m5.cert R = 48) | 0.344137028314 (GL3A) |
| 6 | max(0.299420298303 GL4B m6.cert R = 24, **RC6** R = 32 expected 0.302574293220) | (GL4 0.310520231557, descriptive) |
| 7 | 0.266714740095 (GL4B m7.cert R = 18) | (GL4 0.283599151130, descriptive) |
| 8 | max(**RC8** R = 16 expected 0.241763765600, **new** R = 20, unseen) | **CE8**: min(rebuilt db11, pinned dev db11 0.261608372434) |
| 9 | - | **CE9**: min(rebuilt db11, pinned dev db11 0.243461463557) |

No feedback (GL3B, sealed af12da87d9): L_1 0.574129234755 (PF_LB1 as_floor); L_2..L_6 0.426932512651,
0.345541003226, 0.292468482302, 0.254096021261, 0.225326042222; U_2..U_6 0.427475512427, 0.347241035585,
0.296025766263, 0.262410943263, 0.236814847514. SRC checks every printed decimal against the pinned sealed file.
A bold entry enters the bracket only if its own item passes; otherwise the bracket falls back to the sealed entries.

## 4. Scored items (verdict_gl5.py; HOLD iff every scored item passes AND the run used the sealed main settings)

**A. CERTIFICATION** (values seen in dev; re-made under seal; can still fail):

| item | passes iff | FAILED means |
|---|---|---|
| RC4 | cert.py on rs_M4_R130.json (sha 299f8fe6..., recorded before the checker ran): VALID, M = 4, R = 130, D = 2^30, certified_lower == "0.388140462302" and exact == 194070231151/500000000000 | dev certificate not reproducible |
| RC6 | same on rs_M6_R32.json (be8b4927...): M = 6, R = 32, certified_lower == "0.302574293220" | same |
| RC8 | same on rs_M8_R16.json (7e4f908f...): M = 8, R = 16, certified_lower == "0.241763765600" | same |
| CE8, CE9 | the rebuilt certificate certs/fb_ceil_M{8,9}.json (ceil_float M db 11; mkcert M ... 40 46) and the pinned dev certificate are both qcert-VALID with header M and 2048 nodes; U_M = the smaller certified_upper | a ceiling certificate failed |
| MONO_fb_7to8 | L_7 = 0.266714740095 > U_8 (expected U_8 0.261608372434, margin 0.005106367661) | strict decrease 7 -> 8 not certified |
| CONVEX_fb_c2 | L_1 - 2 U_2 + L_3 > 0 (expected 0.059354816944) | second difference at centre 2 not certified |
| CONVEX_fb_c3 | L_2 - 2 U_3 + L_4 > 0 (expected 0.029436101535; 0.029230912209 without RC4) | centre 3 not certified |
| CONVEX_fb_c4 | L_3 - 2 U_4 + L_5 > 0 (expected 0.012368737966) | centre 4 not certified |
| CONVEX_fb_c5 | L_4 - 2 U_5 + L_6 > 0 (expected 0.002440698894; it needs RC6: with the sealed L_6 0.299420298303 it is -0.000713296023 with RC4, -0.000918485349 without) | centre 5 not certified |
| CONVEX_nofb_c2 | L_1 - 2 U_2 + L_3 > 0 (GL3B; expected 0.064719213127) | centre 2 not certified |
| CONVEX_nofb_c3 | (expected 0.024918923783) | centre 3 not certified |
| CONVEX_nofb_c4 | (expected 0.007585491961) | centre 4 not certified |
| NF_U9 | the rebuilt no-feedback ceiling (ceil_opt.py 9 2 10, --tmax 540, warm start GL4 T/M9_k9.npy) and the pinned dev certificate dev/nofb/nf_ceil_M9_k10.json (sha 85aea954...) both PASS the sealed Instrument A (verify_collapsed_gb.py) with header M = 9, K = 2, k = 10, rc 0; U_9 = the smaller exact rho_up (dev value 0.184020773009). Both must pass, so HOLD depends on a rebuild capped by wall clock (--tmax 540); accepted (dev rebuild 9 min 2 s) | a no-feedback ceiling certificate failed |
| NF_L8 | sealed floor_cert.py 8 on GL4's tuned input inputs/M8.txt (sha 8392feb4...), N = 22: header M = 8, input M8.txt, the header's input sha prefix = the pinned M8.txt sha, N = 22, published-kernel line = the pins, PASS, rc 0, endpoint == "0.18486606894760" | the GL4 floor is not reproducible |
| MONO_nofb_8to9 | L_8 (NF_L8) > U_9 (NF_U9) exactly (expected margin 0.000845295939) | strict decrease 8 -> 9 without feedback not certified |

Centres 2, 3, 4 feedback and all three no-feedback centres are already certified by sealed brackets alone: the
verdict tags them "no new content (re-statement of sealed brackets)" and no release may count them as new; only
feedback centre 5 is new under seal (it rests on RC6). The no-feedback step 8 -> 9 is new under seal: GL4 missed it by
9.6e-4 at order k = 9; the dev probe at k = 10 (Sec. 6, P5 of the design notes) lowered U_9 by 1.81e-3. Nothing
above is a prediction.

**B. REACH / COVERAGE test** (unseen value; scored; not evidence for the creep model):

| item | passes iff | FAILED means |
|---|---|---|
| COV8 | the new M = 8 item is certified with the full identity chain: cert.py verdict VALID; checker M = 8, R = 20, D = 2^30; scheme's own M = 8; scheme sha256 at scoring == sha recorded by the driver BEFORE cert.py ran; checker output sha256 == the sha recorded right after it; exact/decimal agree; 0 < L < 1 | the scored M = 8 floor does not exist (coverage) |
| G8 | new L_8 > 0.241763765600 (the seen R = 16 floor) | refining the lattice 16 -> 20 gave no certified gain |
| STEP_fb_8to9 | L_8 = max(RC8, new) > U_9 (expected U_9 0.243461463557; L_8 must exceed it by any positive amount) | C^fb_8 > C^fb_9 not certified at R = 20 (a reach failure, not an increase) |

Predicted (DESCRIPTIVE, pred_gl5.py; inputs Disclosure 3): new L_8 in [0.244574, 0.247720], point 0.246618 (deficit
to C_8 shrinking like (16/R)^p, p in [0.75, 1.6], C_8 in [0.2600, 0.2616]); step margin +1.11e-3 .. +4.26e-3. The
step fails if p < 0.40 .. 0.44 (break-even, pred_gl5.out).
Naive extrapolation through the two seen M = 8 floors (doctrine #23; referee REFEREE-GL5.md 1b): L_8(8) =
0.220915306562 (DEV, only 2 iterations, so biased low, which steepens the fitted slope and makes the extrapolation optimistic) and L_8(16) = 0.241763765600.
A power deficit fitted through them (C_8 in [0.2600, 0.2616]: p = 1.036 to 1.100) gives L_8(20) = 0.245732 to
0.245859, margin +0.002271 to +0.002398; a + b/R gives 0.245933, margin +0.002472. Both predict PASS, inside my band.
So item B separates only "no creep" (stall null, p = 0: STEP FAILED by 1.70e-3) from creep. A HOLD gives NO support
for the creep model over naive extrapolation; it certifies C^fb_8 > C^fb_9 and shows the instrument reaches. A FAILED
with G8 small says the floor stalled between R = 16 and 20.

**C. Controls** (scored; run first; each can fail):

| item | passes iff |
|---|---|
| PIN | every file in verdict PINS has its printed sha256 in the run's hashes.txt and at scoring |
| SRC | pred_gl3a.json L/U, plan_gl3b.json claims (U_M2..U_M6, L_M2..L_M6, PF_LB1 as_floor) and the GL4B sealed run (VERDICT "HOLD", floors, c1/c2/m5/m6/m7 cert M, R, D, certified_lower) hold exactly the decimals of Sec. 3 |
| C2 (toy model) | rsdp M = 1 (seed dp_M1_N120_L21, R = 1000, 8 iterations) certified VALID with 0.694241913630 - 1e-4 < L_1 < 0.694241913630 (floor of log2 phi = 0.6942419136306...) |
| C3 (closed form) | half policy, M = 3, R = 48: cert.py VALID, L in [CF - 1e-12, CF], exact-pi ball contains CF = (3/8)(log2 3 - 1) = 0.219360937770433568... |
| C4a (mutation, scheme) | the C3 scheme with its last non-start point deleted: cert.py REJECT, reason starts "closure fails"; honest C3 VALID |
| C4b (mutation, checker) | a run-folder copy of cert.py differing in exactly one line (first Kuhn weight + 1/10^9, tagged GL4B MUTATION CONTROL) REJECTs the honest C3 scheme with reason "weights do not sum to 1"; honest C3 VALID |
| N4_M8, N4_M9 (closed form at the new M) | R = 1, u = 1/2 scheme (null_r1.py make): cert.py VALID, M, R = 1; exact-pi enclosure of width <= 1e-12 contains sum_s Binom(M,1/2)_s I_s (null_r1.closed, arb, 192 bits); Poisson floor <= its lower end |
| N1_CE8, N1_CE9 | every valid ceiling certificate at M, with rho set to its certified_upper - 1e-12, is REJECTED by qcert with reason exactly "claimed rho below the rho the inequalities need" (qcert.py:168; a parse reject does not count) |
| N1_NF9 | every accepted no-feedback ceiling, re-checked by Instrument A with --claim (its 12-dp rho_up - 1e-12, from gl4util.py ceilnull), is REJECTED (rc 1, "REJECTED" in the transcript, no "VERDICT: PASS") |
| N5_NF8 | floor_cert on the same input and N with --claim (endpoint truncated to 12 dp + 1e-10, gl4util.py floornull) is REJECTED (rc 1, "REJECTED" in the transcript, no "VERDICT: PASS") |
| X8 (consistency) | L_8 < U_8 (two sealed checkers must not contradict each other) |
| CONVEX_NULL (scorer control) | the convexity scorer refuses (lower bound not > 0) every planted set: a concave sequence 1/2 - M/100 - M^2/1000 at centres 2..5, a linear sequence 1/2 - M/20 at centres 2..5 (second difference exactly 0: refused because the test is strict), and, at centre 5 on THIS run's real brackets, U_5 raised by lb_5/2 + 1e-15 and L_6 lowered by lb_5 + 1e-15; it accepts the convex 1/(M+1) at centres 2..5; and the honest centre 5 closes in this run (else the adaptive plant has no content: FAILED) |
| STEP_NULL (scorer control) | the strict comparison refuses L_7 vs itself, U_8 vs L_7, U_8 vs itself, and accepts the honest L_7 > U_8 |
| DET_CERT | cert.py re-run on gl4b/dev/rs_M4_R80.json writes output byte-identical to the sealed GL4B c1.cert.json (sha a537c9b8...) |

Only cert.py JSON, qcert output, Instrument A transcripts (exact rho_up) and floor_cert transcripts (14-dp
endpoint rounded DOWN) are scored; no value is read from an rsdp, ceil_float, mkcert or ceil_opt log (ceil_opt prints
float search brackets with nearest rounding: search only, never read). A DEV or
PLANTED run can never give HOLD (label in the verdict).

**Descriptive (reported, never scored):** new L_8 inside the predicted band; rebuilt U_8, U_9 equal to the dev
values; centres fb 6 (with GL4 U_6) and 7 (with GL4 U_7), nofb 5..8 (GL4 brackets, U + 1e-12); fb centre 2 with the
GL3A M = 1 floor; centre 5 with sealed floors only; nofb 8 -> 9 margin with GL4 brackets; DET_RSDP (rsdp re-run at
M = 3, R = 300 byte-identical to sha 3327a797...). False descriptive flags are listed under VERDICT.json
"expected_false".

## 5. Not in this bar

- fb centre 6 (-0.0138 with GL4 U_6) and 7: need L_5, L_7 and U_6 moves well beyond this rung.
- A db12 ceiling at M = 9 (would lower the bar for B): not probed (memory unknown, ~3.4 GB at db11); Decision 3.

## 6. Settings, cost and reach

Main (sealed in run_gl5.sh, checked by the verdict's settings string): RC as Sec. 4; CEIL = M 8, 9 at de Bruijn
order 11; ITEM = M 8, seed dp_M8_N10_L2.npz, R = 20, 12 iterations, D = 2^30; cert.py exact-pi limit 0 (main
floors), 400 (C3), 100 (N4). Memory cap 10 GB per process (memcap), one process at a time. Timeouts: rsdp 21600 s,
cert.py 3600 s, ceil_float 1800 s, mkcert 900 s, verdict 3600 s.

Cost probe (dev/cost/cost_probe_M8.log, rsdp iteration-0 closed reachable set from the pinned seed; <= 90 s each,
killed by timeout through memcap's job object, no value printed): R = 16 202,889 points (dev full run: 36 min, peak
3.98 GB, final 209,017); R = 17 271,637; R = 18 353,588; R = 20 622,994; R = 22 939,836 (peak 4.86 GB in 90 s).
Points grow ~R^5.0 at M = 8 (16 -> 20).

Reach twin (doctrine #32; dev/twin_M8_R20/twin.sh): the EXACT main item commands at the scored M = 8 and R = 20,
same pinned seed, same memcap, only 4 of 12 iterations; the certificate went to blind/ and only cost fields were
extracted (twin_cost.py prints verdict, M, R, D, points, reachable; never a value).

| step | result |
|---|---|
| rsdp, iteration points | it0 622,994 (10 s); it1 1,143,368 (720 s); it2 1,022,719 (1591 s); it3 947,092 (2402 s); 0.76-0.79 ms per point per iteration |
| rsdp exact closure | 942,206 points, 377 s; total 46 min 21 s; peak 5.41 GB (cap 10) |
| cert.py (lim 0) | VALID, M = 8, R = 20, D = 2^30, 942,206 points = reachable; 13 min 22 s; peak 3.68 GB |

Reading for the main run: the instrument closes end to end at full size on the scored M and R, inside memory. The
transient peak at R = 20 is 1.84x the iteration-0 set (R = 16: 1.55x), reached at iteration 1, then the set
shrinks. Projection for 12 iterations (iterations 4..11 at ~0.95e6 points): rsdp ~2.3-2.5 h, cert ~14 min, so item
B ~2.7 h; the rest of the run (controls ~4 min, three re-certs ~13 min, two fb ceilings ~10 min, the no-feedback
block ~12 min, DET ~10 min, verdict ~3 min) ~50 min: total about 3.4 h. Speedup pass: SPEEDUP-GL5.md (doctrine
#33; three moves considered, none adopted; cost driver points x iterations ~ R^5 x 12). ETA range for the record
(the lead's go under the con stands in for the owner's go): typical 3.2 to 3.8 h; a late transient like M = 6,
R = 32 about 5 h; the M = 4, R = 80 shape about 5.7 h; hard cap about 7.2 h.
rsdp timeout (referee 4b arithmetic): rsdp writes the scheme only at the end (rsdp.py:283), so a timeout is COV8
FAILED. With 14400 s, after it3 there would be about 11,600 s for iterations 4..11, enough for an average of about
1.86M points (1.96x it3). M = 4, R = 80 peaked at it4 at 5.3x its it0 (322,584 / 60,996) and M = 6, R = 32 rose
until it3 (3.35x); the M = 4 shape mapped onto R = 20 at 0.78 ms per point needs about 16,800 s. The timeout is
therefore 21600 s: it costs nothing unless needed. Memory is not binding (about 4 GB seed + 1.25 GB per million
points stays under 10 GB up to about 4.5M points). Not tested by the twin: iterations 4..11 at R = 20 (their point
counts and the floor's convergence); doctrine #32 risk named. R = 18 (half the cost) was
rejected on reach: its break-even creep exponent is ~0.78, inside my band. R = 22 (4.6x R = 16 at iteration 0)
would push the run past 4 h.

Tricks (lab.py tricks --file BAR-GL5.md): T12 (exact order-k ceiling engine) and T13 matched; declined: item B
needs a FLOOR, and the no-feedback step is already reached at k = 10 by the sealed rung-3 instruments.

## 7. Dry runs, planted errors, selftest

1. DEV run runs/GL5-20261219-143651-DEV (GL5_DEV=1: the same steps with ceilings at order 7, the new floor at R = 8
   with 2 iterations, the no-feedback ceiling at k = 6 for 60 s and the floor at N = 12; 15 min 12 s; peaks: RC4 cert
   1.99 GB, RC6 1.60, RC8 0.82, ceil_float 2.2, rsdp 3.98, verdict 0.73). Every command parsed and closed (29 steps,
   rc as expected: 0, and 1 for every null). VERDICT DEV-FAILED with failures exactly G8, NF_L8, MONO_nofb_8to9,
   STEP_fb_8to9, the four items the DEV settings cannot pass (coarse floor, shallow no-feedback floor). Every other
   item passed on real checker output: PIN (43 files), SRC, C2, C3, C4a, C4b, N4_M8, N4_M9, RC4/RC6/RC8 equal to the
   dev values, CE8/CE9 (pinned dev db11 certificates VALID), all N1 nulls REJECTED, N5_NF8 REJECTED, MONO_fb_7to8
   0.005106367661, CONVEX fb c2..c5 and nofb c2..c4 with the margins of Sec. 4, CONVEX_NULL, STEP_NULL. VERDICT.json
   sha a6adee32fbe47cbb....
2. Planted run runs/GL5-20261219-145447-DEV-PLANTED (GL5_DEV=1 GL5_PLANT=2: the RC6 scheme path points at a missing
   file). The driver survived: all 29 steps ran (cert.py wrote REJECT "unreadable scheme file"; ceilings, no-feedback
   block and item B ran after it). Failures = the DEV four + exactly RC6, CONVEX_fb_c5 (falls back to the GL4B M = 6
   floor: -0.000918485349, the descriptive "sealed only" value) and CONVEX_NULL (honest centre 5 no longer closes, so
   the adaptive plant has no content). VERDICT.json sha c1f6003e6871f242....
3. DEV pass with determinism, after the referee fixes: runs/GL5-20261219-151656-DEV (GL5_DEV=1 GL5_DET=1, driver
   sha d1db6375..., the sealed driver bytes; 15:16:56 -> 15:35:03, 18 min). 31 steps closed; PIN 44 files; DEV-FAILED
   with exactly the DEV four (G8, NF_L8, MONO_nofb_8to9, STEP_fb_8to9); every other item passed, including
   DET_CERT (cert.py re-run on rs_M4_R80 byte-identical to GL4B c1.cert.json, sha a537c9b8...; 0.38 GB) and the
   descriptive DET_RSDP true (det.scheme.json sha 3327a797..., 0.87 GB). settings.txt records THREADS: OMP, OPENBLAS,
   MKL, NUMEXPR unset, 12 logical CPUs. The driver's own verdict output is kept as verdict.driver.out /
   VERDICT.driver.json; the folder was re-scored with the final verdict_gl5.py (sha 94750686..., role labels only
   changed) into VERDICT.json (sha c97c07c4...), same failures.
4. Selftest (selftest.log on that DEV pass, sha 2558e128...; the last line records the verdict sha 94750686...):
   baseline (main-shaped folder) HOLD; 38 plants each flip exactly their expected items and nothing else (scheme sha
   moved after the run, RC floors off, a ceiling certificate edited, ceiling nulls accepted or rejected for a wrong
   reason, dev ceiling tampered, convexity sources off, the new floor above / at / below U_9, the no-feedback
   ceiling above L_8, the no-feedback floor endpoint off by one unit or its input sha wrong, published-kernel line
   mismatch, wrong k header, hashes.txt missing, settings not main, ...). selftest_pass True.
5. The main run has NOT been run (it is the sealed run). The item B search and certificate were run at full size
   only in the blind twin (Sec. 6).

## 8. Decisions for the lead

1. A-items are certification only. If you want any of them as predictions, they cannot be: every value was seen.
2. nofb 8 -> 9 is IN as a certification item (MONO_nofb_8to9): the dev k = 10 ceiling 0.184020773009 clears the
   re-certified GL4 floor 0.18486606894760 by 8.45e-4. Cost ~12 min, 0.8 GB (ceiling) and 2.7 GB (floor).
3. Ceiling lever for B: a db12 ceiling at M = 9 is not in this bar (no probe; memory risk). If B fails narrowly it is
   the cheapest next lever; it would be a new bar.
4. Do not open dev/twin_M8_R20/blind/ before B settles.

## Seal fields

- formula_ref: <LAB>/src/arxiv-2611.24700.txt:404-409; <LAB>/src/arxiv-2611.24700.txt:528-530; <LAB>/src/arxiv-2611.24700.txt:1707; <LAB>/ladder/gl1/BAR-GL1.md:15-37; <LAB>/ladder/gl3a/floor/cert.py:1-19; <LAB>/ladder/gl3a/qcert.py:155-173; <LAB>/ladder/gl3a/null_r1.py:1-8; <LAB>/ladder/gl5/verdict_gl5.py:188-194; <LAB>/ladder/gl5/verdict_gl5.py:201-223; <LAB>/ladder/gl5/verdict_gl5.py:236-259; <LAB>/ladder/gl5/verdict_gl5.py:578-661
- calibrated_on: eece89e8b1 (GL3A HOLD: the feedback brackets at bag sizes one to five and the form of the R = 1 closed-form control); af12da87d9 (GL3B HOLD: the no-feedback brackets at bag sizes one to six); 51dd50b2c2 (GL4B HOLD: the route-2 floors at bag sizes four to seven, the bag-size-one route-2 floor, and the forms of the toy, closed-form and mutation controls reused here); 8c92f1788e (GL1 HOLD: the floor checker and its theorem chain); a4af418dcf (GL2 HOLD: the no-feedback ceiling checker, Instrument A); db05975881 (GL4 FAILED on coverage: its tuned no-feedback input at bag size eight and its order-nine test law at bag size nine, reused as pinned inputs and re-certified here)
- depends_on: eece89e8b1, af12da87d9, 51dd50b2c2, 8c92f1788e, a4af418dcf, db05975881
- null_not_symmetry: the convexity nulls change the bracket values (a concave and a linear sequence, and the real centre-5 brackets with U_5 raised or L_6 lowered by more than half / all of the margin), not a sign or label; the stall null for B (no creep, L_8(20) = L_8(16)) predicts the opposite step outcome to any creep (it is not a theory-free extrapolation: naive extrapolation through the seen R = 8 and R = 16 floors predicts the same PASS as the model, so B is a reach test); the instrument nulls change the scheme (one point deleted), the checker (one Kuhn weight + 1e-9), the ceiling claim (- 1e-12, both feedback and no-feedback), the no-feedback floor claim (+ 1e-10), or the policy to one with a closed form (half policy, R = 1 policy)
- target_form: floors exact rationals printed 12 dp ROUND_FLOOR (cert.py); ceilings exact rationals printed 12 dp ROUND_CEILING (qcert); MONO and STEP pass iff L_M > U_{M+1} exactly; CONVEX passes iff L_{M-1} - 2 U_M + L_{M+1} > 0 exactly
- parameters: K = 2 fixed (the ladder is K = 2); feedback M = 1..9 (brackets), new floor at M = 8 only; R = 130 (M = 4), 32 (M = 6), 16 and 20 (M = 8); de Bruijn order 11 at M = 8, 9; no-feedback ceiling order k = 10 at M = 9 (ceil_opt --tmax 540, warm start), no-feedback floor depth N = 22 at M = 8; convexity centres fb 2..5, nofb 2..4; closed-form controls at M = 1, 3, 8, 9
- instruments: <LAB>/ladder/gl5/run_gl5.sh <LAB>/ladder/gl5/verdict_gl5.py <LAB>/ladder/gl5/pred_gl5.py <LAB>/ladder/gl4b/rsdp.py <LAB>/ladder/gl4b/design_gl4b.py <LAB>/ladder/gl3a/floor/cert.py <LAB>/ladder/gl3a/qcert.py <LAB>/ladder/gl3a/ceil_float.py <LAB>/ladder/gl3a/mkcert.py <LAB>/ladder/gl3a/qg.py <LAB>/ladder/gl3a/primal.py <LAB>/ladder/gl3a/null_r1.py <LAB>/ladder/gl3a/floor/make_scheme.py <LAB>/ladder/gl4b/seal/gl4butil.py <LAB>/ladder/gl3b/ceil_opt.py <LAB>/ladder/gl3b/gbm.py <LAB>/ladder/gl3b/seal/floor_cert.py <LAB>/ladder/gl2/seal/verify_collapsed_gb.py <LAB>/ladder/gl4/gl4util.py
- tolerances: every scored comparison is strict and exact (no tolerance); C2 window 1e-4 below log2 phi (GL4B sealed value 8.9e-6 below it); C3 window 1e-12 = one unit of the printed 12th digit; N4 enclosure width 1e-12 (rung 4 observed ~1e-15); ceiling null offset 1e-12 = one unit of the printed digit; convexity adaptive plant offset 1e-15 (the smallest scored margin 0.002440698894 is 2e12 times larger); timeouts rsdp 21600 s against a projected 140 to 150 min (SPEEDUP-GL5.md) (twin: 4 iterations in 40 min at about one million points), cert 3600 s against 13 min 22 s (twin)
- ceiling: B's comparator is the M = 9 ceiling; the step needs the new floor to beat U_9 0.243461463557, 1.70e-3 above the seen R = 16 floor; predicted margin +1.1e-3 .. +4.3e-3 (p in [0.75, 1.6]), break-even creep exponent ~0.4; the A items certify only finite K = 2 instances; convexity at fb centre 5 rests on one re-made floor (RC6) and is 0.0024 above zero; fb centre 6 is -0.0138 and out of reach
- toy_model: M = 1 feedback (log2 phi, PCVW) through rsdp + cert.py (C2); half policy at M = 3, R = 48 with closed form (3/8)(log2 3 - 1) through cert.py (C3); R = 1 half policy at M = 8, 9 with closed form sum_s Binom(M,1/2)_s I_s through cert.py (N4)
