# BAR-GL5B: sealed re-certification of the M = 8, R = 20 twin scheme (feedback step 8 -> 9)

## In plain words
GL5 (39a67c221a, settled FAILED) built a new 8-ball feedback floor at grid R = 20 with 12 policy-iteration rounds.
The search tool keeps only its LAST round, and the last round was poor (0.175153057015), so the step 8 -> 9 was not
certified. The full-size reach twin of the same command, stopped after 4 rounds, had already produced a scheme that
the sealed checker certified at 0.245060990681. That value was opened only after GL5 settled, so this bar is pure
CERTIFICATION, not prediction: it pins that exact scheme file and re-runs the sealed checker on it under seal.
If the scheme certifies as before, the 8-ball feedback capacity is above the sealed 9-ball ceiling, and strict
decrease with feedback is certified at the step 8 -> 9 as well (a finite-range partial answer to the open
monotonicity question, never "monotonicity proved").

## Inputs (fixed)
- Scheme: inputs/M8_R20_it4.scheme.json, sha256 7911bd5caaa86b38ecbbd5ccb5bbc3725655ef4a38e877a5a21f7447803dcdec
  (copied byte-for-byte from gl5/dev/twin_M8_R20/blind/twin.scheme.json; rsdp.py on dp_M8_N10_L2.npz, R = 20, --iters 4).
- Positive control scheme: inputs/c3.scheme.json, sha256 6ee137363b9aef929821548a868a7dad0e6329a4a960a5a9cec0c889ebc9b68f
  (GL5 main run C3, half policy at M = 3; sealed certified_lower 0.219360937770).
- Checker: <LAB>/ladder/gl3a/floor/cert.py, sha256 ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972 (sealed, unchanged).
- Mutation helper: <LAB>/ladder/gl4b/seal/gl4butil.py, sha256 5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab.
- Comparator: U_9 (feedback, every initial state) = 0.243461463557, the certified_upper of GL5 item CE9 (sealed 39a67c221a, item HOLD, rounded upward).

## Scored items
| item | passes if | FAILED means |
|---|---|---|
| PIN | the scheme, the C3 scheme, cert.py and gl4butil.py have exactly the shas above | an input changed |
| C3 | sealed cert.py on the C3 scheme: VALID, certified_lower_exact = 21936093777/100000000000 | checker or environment broken |
| C4 | the twin scheme with one reachable point deleted (gl4butil drop_point): cert.py REJECT with a reason starting "closure fails" | the checker accepts a broken scheme at full size |
| RC8T | sealed cert.py on the pinned twin scheme: VALID, M = 8, R = 20, certified_lower_exact = 245060990681/1000000000000 (CERTIFICATION, value seen) | the twin certificate does not reproduce |
| STEP_fb_8to9 | Fraction(RC8T certified_lower_exact) > Fraction("0.243461463557") strictly (expected margin 0.001599527124) | strict decrease 8 -> 9 with feedback not certified |
| STEP_NULL | the scorer refuses L = U_9 and L = U_9 - 1e-12 | the step scorer is not strict |
Every item is wrapped; an exception records that item FAILED and scoring continues. HOLD iff every item passes.

## Convention
Floors are for the known initial state, for every s0 (PCVW Thm 3); a Dabora-Goldsmith prefix of x = 0 transfers them to Chen-Sakai's worst initial state (BAR-GL1 items 5-6, <LAB>/ladder/gl1/BAR-GL1.md:15-37). Ceilings are valid for every initial state.

## Descriptive only
Wall time and peak memory of each checker call. The GL5 final-iterate floor 0.175153057015 (for the record).

## Disclosure
The lead saw 0.245060990681 before writing this bar (after GL5 settled). Nothing here is a prediction. The rsdp keep-last
defect is logged as a GL5 slip; the keep-best fix is a separate instrument change for later rungs.

## Seal fields
formula_ref: <LAB>/ladder/gl1/BAR-GL1.md:15-37; <LAB>/ladder/gl3a/floor/cert.py:1-19; <LAB>/src/arxiv-2611.24700.txt:1707
calibrated_on: 39a67c221a
depends_on: 39a67c221a, 51dd50b2c2, eece89e8b1, 8c92f1788e
null_not_symmetry: C4 deletes one reachable point, which breaks the closure the floor theorem needs (a structural defect, not a relabel); STEP_NULL feeds L equal to and just below U_9, where a strict decrease is false
target_form: exact rational 245060990681/10^12 as a floor (rounded down by cert.py), compared strictly against 0.243461463557 rounded up
parameters: M = 8, R = 20 fixed - this bar re-checks one pinned certificate; the M and R sweep lives in GL4B/GL5
instruments: run_gl5b.sh, verdict_gl5b.py
tolerances: none - exact rational comparison; margin 1.6e-3 against U_9
ceiling: true C_8 lies below U_8 = 0.261608372434 (GL5 CE8); this floor sits 0.0165 under it
toy_model: C3 half policy at M = 3 with closed form 0.219360937770433568... (GL5 C3) through the same cert.py
