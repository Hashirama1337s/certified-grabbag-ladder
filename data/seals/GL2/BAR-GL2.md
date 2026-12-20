# BAR-GL2 (READY TO SEAL): C_3 < C_2 and C_4 < C_3 for the binary grabbag channel, without feedback, worst initial state

Grabbag ladder, rungs 2 and 3. Prepared 2026-12-18 by the GL2 seal-prep seat, for the lead to seal.
- It applies REFEREE-GL2.md (FIXES THEN SEAL): fixes 1a, 1b, 2a, 2b, 3a, 3b and 3c, and P1 run on Instrument A.
- It applies the gate gate/PRIOR-ART-GL2-2026-12-18.md (A OPEN; B and C PARTIAL) and the lead's two requirements:
  - the worst-state floor is a scored item (WS);
  - the method is worded as an extension of 1911.02113 Sec. IV-B.
- Proof: PROOF-GL2.md (this folder). The probe files in ladder/gl2/ are not edited.

## In plain words

A bag holds M balls. Each use, you drop a ball in and a random ball falls out; the colour that falls out is what
the receiver sees. Chen and Sakai left open whether a bigger bag always lets less through. We settle two steps of it
with four exact certificates:
- **Rung 2.** No code gets more than 0.371563749856 bits per use through a 3-ball bag. A simple source gets at least
  0.4137170125 through a 2-ball bag. Gap 0.042.
- **Rung 3.** The 4-ball bag is capped at 0.309695905236. The 3-ball bag gets at least 0.332480967845. Gap 0.023.

Each certificate is checked twice:
- by this seat's exact checker;
- by the hostile referee's own checker, written a different way and copied here byte for byte.

Two known answers must come out right:
- the published trapdoor ceilings (M = 1);
- the lab's sealed trapdoor floor.

Eight broken inputs must be refused by both checkers.

**Not blind.** This prep seat ran every item below in dev (seal/dev/dryrun, verdict HOLD 22/22), so the numbers are
known. The sealed run is a reproducibility record on hashed instruments and inputs. It is not a prediction. The
only fresh part is that the run happens on the files as hashed at seal time.

## Claim (worded as the gate allows; K = 2)

For Chen-Sakai's binary grabbag channel (arXiv:2611.24700 eq. (12)), without feedback, under their worst-initial-state
criterion (14):
- C_3 <= 0.371563749856 < 0.4137170125 <= C_2;
- C_4 <= 0.309695905236 < 0.332480967845 <= C_3.

These are the K = 2 steps M = 2 -> 3 and 3 -> 4 of the question they leave open (src/arxiv-2611.24700.txt:1707). They
are not monotonicity in M.

**Ceiling method.** We extend the finite collapse of arXiv 1911.02113 Sec. IV-B (eq. 13) from input-driven to all
unifilar channels, by revealing s_{t-k-1}. This is a relaxation of their Theorem 3, not a new kind of bound. The
lab's part is the finite certificate, checkable in exact arithmetic, and a proof without indecomposability.

**Floor method.** The genie lower sandwich L_N of a rational order-1 Markov source, moved to the worst initial state
per starting pair (input state, bag) with penalty log2 6 (M = 2) or log2 8 (M = 3). This uses Chen-Sakai eq. (102),
CITED.

**Context.** The only published M >= 2 number is the zero-error floor 1/(M+1) bit (Chen-Sakai Sec. V-A, citing
Ahlswede-Kaspi 1987; known-state convention). It cannot separate either rung: 1/3 < 0.3716 and 1/4 < 0.3097.

## Instruments

| role | file (all in ladder/gl2/seal/) | notes |
|---|---|---|
| Instrument A, ceiling | verify_collapsed_gb.py | any M, K. Exact integers plus arb 256-bit logs rounded up to 2^-64; prints rho_up ROUND_CEILING at 12 and 15 dp. Self-tests S1/S3/S4 on every call; `--claim U` exits 1 and prints REJECTED unless rho_up <= U exactly |
| ref ceiling checker | ref_ceil.py | the GL2 referee's. Closed-form kernel, forward propagation, D as whole arb balls; prints rho_up rounded up to 15 dp. Copied unmodified; pinned in REF-PINS.sha256 |
| Instrument B, floor | cert_floor_gb.py | exact pi (rank-checked uniqueness), integer word weights, arb 512-bit logs; prints the lower endpoint ROUND_FLOOR at 12 and 15 dp. Self-tests F1-F3; `--claim L` exits 1 unless endpoint >= L |
| ref floor checker | ref_floor.py | the GL2 referee's. fmpq_mat A_y, rank-checked pi, matrix products; prints the lower endpoint rounded down to 12 dp. Copied unmodified; pinned in REF-PINS.sha256 |
| null builder | mknull_gb.py | writes the two file nulls; prints no bound |
| run | run_gl2.sh | writes <LAB>/gl2_runs/; refuses if that folder exists |
| verdict | verdict_gl2.py | `--selftest`: the good set HOLDs, 18 bad sets each fail exactly their item, and the json bools are real bools: 20/20 before sealing |

**Pins.** REF-PINS.sha256:
- ref_ceil.py = 661d22241f0f19bf3ae258d3eaa6885feef7659035b95204d9b135905fa91410;
- ref_floor.py = 39c89809f5c552bbfdb09eb116d2b1b38ee2f2c022fc89adbab794ef9315181e.

Each is identical to the referee's scratch folder original.

**Reading of the two ref checkers.** They have no claim flag.
- "VALID under ref_ceil" means its printed 15-dp rounded-up value is <= U. U has at most 12 decimals, so this holds
  iff the exact value is <= U. "REJECTED" means printed > U.
- "VALID under ref_floor" means its printed 12-dp rounded-down value is >= L. L has at most 12 decimals, so this
  holds iff the exact endpoint is >= L. "REJECTED" means printed < L.

**Inputs (hashed at seal; the run re-hashes them into gl2_runs/hashes.txt).**
- certs/cert_M3_k2.json: a byte copy of ladder/gl2/probecert_M3_k2.json.
- certs/cert_M4_k3.json: built by dev/mkcert.py from ladder/gl2/T_M4_K2_k3.npy, with h from a float RVI. Any T and h
  give a valid bound.
- certs/cert_M2_k2.json: consistency only.
- certs/cert_M1_k1.json: a copy of probecert_M1_k1.json.
- theta/theta_o1_f3_14.txt, theta_o1_f1_6.txt, theta_o1_f1_4.txt (the null input), and theta_k4_LB1.txt (a byte copy
  of lead/theta_k4.txt).
- M = 1 certificates:
  - published release data/milestones/ and data/ceiling/: k7, k11, k13, k15_sm, k15_cont;
  - build-ub3/certs/: k3_opt, k4_cvx, k8_cvx. These are the referee's P1 targets. They are not in the published data
    folder, but their 15-dp values appear in the published transcripts/ceiling-referee/run_small.out (k3, k4) and in
    build-ub3/logs/verify_cvx_k8_10.log (k8).
  - The published k7, k11 and k15_sm files are byte-identical to their build-ub3 copies.

## Scored items (verdict_gl2.py; exact rational checks, no float thresholds)

| id | statement |
|---|---|
| K0 | constants:<br>- margins L2 - U3 >= 0.01 and L3 - U4 >= 0.01, exactly;<br>- each N1 claim = stated - 1e-12; each N5 claim = stated + 1e-10;<br>- zero-error 1/3 < U3 and 1/4 < U4 (the literature cannot separate either rung);<br>- the TD2C M = 3 feedback reading 0.4515750 >= U3;<br>- the floors are below the consistency ceilings |
| WS | worst-state transfer (PROOF-GL2 Lemma WS), for each floor:<br>- the hidden-state count from Instrument B, and the referee checker's exact pi, both have exactly 2(M+1) pairs (6 at M = 2, 8 at M = 3);<br>- pi sums to 1 and is >= 0;<br>- the explicit finite-n bound B_n = ((n-N+1) L - (N-1) - 2 log2(2(M+1)))/n, with log2 rounded up, exceeds the next rung's ceiling at some n0 <= 10^4 (n0 computed exactly) |
| X C3 ceiling | cert_M3_k2: A prints rho_up <= 0.371563749856 and accepts claim 0.371563749856 (rc 0, self-tests PASS, argmax (2, '11', 0)); ref_ceil 15 dp <= claim and equal to A's 15 dp |
| X C4 ceiling | the same for cert_M4_k3 at 0.309695905236 (argmax (0, '001', 1)) |
| X C2 floor | M = 2, f = 3/14, N = 8: B accepts 0.4137170125; ref_floor 12 dp >= claim and equal to B's 12 dp |
| X C3 floor | M = 3, f = 1/6, N = 10: the same at 0.332480967845 |
| SEP rung 2, SEP rung 3 | floor - ceiling >= 0.01 from the printed values of each checker pair: (A, B) and (ref_ceil, ref_floor) |
| PC1 (positive control) | M = 1 trapdoor certificates:<br>- A reproduces the published 15-dp value and argmax for k3, k4, k7, k8, k11, k13, k15_sm and k15_cont: 0.578638551235890, 0.576155708535299, 0.575232734722443, 0.575133916824167, 0.575008505467843, 0.574977689196035, 0.574968594274944, 0.574968285760847;<br>- ref_ceil reproduces the 15-dp value for k3-k13. Its argmax is not scored: ties break differently, e.g. k13) |
| PC2 | M = 1, k = 1: both ceiling checkers give a value in [log2(3/2), log2(3/2) + 1e-6]. log2(3/2) is the known trapdoor ceiling (1911.02113 Thm 7, via Chen-Sakai line 48-49) |
| PC3 | Instrument B on the sealed LB1 input (lead/theta_k4.txt, M = 1, N = 14) prints the 15-dp rounded-down endpoint 0.574129234755855, equal to sealed fac3ef4afd, with 32 hidden pairs |
| PC4 | consistency:<br>- the M = 2, k = 2 ceiling (both checkers, A accepts 0.440224755860) >= the M = 2 floor;<br>- the M = 3 ceiling (ref) >= the M = 3 floor |
| N1 M3, N1 M4 (null) | claim = stated - 1e-12: A REJECTS (rc 1, n >= 1 violated state-actions); ref_ceil's 15-dp value > that claim |
| N2 M3, N2 M4 | perturbed test law (mknull --kind perturbT at the binding row): REJECTED by A and by ref_ceil at the stated claim |
| N3 M3, N3 M4 | the M-ball certificate read as an (M-1)-ball certificate (mknull --kind asM): REJECTED by both at the stated claim |
| N4 F2, N4 F3 | perturbed input f = 1/4 at the stated floor claim: REJECTED by B and by ref_floor |
| N5 F2, N5 F3 | floor claim raised by 1e-10 (0.4137170126; 0.332480967945), above the true endpoint: REJECTED by B and by ref_floor |

**HOLD iff all 22 items PASS. FAILED if any item fails.** That includes:
- a missing transcript, a Traceback or a wrong exit code;
- a claim line that differs from the plan;
- a failed self-test.

An item that errors is scored FAIL, and the others are still scored.

**Partial outcomes.**
- If only the rung-3 items fail (X C4 ceiling, X C3 floor, SEP rung 3, N* M4, N* F3), the bar is FAILED. Rung 2 may
  then be quoted only through an amendment sealed before any rerun.
- If the WS item fails, neither floor may be quoted under the worst-state criterion.

## Seal fields

Line numbers in `formula_ref` are lab.py's (`splitlines()`). Grep numbers in the prose of REFEREE-GL2.md and the probe
run a few lines lower in the two PDF text dumps.

```
formula_ref:       src/arxiv-2611.24700.txt:404-408; src/arxiv-2611.24700.txt:411-424; src/arxiv-2611.24700.txt:435; src/arxiv-2611.24700.txt:443-450; src/arxiv-2611.24700.txt:1803-1810; src/arxiv-2611.24700.txt:1794-1798; src/arxiv-2611.24700.txt:1707; src/arxiv-2611.24700.txt:1556-1558; src/arxiv-2611.24700.txt:48-49; src/arxiv-1911.02113.txt:319-325; src/arxiv-1911.02113.txt:409-424; ladder/gl2/seal/PROOF-GL2.md:82-89; ladder/gl2/seal/PROOF-GL2.md:139-162; ladder/gl2/seal/verify_collapsed_gb.py:58-66; ladder/gl2/seal/verify_collapsed_gb.py:108-126; ladder/gl2/seal/verify_collapsed_gb.py:271; ladder/gl2/seal/cert_floor_gb.py:38-46; ladder/gl2/seal/cert_floor_gb.py:223-224
calibrated_on:     fac3ef4afd (TRAPDOOR-LB1 HOLD: the PC3 target); the PC1 targets come from the published release's verifier transcripts <V1-REPO>/transcripts/milestones/verify_k13_ipsym.log and <V1-REPO>/transcripts/ceiling-referee/run_small.out (published and refereed, not lab-sealed files) and <LAB>/build-ub3/logs/verify_cvx_k8_10.log for k8; the PC2 value is a published constant; the separation margin rule was fixed in the seat brief before this bar was written
depends_on:        fac3ef4afd (TRAPDOOR-LB1 HOLD: PC3 reproduces its sealed floor), 54848262bc (TRAPDOOR-TD2C HOLD: K0 reads its M = 3, k = 8 feedback-ceiling side reading as a consistency check only)
null_not_symmetry: N1 lowers the claim 1e-12 below the exact maximum rounded up to 12 dp (exact 0.371563749855404 / 0.309695905235462), so the binding state-action must exceed it; N2 moves T(1|q), at the most likely output context q of the binding row, halfway to the far boundary from m_q = E[W(1|Z_k,a) | q]; that row's cross-entropy is strictly convex in T(1|q) with its minimum at m_q, so the row's residual rises by far more than the 6e-13 print slack and the old claim fails (dev: 0.6728 and 0.5664); N3 reads the M-ball file as an (M-1)-ball file, and every valid (M-1)-ball ceiling is >= C_{M-1} >= our floor (0.4137 or 0.3325) > the claimed M-ball ceiling, so the claim must fail; N4 changes the source law (f = 1/4), which changes L_N (dev 0.4102 and 0.3173, below the claims); N5 raises the floor claim 1e-10 above the claim, which is above the true endpoint (0.413717012566314, 0.332480967845802) by more than the 12-dp print step allows; none of the eight maps a valid input to a valid one
target_form:       ceilings: exact rational rho_up <= U with U = 0.371563749856 and 0.309695905236 (decimals rounded UP from exact 0.371563749855404..., 0.309695905235462...); floors: arb lower endpoint >= L with L = 0.4137170125 and 0.332480967845 (rounded DOWN from 0.413717012566314..., 0.332480967845802...); separation: L - U >= 0.01 exactly
parameters:        M = 1, 2, 3, 4; k = 1, 2, 3, 4, 7, 8, 11, 13, 15; N = 8, 10, 14; f = 3/14, 1/6, 1/4; checker = A, ref_ceil, B, ref_floor
instruments:       ladder/gl2/seal/run_gl2.sh ladder/gl2/seal/verdict_gl2.py ladder/gl2/seal/verify_collapsed_gb.py ladder/gl2/seal/cert_floor_gb.py ladder/gl2/seal/ref_ceil.py ladder/gl2/seal/ref_floor.py ladder/gl2/seal/mknull_gb.py ladder/gl2/seal/REF-PINS.sha256
tolerances:        none - every check is an exact rational or rigorous-interval inequality; the only slack is print rounding (12 or 15 dp, always in the safe direction), below 1e-12 against separation margins of at least 2e-2 bits; the 1e-6 window of PC2 is a known-value control, not a stopping rule
ceiling:           C_2, C_3, C_4 themselves are unknown; float probes put 0.42585 <= C_2 <= 0.42809, 0.3402 <= C_3 <= 0.3477, 0.2853 <= C_4 <= 0.2967 (LADDER-GL2-PROBE.md s5); the bar needs only the separations, with 0.042 and 0.023 bits to spare
toy_model:         M = 1 (the trapdoor) through the same engines: Instrument A on eight published/lab trapdoor certificates (15 dp and argmax), Instrument B on the sealed LB1 input (fac3ef4afd), and the k = 1 ceiling at log2(3/2); dev run seal/dev/dryrun passed all three
```

**Memcap and time.** Every Python call runs under memcap 6 GB and `timeout 590`. There are 48 checker or builder
steps; the largest is ref_ceil on the published k13 file, about 71 s. The dev dry run took 2.6 min in all.

## Run and score (for the lead, after sealing)

0. Seal command (from <LAB>):
   `py -3.11 <MEMCAP> 1 py -3.11 <POCKETLAB>/lab/tools/lab.py seal-file <LAB>/ladder/gl2/seal/BAR-GL2.md <LAB>/ladder/gl2/seal/PROOF-GL2.md <LAB>/ladder/gl2/seal/run_gl2.sh <LAB>/ladder/gl2/seal/verdict_gl2.py <LAB>/ladder/gl2/seal/verify_collapsed_gb.py <LAB>/ladder/gl2/seal/cert_floor_gb.py <LAB>/ladder/gl2/seal/ref_ceil.py <LAB>/ladder/gl2/seal/ref_floor.py <LAB>/ladder/gl2/seal/mknull_gb.py <LAB>/ladder/gl2/seal/REF-PINS.sha256 <LAB>/ladder/gl2/seal/certs/cert_M3_k2.json <LAB>/ladder/gl2/seal/certs/cert_M4_k3.json <LAB>/ladder/gl2/seal/certs/cert_M2_k2.json <LAB>/ladder/gl2/seal/certs/cert_M1_k1.json <LAB>/ladder/gl2/seal/theta/theta_o1_f3_14.txt <LAB>/ladder/gl2/seal/theta/theta_o1_f1_6.txt <LAB>/ladder/gl2/seal/theta/theta_o1_f1_4.txt <LAB>/ladder/gl2/seal/theta/theta_k4_LB1.txt --tag TRAPDOOR-GL2 --note "grabbag K=2 C3<C2 and C4<C3, non-feedback worst-state; two checkers each side"`
1. `py -3.11 <MEMCAP> 1 py -3.11 <POCKETLAB>/lab/tools/lab.py launch-check <LAB>/ladder/gl2/seal/BAR-GL2.md`
2. `bash <LAB>/ladder/gl2/seal/run_gl2.sh` (about 3 min; it ends by running the verdict).
3. Read gl2_runs/verdict.out and verdict.json, then settle the seal with the item outcomes.

## Owed after a HOLD (not scored here)

- A blind replicator from the word spec.
- Gallager Ch. 4.6 / 5.9, which sit behind eq. (102), are still NOT OPENED.
- The publish gate.

## Lint state at prep (lab.py lint_bar / lint_seal_fields, called read-only)

- HARD: none missing. ERRORS: none.
- SOFT: "baseline" is not mentioned. The literature baseline is the zero-error floor 1/(M+1) (K0), which this bar beats.
- Warnings, accepted:
  - **calibrated_on names three files that are not lab-sealed.** These are the published release's own verifier
    transcripts and the build-ub3 k8 log. They are published and refereed, not exploratory numbers.
  - **ref_ceil.py and ref_floor.py contain bare `assert` lines.** They must stay byte-identical to the referee's
    copies. run_gl2.sh never runs Python with -O, so these asserts stay active.
  - This seat's own three scripts use explicit `need()` checks.
