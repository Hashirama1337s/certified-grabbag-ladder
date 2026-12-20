# BAR-GL4B (DRAFT, NOT SEALED): route-2 feedback floors at M = 5, 6, 7 and the A3 / N2 correction question, K = 2 (rung 4b)

Design seat, 2026-12-19. UNSEALED: the lead seals. Nothing published. No sealed file was edited. Units: bits per use.
Labels: **CERTIFIED** = sealed checker output; **PROBE** = float search value or a dev-setting certificate, not a scored
bound; **POST HOC** = seen after the predictions were fixed; **UNTESTED** = my reading, not checked.

## In plain words

Chen-Sakai prove that the bag channel's feedback capacity shrinks like M^(-2/3) as the bag grows (upper bound for
every M, eq. (19), <LAB>/src/arxiv-2611.24700.txt:528-530) and call a limit theorem for M^(2/3) C open
(:1689-1690). The lead's form A3 says the scaled capacity t_M = M^(2/3) C^fb_M is a series in 1/M; the rival N2 says
it is a series in M^(-1/3). Both respect C -> 0. Rung 4b built a better floor search (rsdp.py) whose schemes are
certified by the SEALED gl1 checker cert.py, unchanged. Its two seen floors (M = 3, 4) already tighten the table a
lot: with them, the feedback data M = 1..5 are fitted by A3 only (A2, N2 and the theory-free N1, N3 are all
infeasible on 1..5), and N2 survives only if M = 1 is dropped. This bar writes the A3 and N2 predictions for M = 5, 6, 7
down first (PRED-GL4B.json, logged 08:30), then runs route 2 at M = 5, 6, 7 and scores the new certified floors.
The honest ceiling of this test: no sealed ceiling exists at M = 6, 7 and the sealed M = 5 ceiling is already inside
the fit, so the run adds FLOORS only, and a floor can only knock out a model whose band lies wholly below it. On every
common fit set the A3 band tops out below (or level with) the N2 band at M = 5, 6, 7, so at those M **a floor can
only refute A3** (and then also the theory-free N3), never favour it. No floor at M = 5, 6, 7 can favour A3 over N2. The only floor window that can is at M = 4, fit set 2..5: (0.388614573762, 0.388732036531], 1.17e-4 wide. This bar does not target it. The best seen M = 4 floor (DEV twin, R = 100, 0.388071465042) sits 5.43e-4 below its lower edge. To refute A3:1..5 a
floor must exceed 0.343896073131 at M = 5 (2.41e-4 below the sealed U_5), 0.310018650677 at M = 6 or 0.283343206394 at
M = 7 (Sec. 3 lists every window edge), much closer than any route-2 floor has come to a ceiling so far. So this is mainly a certification
bar (new certified table entries at M = 5, 6, 7 and a predicted gain over the rung-3 floor at M = 5), with a
low-power, honestly one-sided falsification test of A3.

## 0. Disclosures (read before scoring)

1. SEEN before the predictions: the sealed GL3A brackets (pred_gl3a.json); the route-2 floors M = 3 0.450206643154
   (rs_M3_R300.json, sha 3327a797...) and M = 4 0.387935272976 (rs_M4_R80.json, sha d51f5a02...), certified by cert.py
   (ec57adf7...) and re-run by REFEREE-GL4B; RESULTS-GL4B.md dev values at M <= 4 and the cost-only table at M = 5..7
   (points, seconds, memory; no values). The fit set choice (1..5, 2..5, 3..5) is the REFEREE-GL4-R2 next-strike item.
2. NOT SEEN: anything in <LAB>/ladder/gl4b/blind/ (the build seat's cost-probe certificates at M = 5..7 and
   the M = 6, 7 seed DPs), and anything of the sealed GL4 main run (gl4_runs/GL4-20261219-075444/, gl4_main.log). I
   did not open either. The memory index carries no GL4B value.
3. PRED-GL4B.json (sha256 8eab289d2a4498f4a41c386b97c8fe3f1fbcd4605096afe4b17680f8ec8f2a74) was written by fit_gl4b.py
   (sha256 e36a2cb280de4b9cfef1571e33dd699656e327586e1eb9ca6f18d0fac79f82e0) and logged with lab.py at 08:30, BEFORE
   any route-2 run at M >= 5 by this seat (none has run since). Neither file was changed afterwards.
4. Dev values seen while building the driver (all M <= 4, POST HOC to PRED, none at a scored M): plumbing run floors
   M = 3 R = 48 0.449504857143, M = 4 R = 24 0.377540549497, M = 4 R = 32 0.374536791733 (4 iterations, coarse seeds);
   controls C1 0.387935272976, C2 0.694232979408, C3 0.219360937770; reach twin M = 4, R = 100: 0.388071465042
   (Sec. 6; not used by any fit). The selftest uses synthetic
   floors (0.3395, 0.3040, 0.2760), invented, not data.
5. Determinism (REFEREE-GL4B Fix 2): TESTED once: rsdp.py re-run at M = 3, R = 300, 12 iterations, seed
   gl1/dp_M3_N36_L6.npz on this PC gave a byte-identical scheme (sha 3327a797..., dev/det_M3_R300.json, 126 s). The
   claim is limited to that: one re-run, one machine. Validity never depends on it: every scored scheme is pinned by
   its own sha and certified by cert.py. The sealed run repeats the re-run (descriptive DET).
6. POST HOC note for the lead (not part of this bar's scoring): with the seen route-2 floors at M = 3, 4, the frozen
   GL4 control model N3(1..5) is infeasible (PRED-GL4B.json "infeasible"), and A2(2..5), the low end of GL4's scored
   T, is infeasible too. GL4's verdict is not affected (it scores rung-3 instruments only), but its E items no longer
   carry information and its T low end is already excluded by certified data.

## 1. Object and question

- Channel: Chen-Sakai grabbag, K = 2, M retained balls; W(y=1|x,s) = (s+x)/(M+1), s' = s+x-y (:404-409, eq. (12)).
  C^fb_M: noiseless strictly causal feedback, worst initial state. Proved: C^fb_M < 15.51 (M+1)^(-2/3) for every
  M >= 1 (:528-530), so C -> 0. Monotonicity in M is open (:1707).
- Floor instrument (route 2): the gl1 lattice-snapped belief scheme (encoder follows the genie vertex; BAR-GL1
  <LAB>/ladder/gl1/BAR-GL1.md:15-37, HOLD 8c92f1788e), policy found by rsdp.py (reachable-set policy
  iteration, search side only), certified ONLY by the sealed checker cert.py (ec57adf7...). A bad search can only lower
  the floor or make cert.py REJECT (REFEREE-GL4B Claim 1). Route 1 (cert_gl4b.py) is not used or scored.
- Question: what do A3 (t = a + d/M + e/M^2) and N2 (t = a + e M^(-1/3) + f M^(-2/3)) predict at M = 5, 6, 7; can
  route-2 floors at M = 5..7 refute one of them; which forms survive on fit sets 1..5, 2..5, 3..5 (the M = 1 regime).

## 2. Predictions (PRED-GL4B.json; fit_gl4b.py; lower ends ROUND_FLOOR, upper ends ROUND_CEILING, 12 dp)

Method (fit_gl4b.py, docstring and `fit`/`vertices`/`joint_refuted`): the GL4 set-membership fit (exact vertex
enumeration in rationals, outward 40-digit enclosures of M^(2/3), bands widened by 1e-15), with the fit bracket at
M = 3, 4 = [max(GL3A floor, route-2 floor), GL3A ceiling]. Irrational features are solved on both enclosure sides;
largest band-end change 1e-30 (PRED "perturbation").

Fit brackets used: M = 1 [0.694241912910, 0.694241913632]; 2 [0.542469330153, 0.542481386712];
3 [0.450206643154, 0.450586845460]; 4 [0.387935272976, 0.389115410535]; 5 [0.335408556844, 0.344137028314].

**Which forms survive (the M = 1 regime question; REFEREE-GL4-R2 next strike; decided by SEEN data, so a finding, not
a test):**

| fit set | feasible | infeasible |
|---|---|---|
| 1..5 | **A3 only** | A2, N2, N3, N1 |
| 2..5 | A3, N2, N3 | A2, N1 |
| 3..5 | A2, A3, N2, N3, N1 (3 points, 3 parameters: loose) | - |

New since GL4 (POST HOC to its seal): A2(2..5), N3(1..5) and N1(2..5) were feasible on the rung-3 brackets and are
now infeasible; the change comes from the route-2 floors at M = 3, 4.

**Bands, C^fb_M** (12 dp outward):

| model:fit | M = 5 | M = 6 | M = 7 |
|---|---|---|---|
| A3:1..5 | [0.343303484644, 0.343896073131] | [0.309410209213, 0.310018650677] | [0.282737524294, 0.283343206394] |
| A3:2..5 | [0.342818698680, 0.344137028315] | [0.308693556704, 0.310435408663] | [0.281879106680, 0.283870269784] |
| A3:3..5 | [0.335408556843, 0.344137028315] | [0.293761939182, 0.311125734278] | [0.261511117440, 0.285103889734] |
| N2:2..5 | [0.342858238525, 0.344137028315] | [0.308768840561, 0.310693180422] | [0.281976290768, 0.284395298837] |
| N2:3..5 | [0.335408556843, 0.344137028315] | [0.291791426480, 0.311400388503] | [0.256553981360, 0.285788594684] |
| N3:2..5 (theory-free) | [0.341142390879, 0.344137028315] | [0.304195513957, 0.309088473702] | [0.273905390332, 0.280602275127] |
| N3:3..5 (theory-free) | [0.335408556843, 0.344137028315] | [0.288686361694, 0.311154466479] | [0.247782654583, 0.285077914307] |
| N1:3..5 (theory-free) | [0.335408556843, 0.344137028315] | [0.292498940166, 0.312351823052] | [0.258369190679, 0.288381308849] |
| A2:3..5 | [0.342577254090, 0.344137028315] | [0.308248117185, 0.310034565552] | [0.281288505966, 0.283161641660] |

Parameters (side 0, 9 dp): A3:1..5 a [1.116682860, 1.120318252], d [-0.610731129, -0.599748397], e [0.177307450,
0.184654790]; crossover shift c* = -3d/(2a) in [0.805620, 0.817712] (A3:2..5 [0.738490, 0.865953]). N2:2..5 a
[1.048114527, 1.172925602], e [0.016910907, 0.363360745], f [-0.754646899, -0.516242305]. N3:2..5 q0 in
[-0.427888354, -0.338781740] (< 0: contradicts C -> 0); N1:3..5 p0 in [-0.007309714, 0.122389291].

## 3. What a floor can and cannot decide (doctrine #23; the theory-free null)

A new certified floor L_M refutes a model on a fit set iff L_M exceeds the model's band top at M (pointwise), or
iff the fit polytope with the extra constraints C_theta(M) >= L_M at every certified M is empty (joint; checked on
both enclosure sides, so "refuted" is conservative). A floor never refutes a band from below. No sealed ceiling
exists at M = 6, 7, and U_5 is already a fit constraint, so the run adds floors only.

| same fit set | M | lower band top | floor window that refutes it while meeting the other's top | width |
|---|---|---|---|---|
| A3 vs N2, 2..5 | 5 | tie (both = sealed U_5) | none | 0 |
| | 6 | A3 | (0.310435408663, 0.310693180421] | 2.58e-4 |
| | 7 | A3 | (0.283870269784, 0.284395298836] | 5.25e-4 |
| A3 vs N2, 3..5 | 5 | tie | none | 0 |
| | 6 | A3 | (0.311125734278, 0.311400388502] | 2.75e-4 |
| | 7 | A3 | (0.285103889734, 0.285788594683] | 6.85e-4 |
| A3:1..5 (N2 infeasible on 1..5) | 5, 6, 7 | - | refutes A3:1..5 above 0.343896073131, 0.310018650677, 0.283343206394 | - |
| A3 vs N3 (theory-free), 2..5 | 6 | N3 | (0.309088473702, 0.310435408662] | 1.35e-3 |
| | 7 | N3 (bands DISJOINT) | (0.280602275127, 0.283870269783] | 3.27e-3 |

Reading:
- **A3 vs N2: one-sided at M = 5, 6, 7.** On every common fit set the N2 top is at or above the A3 top there, so no
  floor at those M can exclude N2 while A3 survives; a floor in the windows above refutes A3 and leaves N2 standing.
  No floor at M = 5, 6, 7 can favour A3 over N2. The only floor window that can is at M = 4, fit set 2..5:
  (0.388614573762, 0.388732036531], 1.17e-4 wide. This bar does not target it. The best seen M = 4 floor (DEV twin,
  R = 100, 0.388071465042) sits 5.43e-4 below its lower edge.
  Otherwise favouring A3 over N2 on feedback needs a CEILING below the N2 low end, or the M = 1 regime (Sec. 2: with
  M = 1 in, N2 is already out).
  A ceiling at M = 6, 7 exists only in the GL4 main run (unsealed for this bar): POST HOC join only (Sec. 7).
- **Theory-free null (doctrine #23).** N3:2..5 sits below A3:2..5 at M = 6, 7 (disjoint at M = 7), so a floor in
  (0.309088473702, 0.310435408662] at M = 6 or (0.280602275127, 0.283870269783] at M = 7 would refute the theory-free
  extrapolation while A3 survives: the only floor outcome that is evidence FOR the M^(-2/3) 1/M-series over a
  theory-free fit. N3 contradicts C -> 0 (q0 < 0), so even that is evidence against one theory-free shape only.
  At M = 5 every model's top is the sealed U_5, so the M = 5 floor discriminates nothing pointwise (it enters the
  joint test only). Points where the bands do not separate are not evidence.
- **Reach (UNTESTED projection).** To touch any window the floor must lie within 2.41e-4 (A3:1..5 at M = 5: above
  0.343896073131, against the sealed U_5) to 3.27e-3 (A3:2..5 vs N3 at M = 7: above 0.280602275127, against the A3 top
  0.283870269784) of the band tops. The best route-2 floor so far sits 1.18e-3 below its ceiling at
  M = 4 (R = 80) and the planned R at M = 5..7 is coarser per dimension (R = 48, 24, 18). I expect every floor below
  every window: S1, S2 predicted to survive; the theory-free and N2 items descriptive and expected not refuted.

## 4. Scored items (verdict_gl4b.py; HOLD iff every scored item passes AND the run used the sealed main settings)

Comparators (all exact rationals of these printed decimals):

| item | passes iff | FAILED means |
|---|---|---|
| PIN | every pinned file (Sec. 5) has its printed sha256, in the run's hashes.txt and at scoring | instrument or input changed |
| PRED | the thresholds below equal PRED-GL4B.json "refute_thr", and PRED's M = 5 bracket is [0.335408556844, 0.344137028314] | predictions file inconsistent |
| C1 (positive) | cert.py on dev/rs_M4_R80.json (sha d51f5a02...) is VALID, M = 4, R = 80, certified_lower == "0.387935272976" | checker or file drifted |
| C2 (positive, toy model) | rsdp M = 1 (seed gl1/dp_M1_N120_L21.npz, R = 1000, 8 iterations) certified VALID with M = 1 and 0.694241913630 - 1e-4 < L_1 < 0.694241913630 (floor of log2 phi = 0.6942419136306...; C^fb_1 = log2 phi, PCVW) | above the known capacity (broken) or no content |
| C3 (closed form, REFEREE-GL4B control (b), route-1-free) | make_scheme.py half policy (num = D/2 everywhere), M = 3, R = 48: cert.py VALID, M = 3, R = 48, and L within [CF - 1e-12, CF] and its exact-pi ball contains CF, CF = (3/8)(log2 3 - 1) = 0.219360937770433568... (i.i.d. fair input: the binomial belief is a lattice point at R = 48 and a fixed point of the filter, so the chain's rate is 1 - E h2(Bin(4,1/2)/4)) | split / reward / certificate arithmetic wrong |
| C4a (mutation, scheme) | the C3 scheme with its last non-start point deleted: cert.py REJECT with reason "closure fails..."; and honest C3 VALID | closure check has no teeth |
| C4b (mutation, checker) | a run-folder COPY of cert.py differing in exactly one line (first Kuhn weight + 1/10^9, tagged GL4B MUTATION CONTROL) REJECTs the honest C3 scheme with reason "weights do not sum to 1"; and honest C3 VALID | exact weight check has no teeth |
| COV | M = 5, 6, 7 each certified with the full identity chain (Fix 1): cert.py verdict "VALID"; cert.py output M == target M; R == planned (48, 24, 18); D == 2^30; scheme file sha256 at scoring == sha recorded by the driver BEFORE cert.py ran; scheme's own M == target; cert output sha256 == the sha recorded right after it; exact/decimal agree; 0 < L < 1 | a scored M lacks a valid certificate for the right channel |
| X5 (consistency) | L_5 < 0.344137028314 (sealed GL3A ceiling) | two sealed checkers contradict each other: an instrument fault |
| G5 (prediction) | L_5 > 0.335408556844 (sealed GL3A floor, gl1 full DP at R = 24) | route 2 at R = 48 does not beat the rung-3 floor at M = 5 |
| S1 (falsification of A3:1..5) | not refuted: L_5 <= 0.343896073131, L_6 <= 0.310018650677, L_7 <= 0.283343206394, and not joint-refuted | A3 on 1..5 refuted by certified floors (a finding against the lead's form) |
| S2 (falsification of A3:2..5) | not refuted: L_5 <= 0.344137028315, L_6 <= 0.310435408663, L_7 <= 0.283870269784, and not joint-refuted | A3 on 2..5 refuted |

The floor at M = 5 used in S1/S2 is max(L_5, 0.335408556844). Only cert.py output is read; no value comes from an
rsdp log. A DEV, TWIN or PLANTED run can never give HOLD (label in the verdict). S1/S2 are one-sided by design
(Sec. 3): their HOLD does NOT favour A3 over N2 or over the theory-free null.

**Descriptive (reported, never scored):** F5, F6, F7 (each certified floor with points and R); the refutation status
(pointwise + joint) of A2:3..5, A3:3..5, N2:2..5, N2:3..5, N3:2..5, N3:3..5, N1:3..5 (thresholds = PRED "refute_thr");
U_5 - L_5; DET (byte-identical re-run of the M = 3 scheme). A refutation of N3:2..5 while S2 passes would be the one
floor outcome that is evidence for A3 over the theory-free null (Sec. 3); it is descriptive because the projection
says it is out of reach. Refutation false is listed in VERDICT.json "expected_false".

## 5. Instruments and pins (sha256; checked by PIN)

- Search: <LAB>/ladder/gl4b/rsdp.py 98935670958c92e5f1cd500d7af1455a092a2251f913260b484ccf06b84d8cf4,
  imports design_gl4b.py bf054bdfca863f7e22721f7f3b7b7caab98622dd7b4d4006d9e465d054f70df8.
- Checker (the ONLY certifying code): <LAB>/ladder/gl3a/floor/cert.py
  ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972 (= gl1/cert.py, byte-identical, also pinned).
- Seeds: gl1/dp.py 29d793640944269c891a1672d5d946fc310a7ee1a95bf7a6f001af629c0c7253 (generates the M = 6, 7 seeds
  fresh in the run folder); gl3a/floor/dp_M5_N16_L3.npz 1b09bc4ed1fd5fe30c246497b253e9dd54016d6aa5babd6480a4f3f62b333120;
  control seeds gl1/dp_M1_N120_L21.npz 09995413aa6fabdd9591b9247b599fc47b5b92604dded1edec45f14cf11913dc,
  gl1/dp_M3_N36_L6.npz 2ff17f60c7612b0030c23b267d3bbc4570828c7fef11f8e3ff3a8b1acb7fd84f,
  gl1/dp_M4_N16_L5.npz ec7cf947e15c30f73ed7f0b16ca34b89b6243f53bdcc001724b3d907b07d75a1,
  gl3a/floor/dp_M3_N48_L5.npz c01687dd55ca98f1b925cfbb81477216f1302af238082761f23b8e9d686a3333;
  gl3a/floor/make_scheme.py 0c9bc8f09f149d93e8ed302e92e5e8a4ae633f506928d3e6f08b1cd54428f361.
- C1 input: gl4b/dev/rs_M4_R80.json d51f5a02bbb43d713dd5a5ed79c478f8ce39369de2265a77dec4eddca2ba3529.
- Prediction: seal/fit_gl4b.py e36a2cb280de4b9cfef1571e33dd699656e327586e1eb9ca6f18d0fac79f82e0, seal/PRED-GL4B.json
  8eab289d2a4498f4a41c386b97c8fe3f1fbcd4605096afe4b17680f8ec8f2a74, gl4/fit_gl4.py
  6f0065586e19cdfc1430c1703d45e4625bb1a9eebdbe53aba61032b5e9a2928e, gl3a/pred_gl3a.json
  9bf52cd23f97d9a894caedd68e58f1842f45e1c0f9bf695e14547c6846f48dd9.
- Driver and helpers: seal/run_gl4b.sh, seal/gl4butil.py (pinned inside verdict_gl4b.py), seal/verdict_gl4b.py
  (sealed with this BAR).

## 6. Settings, cost and reach

Main (sealed in run_gl4b.sh, checked by the verdict): M = 5: seed dp_M5_N16_L3.npz, R = 48, 12 iterations;
M = 6: seed gl1 dp.py `6 12 2` (generated in the run folder), R = 24, 12 iterations; M = 7: seed `7 10 2`, R = 18,
12 iterations; D = 2^30; cert.py exact-pi limit 0 for main items. Memory cap 6 GB per process (memcap), one process
at a time. Timeouts: seed 1800 s, rsdp 5400 s, cert.py 2400 s per item. Controls first (~2 min), DET last (~2 min).

Cost (PROJECTED from RESULTS-GL4B.md, UNTESTED at these R): M = 5 ~2.8e5 points, ~20 min search + ~3 min cert;
M = 6 ~1.7e5, ~13 + 2 min; M = 7 ~2.3e5, ~20 + 3 min; seeds ~1.5 and ~2.5 min; total ~1-2 h; peak memory projected
2-3 GB with a ~2.3-2.6x transient in early iterations (M = 4, R = 80: 322,584 transient vs 125,806 final points,
1.18 GB). Cost-only probes at M = 5..7 (build seat; values in blind/, unread): R = 32/16/12 at 54k/22k/20k points,
<= 4 min, ~1 GB each.

Reach twin (dev, M = 4, the hard side I may dev at; same driver path, R = 100, 12 iterations, seed
gl1/dp_M4_N16_L5.npz; point count chosen to match the M = 5 projection): runs/GL4B-20261219-084506-TWIN: controls all PASS; rsdp 12 iterations
in 996 s, transient peak 594,830 points at iteration 5, final 253,817 points, peak 1.52 GB; cert.py 130 s, 0.76 GB;
VALID, certified 0.388071465042 (DEV, M = 4, POST HOC to PRED and not used by any fit; 1.04e-3 below the GL3A ceiling
0.389115410535). Reading for the main run: at a matching point count the search takes ~17 min and ~1.5 GB, inside the
5400 s / 6 GB limits; and even at R = 100 the M = 4 floor stays 1.04e-3 below its ceiling, which supports the Sec. 3
projection that S1/S2 will not be touched.

Probing the ends: the low end (M = 3, R = 48; M = 4, R = 24, 32, coarse seeds, 4 iterations) ran end to end in the
plumbing run; the high end is the twin above. No probe at M >= 5 was run by this seat (dev only at M <= 4); the
M >= 5 reach rests on the build seat's cost-only probes. Doctrine #16 risk named: M = 7 at R = 18 is the coarsest
lattice per dimension in the bar, and its transient size was probed only at R = 12 with 4 iterations.

## 7. POST HOC join after both runs settle (descriptive, never scored)

After BOTH this run and the sealed GL4 main run (db05975881) have settled, the GL4 feedback ceilings U_6, U_7 (de
Bruijn order 11) may be joined with these floors to report brackets [L_M, U_M] at M = 6, 7, the A3 / N2 exclusive
zones of Sec. 3b of BAR-GL4 recomputed on PRED-GL4B bands, and the strict decrease L_6 > U_7. Labelled POST HOC; it
changes no verdict; the GL4 ceilings were not sealed for this bar and must not be read before this bar is sealed.

## 8. Dry runs, planted errors, selftest

- Plumbing dry run (GL4B_DEV=1): runs/GL4B-20261219-084052-DEV, every step rc 0, verdict DEV-FAILED by design (X5, S1,
  S2 fail on M <= 4 floors standing in for M = 5..7; C1 failed only because that early driver did not record the
  c1 cert sha, fixed). Re-run after the fix: see the final dry run in Sec. 10.
- Planted-error run (GL4B_DEV=1 GL4B_PLANT=2): runs/GL4B-20261219-084255-DEV-PLANTED: item 2's seed is missing; the
  driver recorded rsdp rc 1, wrote an empty sha record, went on, certified item 3; the verdict failed F6 ("malformed
  sha record"), COV (missing [6]) and scored every other item (C1-C4b PASS).
- Selftest (verdict_gl4b.py --selftest on the planted run's controls, synthetic main floors): baseline HOLD, 19 plants
  each flip the expected item and block HOLD: cert wrong M, scheme wrong M, scheme sha changed, cert output changed,
  cert REJECT, cert wrong R, missing item, L_5 above U_5, L_5 not a gain, A3:1..5 refuted at M = 6, both A3 refuted at
  M = 7, C1 off by 1e-12, C2 above log2 phi, C3 off by 1e-11, C4a mutation accepted, C4b mutation accepted, hashes
  missing, DEV label, PLANTED label. Log: seal/selftest.log.
- Not covered by a plant: a joint-only refutation (every floor below its pointwise threshold but the joint polytope
  empty). A joint bug could only hide a joint-only refutation (false HOLD there); this case is not planted. A
  pointwise refutation is scored independently of the joint path, so a joint bug cannot hide it.

## 9. Decisions for the lead

0. depends_on omits db05975881 (GL4, still open): this bar imports only fit_gl4.py's helpers (pinned by sha) and its
   A3 / N2 framing, never a GL4 result. The C1 comparator is the REFEREE-GL4B re-run of the seen scheme.

1. Accept that this is a certification bar with a one-sided, low-power A3 falsification (S1, S2), or drop S1/S2 to
   descriptive. My draft keeps them scored: they can fail, the failure would be a real finding, and the scored
   thresholds are fixed now.
2. Theory-free null N3:2..5 and N2 refutations: descriptive here (projected unreachable). Promote to scored only if
   you want the bar to FAIL by design when unreachable.
3. Whether to run GL4B while GL4 main is still running (one slot each: ~3 GB here; GL4 uses up to 8 GB).
4. No floor at M = 5, 6, 7 can favour A3 over N2. The only floor window that can is at M = 4, fit set 2..5:
   (0.388614573762, 0.388732036531], 1.17e-4 wide. This bar does not target it. The best seen M = 4 floor (DEV twin,
   R = 100, 0.388071465042) sits 5.43e-4 below its lower edge.
   Apart from that M = 4 window, a ceiling route at M = 6, 7 is the only way the feedback side can favour A3 over N2
   without M = 1. Neither is in this bar (REFEREE-GL4B-BAR next strike: a separate M = 4 high-R floor aimed at it).

## 10. Final dry run on the files to be sealed

runs/GL4B-20261219-090516-DEV (GL4B_DEV=1, files as sealed: run_gl4b.sh 2dc0c3d6..., gl4butil.py 5cc6e94b...):
every step rc 0; PIN, PRED, C1, C2, C3, C4a, C4b, COV, G5 PASS; X5, S1, S2 FAIL by design (M = 3, 4 dev floors stand in
for M = 5..7, so they sit above U_5 and above every A3 band); verdict DEV-FAILED. Selftest on this run's controls:
baseline HOLD, 19/19 plants ok (seal/selftest.log). The lead's GO controls file is this run's VERDICT.json, or a fresh
DEV run after sealing.

## Seal fields

- formula_ref: <LAB>/src/arxiv-2611.24700.txt:528-530; <LAB>/src/arxiv-2611.24700.txt:1689-1690; <LAB>/src/arxiv-2611.24700.txt:1707; <LAB>/src/arxiv-2611.24700.txt:404-409; <LAB>/ladder/gl1/BAR-GL1.md:15-37; <LAB>/ladder/gl3a/floor/cert.py:1-19; <LAB>/ladder/gl4b/seal/fit_gl4b.py:57-171; <LAB>/ladder/gl4b/seal/verdict_gl4b.py:103-127; <LAB>/ladder/gl4b/seal/verdict_gl4b.py:129-302
- calibrated_on: eece89e8b1 (GL3A HOLD: the sealed feedback brackets and the U_5, L_5 comparators); 8c92f1788e (GL1 HOLD: the sealed checker, its theorem chain and the form of the half-policy closed-form control)
- depends_on: eece89e8b1, 8c92f1788e
- null_not_symmetry: N2 (series in M^(-1/3)) and the theory-free N3 (C in M^(-1/3), no M^(-2/3) factor) and N1 (C in 1/M) are different function classes fitted to the same certified brackets, with different bands at M = 6, 7 (N3:2..5 disjoint from A3:2..5 at M = 7 by at least 1.27e-3); the instrument nulls change the scheme (one reachable point deleted, C4a) or the checker (one Kuhn weight + 1e-9, C4b), and C3 changes the policy to a constant with a known closed form; none is a sign flip, relabelling or gauge
- target_form: certified floors L_M as exact rationals printed 12 dp ROUND_FLOOR (cert.py); thresholds are band tops 12 dp ROUND_CEILING from PRED-GL4B.json; refutation iff L_M > threshold (exact), or the joint polytope is empty on both enclosure sides
- parameters: K = 2 fixed (the question is K = 2 feedback only); M = 5, 6, 7 scored; fit sets 1..5, 2..5, 3..5; models A3 (scored), N2, N3, N1, A2 (descriptive); R = 48, 24, 18 at M = 5, 6, 7; controls at M = 1 (R = 1000), 3 (R = 48), 4 (R = 80)
- instruments: <LAB>/ladder/gl4b/seal/run_gl4b.sh <LAB>/ladder/gl4b/seal/verdict_gl4b.py <LAB>/ladder/gl4b/seal/gl4butil.py <LAB>/ladder/gl4b/seal/fit_gl4b.py <LAB>/ladder/gl4b/seal/PRED-GL4B.json <LAB>/ladder/gl4b/rsdp.py <LAB>/ladder/gl4b/design_gl4b.py <LAB>/ladder/gl3a/floor/cert.py <LAB>/ladder/gl1/dp.py <LAB>/ladder/gl3a/floor/make_scheme.py <LAB>/ladder/gl4/fit_gl4.py
- tolerances: band widening 1e-15 (headroom: the narrowest scored window 2.58e-4 is 1e11 times larger, so the margin cannot move a verdict); C2 window 1e-4 below log2 phi (dev value 8.9e-6 below it); C3 window 1e-12 = one unit of the printed 12th digit (dev error 4.3e-13); joint floor constraint slackened by 1e-15 toward the model; timeouts rsdp 5400 s (projected about 1200 s), cert 2400 s (projected about 180 s); STEPS in fit_gl4.py is a list of step indices, not a tolerance, and is not used here
- ceiling: no floor at M = 5, 6, 7 can favour A3 over N2 (Sec. 3: on every common fit set the N2 band top >= the A3 band top there); the only floor window that can is at M = 4, fit set 2..5: (0.388614573762, 0.388732036531], 1.17e-4 wide, not targeted here, and the best seen M = 4 floor (DEV twin, R = 100, 0.388071465042) sits 5.43e-4 below its lower edge; a floor refutes A3 only inside windows 2.6e-4 to 6.8e-4 wide at M = 6, 7 whose lower edges are 0.310435408663 / 0.283870269784 (2..5) and 0.311125734278 / 0.285103889734 (3..5), and at M = 5 above 0.343896073131 (A3:1..5, 2.41e-4 below the sealed U_5), while the best route-2 floor sits 1.18e-3 below its ceiling at M = 4, so S1/S2 are expected to survive and carry little evidence; M = 5 discriminates nothing pointwise (every top = sealed U_5); apart from the M = 4 window, favouring A3 over N2 needs a ceiling at M = 6, 7 (only POST HOC here) or M = 1 (already decided by seen data: N2 infeasible on 1..5)
- toy_model: M = 1 feedback (C^fb_1 = log2 phi, PCVW) through rsdp + cert.py (C2); i.i.d. half policy at M = 3, R = 48 with closed form (3/8)(log2 3 - 1) through cert.py (C3)
