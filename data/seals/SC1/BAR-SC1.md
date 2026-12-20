# BAR-SC1: certified feedback floors at M = 7 and M = 9 from a limit-channel policy (DRAFT, NOT SEALED)

## In plain words
The ladder's feedback floors come from a policy found by brute dynamic programming on the whole belief grid. That stops being affordable at M = 9.

The large-bag theory gives us a policy that needs no DP at all: tell the receiver whether the bag is above or below where they think it is. We build the floor scheme straight from that rule on the lattice the sealed checker uses, polish it a little, and let the sealed checker certify it.

The catch, measured on the dev twins: snapping the receiver's belief onto a finite grid costs real information. The loss is still 0.005-0.02 bits at the largest grids the PC can hold.

The bar therefore asks five separate questions:
- **P1 (reach):** does the floor reach the referee's promise? That is 0.270 at M = 7 and 0.230 at M = 9. The build seat expects it to miss.
- **P2 (coverage):** does it reach the lead's own dev-twin prediction, 0.262 and 0.212?
- **V9:** is the M = 9 floor above the certified no-feedback CEILING 0.184020759483? A pass would be the first feedback-specific floor at M = 9 in this lab's ledger, i.e. certified proof that feedback strictly helps at M = 9. (Outside the lab only the Chen-Sakai abstract was checked, not the full paper.)
- **B7:** does it beat the best certified M = 7 floor we already have (0.266714741589)? The lead calls this a coin flip.
- **Theory-free nulls:** where does L_9 sit against naive extrapolations of the seen floors? Descriptive only.

## Policy choice (made on DEV twins M = 6 and M = 10 only; M = 7 and M = 9 untouched)
Two candidate generators, both in <LAB>/ladder/sc1/sc1gen.py:
- **Smooth run-away:** u_v(s) = (1 + clip(a·2(s - m)/(M+1)^{2/3} + (M/2 - m)/M, -1, 1))/2, with m the lattice-belief mean and a = 2 (<LAB>/scaling/SCALING-2026-12-19.md:184-189; finite_smooth.py:2-6; referee/rb_check.py:6).
- **Median split (Horstein bisection):** x = 1 iff s is above the posterior median cell s*. At s* a coin with u* = (F(s*) - 1/2)/p(s*) (<LAB>/limitL/LIMIT-L-2026-12-19.md:98,118; sc1gen.py median_num with q = 1/2, lines 32-46).

Certified floors at the dev twins (sealed cert.py; gbcheck run on every median scheme agreed at all 12 decimals):

| twin | smooth a=2, raw | median, raw | smooth + rsdp2 4 it | median + rsdp2 4 it + reh |
|---|---|---|---|---|
| M=6 R=24 | 0.289855208050 | **0.293278373613** | 0.298762650443 | **0.299270632929** |
| M=10 R=12 | 0.183936562051 | **0.195990662475** | - | - |
| M=10 R=10 polished | - | - | 0.195336401170 (gbcheck, after reh) | **0.195527335831** |

The median split certifies higher in every comparison, so this bar uses it (POL = median). The choice was made on dev data only.

**N1:** the referee's P1 promise (REFEREE-SCALING.md:55) was made for a floor seeded with the SMOOTH policy. P1 is applied here to a different policy than the one promised.

## Inputs and instruments (pinned by sha256 in verdict_sc1.py PINS and checked against each run's hashes.txt)
- **Checker** (sealed, unchanged): <LAB>/ladder/gl3a/floor/cert.py ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972.
- **Second checker** (seat C, unchanged): <LAB>/blindC/seatC/gbcheck.py 17825c8aac83950a26502efb3e2cee63c9aa83f871a113723f398f71a04dd692, run via sc1/gbrun.py.
- **Search/build** (untrusted; can only lower the floor or cause REJECT):
  - sc1/sc1gen.py: exact-integer closure, float Poisson h. bicgstab info and residual span go to the info files (N3).
  - sc1/mkseed.py: coarse full-lattice seed npz.
  - <LAB>/ladder/rsdp2/rsdp2.py: keep-best polish, unchanged.
  - sc1/reh.py: recomputes h on the final scheme. rsdp2.py:279-282 `hmap.get(p, 0.0)` leaves h = 0 at closure points missing from its float store. On the dev twin M=10 R=10 that dropped the certificate from 0.1953 to 0.0190 while gbcheck agreed: an h defect, not a checker defect.
- **Mutation helper:** <LAB>/ladder/gl4b/seal/gl4butil.py 5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab.
- **Driver and scorer:** run_sc1.sh and verdict_sc1.py. The scorer uses exact Fractions, refuses -O, survives errors item by item, and checks M, R and D = 2^30 on every certificate (F8). `--selftest` catches all 23 mutations.
- **Speed:** SPEEDUP-SC1.md (doctrine #33).
- **tricks checked:** `lab.py tricks --file BAR-SC1.md` listed T12, T1, T13, T5 and T3. None applies to a feedback floor certificate (SPEEDUP-SC1.md "Tricks checked").

## Run (fixed parameters; all schemes generated inside the sealed run)
| slot | M | route A: median scheme R_A | route B: seed R0, polish R_B, iters |
|---|---|---|---|
| M7 | 7 | 24 (1,592,740 closure points, counted only) | R0 = 8, R_B = 22 (960,262 raw-median points), 4 |
| M9 | 9 | 16 (1,079,346 closure points, counted only) | R0 = 6, R_B = 14 (454,263 raw-median points), 4 |

- **Machine gate (R2-1).** Before hashes.txt and before any step, the driver logs free physical RAM (/proc/meminfo MemFree). Sealed mode needs >= 18 GB (two 9 GB memcap lanes); below that it writes ABORTED.txt and exits 3. This rests on the owner's 12-19 headroom rule (up to 3 heavy jobs at once, keep >= 6 GB free), which supersedes doctrine #45 ("never pair two memory-heavy runs") while it holds. The lead runs no other capped job during SC1.
- **Wall line (R2-5).** 4.5 h (16,200 s) from launch, enforced in the driver as a deadline. Each step's timeout is cut to the time left, and a step reached after the line is not started (rc 125, WALL_LINE in progress.log). The driver signals no PID itself; `timeout` stops only the step it launched. The verdict still scores what exists. The worst-case sum of step timeouts would otherwise be 16.25 h.
- **Completion.** Judged by the final `DONE` line in progress.log (R2-4), never by the launcher's exit code. `--plant` and `--steperr` are refused without `--dev` (R2-6).
- **Order of steps.** C6 and NEAR6 run first. Then the M = 7 and M = 9 slots run as two parallel lanes (SPEEDUP-SC1.md move 2). Inside the M = 7 lane, flip7 and drop7 run immediately after M7A_cert (F4).
- **Why not larger R.**
  - The full-size twin M = 10 R = 16 has 2,522,895 points, the size of M = 7 R = 26 and M = 9 R = 18. cert.py certified it VALID but peaked at 7.87 GB of the 9 GB cap in 51 min, and gbcheck ran out of memory on it.
  - F3 reach probe for gbcheck at M7A's size, on the hard side of both point count and width: sc1gen M = 10 R = 15 median, 1,596,060 points (M7A has 1,592,740), then gbrun.py under memcap 9. Result: VALID 0.201833382759, 89 s, peak 7.12 GB, which passes the 7.5 GB bar. R_A = 24 at M = 7 stays.
  - gbcheck's dominant array scales as (M+1)^2 per point, so M = 7 needs about 0.53x of M = 10 per point.
- **The floor.** L_M is the larger of the two routes' VALID certified_lower_exact. A max of certified floors is a floor.
- **Point counts.** At M = 7 and 9 they come from `sc1gen.py --countonly`, which prints the closure size only (no reward or value printed or written).

## Scored items
| item | role | passes if | FAILED means |
|---|---|---|---|
| PIN | control | every pinned file has the sha above | an instrument changed |
| C6 | positive control | median scheme M=6 R=24 (built in the run): cert.py VALID, R = 24, D = 2^30, \|L - 293278373613/10^12\| <= 1e-9, L <= U6 = 0.310520231557 | generator/checker/environment drift |
| P1_M7 | REACH (referee promise) | L_7 >= 0.270000 | promise not met at M = 7 |
| P1_M9 | REACH (referee promise) | L_9 >= 0.230000 | promise not met at M = 9 |
| P2_M7 | COVERAGE (lead prediction; set from dev twins M=6, M=10 only; no M=7/M=9 value seen) | L_7 >= 0.262000 | lead prediction missed at M = 7 |
| P2_M9 | COVERAGE (lead prediction; set from dev twins M=6, M=10 only; no M=7/M=9 value seen) | L_9 >= 0.212000 | lead prediction missed at M = 9 |
| V9 | first feedback-specific floor at M = 9, above the no-feedback ceiling | L_9 > 0.184020759483 strictly (U_9^nofb, GL5 39a67c221a, ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:174 NF_U9) | feedback not shown to help at M = 9 |
| B7 | beats the best certified M = 7 floor (lead's coin flip) | L_7 > 0.266714741589 strictly (= 266714741589/10^12, the re-h'd M=7 R=18 certificate, <LAB>/ladder/reh_old/run-20261220-002556/m7r18.cert.json; was 0.266714740095 as sealed in GL4B 51dd50b2c2) | no improvement at M = 7 |
| SANE | consistency | L_7 <= U_7 = 0.283599151130 (gl4_runs/GL4-20261219-075444/certs/fb_ceil_M7.info.json:13) and L_9 <= U_9 = 0.243461463557 (ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:134, CE9) | a floor above a sealed ceiling: instrument contradiction |
| GB_M7, GB_M9 | second checker | gbcheck reach_all_deltas lower_bound_12 equals cert.py certified_lower_exact within 1e-10 on every VALID scheme of the slot (headers M, R checked) | the two checkers disagree |
| PLANT_FLIP | negative control | anti-median scheme (num = D - median num, M = 7, R = 24) certifies strictly below M7A, both VALID | the checker cannot tell a wrong policy |
| PLANT_DROP | negative control | M7A VALID at R = 24 (else VOID-for-control, scored not-pass, F5), and M7A with one reachable point deleted (gl4butil drop_point): REJECT "closure fails" | checker accepts a broken scheme at full size |
| SCORER_CTRL | scorer control (not a null) | on the sealed thresholds the scorer rejects 0.266714740095 for P1_M7, 0.229999999999 for P1_M9, 0.261999999999 for P2_M7, 0.211999999999 for P2_M9, 0.184020759483 for V9 and 0.266714741589 for B7; it accepts each P1/P2 threshold exactly and V9/B7 at +1e-12 | threshold scorer not as stated |

- HOLD iff every item passes. Every item is wrapped: an exception records FAILED and scoring continues.
- **Lost routes and step errors (R2-3).** VERDICT.json records `routes_lost` (every route without a VALID certificate at its sealed M, R, D) and `step_errors` (every nonzero `*.out.rc`; 124 = timeout, 125 = not started past the wall line). verdict.txt carries both on its headline. They do not change any item, but the report of the run must name every lost route and every step error.
- P1 is the referee promise kept as written, so an overall FAILED driven only by P1 is the expected outcome. P2, V9 and B7 are scored on their own lines.
- **V9 transfer.** A V9 pass certifies C^fb_9 > C_9 under the Chen-Sakai worst-initial-state convention. Feedback floors transfer to the worst state via the Dabora-Goldsmith prefix (BAR-GL1.md:15-37). The no-feedback ceiling's worst-state reading rests on Chen-Sakai eq. (102), which is CITED, NOT OPENED (TOOLS-MAP.md:102).
- **Threshold origins.**
  - P1's 0.270000 and 0.230000 are the referee's promise thresholds (<LAB>/scaling/REFEREE-SCALING.md:55). They came from SEEN Monte Carlo rates of the smooth policy (rb_check.out: M=7 0.277688, M=9 0.237063 bits) minus a lattice allowance.
  - P2 is the lead's: the build seat's dev-twin projection lower edges 0.264 / 0.215, minus 0.002 / 0.003.

## Theory-free null (sealed-test rule 15)
The REFEREE-SC1 F2 extrapolations of the seen feedback floors at M = 6, 7, 8 predict L_9:
- 0.237613044978 (quadratic);
- 0.223407241267 (linear through M = 7, 8);
- 0.228438-0.231250 (L_8 ((8+a)/(9+a))^{2/3}, a = 1..3).

P2_M9 (0.212) and V9 (0.184) lie below every null, and P1_M9 (0.230) lies inside the null range. So no M = 9 item discriminates this route from naive extrapolation. P1 and P2 are labelled reach and coverage, not evidence for the median route.

The scorer records whether L_9 is above each null (NULL9_theory_free_descriptive). That is descriptive only, because no item here claims a prediction the nulls could contradict. V9 and B7 compare against certified bounds (a ceiling, an incumbent floor), not extrapolations.

## Descriptive only
- **NEAR6** (referee N5): a near-honest plant, a 0.45-quantile split (sc1gen `q45`), at M = 6 R = 24 against C6. It reports whether it certifies below the median split, and the gap.
- **STEP_8to9:** L_9 against the M = 8 floor 0.245060990681 (GL5B f4b83a4224 RC8T).
- **M7_vs_old_sealed_floor:** L_7 against 0.266714740095.
- **Per-route values and logs:** float gains, bicgstab info and residual span (info files); wall time and peak memory of every step (progress.log).

## Build-seat expectation from dev twins (written before any M = 7 / 9 value exists)
Lattice deficit of the median route against the smooth-policy Monte Carlo rate (rb_check, a = 2):
- M = 6: raw R=24 0.0113; polished R=24 0.0054.
- M = 10: raw R=12 0.0254, R=14 0.0217 (gbcheck), R=16 0.0186 (cert.py); polished R=10 0.0259.

Carried to M = 7 (R_A = 24, R_B = 22) and M = 9 (R_A = 16, R_B = 14) by eye: L_7 ~ 0.264-0.269 and L_9 ~ 0.215-0.222.

So P1_M9 is expected to FAIL and P1_M7 is a coin flip at best. B7 is also a coin flip: at M = 6 the best median route lost to the incumbent (see disclosure). V9 is expected to pass by a wide margin, since every dev-projected L_9 is above 0.184.

## Disclosed before sealing (rule 19)
- **Smooth-policy Monte Carlo seen** (rb_check.out): M=6 0.304625, M=7 0.277688, M=8 0.255629, M=9 0.237063 bits; M=10 0.221391 (this seat's run).
- **`--countonly` closure sizes seen at M = 7 / 9** (no values):
  - smooth M7 R=18/24/28: 303,194 / 1,492,275 / 3,594,553;
  - median M7 R=22/24/26: 960,262 / 1,592,740 / 2,561,394;
  - smooth M9 R=12/14/16: 178,963 / 464,517 / 1,094,916;
  - median M9 R=14/16/18: 454,263 / 1,079,346 / 2,370,050.
- **Incumbent feedback floors:**
  - M=6 0.302574293220 (RC6, R=32; item PASS inside a FAILED run); re-h'd 0.302574297068 (reh_old run-20261220-002556/m6r32.cert.json);
  - M=6 DP-seeded rsdp at R=24, re-h'd: 0.299420300149 (reh_old run-20261220-002556/m6r24.cert.json). This is 0.000149667220 ABOVE the median route's 0.299270632929 at the same R = 24, so at M = 6 the median route lost to the incumbent route even at equal R. This bears directly on B7;
  - M=7 0.266714740095 (GL4B 51dd50b2c2), re-h'd 0.266714741589 (reh_old run-20261220-002556);
  - M=8 0.245060990681 (GL5B f4b83a4224 RC8T), plus DEV 0.245722041161 (re-h of the GL5 R=20 last-iterate scheme, sc1/dev/gl5_m8_reh.cert.json, value seen, not sealed).
- **No-feedback bracket at M = 9:** [0.16981077937826, 0.184020759483].
- **M = 6 loss (F1):** the best median route at the M = 6 dev twin (0.299270632929, R = 24 polished) is 0.003303664139 BELOW the best certified M = 6 floor, the re-h'd 0.302574297068 (DP-seeded rsdp, R = 32); against the unre-h'd 0.302574293220 it is 0.003303660291 below.
- **Sweep:** none of this seat's files holds an M = 7 or M = 9 certificate, float gain or policy value.

## Pipeline checks done before sealing (DEV, M = 6 / 10 at small R; runs/ folder; final scorer and driver)
- `run_sc1.sh --dev`, round-2 driver and scorer (runs/SC1-DEV-20261220-012058): free RAM logged (13 GB, owner gaming; DEV gate 0), all 25 steps rc = 0, `DONE` line written, verdict "DEV-HOLD failures: none; routes_lost: none; step_errors: none" on all 14 scored items.
- RAM-gate positive control (R2-1; runs/SC1-DEV-20261220-012053): `SC1_DEV_RAM_MIN=999 run_sc1.sh --dev` logged free RAM 13 GB < gate 999 GB, wrote ABORTED.txt, ran no step, exit 3. (At that moment the SEALED gate of 18 GB would also have refused.)
- `--plant` or `--steperr` without `--dev`: refused, exit 2 (R2-6).
- Round-1 dev runs (driver 41ad77cf, before the round-2 edits): `--dev` runs/SC1-DEV-20261220-003651 DEV-HOLD; `--dev --plant` runs/SC1-DEV-PLANTED-20261220-004659 DEV-FAILED on PLANT_FLIP only (the plant was caught; P1 alone would not catch it, because route B still carries the slot); `--dev --steperr` runs/SC1-DEV-STEPERR-20261220-005659 (F6): M9A.scheme.json deleted before M9A_cert, cert.py REJECT "unreadable scheme file", M9A_gb rc = 1, every other step ran and all items scored.
  - Re-scored with the round-2 scorer on copies (sc1/dev/rescore_r2/, originals untouched): headlines "routes_lost: none; step_errors: none", "...none; none" (+ PLANT_FLIP), and "routes_lost: M9A; step_errors: M9A_gb(rc=1)". All three also FAIL PIN, as they must: sc1gen.py and mkseed.py changed after those runs (docstring-only edits, R2-7).
- `verdict_sc1.py --selftest`: the honest synthetic folder scores HOLD and all 23 mutations are caught, plus the R2-3 headline check (one lost route and a failed step are named in VERDICT.json and verdict.txt). Among the mutations:
  - P2_M7 and P2_M9;
  - V9 at the nofb ceiling, and V9 with no certificate;
  - B7 at NULL7 and at the old floor;
  - wrong M, R and D in certificate headers;
  - PLANT_DROP VOID;
  - a loose `>=` and a loose `>` in SCORER_CTRL.

  `py -O` is refused (exit 2).
- Sealed-mode ETA (SPEEDUP-SC1.md): 2.1-3.1 h wall with two parallel lanes. Every step is <= 9 GB. Launch only with free RAM >= 18 GB (enforced by the driver's gate).

## Convention
Floors are for the known initial state, every s0 (PCVW Thm 3). A Dabora-Goldsmith x = 0 prefix transfers them to the Chen-Sakai worst initial state (<LAB>/ladder/gl1/BAR-GL1.md:15-37). Ceilings hold for every initial state.

## Cost (dev twins, measured)
- **cert.py:**
  - M=6 404,413 pts: 327 s, 1.16 GB.
  - M=10 349,445 pts: 370 s, 0.99 GB.
  - M=10 R=16 median 2,522,895 pts: VALID 0.202768218387, 3071 s, 7.87 GB. Too close to the cap, so not used.
- **gbcheck:** M=10 R=14 991,562 pts in 54 s at 4.53 GB; M=10 R=15 1,596,060 pts in 89 s at 7.12 GB; M=10 R=16 OUT OF MEMORY.
- **rsdp2, 4 iterations:** M=6 R=24 601 s at 1.59 GB; M=10 R=10 496 s at 1.67 GB. Referee N2 projects 50-90 min for M7B.
- **sc1gen** M=10 R=16: 111 s at 5.22 GB.
- **N4:** `timeout` signals the memcap wrapper. memcap's job object owns the child tree. A dev run aborted mid-run (runs/SC1-DEV-20261220-003534, ABORTED.txt) left no child py processes after its PIDs were killed (checked with `ps -W`).

## Seal fields
formula_ref: <LAB>/ladder/gl1/BAR-GL1.md:15-37; <LAB>/ladder/gl3a/floor/cert.py:1-19; <LAB>/ladder/sc1/sc1gen.py:32-46; <LAB>/limitL/LIMIT-L-2026-12-19.md:98; <LAB>/scaling/REFEREE-SCALING.md:41-55; <LAB>/ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:134; <LAB>/ladder/gl5/runs/GL5-20261219-154051/VERDICT.json:174; <LAB>/gl4_runs/GL4-20261219-075444/certs/fb_ceil_M7.info.json:13
calibrated_on: f4b83a4224 (GL5B: cert.py reproduces and rejects at full size M=8 R=20); C6 reference from this seat's dev twin (sc1/dev/med_M6_R24.cert.json)
depends_on: f4b83a4224, 39a67c221a, 51dd50b2c2, db05975881, eece89e8b1, 8c92f1788e
null_not_symmetry: SCORER_CTRL feeds the old M = 7 floor against P1_M7 and values at or 1e-12 below every other threshold (a scorer control, not a null); the theory-free nulls (quadratic 0.237613044978, linear 0.223407241267) are extrapolations of seen floors, a different construction from the median route, reported descriptively; PLANT_FLIP inverts which side of the median sends colour 1, which turns bisection into "push the bag toward the receiver's guess" (a different code, not a relabel of the honest one); NEAR6 moves the split to the 0.45 quantile (a nearby, different code); PLANT_DROP removes a reachable point, breaking closure
target_form: exact rational certified_lower_exact (floored at 12 dp by cert.py); L_M = max over the two routes; P1 >= 0.270000 / 0.230000, P2 >= 0.262000 / 0.212000 (M = 7 / 9), V9: L_9 > 0.184020759483, B7: L_7 > 266714741589/10^12, all exact Fraction compares
parameters: M = 7, 9 (scored); thresholds P1 = 0.270000 / 0.230000 (REACH, referee promise from seen Monte Carlo), P2 = 0.262000 / 0.212000 (COVERAGE, lead, from dev-twin projection lower edges 0.264 / 0.215 minus 0.002 / 0.003); V9 bar 0.184020759483 (nofb ceiling); B7 bar 0.266714741589 (best certified M=7 floor); R_A = 24 / 16, R_B = 22 / 14 (one value each - fixed by the 9 GB budget measured on dev twins and the F3 probe; two routes per M give two lattice values each)
instruments: run_sc1.sh, verdict_sc1.py, sc1gen.py, mkseed.py, reh.py, gbrun.py, rsdp2.py, cert.py, gbcheck.py, gl4butil.py
tolerances: C6_TOL = 1e-9 (C6 reproduction: dev was exact to 1e-12, so 1000x headroom, because both sides are exact rationals printed to 12 dp); GB_TOL = 1e-10 (cert.py vs gbcheck: dev agreement exact at 12 dp, headroom 100x over the 1e-12 print rounding, because both are independent exact checkers); no tolerance on P1/P2/V9/B7 (exact compare)
ceiling: U_7 = 0.283599151130, U_9 = 0.243461463557; expected floors sit ~0.015-0.02 below them
toy_model: C6 (M = 6 median scheme, dev twin certified 0.293278373613, same engine); the M = 3 half-policy closed form (GL5 C3) is the checker's known-answer control
speedup: SPEEDUP-SC1.md (ETA 2.1-3.1 h; owner go required); wall line 4.5 h (driver deadline); RAM gate >= 18 GB free (driver, exit 3)
