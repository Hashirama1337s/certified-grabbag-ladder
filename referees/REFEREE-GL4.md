# REFEREE-GL4 (hostile referee of the UNSEALED draft BAR-GL4; 2026-12-19)

Seat saw every target value in PRED-GL4.json (not blind). Own script: [a scratch folder on the lab machine, redacted], output ref_gl4.out next to it (mpmath 50 digits, own vertex enumeration, plus a float LP cross-check). Hashes of PRED-GL4.json, fit_gl4.py, verdict_gl4.py, gl4util.py, plan_gl4.json, run_gl4.sh match the bar.

## In plain words
The fitting code is sound: I rebuilt the key bands with my own code and got the same 12 digits. The weak point is the evidence. A WIN at feedback M = 5, 6, 7 only rules out one null: a quadratic in M^(-1/3) fitted through all five points, M = 1 included. Make that null slightly more honest (drop M = 1, add one term, or use N1 or N2) and it overlaps the theory band at all three points. So a WIN is a passed control, not evidence for the M^(-2/3) law over a theory-free extrapolation, and the bar's wording has to say that. Three small fixes are also needed in the verdict, and the formula_ref line numbers point at the wrong lines.

## 1. Fit correctness: CORRECT WITH FIXES
- Soundness. For distinct M, the features span R^d, so the intersection of slabs P is bounded and a linear function's max over P sits at a vertex. The enumeration over all d-subsets of the 2|S| planes, with an exact feasibility test, is complete. For scaled models, C = t / M^(2/3) is monotone in t. Steps and c* are linear (or linear-fractional with a > 0) in theta, so vertices suffice there too. The outward rounding is right: bracket scaling L*lo and U*hi, interval division in cval, Decimal ROUND_FLOOR/ROUND_CEILING.
- Re-derivation (independent code, 50 digits):
  - fb M=5: A2 [0.340721692861408, 0.341370031138111], A3 [0.343115972670695, 0.343896073130683]. So the T upper end is 0.343896073130683 (PRED 0.343896073131, rounded up, correct).
  - N3 on 1..5, M=5: [0.336422629537093, 0.337864657951634] (PRED 0.337864657952, correct). Gap 0.00285703490977395 (bar 2.857e-3).
  - N3 upper ends at M=6 and M=7: 0.299163729402423 and 0.267224330282638 (PRED 0.299163729403 and 0.267224330283). The T upper ends are 0.310018650676135 and 0.283343206393501. The float LP agrees to about 1e-15.
- Fix (wording only). For N2, N3, N1L3 and N3L3, phi() uses the LOWER rational enclosure of M^(-1/3) and M^(-2/3) as if it were exact (fit_gl4.py:117-118). That is a perturbed basis, not an enclosure. The docstring claim (fit_gl4.py:23-24) that "neither rounding nor the enclosure can narrow a band" is not proved for these models. In practice the error is about 1e-40 times the conditioning, far below the 1e-15 widening, and my exact-basis run agrees to 15 digits. Reword the docstring, or state the perturbation bound.

## 2. Null design (Disclosure 2): WRONG as worded, so the evidence claim must be rescoped
Alternative nulls at fb M=5, 6, 7 (my bands; T = [0.340722, 0.343896], [0.306273, 0.310019], [0.279293, 0.283343]):
- N3 on 2..5: [0.335409, 0.344137], [0.295393, 0.309182], [0.262218, 0.280791]. This **overlaps T at all three points.**
- N3 + 1/M term (cubic) on 1..5: [0.335409, 0.344137], [0.295080, 0.310166], [0.261470, 0.283140]. **Overlaps at all three.**
- N1 on 2..5 (already in the bar), N1 + 1/M^3 on 1..5, and N2 on 2..5: all overlap T at all three points.
- The theory side is fragile too. A4 (three correction terms) on 1..5 gives low ends 0.337525, 0.301856, 0.274066. **A4 overlaps N3(1..5) at M=5** (N3 high is 0.337865).

The "longest feasible suffix" rule is uniform across models (A2 is also its longest feasible suffix), so the rule itself is not rigged. But it was picked after a seen-data sweep. Every bit of evidence rests on that one choice: N3 includes M = 1, whose bracket is pinned to 7e-10. The disclosure reports the A3 variant of the sweep but not the N3-on-2..5 variant, which wipes out all three evidence points.

N3 is also inadmissible on facts already proved. Its constant term q0 is in [-0.5208, -0.5074], so it predicts C <= 0 near M ~ 31 (rough, PROBE). Chen-Sakai prove C_M <= 15.51 (M+1)^(-2/3) for K = 2 (src/arxiv-2611.24700.txt grep line 520, eq. (19); OPENED), so C_M → 0. N1 has p0 ≈ 0.11 and fails the same way. Any null that respects that theorem must take the form M^(-2/3)(a + ...). So the only live question is the correction structure (A versus N2), and the bar itself says that is unreachable.

Also note that M = 5 is in-sample: both T and N3 were fitted through the sealed M = 5 bracket, so E_fb_M5 is an interpolation test, not a prediction.

**Plain answer: a WIN would show the seen table is not a quadratic in M^(-1/3) through M = 1. It would NOT be evidence for the M^(-2/3) law over a theory-free extrapolation.**

Fix:
- Keep the E items (frozen), but relabel them "control: N3(1..5) excluded".
- Print the N3(2..5), N3-cubic, N1-cubic and A4 bands in Sec. 2 and Sec. 3 as POST HOC context.
- Delete "A certified floor alone can tell them apart" from the magic-trick line, or replace it with "can exclude one theory-free null".
- Call T "the lead's conjectured form". Chen-Sakai prove the order only, with the lower bound only for M >= 216 (grep line 146); a limit is open (grep lines 1666-1667) and no 1/M series appears anywhere in the paper.

## 3. A2 on M >= 2, A3 on all M: CORRECT (it does not move any E outcome)
- The E outcome depends only on T_hi (which is A3's) and N3_hi. A2 sets only T_lo, which affects only the P items. Using A3 on 2..5 would still leave T disjoint from N3 at M=5, by 5.8e-5.
- The choice that does matter is the null's fit set (Sec. 2 above), not the theory's.
- Add one line: A2 is already refuted by the seen data at M = 1, yet it sits inside the scored T.

## 4. verdict_gl4.py: CORRECT WITH FIXES
- Correct as written:
  - Strict bools (sb), the -O refusal at import, per-item guards, and json.dump without default.
  - The E logic (verdict_gl4.py:296-302): WIN iff the bracket meets T and misses N3, and every other outcome FAILS.
  - Step items (307-323) are scored only when the sign is certified, using outward pow3(M+1, 2).
  - I found no path to a false WIN.
- Fixes:
  - (a) The E items are decided by the FLOOR, but floors are read from cert.py's JSON and never re-checked (verdict_gl4.py:205-210), whereas ceilings are re-run in qcert. The code also ignores floor_fb_M*.out.rc and does not compare j["R"] and j["D"] with the plan. At minimum, require rc == 0, R equal to the planned N, and D = 2^30. Better: re-run cert.py on scheme_fb_M{5,6,7}.json inside the verdict.
  - (b) PIN compares only plan["pins"] (160-162). verdict_gl4.py, run_gl4.sh and plan_gl4.json are written to hashes.txt but never checked, and the plan is loaded from the run folder's copy (141). Load the plan from HERE, check that the run copy has the same sha, and have the lead compare those three hashes.txt lines with the seal at settle.
  - (c) The PLANT=1 run without DEV=1 is not labelled. Prefix "PLANTED-" when PLANTED.txt exists.
  - (d) Minor: the "REJECTED" substring test on null transcripts (244, 259, 263) does not tie the transcript to its certificate. Acceptable, with rc == 1 also required.

## 5. Seal-field lint
- <LAB>/ladder/gl4/BAR-GL4.md:249: formula_ref :1689-1690, :1707 and :575 use the Python splitlines numbering. In editor/grep numbering those lines are the acknowledgements and a blank line. Use grep numbering: src/arxiv-2611.24700.txt:1666-1667, :1684, :567 (eq. 25), :398-405 (eq. 12), and add :520 (eq. 19). Then the Sec. 0/1 text can drop the dual-numbering note.
- BAR-GL4.md:249: add <LAB>/ladder/gl4/verdict_gl4.py:289-323 (the E and step logic) to formula_ref.
- BAR-GL4.md:252: null_not_symmetry should say that N1 and N3 both violate C → 0 (proved), so they test the seen-data shape only.
- BAR-GL4.md:257: the ceiling field should add "a WIN excludes N3(1..5) only; N3(2..5) and N2 overlap T at M = 5..7".
- BAR-GL4.md:18-21: the magic-trick line overclaims (see Sec. 2 above).

## What blocks the seal
1. Rescope the evidence language (Sec. 2 fixes). This is wording only; the frozen items and thresholds stay.
2. Verdict fixes 4(a) and 4(b).
3. Correct the formula_ref line numbers.
None of these needs a new fit, and PRED-GL4.json is unchanged.

## Next strike
Add a theorem-respecting rival as a descriptive item: N2-type t = a + e M^(-1/3) + f M^(-2/3) against A3, fitted on the same set. Report the width at fb M = 4..5 that would separate them. That is the only comparison here that can count as evidence for a "1/M series", and it tells the new floor instrument exactly what width to aim for.
