# BAR-ZE4: exact zero-error feedback message counts, M=4, T=19..24

## In plain words
With feedback, a 4-ball bag (two colours, known start) can deliver N(T) messages with zero error in T uses.
Theorem A (PROOF-C1-2026-12-19.md) says N(T) follows a min-over-splits recursion. Nobody has computed
N(T) for M=4 beyond T=18. We write the six predicted values now, then run the ORIGINAL brute-force game
solver (written before the proof, by a different seat, sharing no code with the recursion) to T=24.

## Predictions (exact integers; any mismatch at a reached T = FAILED for that item)
N(T) is the solver's value for EVERY start position j=0..4 (all five must equal the prediction).
- P19: N(19) = 32
- P20: N(20) = 43
- P21: N(21) = 54
- P22: N(22) = 64
- P23: N(23) = 86
- P24: N(24) = 107
Required: P19, P20, P21 (unreached = FAILED on coverage). P22-P24: scored if reached within the wall-clock
cap (8 h); unreached = UNREACHED (not scored; reported).
Overall HOLD iff every required item HOLDS, every reached optional item HOLDS, and the control holds.

## Control (positive): the solver run must reproduce the already-seen table for T=1..18:
1 1 1 1 2 2 2 3 4 4 6 7 8 11 14 16 22 27 (all five start positions each), else VOID.

## Theory-free nulls (scored; each is expected to be REFUTED by the data)
- NULL-33 (balanced recursion only, the earlier conjecture's form): N(T) = 2 N(T-3) -> N(20)=44, N(24)=108.
  Differs from the prediction at T=20 and T=24.
- NULL-24 ((2,4) recursion only): N(T) = N(T-2)+N(T-4) -> N(19) = 22+14 = 36. Differs at T=19.
A null "survives" if the solver matches it at every T where it differs from the prediction.
Descriptive only: run time per T, peak memory.

## Seal fields
formula_ref: <LAB>/zeroerror/proof/nstar.py:19-31
calibrated_on: none - exact integer predictions from a proved recursion; no thresholds calibrated
depends_on: none - first sealed test of the zero-error lane (seen table T<=18 in <LAB>/zeroerror/fast_M4_long.txt)
null_not_symmetry: NULL-33 and NULL-24 are different recursions (different splits) giving different integers at T=19, 20, 24; not relabelings
target_form: six exact integers N(19..24) = 32, 43, 54, 64, 86, 107
parameters: M = 4 fixed - the only bag size where the min over splits switches between (3,3) and (2,4) infinitely often (PROOF-C1 correction); smaller M are already tabulated
instruments: <LAB>/zeroerror/ze_chip2fast.py (sha256 b687cefdcbfc69f6...), run_ze4.sh, verdict_ze4.py
tolerances: none - exact integer equality
ceiling: N(T) <= lambda_4^T with lambda_4 = 2^{1/3} (Theorem B); 2^{24/3} = 256 >= 107
toy_model: M=1 same solver reproduces Fibonacci (PCVW known result), chip_M1.txt / fast_M1.txt
