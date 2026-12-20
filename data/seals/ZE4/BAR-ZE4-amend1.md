# BAR-ZE4 amendment 1 (disclosure only; no scored item, threshold or instrument changes)

## In plain words
The referee of PROOF-C1 (<LAB>/zeroerror/REFEREE-PROOF-C1.md, item 7) found that the parent
BAR's `parameters` justification overstates a fact. The parent says M=4 is "the only bag size where the min
over splits switches between (3,3) and (2,4) infinitely often". That is not established: for u <= 1500 the
non-balanced split still strictly wins at M = 4, 8, 10, 12 (498, 595, 496, 635 times), while for
M = 2, 5, 6, 7, 9, 11 the last strict win is at u = 5, 10, 17, 13, 21, 33. Both "infinitely often" and
"finitely many" are NUMERICAL observations. Corrected reason for choosing M=4: it is the smallest M at which the
non-balanced split keeps winning strictly in the computed range, and its game values beyond T=18 were never computed.

Also corrected (wording in PROOF-C1, not in this BAR): at T=20 only the (2,4) split attains 43 (2N(17) = 44);
the two splits tie at T=21 (54).

Scored items P19-P24, the control, the nulls, the instrument and the verdict script are unchanged.

## Seal fields
formula_ref: <LAB>/zeroerror/proof/nstar.py:19-31
calibrated_on: none - disclosure amendment, no thresholds
depends_on: 48fd9c2bff
null_not_symmetry: unchanged from parent (NULL-33, NULL-24 differ from the prediction at T=19, 20, 24)
target_form: unchanged from parent - six exact integers 32, 43, 54, 64, 86, 107
parameters: M = 4 fixed - smallest M whose non-balanced split keeps winning strictly for u <= 1500 (NUMERICAL); game values T >= 19 never computed before the parent seal
instruments: unchanged (ze_chip2fast.py, run_ze4.sh, verdict_ze4.py)
tolerances: none - exact integers
ceiling: unchanged (N(T) <= 2^{T/3})
toy_model: unchanged (M=1 Fibonacci)
