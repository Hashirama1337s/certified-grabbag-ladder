# Scorecard: the grabbag ladder and its zero-error companion (sealed tests)

## In plain words

| Test | What was predicted (sealed before the run) | What happened |
|---|---|---|
| TD2C | every two-ball feedback ceiling from two seats is valid under both checkers and below the one-ball capacity | HOLD: all valid, so C_2 < C_1 |
| GL1 | a certified two-ball feedback floor within 2e-4 of the ceiling | HOLD: floor at least 0.542452; bracket width 1.6e-4 or less |
| GL2 | without feedback, C_3 < C_2 and C_4 < C_3, each bound under two checkers | HOLD: margins 0.042 and 0.023 bit |
| GL3A | feedback brackets for M = 1..5, each floor above the next ceiling | HOLD: 37 of 37 items; strict ladder M = 1..5 |
| GL3B | no-feedback brackets for K = 2 (M = 1..6) and K = 3 (M = 1..3), strict steps | HOLD: 75 of 75 items |
| GL4 | feedback brackets M = 4..7 and no-feedback brackets M = 4..9 inside predicted bands | FAILED: the feedback floor builds for M = 6, 7 ran out of memory; every bracket that was built passed |
| GL4B | new feedback floors M = 5..7 from a second builder | HOLD: 11 of 11 items |
| GL5 | M = 8, 9 brackets, a finer M = 8 feedback floor, strict step 8 to 9 with feedback | FAILED: the finer M = 8 search went backwards (0.1752), so step 8 to 9 was not certified; 32 of 34 items passed |
| GL5B | an earlier iterate of the same M = 8 search certifies step 8 to 9 | HOLD: floor at least 0.245060, margin 0.0016 (a certification after the fact, not a prediction) |
| SC1 | M = 7 and M = 9 feedback floors, the M = 9 floor at least 0.230 | FAILED on the 0.230 target only (0.2200); 13 of 14 items passed, including feedback above no feedback at M = 9 |
| SC2 | a finer M = 9 feedback floor lies above SC1's 0.220009796735 (core); stretch items: above a linear extrapolation 0.223407, and at least 0.230 | FAILED on the 0.230 stretch target only: new floor 0.224101 (scorer and cert.py agree exactly); all 14 core items and the other stretch item held |
| ZE4 | exact zero-error counts at M = 4: N(19..24) = 32, 43, 54, 64, 86, 107 | FAILED on coverage: 32 and 43 confirmed; the solver hit its 8-hour cap at T = 21 |
| ZE5 | the same counts for T = 21..24, from an independent solver | HOLD: 54, 64, 86, 107 confirmed |

The generated table below is the lab ledger's own record of the same tests, with item-by-item results.

| Test | Verdict | Measured | Sealed |
|---|---|---|---|
| TD2C: two-ball feedback ceilings, two seats | 🟢 HOLD | Grabbag K=2: three M=2 feedback-dual certificates (two seats, U = 0.574063 k1, 0 | 2026-12-18 `54848262bc` |
| GL1: two-ball feedback floor<br>note: the lab checker printed "result file not found" because the run folder, not a file, was registered as the result; the folder and its VERDICT.json exist in the lab record. | 🟢 HOLD | Grabbag K=2 M=2 feedback: certified floor C^fb >= 0.542452403149 (R=240; R=160 0 | 2026-12-19 `8c92f1788e` |
| GL2: no feedback, C_3 < C_2 and C_4 < C_3 | 🟢 HOLD | Grabbag K=2 non-feedback worst-state: C_3 <= 0.371563749856 < 0.4137170125 <= C_ | 2026-12-19 `a4af418dcf` |
| GL3A: feedback brackets, M = 1..5 | 🟢 HOLD | Grabbag K=2 feedback, worst state: certified [floor, ceiling] M=1 [0.69424191291 | 2026-12-19 `eece89e8b1` |
| GL3B: no-feedback brackets, K = 2 and 3 | 🟢 HOLD | Grabbag non-feedback, worst state: certified brackets K=2 M=1..6 (M=2 [0.4269325 | 2026-12-19 `af12da87d9` |
| GL4: feedback M = 4..7, no feedback M = 4..9<br>↳ amended: bar-gl4-amend1.md `399b258677`<br>⚠ disclosed slip: Lead: dev twins built fb schemes only at tiny sizes (seconds); the full-size M=6,7 route-1 scheme bu | 🔴 FAILED<br>🟢 PLAN 🟢 PIN 🟢 FIT 🟢 PC_FB_M1 🟢 PC_NF_M1 🟢 N4 🟢 X_FB_FLOOR_M4 🟢 X_FB_FLOOR_M5 🔴 X_FB_FLOOR_M6 🔴 X_FB_FLOOR_M7 🟢 X_FB_CEIL_M6 🟢 X_FB_CEIL_M7 🟢 N1_FB_CEIL 🟢 X_NF_M4-9 🟢 N1_NF 🟢 BR_fb_M4 🟢 W_fb_M4 🟢 P_fb_M4 🟢 BR_fb_M5 🟢 W_fb_M5 🟢 P_fb_M5 🔴 P_fb_M6 🔴 W_fb_M6 🔴 P_fb_M7 🔴 W_fb_M7 🟢 P_nofb_M4-9 🟢 W_nofb_M4-9 🟢 E_fb_M5 🔴 E_fb_M6 🔴 E_fb_M7 🟢 MONO_fb_3to5 🔴 MONO_fb_5to7 🟢 NOINC_fb_3to5 🔴 NOINC_fb_5to7 🟢 MONO_nofb_3to7 🟢 NOINC_nofb | GL4 main GL4-20261219-075444: VERDICT FAILED on coverage. Route-1 feedback schem | 2026-12-19 `db05975881` |
| GL4B: feedback floors M = 5..7 | 🟢 HOLD<br>🟢 PIN 🟢 PRED 🟢 C1 🟢 C2 🟢 C3 🟢 C4a 🟢 C4b 🟢 COV 🟢 X5 🟢 G5 🟢 S1 🟢 S2 | GL4B main GL4B-20261219-091453: all 11 scored items PASS. New certified floors ( | 2026-12-19 `51dd50b2c2` |
| GL5: M = 8, 9 brackets and convexity<br>⚠ disclosed slip: Lead/design: rsdp emits the final policy-iteration iterate, not the best; no dev run ever tracked th | 🔴 FAILED<br>🟢 PIN 🟢 SRC 🟢 C2 🟢 C3 🟢 C4a 🟢 C4b 🟢 N4_M8 🟢 N4_M9 🟢 RC4 🟢 RC6 🟢 RC8 🟢 CE8 🟢 N1_CE8 🟢 CE9 🟢 N1_CE9 🟢 COV8 🔴 G8 🟢 NF_U9 🟢 N1_NF9 🟢 NF_L8 🟢 N5_NF8 🟢 MONO_nofb_8to9 🟢 MONO_fb_7to8 🟢 X8 🔴 STEP_fb_8to9 🟢 CONVEX_fb_c2 🟢 CONVEX_fb_c3 🟢 CONVEX_fb_c4 🟢 CONVEX_fb_c5 🟢 CONVEX_nofb_c2 🟢 CONVEX_nofb_c3 🟢 CONVEX_nofb_c4 🟢 CONVEX_NULL 🟢 STEP_NULL 🟢 DET_CERT | GL5 main GL5-20261219-154051: 34 scored items, 32 PASS, FAILED on G8 + STEP_fb_8 | 2026-12-19 `39a67c221a` |
| GL5B: M = 8 feedback floor, step 8 to 9 | 🟢 HOLD<br>🟢 PIN 🟢 C3 🟢 C4 🟢 RC8T 🟢 STEP_fb_8to9 🟢 STEP_NULL | GL5B main GL5B-20261219-184611: all 6 items PASS. Sealed cert.py on pinned twin  | 2026-12-19 `f4b83a4224` |
| SC1: feedback floors M = 7 and 9 | 🔴 FAILED<br>🟢 PIN 🟢 C6 🟢 P1_M7 🔴 P1_M9 🟢 P2_M7 🟢 P2_M9 🟢 V9 🟢 B7 🟢 SANE 🟢 GB_M7 🟢 GB_M9 🟢 PLANT_FLIP 🟢 PLANT_DROP 🟢 SCORER_CTRL | SC1 sealed run SC1-20261220-023824: 13/14 scored items PASS, FAILED on P1_M9 onl | 2026-12-20 `2733be48f7` |
| SC2: finer M = 9 feedback floor | 🔴 FAILED<br>🟢 PIN 🟢 FC_PLATFORM 🟢 C9B 🟢 C8 🟢 C10 🟢 SAB 🟢 PLANT_DROP 🟢 PLANT_FLIP 🟢 XCHK 🟢 GB 🟢 IMP 🟢 P2 🟢 SANE 🟢 SCORER_CTRL 🟢 NL 🔴 P230 | SC2 run SC2-20261220-093929 (DONE, routes_lost none, step_errors none): core HOL | 2026-12-20 `80304e4513` |
| ZE4: zero-error counts at M = 4, T = 19..24<br>↳ amended: bar-ze4-amend1.md `5a6dc5edc7` | 🔴 FAILED<br>🟢 control 🟢 P19 🟢 P20 🔴 P21 🟢 NULL-33 🟢 NULL-24 | ZE4 run ZE4-20261219-211424: FAILED on coverage only. Controls T=1..18 HOLD; P19 | 2026-12-20 `48fd9c2bff` |
| ZE5: zero-error counts at M = 4, T = 21..24, new solver<br>↳ amended: bar-ze5-amend1.md, speedup-ze5.md `97d851f9bf` | 🟢 HOLD<br>🟢 CONTROL 🟢 P21 🟢 P22 🟢 P23 🟢 P24 🟢 NULL-33 🟢 NULL-24 | ZE5 run ZE5-20261220-053412: all items HOLD. Independent C solver ze5 (no shared | 2026-12-20 `e5dd99b578` |

8 HOLD · 5 FAILED · 0 VOID · 0 open. Every row was sealed (hashed) before its run; FAILED rows are results, not deletions. Verify: `python lab.py verify`.
