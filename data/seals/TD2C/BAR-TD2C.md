# BAR-TD2C (READY TO SEAL): two seats' M = 2 grabbag feedback ceilings, each checked by the other seat's checker

Route (c) of DESIGN-TRAPDOOR2.md. Rewritten 2026-12-18 by the TD2C seal-prep seat for the lead to seal. Applies
REFEREE-TD2C.md (FIXES THEN SEAL) and the gate gate/PRIOR-ART-TD2C-2026-12-18.md.

## In plain words
Two seats each built a certificate saying "the two-ball bag (M = 2) cannot carry more than about 0.543 bits per
use, even with feedback". Each seat also wrote its own exact checker. So far each certificate has only been checked
by its own seat's checker (plus the referee's re-check of seat A). This bar swaps them: seat A's checker reads seat
B's certificate, and seat B's checker reads seat A's. Both must say VALID, and the bound must sit below the trapdoor
floor, both ours (0.57493196741) and the older published one (0.572). Two known-answer checks and three broken
certificates make sure both checkers can still say no.

**Not blind, and what is fresh.** Each seat already ran its own checker on its own certificates, so the per-seat
numbers are known (PROOF-TD2C.md, seatB_td2c/REPORT.md). What has NOT been run is every cross-run below: seat A's
checker on seat B's files, seat B's checker on seat A's files, and every null under either checker. The prep seat
ran only the adapters (format conversion and the two null builders) and the checkers' own file loaders, to confirm
parsing; no checker verdict on any cross or null input has been seen.

## Claim (worded as the gate allows; K = 2 throughout)

C_{2,2} <= C^fb_{2,2} <= U_2 < 0.572 <= C_{1,2}, and C_{1,2} >= 0.57493196741, for Chen-Sakai's binary grabbag
channel (arXiv:2611.24700 eq. (12)) under their worst-initial-state criterion (14). This is the first resolved
instance (K = 2, M = 1 to 2) of the question they leave open (src/arxiv-2611.24700.txt:1684), not monotonicity. The
method is the published duality upper bound (Chen-Sakai refs [43], [44]; arXiv:1911.02113; arXiv:2401.05102); only
the M = 2 numbers are new. No feedback-against-feedback claim is scored here (see PROOF-TD2C.md Section 3).

## Instruments

- Proof: trapdoor2/td2c/PROOF-TD2C.md (Steps 1-6; Section 3 for the two floor chains).
- Seat A checker: trapdoor2/td2c/verify_fb_dual.py (exact Fractions, Arb 192-bit logs rounded up to 2^-64,
  self-tests S1-S3 on every call; `--claim U` exits 1 and prints REJECTED if any state-action violates (B)).
- Seat B checker: seatB_td2c/certify.py (Arb 256-bit balls, every inequality at the lower end of its ball; prints
  VALID or REJECTED).
- Adapter: td2c_xcheck/convert.py (A <-> B format, exact rationals, round-trip self-check on every call; refuses a
  non-de-Bruijn B graph). Null builder: td2c_xcheck/mknull.py. Neither checker is edited.
- Run script: trapdoor2/td2c/run_td2c.sh (writes <LAB>/td2c_runs/, refuses if it exists).
- Verdict: trapdoor2/td2c/verdict_td2c.py td2c_runs (selftest `--selftest`: 1 good set HOLDs, 12 bad sets each fail
  exactly the item they break, verdict.json bools are real bools; passed 14/14 before sealing).

Certificates (inputs, hashed at seal):
| name | file | M | k | stated gain U (the seat's own value, rounded up) |
|---|---|---|---|---|
| A_M2_k1 | trapdoor2/td2c/certs/cert_M2_k1.json | 2 | 1 | 0.574062957915 |
| A_M2_k2 | trapdoor2/td2c/certs/cert_M2_k2.json | 2 | 2 | 0.554394152747 |
| A_M2_k8 | trapdoor2/td2c/certs/cert_M2_k8.json | 2 | 8 | 0.543264360099 |
| B_M2_k12 | seatB_td2c/certs/cert_M2_k12.json | 2 | 12 | 0.5426110740845 |
| A_M1_k8 | trapdoor2/td2c/certs/cert_M1_k8.json | 1 | 8 | 0.694750734145 |
| B_M1_k12 | seatB_td2c/certs/cert_M1_k12.json | 1 | 12 | 0.6942641276799 |

"VALID under A" means: verify_fb_dual.py with `--claim U` prints the right M and k, all self-tests PASS, "claim U =
<U>: ACCEPTED", "VERDICT: PASS", exit 0, and its printed U_up is at most U + 1e-12 (A prints 12 decimals rounded up).
"VALID under B" means: certify.py on the B-format file with rho = U prints "VALID | all ..." and "rho = <U>".
"REJECTED under A" means "claim U = <U>: REJECTED (n violated state-actions)" with n >= 1, "VERDICT: FAIL", exit 1,
self-tests still PASS (a crash is not a rejection). "REJECTED under B" means "REJECTED | violated at ..." (a
violated inequality, not a format refusal), with rho = U.

## Scored items (verdict_td2c.py; exact rational checks, no float thresholds)

| id | statement |
|---|---|
| K0 | constants: 0.57493196741 <= sealed floor endpoint 0.57493196741521; 0.572 < 0.57493196741; 0.6942419136 < log2 phi (60-digit Decimal); each n1 claim equals the stated gain minus exactly 1e-12; each headline stated gain < 0.572; the A_M2_k1 gain < 0.57493196741 |
| C0 | every adapter step (convert.py, mknull.py) exits 0; every conversion prints "round-trip exact: PASS" |
| X A_M2_k2, X A_M2_k8, X B_M2_k12 | the certificate is VALID under A and VALID under B at each of U = stated gain, U = 0.57493196741, U = 0.572 (six checker runs each) |
| X A_M2_k1 | the 6-state certificate is VALID under A and under B at U = stated gain and U = 0.57493196741 (it is not expected to clear 0.572) |
| PC A_M1_k8, PC B_M1_k12 (positive control) | M = 1 (the trapdoor, whose known-state feedback capacity is exactly log2 phi, Permuter-Cuff-Van Roy-Weissman): VALID under both checkers at its stated gain; REJECTED under both at U = 0.6942419136 (log2 phi rounded down); A's printed U_up >= 0.6942419136 in both runs |
| N1 (three headline certs) | rho lowered by 1e-12 (U = stated - 1e-12): REJECTED under A and under B |
| N2 (three headline certs) | one perturbed test-law entry (mknull.py --kind perturbQ), U = stated: REJECTED under A and under B |
| N3 (three headline certs) | the M = 2 certificate read as M = 1 (mknull.py --kind asM1), U = stated: REJECTED under A and under B |

**HOLD iff all 17 items PASS. FAILED if any item fails**, including a missing transcript, a crash, a Traceback, a
claim that differs from the plan, or a wrong exit code. An item that errors is scored FAIL and the others are still
scored. If X passes for one seat's certificates but not the other's, the bar is FAILED and the claim may be quoted
only on the passing seat's certificates through its own checker (as before this bar), not as cross-checked.

## Seal fields

Line numbers in `formula_ref` are lab.py's (Python `splitlines()`). In the two PDF text dumps they run a few lines
above grep/editor numbers because of form feeds (for example Chen-Sakai eq. (12) is splitlines line 404, grep line
398). The prose here and in PROOF-TD2C.md, the referee and the gate use grep numbers.

```
formula_ref:       src/arxiv-2611.24700.txt:404; src/arxiv-2611.24700.txt:407-408; src/arxiv-2611.24700.txt:411-424; src/arxiv-2611.24700.txt:435-441; src/arxiv-2611.24700.txt:454; src/arxiv-2611.24700.txt:1642-1644; src/arxiv-2611.24700.txt:1707; src/arxiv-2611.24700.txt:1805; src/arxiv-2611.24700.txt:48; src/arxiv-2611.24700.txt:130; src/arxiv-2611.24700.txt:169; src/arxiv-1911.02113.txt:507-509; trapdoor2/td2c/PROOF-TD2C.md:40-45; trapdoor2/td2c/verify_fb_dual.py:34-41; trapdoor2/td2c/verify_fb_dual.py:86-100; trapdoor2/td2c/verify_fb_dual.py:111-112; seatB_td2c/certify.py:44-66
calibrated_on:     2cbf9db44e (item P1 HOLD: the certified trapdoor floor endpoint, used here rounded down); the other two thresholds (the literature trapdoor floor in bits and log2 phi) are published values cited in formula_ref and target_form, not lab numbers
depends_on:        2cbf9db44e (BAR-PUSH1: item P1 HOLD gives the floor; the bar FAILED as a whole on control N2), 086dd515e0 (AMENDMENT-PUSH1b: replacement live control N2b HOLD)
null_not_symmetry: N1 lowers the claimed gain U by 1e-12 below the seat's own value, which is its exact maximum rounded up to 12 or 13 decimals, so the binding state-action must now violate (B); N2 moves one test-law entry T(1|c), at the context c of the float-binding row, halfway to the boundary away from that row's W(1|z,x); cross-entropy is strictly convex in T(1|c) with its minimum at W(1|z,x), so that row's value rises by far more than the 1e-12 slack and (B) fails at the old U; N3 reads the M = 2 certificate as M = 1 (h rows z = 0, 1 kept), and every valid M = 1 certificate has gain >= C^fb_1 = log2 phi > 0.69 > every M = 2 claim, so the old U must be rejected; none of the three maps a valid certificate to a valid one
target_form:       each headline certificate is VALID at U = 0.572 exactly and at U = 0.57493196741 exactly (exact rational inequality (B) at every state-action); claimed gains are decimals rounded UP; floor 0.57493196741 = sealed endpoint 0.57493196741521 rounded DOWN; positive-control reject point 0.6942419136 = log2 phi rounded DOWN
parameters:        M = 1, 2; k = 1, 2, 8, 12; checker = A (verify_fb_dual.py), B (certify.py); claimed U = stated, 0.57493196741, 0.572; null = n1, n2, n3
instruments:       trapdoor2/td2c/run_td2c.sh trapdoor2/td2c/verdict_td2c.py trapdoor2/td2c/verify_fb_dual.py seatB_td2c/certify.py td2c_xcheck/convert.py td2c_xcheck/mknull.py
tolerances:        none - every check is an exact rational or rigorous-interval inequality; the only slack is print rounding (A prints U_up at 12 decimals rounded up, so U_up <= U + 1e-12 is accepted), which is below 1e-11 against a margin of at least 0.0287 bits to 0.572
ceiling:           C^fb_{2,2} itself is unknown; the order-k dual is not converged in k (seat B: 0.54656 k=4, 0.54325 k=8, 0.54282 k=10, 0.54261 k=12, drops halving per step) and a non-rigorous belief-policy Monte Carlo reaches about 0.5405, so the true value probably lies in about [0.540, 0.5426]; the bar needs only U_2 < 0.572, with 0.029 bits to spare
toy_model:         M = 1 (trapdoor, exact known-state feedback capacity log2 phi) through both checkers as items PC; earlier own-seat runs: verify_fb_dual.py M = 1 k = 1 gave 0.7048455 >= log2 phi (trapdoor2/td2c/logs_verify.txt) and certify.py on seat B's 9-node M = 1 belief graph sits 1.96e-10 above log2 phi (seatB_td2c/controls.log); the 6-state M = 2 k = 1 certificate was checked by hand (REFEREE-TD2C.md Claim 3)
```

memcap and time: every Python call runs under memcap 6 GB and `timeout 590`; 48 checker runs and 32 adapter steps,
the largest being seat A's checker on the 12288-state files (expected about 1-2 min each, about 15-25 min in all).

## Run and score (for the lead, after sealing)

1. `py -3.11 <MEMCAP> 1 py -3.11 <POCKETLAB>/lab/tools/lab.py launch-check <LAB>/BAR-TD2C.md`
2. `bash <LAB>/trapdoor2/td2c/run_td2c.sh` (background, with a watcher; it ends by running the verdict)
3. Read td2c_runs/verdict.out and verdict.json; settle the seal with the item outcomes.

## Side reading (not a prediction)

M = 3, k = 8 (seat A): U_up <= 0.4515750. That is above the float M = 2 lower context 0.4221, so the next step
(K = 2, M = 2 to 3) still needs a feedforward ceiling or a worst-state M = 2 floor, as DESIGN-TRAPDOOR2 said.
