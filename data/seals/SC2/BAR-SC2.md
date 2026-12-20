# BAR-SC2: a finer-grid certified feedback floor at M = 9 (DRAFT, NOT SEALED)

## In plain words
SC1 (seal 2733be48f7) gave the first feedback-specific floor at M = 9 in this lab's ledger: L_9 = 0.220009796735 bits, from a polished median-split scheme on the R = 14 belief grid. It missed the referee's 0.230 promise. Every dev twin says the same thing: the gap to the smooth-policy Monte Carlo rate shrinks like 1/R. So the lever is a finer grid.

A finer grid was blocked by the checker: cert.py needs about 1.1-1.2 ms per point and about 3 GB per million points. The new fastcert v3 certifies the same schemes with bit-identical results about 65x faster at about a third of the memory. Two hostile referee rounds found it SOUND WITH FIXES. The v3 fixes were applied and checked by the build seat only; no third referee round has checked them. With certification cheap, the limits move to building the schemes (sc1gen, rsdp2) and to memory.

**Scope of a HOLD.** A core HOLD certifies L_9 > 0.220009796735 and L_9 >= 0.220800 by fastcert v3, whose dd error analysis has not been blindly replicated. It is also an exact cert.py result only if `L9_route_crosschecked_by_certpy` is true. If route A (A18 or A19), or a B17 whose cert.py step was cut, carries L_9, the claim is fastcert-only and the report must say so in those words.

SC2 builds four M = 9 schemes on finer grids:
- A18 and A19: raw median split at R = 18 and 19.
- B16 and B17: median seed polished by rsdp2, at R = 16 and 17.

fastcert certifies each scheme. cert.py re-certifies every route-B scheme and must give exactly the same number. L_9 is the best VALID certificate.

The questions:
- **IMP (core):** does the finer grid strictly beat SC1's certified 0.220009796735?
- **P2 (core, coverage):** does it reach the lead's dev-twin projection, 0.220800?
- **NL (reach):** is it above SC1's theory-free linear null 0.223407241267? The build seat calls this a coin flip, and it rests on the stretch route B17.
- **P230 (reach):** is it at or above the 0.230 promise? Expected to FAIL. Dev twins say these routes would need R of about 30 or more.

## What changed since SC1 (and why)
- **Scorer:** fastcert v3 replaces cert.py as the scorer. cert.py stays as the exact cross-check (XCHK). See "Instrument change".
- **Grids:**
  - Route A moves from R = 16 to 18 and 19.
  - Route B moves from R_B = 14 to 16 and 17. B16 keeps SC1's 4 rsdp2 iterations; B17 uses 3 to fit the wall line.
  - Evidence both ways, disclosed: on the two dev twins with M+1 odd (M8 R16, M10 R12, 4 iterations) the best iterate was iterate 2 (index from 0) and iterate 3 was worse. But both same-parity runs this lab has (M+1 even, like M = 9) gained at iterate 3: SC1 M9 R14 0.2198926167 -> 0.2200097967 (+1.17e-4, sc1/runs/SC1-20261220-023824/M9B_pol.out) and SC1 M7 R22 0.2698657015 -> 0.2700085390 (+1.43e-4, M7B_pol.out). rsdp2 keeps the best iterate, so an extra round can only cost time. B17 at 3 iterations may give up about 1e-4, which matters for NL.
- **Lanes:** one lane, one heavy job at a time, memcap 9 GB, RAM gate 15 GB. SC1 used two lanes and an 18 GB gate.
- **Second checker:** gbcheck now runs on route B only. Route A at R >= 18 is beyond gbcheck's memory, which hit OOM at 2.5 M points in SC1 dev.

## Policy and routes (all chosen on DEV twins M = 8 and 10, plus a parity twin at M = 7; no new M = 9 value seen)
- **Route A** (<LAB>/ladder/sc1/sc1gen.py:32-46, `median`): Horstein median split on the lattice belief, with an exact-integer closure and a float Poisson h. The certified value equals the float gain to 1e-12. Checked at M8 R18 and R20 and at M10 R16, where fastcert and cert.py agree exactly (DESIGN-SC2.md Table 1).
- **Route B** (sc1/mkseed.py median seed at R0 = 6; <LAB>/ladder/rsdp2/rsdp2.py `--iters 4` for B16 and `--iters 3` for B17, keeping the best iterate; sc1/reh.py re-solves h on the final scheme): the SC1 route B, unchanged code.
  - rsdp2.py:279-282 leaves h = 0 at closure points missing from its float store. reh.py repairs this, and every route-B scheme goes through reh before any checker.
- **Why these four.** Measured on dev twins (DESIGN-SC2.md Tables 1-3), with the 9 GB memcap:
  - **A18** (2,370,050 points by `--countonly`): closure peak 4.58 GB.
  - **A19** (about 3.4 M points, estimated): the countonly run hit the 6 GB dev cap. Estimated gen peak is about 6.6 GB under the 9 GB cap. This is a STRETCH route: if it is lost, it is reported and fails no item (exact tolerance rule under "Scored items").
  - **A20** (about 4.9 M points) is beyond 9 GB.
  - Route-B memory model (one set, DESIGN-SC2.md section 5): rsdp2 peak = about 0.7 GB + about 4.0 GB per million it-0 points at M = 9 (SC1 M9B_pol: 2.51 GB at 463,227 points; probe9, M10 R15 at 1,638,291 points, 2 iterations, memcap 9: **peak 8.76 GB of 9.00, rc 0, 3110 s**, scaled by M(M+1) = 90/110).
  - **B16** (about 1.1 M points at iterate 0): about 5.1 GB, about 64 min with 4 iterations.
  - **B17** (about 1.6-1.65 M points; the R0 = 6 seed runs x1.02-1.03 above the median closure count): about 7.1-7.3 GB (about 8.1 GB under a pessimistic linear-in-(M+1) scaling), about 71 min with 3 iterations. STRETCH route. probe9 is heavier per point and stayed under the cap, so B17 should fit with about 1.7 GB margin (REFEREE-SC2 round 2); an it-0 count about 25% above estimate would hit the cap (rc 137: route lost, tolerated).
  - **B18** (about 2.4 M points): about 10.3 GB, so not used.
- **Parity.** Both dev twins M = 8 and 10 have M+1 odd. On both, odd R certifies better than the even-R trend would give. M = 9 has M+1 even. The M = 7 parity twin (M+1 even) gives PARITY_M7 below. That is why the set includes one even and one odd R per route.

## Instrument change (sealed section): fastcert v3 is the scorer
- **What:**
  - <LAB>/ladder/fastcert/fastcert.py v3, sha256 eafe3153654dfe9e76b4a821586bb99a242bfd4bc34d9c9fa671ebef661b8fc5.
  - Its dd.py: ea7b17a7064845290a4ddddcb72e8d18cb9252cdc89ab820a8ef91df832f64dd.
  - Its platform selftest.py: 203ef70c2585ab464ac15c37adb565af5bf4ceb8358729e445cdb1bba097004c.
  - All three are pinned in verdict_sc2.py PINS and checked against the run's hashes.txt.
- **Why not cert.py as scorer:**
  - cert.py costs about 3.0-3.1 GB per million points and 1.1-1.2 ms per point (SC1 log: M9A 3.27 GB / 1208 s at 1.08 M; dev M10 R16 7.87 GB / 3071 s at 2.52 M).
  - A19 (about 3.4 M) would need about 10.5 GB, which is outside the 9 GB envelope.
  - A18 (2.37 M) would take about 7.3 GB and about 50 min. Together with the route-B cross-checks, that would push the run past the wall line.
- **What fastcert is** (fastcert/REPORT.md):
  - The same scheme files and output fields as cert.py.
  - A rigorous double-double enclosure of every residual.
  - cert.py's own Fraction/arb code, copied verbatim, recomputes every candidate for the minimum.
  - "Exact replica" mode gives rho bit-identical to cert.py whenever cert.py's arb radius is < 2^-101. The output flag `identity_guaranteed` records this.
- **Evidence:**
  - 28 agreement rows, all identical in every field (REPORT.md agreement table).
  - New this seat: dev M10 R16, 2,522,895 points. fastcert 202768218387/10^12 equals cert.py's stored 202768218387/10^12 exactly, in 49 s at 2.54 GB (sc2/dev/medA_M10_R16.fc.json; sc1/dev/med_M10_R16.cert.json). This is the largest scheme cert.py has certified.
  - 38/38 reject controls.
  - 396 fuzz runs with 0 cases of fastcert above cert.py.
  - Two hostile referee rounds (REFEREE-FASTCERT.md), SOUND WITH FIXES. The v3 fixes (REPORT.md:5-11) were verified by the build seat only, not by a third referee round.
- **Open risk, disclosed:** no blind replicator has rebuilt dd.py's error analysis (REPORT.md open risk 1). XCHK below is the run's own guard.
- **Controls of the instrument inside this run** (all before any route):
  - FC_PLATFORM: selftest.py must print SELFTEST PASS with rc 0.
  - C9B: SC1's sealed M9B scheme, pinned by sha256 26d07548..., must give exactly 44001959347/200000000000, cert.py's value in SC1.
  - SAB: `--sabotage=1` on the same scheme must FAULT with reason "INSTRUMENT FAULT ...". That is the dd self-check firing, not only the forced-FAULT backstop.
  - C8: a dev-twin scheme rebuilt in the run must reproduce fastcert's own dev value exactly. This is a reproducibility control only; it cannot catch a fastcert bias.
  - C10: sc1gen median M = 10 R = 16 (2,522,895 points) rebuilt in the run must give exactly 202768218387/10^12, the value cert.py certified on that scheme (sc1/dev/med_M10_R16.cert.json). This anchors fastcert to cert.py at route-A scale.
- **Every scored certificate** must carry the pinned instrument_sha256, options.sabotage = 0, probe = pass and selfcheck_violations = 0 (verdict_sc2.py fc_value).
- **XCHK:** every route-B scheme that fastcert certifies VALID is re-certified by pinned cert.py. Its certified_lower_exact must be EQUAL, as an exact Fraction, to fastcert's, and B16 must be among them. The likely carrier of L_9 (route B) is therefore certified by the sealed-lineage checker too. VERDICT.json records `L9_route_crosschecked_by_certpy`.

## Inputs and instruments (pinned by sha256 in verdict_sc2.py PINS and checked against hashes.txt)
- cert.py ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972 (sealed lineage 8c92f1788e)
- gbcheck.py 17825c8aac83950a26502efb3e2cee63c9aa83f871a113723f398f71a04dd692, via sc1/gbrun.py dba5b4c7b4b0f686d7394536ec9d8d76ebf6172755af9fe491b19a0a0d84100f
- sc1gen.py 7ca0e14b5eee9549305bf74274aa1327c73aa1b4fcd2790bcca09f25357bb6c3
- mkseed.py 2dadce852d205f823205e263865f9aa9d64de298eb629f90e8d095b915c6a931
- reh.py a04a5c4ff2d1b09a8f6af29766d78351643ec15604d9a8fa871adfb92a3af683
- rsdp2.py aa71dd964b3634eb3af596deafd6e6a930f9d41da303b46ce219abd1e38f88ca
- gl4butil.py 5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab
- fastcert.py, dd.py, selftest.py (above)
- reference scheme sc1/runs/SC1-20261220-023824/M9B.scheme.json 26d07548c5ad4eceec3590c39ac3c598869637b20c8945f96b3c86dfe08c61d5
- Driver and scorer: run_sc2.sh and verdict_sc2.py.
  - The scorer uses exact Fractions, refuses -O, survives errors item by item, and checks M, R, D = 2^30 and the instrument fields on every certificate.
  - `--selftest` catches all 41 mutations, plus the lost-route/step-error headline check and three tolerated B17 cases (cert.py past the wall line; cert.py and gbcheck at rc 137; an unreadable B17.fc.json).

## Run (fixed parameters; every scheme is generated inside the sealed run)
| step order | what | M, R | cap / timeout |
|---|---|---|---|
| 1 | fc_selftest, C9B, SAB, C8 (gen + fc), C10 (gen + fc) | 9/14 (pinned file), 8/18, 10/16 | 3 / 9 GB; 900-1800 s |
| 2 | A18 gen, flip9 gen (anti-median, M = 9, R = 18), A18 fc, flip9 fc, drop9 make (gl4butil drop_point on A18), drop9 fc | 9/18 | 9 GB; 1800 s each |
| 3 | seed (mkseed median R0 = 6); B16 pol (rsdp2, 4 iterations), reh, fc, cert.py, gbcheck (REQUIRED) | 9/16 | 9 GB; pol 7200 s, cert 5400 s |
| 4 | free-RAM re-check; A19 gen, A19 fc (STRETCH) | 9/19 | 9 GB; 1800 s each |
| 5 | free-RAM re-check; B17 pol (3 iterations), reh, fc, cert.py, gbcheck (STRETCH) | 9/17 | 9 GB; as B16 |
| 6 | verdict_sc2.py | - | 3 GB; 600 s |

- **Stretch RAM re-check.** Before A19 and before B17 the driver reads free physical RAM. If it is below cap + 6 GB (15 GB), it writes rc 126 for every step of that route, logs STRETCH_SKIP, and the route is lost.

- **Machine gate.** Free physical RAM is logged before hashes.txt and before any step. Sealed mode needs >= 15 GB: one 9 GB lane plus the owner's 12-19 rule of keeping >= 6 GB free. Otherwise the driver writes ABORTED.txt and exits 3. The lead runs no other capped job during SC2; a 12 GB Lean job cannot run alongside.
- **Wall line.** 4.5 h (16,200 s), enforced in the driver as a deadline. Nominal run about 3.3 h (DESIGN-SC2.md section 5); at the 1.3x busy factor seen in SC1 about 4.3 h, so B17 just fits; at about 1.4x or more, B17's tail (cert.py, gbcheck, or the whole route) is cut. **NL may then be untestable in practice:** the build seat projects NL to need B17 (B16 central 0.2224 < 0.223407). A cut B17 leaves NL scored on what remains, which most likely FAILS it. A step past the line is not started (rc 125, WALL_LINE). The driver signals no PID itself; `timeout` stops only its own step.
- **Completion.** Judged by the final `DONE` line in progress.log. `--plant` and `--steperr` are refused without `--dev`.
- **The floor.** L_9 = max over the four routes of VALID fastcert certified_lower_exact. A max of certified floors is a floor.

## Scored items
| item | role | passes if | FAILED means |
|---|---|---|---|
| PIN | control | every pinned file has the sha above | an instrument or the C9B reference changed |
| FC_PLATFORM | control (instrument) | fastcert selftest.py: rc 0 and "SELFTEST PASS" | platform arithmetic or table fault |
| C9B | positive control (instrument) | fastcert on SC1's sealed M9B scheme: VALID, M = 9, R = 14, D = 2^30, certified_lower_exact == 44001959347/200000000000 exactly (cert.py's SC1 value) | fastcert does not reproduce the sealed checker on a known M = 9 scheme |
| C8 | reproducibility control (generator + scorer) | sc1gen median M = 8 R = 18, built in the run, then fastcert: == 119441186691/500000000000 exactly. The reference is fastcert's OWN dev value (sc2/dev/medA_M8_R18.fc.json); cert.py never certified M8 R18, so C8 cannot catch a fastcert bias | generator / scorer / environment drift |
| C10 | positive control (instrument, cert.py-anchored) | sc1gen median M = 10 R = 16, built in the run (2,522,895 points), then fastcert: == 202768218387/10^12 exactly, cert.py's stored value (sc1/dev/med_M10_R16.cert.json) | fastcert does not reproduce cert.py at route-A scale, or generator drift |
| SAB | negative control (instrument) | `--sabotage=1` on the C9B scheme: verdict FAULT with reason starting "INSTRUMENT FAULT" | the self-check does not catch a 1e-9 shift of every enclosure |
| PLANT_DROP | negative control | A18 VALID at R = 18 (else VOID-for-control, scored not-pass) and A18 with one reachable point deleted: REJECT "closure fails" | the scorer accepts a broken scheme at full size |
| PLANT_FLIP | negative control | anti-median scheme (M = 9, R = 18) VALID and strictly below A18 | the scorer cannot tell a wrong policy |
| XCHK | instrument cross-check | every route-B scheme with a VALID fastcert has a VALID cert.py certificate with an EQUAL exact certified_lower_exact; B16 is among them | fastcert and the sealed checker disagree, or B16 was lost |
| GB | second checker | gbcheck lower_bound_12 within 1e-10 of fastcert on every VALID route-B scheme (headers M, R checked); B16 is among them | the independent seat-C checker disagrees |
| IMP | CORE claim | L_9 > 0.220009796735 strictly (= 44001959347/200000000000, SC1 M9B, the best certified M = 9 floor at seal time) | the finer grid did not improve the M = 9 floor |
| P2 | COVERAGE (lead prediction from dev twins only) | L_9 >= 0.220800 | the dev-twin projection missed at M = 9 |
| SANE | consistency | 0.184020759483 < L_9 <= U_9 = 0.243461463557 (no-feedback ceiling, GL5 39a67c221a VERDICT.json:174; feedback ceiling, GL5 VERDICT.json:134) | upper side (L_9 > U_9): instrument contradiction. Lower side (L_9 <= the no-feedback ceiling): the floor is uninformative (feedback not shown to help), not a contradiction |
| NL | REACH (theory-free null, rule 15) | L_9 > 0.223407241267 strictly (REFEREE-SC1 F2 linear null through M = 7, 8) | not above naive extrapolation |
| P230 | REACH (SC1 referee promise, REFEREE-SCALING.md:55) | L_9 >= 0.230000 | promise still not met (expected) |
| SCORER_CTRL | scorer control | on the sealed thresholds the scorer rejects IMP at the bar, NL at the null, P2 and P230 at -1e-12, V9 at the ceiling, C9B at +1e-12; it accepts IMP and NL at +1e-12 and P2 and P230 exactly | threshold scorer not as stated |

- `core_verdict` = HOLD iff every item except NL and P230 passes. The overall verdict is HOLD iff every item passes.
- The expected outcome is core HOLD, NL a coin flip, P230 FAILED. A FAILED driven only by P230, or by P230 and NL, is the expected shape.
- Every item is wrapped: an exception records FAILED and scoring continues.
- **routes_lost and step_errors** are recorded in VERDICT.json and on the verdict.txt headline, as in SC1 R2-3. They do not change any item. The run report must name every lost route and every step error.
- A lost A19 or B17 is expected to be possible, since both are stretch routes. A lost B16 fails XCHK and GB.
- **Stretch-route tolerance (exact, matches verdict_sc2.py `timed_out` / `TOLERATED_RC`).** A stretch route is lost, and fails no item, when it has no VALID fastcert certificate (any reason, including an unreadable file). If B17 HAS a VALID fastcert certificate, its cert.py output (XCHK) or gbcheck output (GB) may be missing only when that step's rc is 124 (timeout), 125 (not started: wall line), 126 (skipped by the stretch RAM re-check) or 137 (memcap cap hit); the row then reads "not cross-checked" / "not checked" with that rc, and `L9_route_crosschecked_by_certpy` is false if B17 carries L_9. Any other rc (for example 1) with a missing or non-VALID output FAILS XCHK or GB. B16 has no tolerance at all.

## Theory-free nulls (sealed-test rule 15)
Seen M = 9 values: SC1 A16 = 0.218152004907, B14 = 0.220009796735; MC_9 = 0.237063.

| null | value | at which items it differs from the lead's prediction |
|---|---|---|
| SC1-bar linear (M = 7, 8 old floors) | 0.223407241267 | scored as NL (reach) |
| SC1-bar quadratic (M = 6, 7, 8 old floors) | 0.237613044978 | descriptive; above every projection |
| SC1-bar power law L_8((8+a)/(9+a))^{2/3}, a = 1..3 | 0.228438-0.231250 | descriptive |
| linear through M = 7, 8 with SC1's new M = 7 floor (2 L_8 - L_7 = 2 x 0.245060990681 - 0.270008538990) | 0.220113442372 | descriptive; just above the IMP bar |
| quadratic through M = 6, 7, 8 updated (L_6 - 3 L_7 + 3 L_8) | 0.227731652141 | descriptive |
| **R-scaling from the seen M = 9 points** (deficit x R constant against MC_9: A(R) = MC_9 - (MC_9 - A16) 16/R, B(R) = MC_9 - (MC_9 - B14) 14/R) | A18 0.220253, A19 0.221138; B16 0.222141, B17 0.223019 | **does NOT differ from P2's model by more than the band.** The dev-twin model is the same 1/R law. P2 and IMP are therefore labelled coverage and improvement, not evidence for any theory of the floor. |

The scorer records whether L_9 and each route lie above each null (NULL9_theory_free_descriptive, NULL_R_seen_m9_descriptive).

## Build-seat expectation from dev twins (written before any new M = 9 value exists)
Model (dev/sc2_project.py, DESIGN-SC2.md section 3):
- k_A = (MC_M - A(M, R)) x R is the raw-median deficit times R.
- At M = 9, k_A is the mean of the M = 8 and M = 10 twins at the same R.
- Route B deficit = rho x raw deficit. rho is in [0.727, 0.841] over the three twin points run with >= 3 rsdp2 iterations (M8 R16, M10 R10, M10 R12), the sealed configuration. The two 2-iteration probes give 0.705 (M8 R18) and 0.867 (M10 R14); they are shown for information and are not in the band.
- Validation on seen M = 9 points, not used to set anything: the model gives A16 = 0.218161 (seen 0.218152) and B14 in [0.21918, 0.22102] (seen 0.220010).

Projected:
- A18 0.2205 [0.2203, 0.2206].
- A19 0.2219 if odd R helps at M = 9 as on the twins, about 0.2215 if parity is neutral.
- B16 [0.2212, 0.2233], central 0.2224.
- B17 [0.2226, 0.2246], central about 0.2236 (odd-R-favourable twins).

Expected L_9 (max): about 0.2224 without B17, about 0.2236 with B17.
- **P2:** set at 0.220800. That is below the B16 lower edge 0.221168 (rho = 0.841) and covers rho up to about 0.86, the 2-iteration M10 R14 value. B17 and A19 are stretch routes and are not counted.
- **IMP:** expected to pass with margin 0.001-0.004.
- **NL:** a coin flip that needs B17.
- **P230:** expected FAIL. Reaching 0.230 needs a deficit of 0.0071, which means R of about 43 (route A) or about 34 (route B).

## Disclosed before sealing (rule 19)
- **All M = 9 values seen by the lead and this seat:**
  - SC1 M9A (R = 16) 0.218152004907; M9B (R = 14) 0.220009796735.
  - SC1 rsdp2 iterate gains at M = 9 R = 14: 0.2145342498, 0.2195811682, 0.2198926167, 0.2200097967.
  - SC1 M9B reh float gain 0.220009796736.
  - Smooth MC 0.237063.
  - No-feedback bracket [0.16981077937826, 0.184020759483].
  - Ceiling U_9 0.243461463557.
  - fastcert's re-certification of M9A and M9B (identical to cert.py).
- **`--countonly` closure sizes at M = 9 seen by this seat** (no value):
  - R = 17: 1,614,580;
  - R = 18: 2,370,050;
  - R = 19 and R = 20: not completed (memcap 6 GB hit during closure; the front reached 1,029,846 points at R = 19 and 1,482,514 at R = 20).
  - SC1 disclosed R = 14, 16, 18 (median) and the smooth counts.
- **M = 9 runs by this seat:** none beyond `--countonly`. The dev driver runs C9B and SAB, fastcert on SC1's already-sealed M9B scheme, and they reproduce the known value only. probe9 (run by the coordinator, sc2/probe9/) is an M = 10 dev twin (R = 15) and gives memory and time only; its M = 10 float gains (0.2010411380, 0.2054165009) carry no M = 9 information.
- **Incumbent floors (seen):**
  - M = 6: 0.302574297068;
  - M = 7: 0.270008538990 (SC1 M7B, sealed run, item PASS);
  - M = 8: 0.245060990681 (GL5B), DEV 0.245722041161.
- **M = 7 parity-twin values** (this seat, sc1gen median at R = 18..23, DESIGN-SC2.md Table 1b). M = 7 is already sealed; these give no M = 9 information.
- **Sweep:** no file of this seat holds a new M = 9 certificate, float gain or policy value.

## Pipeline checks done before sealing (DEV; M = 8 at small R; sc2/runs/)
All on the final driver 4debf69e and scorer 8956b57f (sc2/dev/driver_sha_at_devrun3.txt). Dev routes run at M = 8: A18 -> R12, A19 -> R13, B16 -> R10, B17 -> R11, with 2 iterations. C8, C9B, SAB and C10 use their sealed commands unchanged (C10 at M = 10 R = 16 under the 6 GB dev cap: 5.22 GB). Order as sealed: controls, A18 + plants, seed, B16, stretch A19, stretch B17.
- **`run_sc2.sh --dev`** (runs/SC2-DEV-20261220-091557, 5.0 min, peak 5.22 GB in c10_gen):
  - free RAM was logged (18 GB; DEV gate 12); both stretch RAM re-checks logged 18 GB (DEV threshold cap 6 + 6 = 12);
  - 27/27 steps rc = 0, and a `DONE` line was written;
  - "DEV-FAILED (core DEV-HOLD) failures: NL, P230; routes_lost: none; step_errors: none". The dev REACH thresholds 0.25 / 0.26 are set to fail on purpose.
  - Every control passed: C9B reproduced 44001959347/200000000000 exactly; C8 reproduced 119441186691/500000000000 exactly; C10 reproduced cert.py's 202768218387/10^12 exactly (2,522,895 points); SAB gave "INSTRUMENT FAULT: dd enclosure does not contain ..."; PLANT_DROP gave REJECT "closure fails"; PLANT_FLIP gave 0.0062 against 0.2291.
  - XCHK: fastcert equals cert.py exactly on both route-B schemes. GB: both diffs are 0. VERDICT.json records identity_guaranteed = true, exact_replica = true and the options (sabotage 0) for every route.
- **`--dev --plant`** (runs/SC2-DEV-PLANTED-20261220-092112): core DEV-FAILED on PLANT_FLIP (flip = honest = 0.0062), as it must; 27/27 steps rc 0.
- **`--dev --steperr`** (runs/SC2-DEV-STEPERR-20261220-092650): B16.raw.json was deleted before reh.
  - Step errors B16_reh(rc=1) and B16_gb(rc=1); routes_lost: B16.
  - XCHK and GB FAIL ("B16 not cross-checked"), as sealed. Every other item was scored (C10 PASS; IMP scored on the remaining routes).
- **Armed-kill run** (`SC2_DEV_WALL=175 SC2_DEV_TPOL=5`, DEV-only overrides, ignored without `--dev`; sc2/dev/sc2_killtest.sh, log sc2/dev/killtest.log, runs/SC2-DEV-KILLTEST-20261220-093207):
  - "end B16_pol rc=124 wall=6s" (the T_POL timeout killed rsdp2; memcap exit 143) and "end A19_gen rc=124 wall=2s" (a step timeout cut to the time left before the wall line);
  - "WALL_LINE A19_fc not started (wall line passed)", then WALL_LINE for all five B17 steps (rc 125);
  - a `DONE` line, and the verdict scored: "DEV-FAILED (core DEV-FAILED) failures: XCHK, GB, NL, P230; routes_lost: A19, B16, B17; step_errors: ... B16_pol(rc=124) ... B17_pol(rc=125) ...";
  - **no orphan:** the python/py/timeout process list after the run holds no process of this run (only another session's run_r5b.py job, present before and untouched). memcap's KILL_ON_JOB_CLOSE took down the py launcher and the python child when `timeout` killed memcap.
- **RAM-gate positive control** (`SC2_DEV_RAM_MIN=999 run_sc2.sh --dev`, runs/SC2-DEV-20261220-093518): logged 17 GB < 999, wrote ABORTED.txt, ran no step, exit 3.
- **`run_sc2.sh --plant` without `--dev`:** refused, exit 2 (also with SC2_DEV_WALL set).
- **`verdict_sc2.py --selftest`** (sc2/dev/selftest_final.log):
  - the honest synthetic folder is core HOLD with only P230 failing, and the all-pass folder is HOLD;
  - 41/41 mutations CAUGHT, including C10 off/missing and B16 cert.py / gbcheck at rc 137 (B16 has no tolerance);
  - the lost-route/step-error headline check passes, and so do three tolerated B17 cases: cert.py past the wall line (rc 125); cert.py and gbcheck killed at the memcap cap (rc 137, labelled "memcap cap hit"); an unreadable B17.fc.json (route lost, not a scoring crash). In each, XCHK and GB pass on B16 and core is HOLD.
  - `-O` is refused (exit 2).
- **`lab.py launch-check BAR-SC2.md`:** the only problem is NOT SEALED (SPEEDUP-SC2.md cited; tricks listed T12, T1, T5 for the stated 270 min).
- **Not yet done** (needs the lead): `seal-file`, a re-referee of the changed lines.

## Convention
Floors are for the known initial state, every s0 (PCVW Thm 3). A Dabora-Goldsmith x = 0 prefix transfers them to the Chen-Sakai worst initial state (<LAB>/ladder/gl1/BAR-GL1.md:15-37). Ceilings hold for every initial state.

## Seal fields
formula_ref: <LAB>/ladder/gl1/BAR-GL1.md:15-37; <LAB>/ladder/gl3a/floor/cert.py:1-19; <LAB>/ladder/fastcert/REPORT.md:78-113; <LAB>/ladder/sc1/sc1gen.py:32-46; <LAB>/ladder/sc2/dev/sc2_project.py:1-9; <LAB>/ladder/sc1/runs/SC1-20261220-023824/VERDICT.json:36-44; <LAB>/scaling/REFEREE-SCALING.md:55; <LAB>/ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:134; <LAB>/ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:174
calibrated_on: 2733be48f7 (SC1: C9B reference value and scheme; IMP bar); C10 reference = cert.py value on sc1gen median M10 R16 (sc1/dev/med_M10_R16.cert.json); C8 reference = fastcert's own dev value (sc2/dev/medA_M8_R18.fc.json), a reproducibility control only
depends_on: 2733be48f7, f4b83a4224, 39a67c221a, 8c92f1788e
null_not_symmetry: SCORER_CTRL feeds values at and 1e-12 around every threshold (a scorer control, not a null); NL is a theory-free extrapolation of seen floors across M (a different construction from a finer-R scheme); PLANT_FLIP inverts which side of the median sends colour 1 (bisection becomes "push the bag toward the receiver's guess": a different code, not a relabel); PLANT_DROP removes a reachable point (breaks closure); SAB shifts every dd enclosure by 1e-9 (the instrument's self-check must see a wrong enclosure, not a relabel)
target_form: exact rational certified_lower_exact (floored at 12 dp); L_9 = max over routes A18, A19, B16, B17; IMP: L_9 > 44001959347/200000000000; P2: L_9 >= 0.220800 (= 1104/5000); NL: L_9 > 0.223407241267; P230: L_9 >= 23/100; all exact Fraction compares
parameters: M = 9 (scored; M = 8 and M = 10 controls); R_A = 18, 19; R_B = 16, 17 (two values per route); R0 = 6; rsdp2 iterations 4 (B16) and 3 (B17), best iterate kept; D = 2^30
instruments: run_sc2.sh, verdict_sc2.py, fastcert.py, dd.py, selftest.py, cert.py, gbcheck.py, gbrun.py, sc1gen.py, mkseed.py, reh.py, rsdp2.py, gl4butil.py
tolerances: none - C9B, C8, C10, XCHK, IMP, P2, NL, P230 are exact equality or exact Fraction compares; the one tolerance is GB_TOL = 1e-10 (gbcheck prints 12 dp; 100x the print rounding)
ceiling: U_9 = 0.243461463557; projected L_9 about 0.2224-0.2236, about 0.020 below it
toy_model: C9B (SC1 sealed M9B scheme, known cert.py value 0.220009796735, same scorer), C10 (M = 10 R = 16 median scheme, known cert.py value 0.202768218387) and C8 (M = 8 R = 18 median scheme, fastcert's own value)
speedup: SPEEDUP-SC2.md (ETA about 3.3 h nominal, about 4.3 h at 1.3x busy, one lane; per-step budget in DESIGN-SC2.md section 5); wall line 4.5 h; RAM gate >= 15 GB free (driver, exit 3); stretch RAM re-check >= 15 GB before A19 and B17
tricks checked: T12, T13, T1, T5, T6 listed by lab.py tricks; none fit a feedback floor certificate (SPEEDUP-SC2.md "Tricks checked")
