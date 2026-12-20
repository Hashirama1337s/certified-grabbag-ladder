# BAR-GL3A (DRAFT, NOT SEALED): certified feedback-capacity table of the grabbag channel, K = 2, M = 1..5

Grabbag ladder, rung 3a. Lab: Moki & Julio. Status: DRAFT after REFEREE-GL3A (FIXES THEN SEAL), fixes (a)-(g) and the process fixes applied. Every number below comes from an unsealed probe, so every number is DISCLOSED. This is a reproduction bar plus content nulls, not a blind prediction.

## Object
- Channel: Chen-Sakai grabbag (arXiv 2611.24700), K = 2 colours, M retained balls, state s = number of 1-balls.
- Law: W(y=1|x,s) = (s+x)/(M+1), next state s' = s+x-y.
- Feedback is noiseless and strictly causal.
- Target: Chen-Sakai's C^fb_M, error criterion over the worst unknown initial state (Definition 2). Units are bits; nats = bits * ln 2.

## Claim to be tested (the table)
Every bound is an exact rational, printed outward at 12 decimals: floors rounded down, ceilings rounded up.

| M | certified floor L_M | floor route | certified ceiling U_M | ceiling graph (nodes) | width U-L (rounded up) |
|---|---|---|---|---|---|
| 1 | 0.694241912910 | gl1 lattice snap, R = 16000 (sealed HOLD 8c92f1788e) | 0.694241913632 | belief graph R=1000, k=0 (7) | 7.3e-10 |
| 2 | 0.542469330153 (seat B, refereed REFEREE-SEATB-GL1) / 0.542452403149 (gl1, sealed) | seat B Q-graph + genie split (cert5 = cert4 with explicit rejects, N = 2048); gl1 lattice snap R = 240 | **0.542481386712** | belief-window R=1000, k=2 (11531), SLP-polished | **1.21e-5 vs seat B / 2.90e-5 vs sealed gl1** |
| 3 | 0.450084610960 | gl1-method lattice snap, R = 100 (8056 points) | 0.450586845460 | belief-window R=80, k=2 (6539) | 5.03e-4 |
| 4 | 0.384976321823 | gl1-method lattice snap, R = 32 (6314 points) | 0.389115410535 | belief-window R=50, k=2 (10047) | 4.14e-3 |
| 5 | 0.335408556844 | gl1-method lattice snap, R = 24 (14591 points) | 0.344137028314 | de Bruijn, last 12 outputs (4096) | 8.73e-3 |

- **M = 2 provenance.** The 2e-5 width target (W2-seatB, pre-stated in the brief) is met via the seat-B floor. That floor is now refereed: REFEREE-SEATB-GL1 found the theorem and arithmetic CORRECT WITH FIXES and an independent re-check CORRECT to 12 digits on the same 7,217,503 states. It is produced here by floor/cert5.py, which is cert4.py with every assert made an explicit reject (the l.69 assert carried weight under python -O). Against the sealed gl1 floor 0.542452403149 the width is 2.90e-5. W2-sealed scores that against 3.0e-5, a bound set after observing 2.90e-5 (disclosed, regression only).
- M = 1: log2(phi) = 0.6942419136306 lies inside the row. U_1 is 1.4e-12 above it and L_1 is 7.2e-10 below it.
- Certified ordering: U_{M+1} < L_M for M = 1..4. Hence C^fb_1 > C^fb_2 > C^fb_3 > C^fb_4 > C^fb_5 strictly. This is a consequence of the table, not an extra assumption.

## Why the ceilings are valid (bound family of BAR-TD2C, seat B; nothing new in the logic)
- Take any deterministic output graph z' = next(z, y) and any test law Q(y|z) in (0,1).
- If rho + h(s,z) >= sum_y W(y|x,s) [log2 W(y|x,s) - log2 Q(y|z) + h(s+x-y, next(z,y))] holds for every s, z and x, then the steps Fano, conditioning on s0, chain rule with unifilarity, Gibbs and telescoping give (1/n) I(Msg; Y^n) <= rho + O(1/n) for every code and every s0.
- So C^fb,known(s0) <= rho for every s0. By Chen-Sakai l.1853, C^fb <= rho as well.
- The graph can be any graph, so its construction (below) plays no part in validity.

**Checker qcert.py.** It imports only json, fractions, decimal, numpy (integer arrays only), flint and mpmath. It does not import the search code.
- Q is stored as pa/2^40 and h as integers over 2^46.
- Every log term is replaced by an integer upper bound in units 2^-46. That bound is the ceiling of the upper end of an interval ball.
- The inequality is multiplied by (M+1) 2^46 and checked in int64, with an explicit magnitude guard.
- The rho it needs is max(-T)/((M+1) 2^46), an exact rational.
- Two log engines (arb at prec 192, mpmath iv at 60 digits) each compute that rho. VALID requires rho_claimed >= both.
- Every malformed input is an explicit REJECT. There are no bare asserts.
- Third engine: seat B's unmodified certify.py, run on decimal re-encodings of all five headline certificates.

## Why the floors are valid
- **gl1 route** (M = 1, 3, 4, 5, and M = 2 as the second floor). It uses the sealed instrument cert.py, copied byte-identical (sha ec57adf7...). The theorem chain is in BAR-GL1.md: lattice-snapped encoder belief, Poisson certificate, PCVW Thm 3, Dabora-Goldsmith flush for the unknown s0. Nothing in it is specific to M = 2; cert.py takes M from the scheme file.
- **seat B route** (M = 2). floor/cert5.py = seatB_gl1/cert4.py (sha 944181df..., pinned as provenance) with explicit rejects, input-shape and nxt-range checks, and w > 0 checks. Its chain: PCVW eq. (5), genie-split decoder ("our formulation; prior-art check pending"), Poisson certificates, and a sync prefix for the unknown s0 (seatB_gl1/REPORT.md). Per REFEREE-SEATB-GL1, three wording fixes apply to seat B's text: (1) the claim that Chen-Sakai App. A makes C^fb,known(s) independent of s is dropped (only C^fb <= C^fb,known(s), l.1851, is used); (2) the genie split is "our formulation; prior-art check pending", not "not in either paper"; (3) the cross-checks are "four code paths by the same seat", not four independent versions.
- UNTESTED: the M = 3..5 floor schemes are new. They come from the sealed instrument, but no referee has looked at the M >= 3 runs.

## How the ceilings were found (search only; it has no bearing on validity)
**Belief-window graphs (graphs.py).**
- Node = (c, w): c is a point of the simplex lattice K_R, the snapped decoder belief of the state k outputs ago, and w is the last k outputs.
- The belief is computed under a reference policy, the gl1 DP policy (nearest lattice point).
- On output y: c' = snap_R(filter(c, y_oldest)) and w' = (w[1:], y). With k = 0 the update is c' = snap(filter(c, y)).

**Solve and polish.**
- The convex primal (Sabag-Huleihel-Permuter form, cvxpy/Clarabel) gives Q = mu(y|z). h comes from relative value iteration.
- Clarabel reports "inaccurate" on large graphs, and its Q then loses 4-8e-6 to tie-breaking exploitation.
- slp.py removes that loss. It is a sequential LP on the Bellman dual, linearised in Q inside a trust region: the BGU-style convex program on the same graph, solved by HiGHS IPM. Every step is re-scored by exact RVI.

**M = 2 cost curve.** All values in bits. "Hard" is the RVI gain of the test law, i.e. the certifiable rho. All times are single-process.

| graph | nodes | primal | hard / certified | time |
|---|---|---|---|---|
| de Bruijn k=8 | 256 | 0.5432526352 | 0.543252637611 (certified here; seat B's checker agrees) | 3 s |
| de Bruijn k=12 (seat B) | 4096 | 0.5426111 | 0.542611074085 | 231 s |
| belief R=100, k=0 | 171 | 0.5428361 | 0.5428376 | <1 s |
| belief R=400, k=0 | 794 | 0.5425295 | 0.5425295 | 4 s |
| belief R=1000, k=0 | 2924 | 0.5424884 | 0.5424923 -> SLP 0.5424891 | 52 s + 196 s |
| belief R=2000, k=0 | 6214 | 0.5424832 | 0.5424892 -> SLP 0.5424837 | 94 s + 153 s |
| belief R=400, k=4 | 12167 | 0.5424870 | 0.5424901 | 457 s |
| belief R=200, k=6 | 20615 | 0.5424818 | 0.5424900 | 433 s |
| **belief R=1000, k=2** | 11531 | 0.5424807 | 0.5424846 -> SLP **0.542481386712** | 268 s + 382 s |
| belief R=4000, k=0 | 12329 | Clarabel > 590 s (not reached) | - | - |
| pruned R=4000 -> 6000 nodes | 6000 | 0.5424868 | 0.5424876 (worse than R=2000) | 91 s |

- Read (corrected per REFEREE-GL3A (a)): 794 belief nodes (0.5425295) beat the 4096-node de Bruijn k=12 (0.5426111), and 171 belief nodes (0.5428376) beat the 256-node k=8 (0.5432526). That is about 5x fewer nodes at equal bound, not 100x.
- Width under 2e-5 was reached at about 6000 nodes. The last factor of 2 costs about 2x nodes and about 4x time.
- The remaining primal-to-floor gap at M = 2 is 1.1e-5. Graph-limited primal values fall about 3-5e-6 per doubling of nodes, so the next 2x would need graphs Clarabel cannot solve within 10 min.

**M = 3..5 notes.**
- M = 3: belief R=80,k=0 0.4508492; R=80,k=2 0.4505868; R=160,k=0 not reached (Clarabel > 590 s). Preview de Bruijn k=10 0.4508936.
- M = 4: R=40,k=0 0.3900744; R=30,k=2 0.3899583; R=60,k=0 0.3896195; R=40,k=2 0.3894280; R=50,k=2 0.3891154. Preview de Bruijn k=10 0.3897924.
- M = 5: de Bruijn beats belief graphs here: k=10 0.3447695, k=11 0.3444268, k=12 0.3441370; belief R=16,k=2 0.3460455.
- Floors are the weak side at M >= 3. Lattice-DP floors: M = 3 R 24/36/48/64/80/100 = 0.44787/0.44905/0.44956/0.44990/0.44999/0.45008; M = 4 R 16/32 = 0.37669/0.38498; M = 5 R 16/24 = 0.32879/0.33541. The DP over the full lattice costs about R^M points, which is the wall.
- Lab engine T12 (engine_reuse, gbfb:M), POST HOC: it gives exact order-k de Bruijn ceilings up to k = 10 at M = 2 (0.542818793164). The belief graphs here beat it at M = 2 and 3. At M = 4 and 5 it is a candidate warm start for k > 12. It was not used for any number above.

## CONJECTURE (UNTESTED), separate from the bar: belief-set dimension
Nothing in this section is scored or claimed by the bar.

**Observation (search data).** Size of the reachable snapped belief set at k = 0, i.e. nodes of the belief graph under the reference policy:
- M = 1: 7 nodes at every R from 1000 to 16000, and primal mass sits on exactly 4 of them. This matches the 4-point belief set of PCVW (src/arxiv-cs_0610047.txt l.1027: "the following four values of z, {b1 ..., b4}").
- M = 2: 51 / 171 / 353 / 794 / 2924 / 6214 / 12329 nodes at R = 40 / 100 / 200 / 400 / 1000 / 2000 / 4000, roughly R^1.1-1.2. The nodes carrying 99% of primal mass are 444 (R=400) and 2807 (R=2000).
- M = 3: 105 / 362 / 1686 / 6629 / 24453 at R = 20 / 40 / 80 / 160 / 320, roughly R^2.
- M = 4: 121 / 458 / 3001 / 21114 at R = 10 / 20 / 40 / 80 (N16 policy), roughly R^2.8.

**Conjecture.** The feedback-optimal decoder belief set is finite at M = 1 only. For M >= 2 it has dimension about M - 1 inside the M-dimensional belief simplex.
- Caveats: these are snapped reachable sets under a DP reference policy, not the optimal belief MDP, and a large finite set or a fractal would look the same at these resolutions.
- An infinite belief set does NOT by itself imply that no finite Q-graph is optimal, since P(y | belief) is linear in the belief and could take finitely many values (REFEREE-GL3A (g)). That question is left open.

## Predictions (run_gl3a.sh re-runs everything in a fresh folder; verdict_gl3a.py scores)
- **PIN.** Every certificate, floor scheme and checker in the run folder matches the sha256 in pred_gl3a.json.
- **C1..C5.** qcert.check returns VALID on certs/ceil_M{M}.json, with both engines. certified_upper equals U_M in the table exactly (12-decimal ceiling).
- **F1..F5.** The floor certifiers re-run in the run folder return VALID. The best floor per row equals L_M in the table exactly.
  - F1 is gl1 cert.py on scheme_M1_R16000.
  - F2 is the max of gl1 cert.py on scheme_M2_R240 (must give 0.542452403149) and cert5.py on e7_q1536 at N = 2048 (must give 0.542469330153, with cert_sha256 = the cert5.py pin and scheme_sha256 = 4b80a0d9...).
  - F3, F4 and F5 are gl1 cert.py on scheme_M3_R100, scheme_M4_R32 and scheme_M5_R24.
- **PC.** L_1 <= log2(phi) <= U_1, with log2(phi) as an arb ball. U_1 - log2(phi) <= 1e-11 and log2(phi) - L_1 <= 1e-8.
- **W1..W5.** L_M <= U_M, and U_M - L_M <= 1e-8 / 2e-5 / 6e-4 / 4.2e-3 / 8.8e-3 for M = 1..5.
- **ORDER.** U_{M+1} < L_M for M = 1..4.
- **N1 (tampering, M = 2 and M = 3 certificates; strict catches).** Each of these must REJECT:
  - rho - 1e-12;
  - h at qcert's argmax lowered by 1e-11;
  - Q at the argmax node moved by +2^-20, and separately by -2^-20;
  - Q = 0;
  - a graph entry out of range;
  - the certificate read as M + 1;
  - a float in h;
  - a missing field.

  rho + 1e-6 must stay VALID.
- **N2 (third engine).** Seat B's unmodified certify.py (sha-pinned) prints VALID on the decimal re-encodings of all five headline certificates, with rho equal to U_M.
- **N3 (rebuild from the DP policy in the run folder).**
  - M = 1: same graph family and parameters as the headline (belief R=1000, k=0), rebuilt from the DP with 30 SLP steps. VALID, rho <= 0.694241914.
  - M = 2: a different, smaller graph (belief R=400, k=0, 794 nodes) with 3 SLP steps. VALID, rho <= 0.5425300.
  - Lower edge for both: rho_rebuilt >= L_M, which any valid ceiling must satisfy (REFEREE-GL3A (c)).
- **N4 (closed-form null on the floor instrument, M = 3, 4, 5).** null_r1.py writes an R = 1 lattice scheme with u = 1/2. Its exact rate is sum_s Binom(M,1/2)_s I_s with I_s = h2((s+1/2)/(M+1)) - [h2((s+1)/(M+1)) + h2(s/(M+1))]/2.
  - cert.py must return VALID with its exact-pi enclosure (width <= 1e-12) containing the arb closed form, and the Poisson floor must be <= that enclosure.
  - Expected values: 0.0710775507640564, 0.0418232476275378, 0.0269755636723183.
- **PIN (extended).** floor/cert5.py is pinned in pred.sha. seatB_gl1/cert4.py (944181df..., provenance), seatB_gl1/poisson_iter.py (80769147..., imported by cert5) and seatB_td2c/certify.py (3ed0509c...) are pinned in pred.ext_sha. floor_M2_seatB.json must carry cert_sha256 = cert5 pin and scheme_sha256 = the e7_q1536 pin.
- **F2 sub-items.** floor_M2_gl1.json = 0.542452403149 and floor_M2_seatB.json = 0.542469330153 are each scored at exact equality.
- **W2, two scored items.** W2-sealed: U_2 - 0.542452403149 (sealed gl1 floor) <= 3.0e-5, a post-observation regression bound (observed 2.90e-5). W2-seatB: U_2 - 0.542469330153 (refereed seat-B floor via cert5.py) <= 2e-5, the pre-stated target (observed 1.206e-5).

## Verdict
- HOLD iff PIN, C1-5, F1-5 (with every F sub-item), PC, W1-5, ORDER, N1, N2 (x5), N3 and N4 (x3) all pass; FAILED otherwise. Every item is wrapped: a missing or malformed file scores FAIL for that item, the rest are still scored, and VERDICT.json is always written.
- Script: `verdict_gl3a.py RUN_DIR` re-checks every ceiling certificate itself and never trusts logs. Floors are read from the certifier JSON written in the same fresh folder.
- Selftest: `verdict_gl3a.py --selftest` covers:
  - tiny M = 1 and M = 2 certificates built from scratch (VALID; M = 1 bound >= log2 phi);
  - a fake rho = 0.69 REJECTED;
  - rho - 1e-12 REJECTED;
  - the full tamper suite;
  - 8 malformed inputs, each REJECT with no crash;
  - an M = 2 certificate read as M = 1, REJECTED;
  - arb = iv agreement;
  - outward printing.

  It PASSED on 2026-12-18.
- The script refuses to run under -O.
- Dry runs 1-2 (superseded): runs/GL3A-20261219-004133 (old qcert pin) and runs/GL3A-20261219-005715 (after REFEREE-GL3A, 36 scored items, HOLD; an earlier note miscounted these as 39).
- **Dry run 3 (superseded pins):** `runs/GL3A-20261219-013837` scored **HOLD** on all 37 items. They are PIN, C1-5, F1-5 plus 6 F sub-items, PC, W1-5, W2-seatB, ORDER, N1 x2, N2 x5, N3 x2 and N4 x3. Wall time was 3 min 10 s.
- **Dry run 4 (current pins; strict-bool gates, seal-field lint fixes):** `runs/GL3A-20261219-014704` scored **HOLD** on all 37 items, no gate stored as a string.
- **Planted-error run:** `runs/GL3A-20261219-014704-PLANTED` (plants listed in PLANTED.txt).
  - Plants: ceil_M4 rho - 1e-9; floor_M5 deleted; "(negative)" in floor_M3; floor_M2_seatB cert_sha256 set to the old cert4 sha; rebuilt_M2 made a list; third_M3 deleted.
  - Every plant scored FAIL: PIN, C4, F2 and F2:seatB, F3, F5, N2_M3, N3_M2.
  - Dependent items (W3-5, W2-seatB, ORDER, N2_M4) FAILed without crashing.
  - The other 21 items PASSED, and VERDICT.json was written (FAILED).
- **cert5.py checks** (floor/cert5_runs/), on the seat-B main scheme e7_q1536 (sha 4b80a0d9...6bec5ff) at N = 2048:
  - normal run: 0.542469330153 (arb [0.542469330153252196749983854899 +/- 3.99e-31]), 134 s;
  - python -O run: 0.542469330153, with an identical arb ball, 132 s;
  - u_eps tamper (u[0][2] = 16777217/16777216): REJECT "input law outside [0,1]", both normally and under -O.

## Seal fields
- formula_ref: BAR-GL3A.md:26-39; qcert.py:1-18; ../gl1/BAR-GL1.md:15-37; floor/cert.py:1-19; ../../seatB_gl1/REPORT.md:33-61; floor/cert5.py:1-14; floor/cert5.py:72-193; BAR-GL3A.md:41-44
- calibrated_on: none - PC reproduces the published log2(phi) (PCVW 2008) and every other window was set on DISCLOSED unsealed probes, so this is a reproduction bar with no fitted calibration set.
- depends_on: 54848262bc (TD2C ceiling family, seat B), 8c92f1788e (GL1 floor instrument and M = 1, 2 schemes); seat B's GL1 floor (refereed REFEREE-SEATB-GL1; run as floor/cert5.py) was unsealed and is cited as an instrument run read-only.
- null_not_symmetry: N1 changes the certificate data (rho, h, Q, graph, M, types) so validity must fail; N2 swaps the arithmetic engine (decimal rationals plus arb in seat B's code); N3 rebuilds from the DP (M = 1 same graph family as the headline, M = 2 a smaller graph); N4 changes the input law to u = 1/2 on an R = 1 lattice with a closed form about 0.3-0.4 bits below the floors; none of these is a symmetry of the bound.
- target_form: exact rationals; ceilings printed as 12-decimal ROUND_CEILING; floors as 12-decimal ROUND_FLOOR; widths rounded up; table above.
- parameters: ceilings QB = 40, HB = 46; M=1 belief R=1000 k=0; M=2 belief R=1000 k=2 (+1 SLP step, IPM); M=3 belief R=80 k=2; M=4 belief R=50 k=2; M=5 de Bruijn k=12; reference policies gl1 dp_M1_N16000_L21, dp_M2_N240_L11, dp_M3_N36_L6, gl3a floor/dp_M4_N32_L3; floors R = 16000, 240, 100, 32, 24 with DP (levels, refinements) (21, 9), (11, 5), (3, 5), (3, 5), (2, 6), D = 2^30; seat B floor e7_q1536 at N = 2048.
- instruments: qcert.py verdict_gl3a.py run_gl3a.sh pred_gl3a.json graphs.py qg.py primal.py slp.py mkcert.py ceil_float.py to_seatb.py null_r1.py floor/cert.py floor/cert5.py floor/dp.py floor/make_scheme.py ../../seatB_gl1/cert4.py ../../seatB_gl1/poisson_iter.py ../../seatB_td2c/certify.py
- tolerances: C1-5 and F (incl. sub-items) exact 12-decimal equality, no headroom because the certificates are frozen; PC 1e-11 above (observed 1.383e-12, headroom for the 12-decimal ceiling rounding) and 1e-8 below (observed 7.206e-10, headroom for the 12-decimal floor rounding of L_1); W1 1e-8 (observed 7.22e-10); W2-sealed threshold 3.0e-5 vs observed 2.8983563e-5 (set after observation, regression only); W2-seatB threshold 2e-5 vs observed 1.2056559e-5 (the brief's pre-stated target); W3 threshold 6e-4 vs observed 5.022345e-4; W4 threshold 4.2e-3 vs observed 4.139088712e-3; W5 threshold 8.8e-3 vs observed 8.72847147e-3 (W3-W5 headroom only for re-run noise, the certificates are frozen so the observed values are exact); N3 M=1 bar 0.694241914 (3.69e-10 above log2 phi, room for a rebuilt graph's float-solver noise) and M=2 bar 0.5425300 vs observed 0.542529453119 (5.5e-7 room for solver nondeterminism), lower edge rho >= L_M exact; N4 exact-pi width <= 1e-12 vs observed 1e-15 (arb ball width, 3 orders of headroom).
- baseline: shipped incumbents are the de Bruijn k=12 Q-graph ceiling 0.5426111 and the TD2C/GL1 sealed ceiling 0.542611074085 (M = 2); U_2 = 0.542481386712 must beat both.
- ceiling: L_M <= U_M is checked; M = 2 demands width <= 2e-5 against the refereed seat-B floor (W2-seatB) and <= 3.0e-5 against the sealed gl1 floor (W2-sealed).
- toy_model: M = 1 trapdoor (PC), where the optimal belief set is finite (4 points) and the 7-node graph is exact to 1.4e-12.

## Not reached (honest list)
- M = 2 width below 1e-5. The primal of the largest solvable graph is 0.5424807, so the ceiling cannot go below about 0.54248 without about 2x larger graphs. Clarabel needs > 10 min there, and SLP-IPM takes about 6.5 min per step at 11.5k nodes.
- M >= 3 floors are coarse, because the lattice DP grows as R^M. A Q-graph encoder floor with a genie split (seat B style), generalised to M >= 3, is the natural next tool, and the M = 3..5 primal policies from this rung could seed it.
- No referee and no blind seat yet. Prior-art gate for "belief-window Q-graphs": not checked. Nearest neighbours are the Q-graph upper bound of Sabag-Huleihel-Permuter and the learned Q-graphs of Tsur-Aharoni-Goldfeld-Permuter / Aharoni-Sabag-Permuter (Chen-Sakai l.1620-1628).
