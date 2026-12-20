# BAR-ZE5: finish the sealed ZE4 predictions N(21..24), M = 4, with a faster independent solver

## In plain words
BAR-ZE4 (seal 48fd9c2bff) sealed six exact predictions for the zero-error feedback message count of the 4-ball bag.
Its run confirmed N(19) = 32 and N(20) = 43 but ran out of its 8 h cap during T = 21 (settled FAILED on coverage).
A new solver, ze5 (C, written from the game rules by a seat that never saw the recursion code or the T >= 21
predictions), reproduces the whole seen table T = 1..20 in 17 s. This bar scores the four UNCHANGED ZE4 predictions
for T = 21..24 with that solver. The predictions below are copied verbatim from BAR-ZE4.md (sealed before any
T >= 21 value existed); nobody has seen a solver value for T >= 21.

## Predictions (exact integers, every start position j = 0..4 must equal the prediction)
- P21: N(21) = 54
- P22: N(22) = 64
- P23: N(23) = 86
- P24: N(24) = 107
Each item is scored on its own. A level that is not reached within the wall cap is UNREACHED (= FAILED on coverage).
Overall HOLD iff the control holds and all four items HOLD.

## Control (positive, must hold or the run is VOID)
The same run must reproduce T = 1..20: 1 1 1 1 2 2 2 3 4 4 6 7 8 11 14 16 22 27 32 43, all five start positions
equal at every T (the all-start equality is itself a check: the solver computes each start separately).

## Theory-free nulls (scored; each is expected to be REFUTED)
Both are recursions applied to the solver's own measured values (no theory):
- NULL-33: N(T) = 2 N(T-3). Agrees with the prediction at T = 21, 22, 23; differs at T = 24 (108 vs 107).
- NULL-24: N(T) = N(T-2) + N(T-4). Differs from the prediction at T = 22 (70 vs 64), 23 (91 vs 86), 24 (118 vs 107).
A null is REFUTED if the measured value differs from it at some T where it differs from the prediction.
Evidence note: T = 21 discriminates neither null (both give 54; PROOF-C1 / ZE4 amend1: the two splits tie there).

## Negative controls
- verdict_ze5.py --selftest: an honest synthetic log scores HOLD; mutations (one value off at each of T = 21..24,
  one start position different, a control value off, a missing level, a truncated log) must each be caught.
- Independence: ze5.c shares no code with ze_chip2fast.py or with proof/nstar.py (seat report ze5/REPORT.md);
  its cross-check against the original solvers found 0 mismatches at T = 1..13 (ze5/crosscheck_log.txt).

## Run
run_ze5.sh: `ze5.exe 24 <run dir> lastonly` under memcap 3 GB, wall cap 3 h (timeout 10800), then the verdict.
Projected cost (seat measurement, not run): central ~18 min, pessimistic ~2.5 h for N(24).
Descriptive only: per-level time, nodes, peak memory.

## Seal fields
formula_ref: <LAB>/zeroerror/proof/nstar.py:19-31
calibrated_on: none - exact integer predictions copied unchanged from sealed BAR-ZE4 (48fd9c2bff); no thresholds
depends_on: 48fd9c2bff
null_not_symmetry: NULL-33 and NULL-24 are different recursions (different splits) giving different integers at T = 22, 23, 24; not relabelings
target_form: four exact integers N(21..24) = 54, 64, 86, 107
parameters: M = 4 fixed - continuation of the sealed ZE4 test at the same bag size; other M are tabulated or out of scope
instruments: <LAB>/zeroerror/ze5/ze5.c, <LAB>/zeroerror/ze5/ze5.exe, run_ze5.sh
tolerances: none - exact integer equality
ceiling: N(T) <= lambda_4^T with lambda_4 = 2^{1/3} (Theorem B); 2^{24/3} = 256 >= 107
toy_model: control T = 1..20 reproduced by the same binary in the same run
