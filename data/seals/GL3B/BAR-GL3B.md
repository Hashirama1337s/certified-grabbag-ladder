# BAR-GL3B (DRAFT, NOT SEALED): certified non-feedback capacity table for the grabbag channel, worst initial state

Grabbag ladder rung 3b, prepared 2026-12-19 by the GL3B seat for the lead to seal. UNSEALED: probes and this draft
only. Nothing published. No sealed file and no other seat's folder was edited. Units: bits per use.
Labels: **CERTIFIED** = exact or rigorous-interval checker output in dev; **CITED** = from a named source;
**PROBE** = float, not a bound; **POST HOC** = engine_reuse certificates (lead's note 12-18), claimed only through
this bar.

**Not blind.** This seat ran every scored step in dev (section 7), so every number is known. The sealed run is a
reproducibility record on hashed instruments and inputs, not a prediction.

**Disclosures (read before scoring).**
1. **Verdict script changed after seeing data.** The first dev scoring (dev/dryrun) was 65/68. Two fixes were made
   to verdict_gl3b.py after it:
   - (a) a parser bug: ref_ceil prints `0.{dec:015d}`, so its value for a null above 1 bit (1.44) did not match;
   - (b) the floor positive-control window (PF_LB1, PF_GL2) was **loosened after seeing the data**, from two-sided
     1e-13 to one-sided 1e-12. Our endpoints sat 3.1e-13 and 1.8e-13 below target because of floor_cert's own proven
     error term E (2.956e-13, 1.745e-13), so a 1e-13 window could never pass.
   After REFEREE-GL3B 4(a) the window was tightened again, to endpoint <= target and target - endpoint <= E + 2e-14,
   with E read from the same transcript (rounded UP). Every later change, made on the referee's list before any
   final run, is in section 7. No claim value and no certificate value changed. Section 7 records fresh end-to-end
   runs on the final files.
2. **POST HOC ceilings.** C_2 < C_1, C_3 < C_2 and C_4 < C_3 use ceilings from the engine_reuse seat (CHANNELS exact
   engine on the grabbag), made after GL2 and handed to this seat. They are claimed only through this bar, checked
   by both ceiling checkers with N1 and N2 nulls. Pinned sha256:

   | item | engine_reuse original | seal/certs copy (integer re-encoding, same values) |
   |---|---|---|
   | Us_M2 | engine_reuse/gl2certs/eng_M2_k2.json 81afc31f5681a5b1e9905e92b82f3b32123378bdea0b919a59ecbbed06c92724 | Us_M2_eng_M2_k2.json 93145cc046e309737dcd6de9e2495f85a24e3b401f06e780f4400ab8d16d16fc |
   | Us_M3 | engine_reuse/gl2certs/eng_M3_k2.json 61c45736473ab3ecb609bbae1a906560c4826c4c27acf3e47f9960c20f167300 | Us_M3_eng_M3_k2.json 64e33aa2783364bb93ad2e53ff9afb0e78aaa032eb8495ad4ab462b70b1ad26d |
   | Us_M4 | engine_reuse/gl2certs/eng_M4_k3.json 101868697109b95b71551b34b7aec98b3100ec174356481ab9951855179d1f38 | Us_M4_eng_M4_k3.json 644b8e8d16956d16070af38e8968294697883c43230111deb55beee3a3fbf273 |

3. **Width target MISSED except at M = 2.** The brief's target was a width of about 1e-3. Only K=2, M=2 meets it
   (5.43e-4). Every other row misses it: M=3 1.71e-3, M=4 3.56e-3, M=5 8.32e-3, M=6 1.15e-2, and K=3 1.26e-2,
   2.11e-2, 5.22e-2. The intervals are what is claimed; the target is not.

## In plain words

A bag holds M balls of K colours. You drop one ball in, one of the M+1 falls out at random, and the receiver
only sees what falls out. We pin down how many bits per drop get through, with no feedback and the
worst starting bag, for K = 2 colours with M = 2..6 and for K = 3 with M = 1..3. Each capacity sits in a
proven interval: a "crib-sheet" ceiling (the receiver's best order-k guessing rule, checked exactly) and a
"recipe" floor (a run-length input whose rate is computed with every rounding error bounded). Every bigger bag is
strictly worse than the one before it, and a third colour strictly helps, for every pair in the table.

**Magic-trick line.** One 4096-row crib sheet and one 192-state recipe (576 hidden states with the bag) pin the 2-ball bag's capacity to a window
5.4e-4 wide: 0.42693 <= C_2 <= 0.42748.

**Ceiling line.** Only M = 2 reaches the 1e-3 target. For M >= 3 the floors converge slowly in depth and the
ceilings slowly in order (both cost curves below), so widths grow from 2e-3 (M = 3) to 1.2e-2 (M = 6). K = 3 rows are
coarse (small-depth rigorous floors only). This settles the strict decrease only for the listed M. It is not
monotonicity for all M.

## 1. Claim (scored by verdict_gl3b.py)

Chen-Sakai grabbag channel (arXiv:2611.24700 eq. (12)), no feedback, worst-initial-state criterion (14).

| row | certified floor (rounded DOWN) | certified ceiling (rounded UP) | width | floor source | ceiling source |
|---|---|---|---|---|---|
| K=2 M=1 (trapdoor; context) | 0.57493196741521 (CITED, published) | 0.574968285761 | 3.64e-5 | published release v1.0; in-bar re-run PF_LB1 0.57412923475555 | published k=15 cert (re-run, PC) |
| K=2 M=2 | 0.426932512651 | 0.427475512427 | 5.43e-4 | RL(8,6,2) (192 states; 576 hidden), N=22 | order k=12 |
| K=2 M=3 | 0.345541003226 | 0.347241035585 | 1.71e-3 | RL(8,6,1) (96 states; 384 hidden), N=22 | order k=12 |
| K=2 M=4 | 0.292468482302 | 0.296025766263 | 3.56e-3 | RL(8,6,1) (96; 480 hidden), N=22 | order k=11 |
| K=2 M=5 | 0.254096021261 | 0.262410943263 | 8.32e-3 | RL(8,6,1) (96; 576 hidden), N=21 | order k=8 |
| K=2 M=6 | 0.225326042222 | 0.236814847514 | 1.15e-2 | RL(8,6,1) (96; 672 hidden), N=21 | order k=8 |
| K=3 M=1 | 0.979226399465 | 0.991796966299 | 1.26e-2 | sticky order-1, a=13/25, rigorous arb enclosure, N=12 | order k=5 |
| K=3 M=2 | 0.739854524591 | 0.760937307321 | 2.11e-2 | a=16/25, arb enclosure, N=12 | order k=5 |
| K=3 M=3 | 0.601732458062 | 0.653854540604 | 5.22e-2 | a=7/10, arb enclosure, N=12 | order k=4 |

Widths are computed from the printed decimals and rounded UP to 3 significant digits.

**Separations (all strict; margin = floor - ceiling, exact from the plan's decimals).**

| claim | floor used | ceiling used (small-k certificate, both ceiling checkers) | margin |
|---|---|---|---|
| C_2 < C_1 | PF_LB1, as floor 0.574129234755 (in-bar re-run of the sealed LB1 input) | M=2, k=2: 0.440025345619 (engine_reuse T, POST HOC) | 0.134 |
| C_3 < C_2 | 0.426932512651 | M=3, k=2: 0.370743406856 (engine_reuse T, POST HOC) | 0.0561 |
| C_4 < C_3 | 0.345541003226 | M=4, k=3: 0.309551747684 (engine_reuse T, POST HOC) | 0.0359 |
| C_5 < C_4 | 0.292468482302 | M=5, k=4: 0.270732172110 | 0.0217 |
| C_6 < C_5 | 0.254096021261 | M=6, k=4: 0.245910087231 | 0.00818 |
| C_{2,3} < C_{1,3} | 0.979226399465 | K=3 M=2, k=4: 0.765368898786 (Us_K3M2, S4 path check runs) | 0.213 |
| C_{3,3} < C_{2,3} | 0.739854524591 | K=3 M=3, k=4: 0.653854540604 | 0.0859 |
| C_{1,3} > C_{1,2} | 0.979226399465 | trapdoor k=15: 0.574968285761 | 0.404 |
| C_{2,3} > C_{2,2} | 0.739854524591 | 0.427475512427 | 0.312 |
| C_{3,3} > C_{3,2} | 0.601732458062 | 0.347241035585 | 0.254 |

**Answer for the listed pairs.** Chen-Sakai leave monotonicity in M open (src/arxiv-2611.24700.txt:1707: "it is open whether both capacities are nonincreasing in M"). We settle only the pairs listed. Every adjacent pair in the table separates: C_{M+1,K} < C_{M,K} for K = 2, M = 1..5
and K = 3, M = 1..2, and C_{M,3} > C_{M,2} for M = 1, 2, 3. The weak form C_{M,3} >= C_{M,2} is elementary: feed
only colours 1 and 2 from an initial bag without colour 3; this is the K = 2 channel, and by Chen-Sakai (102)
(CITED) the capacity does not depend on the initial state. The table makes it strict.

**Context (CITED).** The only published M >= 2 numbers are the zero-error floor 1/(M+1) bit (Chen-Sakai Sec. V-A,
src/arxiv-2611.24700.txt:1556-1558, known-state convention) and the order-of-magnitude bounds of their Table II,
which are vacuous at these M (their K = 2 ceiling 15.51 (M+1)^(-2/3) is about 4.2 bits at M = 6, above the trivial 1 bit).
GL2 (sealed HOLD) settled C_3 < C_2 and C_4 < C_3 only.

**Incumbent baseline.** Before this bar, the best certified numbers were Chen-Sakai's zero-error floor of 1/(M+1) bit for M >= 2 (no ceiling below 1 bit), GL2's two separations, and the published M = 1 interval.

**What repeats and what is new (doctrine #23).** C_3 < C_2 and C_4 < C_3 repeat GL2 (a4af418dcf). C_2 < C_1 repeats the lead's TD2C cross-check (54848262bc); this seat knows that only from the lead's index and did NOT check it. New here: C_5 < C_4, C_6 < C_5, every K = 3 item, and all the widths.

## 2. What the K=3, M=1 channel is

With M = 1 and K = 3 the bag holds a single ball of colour s. If x = s the output is s and nothing changes;
otherwise the output is x or s with probability 1/2 each and the other ball stays. This is Blackwell's trapdoor
channel with a ternary alphabet (Chen-Sakai Fig. 1 with M = 1). None of our local sources (src/, 17 texts) gives a
capacity for it; Chen-Sakai mention only the binary trapdoor for M = 1. We do not claim it is unstudied: no gate
was run. (K = M + 1 is K = 3, M = 2, also not a named channel in our sources.)

**UNTESTED curiosity (PROBE-EXACT, one data point each).** The order-1 collapsed ceiling is log2(3/2) for the binary
trapdoor up to snapping (our run: Instrument A on a k = 1, M = 1, K = 2 certificate gives 0.584962959857 against
log2(3/2) = 0.5849625007; dev/c_M1K2_k1.json). Our verifier gives 1.000000734816 (T snapped to 2^-40) for the
ternary one, i.e. 1 bit up to snapping. Pattern log2((K+1)/2)? Two points only; not claimed.

## 3. Theorems used (no new theory; all PROVED in sealed or refereed files)

- **Ceiling (Theorem A, ladder/gl2/seal/PROOF-GL2.md:47-117, sealed HOLD a4af418dcf; K-general form
  seal/THEOREM-A-K.md).** For every M, K, k, every test law T in the open simplex and every real h on the collapsed
  states (z, x_1..x_k): C_{M,K} <= rho_cert(T, h), for every initial state. PROOF-GL2 states and proves this for
  K = 2 only (its Sec. 0 sets C_M := C_{M,2}; Steps 4-5 write {0,1}, 2^k, a in {0,1}). THEOREM-A-K.md restates it
  for any K and shows that no step uses binary. Instrument A's general-K code path is the one REFEREE-GL3B Sec. 2
  checked.
- **Floor (Lemma B1 + Lemma WS, PROOF-GL2.md:119-172).** For a stationary finite-state input with a unique
  stationary law on the hidden chain H = (input state, bag), C >= L_N = H(Y_N | Y^{N-1}, H_0) - E_pi H(W). Lemma WS
  is written for an order-r Markov source but uses only that the input is a finite automaton started in its own
  state u_0 (step 1) and |H| finite (step 3); it holds verbatim for the run-length automaton. Uniformity over the
  initial state rests on Chen-Sakai (102) (CITED, Gallager theorems NOT OPENED). For K = 3, step 5 uses
  E_pi H(W) <= log2 3 instead of 1; the limit is unchanged. No finite-n statement is scored here, so no penalty
  constant enters any number. Any finite-n use must take the true hidden-chain size: |H| = nq (M+1) for K = 2
  (576/384/480/576/672 for the five rows), and |H| = K C(M+2,2) = 9/18/30 for K = 3, M = 1..3. Use
  B_n = [(n-N+1) L_N - (N-1) log2 K - 2 log2 |H|]/n, or PROOF-GL2 remark (ii)'s penalty-free route.
- **Floor arithmetic (floor_cert.py).** The published trapdoor kernel `code/floor/cert_backward2.py` and its proof
  ERROR-LEMMA2.md are imported UNCHANGED. That proof needs (i) A_y >= 0, sum_y A_y stochastic, at most two non-zeros
  per row of A_y; (ii) binary outputs; (iii) amin^N/2 > 2^-1000. floor_cert.py checks (i) and (iii) explicitly
  (`need()`, no bare asserts) and (ii) holds for K = 2. Its own additions: the grabbag rows, an exact pi with rank
  n-1 of P - I and a nonsingular normalised system, and pxs replaced by an arb upper endpoint of E_pi H(W).
- **K = 3 floors (floor_exact_K.py).** This is a rigorous arb enclosure, not an exact value: exact rational word
  weights and an exact pi (rank check), with logs as 256-bit arb balls (radius about 1e-21), and the lower endpoint
  printed rounded DOWN. Self-tests F1 (kernel vs ball enumeration), F2 (words vs ball paths, length <= 3), F3 (sums = 1).

## 4. Instruments and inputs

| role | file | notes |
|---|---|---|
| ceiling, Instrument A | ladder/gl2/seal/verify_collapsed_gb.py | sealed (a4af418dcf); any M, K (theorem: THEOREM-A-K.md); claims checked exactly |
| ceiling, second checker | ladder/gl2/seal/ref_ceil.py | GL2 referee's, K = 2 only; run on the five small-k separation certificates |
| N2 null builder | ladder/gl2/seal/mknull_gb.py | sealed; perturbs T at the binding row |
| floor, K = 2 | seal/floor_cert.py | this seat; imports the published kernel unchanged (sha256 printed in every transcript) |
| floor, K = 3 | seal/floor_exact_K.py | this seat; rigorous arb enclosure; positive control PF_EK at K = 2 |
| floor cross-check | ladder/gl2/seal/cert_floor_gb.py | sealed Instrument B, exact; on two Markov inputs |
| plan | seal/plan_gl3b.json | every claim, null claim, certificate and input; read by the verdict |
| run | seal/run_gl3b.sh | generated by ladder/gl3b/mkrun.py; writes <LAB>/gl3b_runs/, refuses if it exists |
| verdict | seal/verdict_gl3b.py | `--selftest`: good set HOLDs, 14 bad sets fail exactly their items, json bools real: PASS |
| published kernel | <V1-FLOOR>/cert_backward2.py, trapcommon.py | full sha256 pinned in the plan; checked in hashes.txt (H0) and in every floor_cert transcript |

Certificates (seal/certs/, byte copies): headline U_* from ladder/gl3b/certs (ceil_opt.py, untrusted float solver,
snapped to 2^-40 / 2^-56); separation Us_M2..Us_M4 from engine_reuse/gl2certs (POST HOC, hashes in Disclosure 2: the engine's test law
is tighter than ours at k <= 3); Us_M5, Us_M6, Us_K3M2 from ladder/gl3b/certs. Inputs (seal/inputs/): RL automata in the
published `# auto A B C` format, written by floor_opt2.py (untrusted float tuner; any input gives a valid floor).

## 5. Scored items

| id | statement |
|---|---|
| K0 | plan constants: every ceiling null claim = claim - 1e-12; every floor null claim = claim + 1e-10; every N4 null at the planned N; every wrong-input null at a = 1/K; floor < ceiling in every row |
| H0 | the run's hashes.txt shows cert_backward2.py and trapcommon.py at the full sha256 pinned in the plan |
| X U_* (14) | Instrument A ACCEPTS the claim, header (M, K, k) as planned, self-tests PASS, rc 0; for the five K=2 Us_*: ref_ceil's 15-dp value <= claim and equal to A's 15 dp |
| N1 U_* (14) | the claim lowered by 1e-12: A REJECTS (>= 1 violated state-action), rc 1 |
| N2 Us_M* (5) | test law perturbed at the binding row (mknull_gb): A REJECTS at the stated claim and ref_ceil prints above it. Content nulls cover only these five K=2 separation certificates; the table ceilings and the K=3 ceilings carry only N1 |
| X L_M* (5) | floor_cert ACCEPTS the claim at the planned N, header as planned, published-kernel sha line equal to the pinned prefixes, rc 0 |
| N5 L_M* (5) | the floor claim raised by 1e-10: REJECTED, rc 1 |
| N4 L_M* (5) | fair-coin i.i.d. input at the planned N (only the input changes) against the stated claim: REJECTED |
| X / N5 / NA L_K3M* (3+3+3) | floor_exact_K ACCEPTS the claim with the planned a (self-tests PASS); claim + 1e-10 REJECTED; uniform input a = 1/3 at the same N against the stated claim REJECTED |
| XC XB_M2, XB_M4 | floor_cert and Instrument B (exact) on the same order-6 Markov input (M=2, N=10; M=4, N=8, timeout 1200 s) agree within 1e-12 |
| PC U_M1 | Instrument A on the published trapdoor k=15 certificate prints 0.574968285760847 (published value) |
| PC PF_LB1 | floor_cert at M=1 on the sealed LB1 input (N=14): endpoint <= 0.574129234755855 (sealed fac3ef4afd) and 0.574129234755855 - endpoint <= E + 2e-14 (E = the transcript's rounded-UP kernel error bound); endpoint >= 0.574129234755, its use as the C_2 < C_1 floor |
| PC PF_GL2 | floor_cert at M=2 on GL2's f=3/14 input (N=10): endpoint <= Instrument B's 0.416839499493755 and within E + 2e-14 of it |
| PC PF_EK | floor_exact_K at K=2, M=2, a=11/14 (GL2's f=3/14 input), N=10: its L_N enclosure meets [0.416839499493755, 0.416839499493755 + 1e-15] (Instrument B's 15-dp lower endpoint) |
| SEP (10) | floor - ceiling > 0 exactly, for the 10 separations above, and both underlying items PASS |

**HOLD iff all 75 items PASS.** FAILED otherwise, including a missing transcript, a Traceback, a wrong exit code or a
claim line that differs from the plan. An item that errors fails alone; the others are still scored.

## 6. Cost curves (dev, this machine, one process; float = PROBE, certified = Instrument A / floor_cert)

**Ceilings, rho_up(k) (certified) and optimiser wall time.** (ceil_opt.py: entropy-smoothed RVI + L-BFGS on logit T,
betas 1e3..1e6, 200 iterations per beta, 300-540 s cap; k >= 10 started from the lifted k-1 law.)

| K, M | k=1 | k=2 | k=3 | k=4 | k=5 | k=6 | k=7 | k=8 | k=9 | k=10 | k=11 | k=12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2, 2 |  | 0.440025387145 (2 s) | 0.437467420393 (4 s) | 0.433807335833 (11 s) | 0.430199783530 (55 s) | 0.429041846665 (32 s) | 0.428625049750 (49 s) | 0.428118932915 (68 s) | 0.427814599088 (118 s) | 0.427662020821 (69 s) | 0.427554618799 (160 s) | 0.427475512427 (395 s) |
| 2, 3 |  | 0.371267583336 (66 s) | 0.358048552447 (26 s) | 0.357541673292 (25 s) | 0.354048030160 (41 s) | 0.350594652677 (31 s) | 0.348937973257 (39 s) | 0.348445714813 (101 s) | 0.347993891527 (164 s) | 0.347653228691 (171 s) | 0.347418333668 (188 s) | 0.347241035585 (427 s) |
| 2, 4 |  | 0.339559905381 (27 s) | 0.335003398965 (13 s) | 0.306088986115 (149 s) | 0.304912288675 (30 s) | 0.301965388266 (59 s) | 0.299045413194 (67 s) | 0.297381521664 (124 s) | 0.296683634657 (189 s) | 0.296368708913 (181 s) | 0.296025766263 (362 s) |  |
| 2, 5 |  | 0.319174669494 (102 s) | 0.283595703191 (12 s) | 0.270732172110 (197 s) | 0.268779631183 (36 s) | 0.267615287458 (75 s) | 0.264816300940 (96 s) | 0.262410943263 (143 s) |  |  |  |  |
| 2, 6 |  | 0.308292607848 (176 s) | 0.257711388987 (128 s) | 0.245910087231 (224 s) | 0.241914615674 (31 s) | 0.240862448496 (41 s) | 0.239315794409 (59 s) | 0.236814847514 (109 s) |  |  |  |  |
| 3, 1 | 1.000000734816 (3 s) | 0.999057747429 (21 s) | 0.994697757171 (26 s) | 0.992533221440 (31 s) | 0.991796966299 (23 s) |  |  |  |  |  |  |  |
| 3, 2 | 0.823587045361 (60 s) | 0.773608218336 (119 s) | 0.771603255763 (263 s) | 0.765368898786 (307 s) | 0.760937307321 (56 s) |  |  |  |  |  |  |  |
| 3, 3 | 0.754773574260 (99 s) | 0.655061157039 (220 s) | 0.654955087732 (307 s) | 0.653854540604 (314 s) |  |  |  |  |  |  |  |  |

The M = 4, k = 2, 3 cells came from an earlier solver build (soft-gain / multichain bug, since fixed; valid bounds, not optimal); the separation certificates at those orders are the engine_reuse ones.

Per-k gains at the top end: M=2 k=11->12 7.9e-5; M=3 k=11->12 1.8e-4; M=4 k=10->11 3.4e-4. Optimiser time grows about 2x per k beyond
k = 9 (states (M+1) 2^k); Instrument A stays under 30 s. Block certificates do not help this route: for a fixed T
the one-step residual with the optimal h already equals the MDP gain U_k(T), so a b-step block check cannot go lower;
seatB's block idea removes value-iteration loss in its belief-DP route, not here.

**Floors, certified L_N against depth (floor_cert, published kernel).**

| M | input (hidden states) | L_17 (float) | certified L_20 | certified L_21 / L_22 | time at top N |
|---|---|---|---|---|---|
| 2 | RL(8,6,2) (576) | | 0.42691243305542 | L_22 0.42693251265112 | 169 s |
| 2 | Markov order 7 (384) | 0.42682607 (L_18) | 0.42688290261199 | | 27 s (N=20) |
| 3 | RL(8,6,1) (384) | 0.34496681 | | L_22 0.34554100322634 | 117 s |
| 3 | Markov order 6 (256) | 0.34404250 | | | |
| 4 | RL(8,6,1) (480) | 0.29114792 | | L_22 0.29246848230273 | 117 s |
| 4 | Markov order 6 (320) | 0.28995489 | | | |
| 5 | RL(8,6,1) (576) | 0.25162532 (L_16) | | L_21 0.25409602126158 | 51 s |
| 6 | RL(8,6,1) (672) | 0.22214639 (L_16) | | L_21 0.22532604222274 | 71 s |

Run-length inputs beat order-6 Markov inputs from M = 3 on. L_N still rises by about 6e-4 per two depth steps at
M = 4 at N = 22, so the M >= 3 widths are floor-limited as much as ceiling-limited. Cost is linear in hidden states
and doubles per depth step (N = 22: about 0.3 s per hidden state).

## Seal fields

```
formula_ref:       <LAB>/src/arxiv-2611.24700.txt:398-403; <LAB>/src/arxiv-2611.24700.txt:404-408; <LAB>/src/arxiv-2611.24700.txt:443-450; <LAB>/src/arxiv-2611.24700.txt:1802-1809; <LAB>/src/arxiv-2611.24700.txt:1556-1558; <LAB>/src/arxiv-2611.24700.txt:1707; <LAB>/ladder/gl2/seal/PROOF-GL2.md:47-117; <LAB>/ladder/gl2/seal/PROOF-GL2.md:119-172; <LAB>/ladder/gl3b/seal/THEOREM-A-K.md:16-53; <V1-REPO>/proofs/ERROR-LEMMA2.md:54-65; <LAB>/ladder/gl3b/seal/floor_cert.py:47-118; <LAB>/ladder/gl3b/seal/floor_exact_K.py:60-80
calibrated_on:     a4af418dcf (TRAPDOOR-GL2 HOLD: Instrument A, Instrument B, ref_ceil, mknull and the GL2 sticky input behind PF_GL2 and PF_EK are reused unchanged); fac3ef4afd (TRAPDOOR-LB1 HOLD: the PF_LB1 target)
depends_on:        a4af418dcf (TRAPDOOR-GL2 HOLD), fac3ef4afd (TRAPDOOR-LB1 HOLD)
null_not_symmetry: N1 lowers each ceiling claim 1e-12 below the exact maximum rounded up to 12 dp, so the binding state-action must exceed it; N2 moves T(1|q) at the binding row's most likely context halfway to the far boundary from m_q (strictly convex row, GL2 argument), a different test law; N5 raises each floor claim 1e-10 above the 14-dp endpoint truncated to 12 dp, so above the true endpoint; N4 replaces the input by a fair coin at the same N (different source law); NA replaces the K=3 sticky input by the uniform input a = 1/K at the same N (different source law); none maps a valid input or test law to itself
target_form:       ceilings: exact rational rho_up <= U (U = 12-dp decimal rounded UP); floors: rigorous lower endpoint >= L (L = 12-dp decimal rounded DOWN); separations: L - U > 0 exactly from the plan's decimals
parameters:        K = 2, 3; M = 1, 2, 3, 4, 5, 6; k = 2, 3, 4, 5, 8, 11, 12; N = 8, 10, 12, 14, 21, 22; a = 13/25, 16/25, 7/10, 11/14, 1/3; input = RL(8,6,1), RL(8,6,2), Markov order 6, sticky order 1, fair coin
instruments:       <LAB>/ladder/gl3b/seal/run_gl3b.sh <LAB>/ladder/gl3b/seal/verdict_gl3b.py <LAB>/ladder/gl3b/seal/plan_gl3b.json <LAB>/ladder/gl3b/seal/floor_cert.py <LAB>/ladder/gl3b/seal/floor_exact_K.py <LAB>/ladder/gl2/seal/verify_collapsed_gb.py <LAB>/ladder/gl2/seal/ref_ceil.py <LAB>/ladder/gl2/seal/cert_floor_gb.py <LAB>/ladder/gl2/seal/mknull_gb.py <V1-FLOOR>/cert_backward2.py <V1-FLOOR>/trapcommon.py
tolerances:        XC window 1e-12, safe because each instrument is within its own proven error (floor_cert E <= 3e-13 at these N; Instrument B ball radius < 1e-20), so 1e-12 leaves 3x headroom; PC floor window E + 2e-14, where 2e-14 covers the 14-dp truncation (1e-14) plus the 15-dp target truncation (1e-15) with 2x margin; PF_EK target width 1e-15, because the target is Instrument B's 15-dp rounded-DOWN endpoint and its ball radius is below 1e-20; null offsets 1e-12 / 1e-10 because each is at least one unit of the printed last digit; no bound has a tolerance, as every bound check is an exact rational or rigorous-interval inequality
ceiling:           the C values themselves are unknown inside each interval; nothing here says where; float sandwiches (PROBE) suggest the M >= 3 floors are still about 1e-3 below their input's own rate
toy_model:         M = 1 (the trapdoor) and GL2's M = 2 input through the same engines: Instrument A on the published k=15 certificate (PC U_M1); floor_cert on the sealed LB1 input (PF_LB1) and on GL2's f=3/14 input against Instrument B (PF_GL2); floor_exact_K at K = 2 on the same input (PF_EK)
```

## 7. Dev dry runs

**Run history (all in ladder/gl3b/dev/; none in <LAB>/gl3b_runs/).**

| run | files | result |
|---|---|---|
| dev/dryrun (01:04-01:35) | first draft | 65/68 at first scoring; 68/68 after the two verdict fixes in Disclosure 1, rescored on the same transcripts |
| dev/dryrun_aborted1 | first draft | stopped by me: ref_ceil could not read engine certificates stored with string integers (fixed by integer re-encoding, same values) |
| dev/fresh1 (01:39-02:02) | pre-referee files | stopped by me at bx_XB_M2 (my own PIDs), superseded by the referee fixes; no verdict |
| **dev/fresh2 (02:03-02:38)** | **final seal/ files** | **75/75 HOLD**, 35 min, 81 steps |
| **dev/planted2 (02:38-03:13)** | final files with two planted errors | **70/75 FAILED**, exactly the expected items |

**Fresh run on the final files.** dev/run_fresh2.sh is seal/run_gl3b.sh with one line changed (`OUT=` points to
dev/fresh2). Exit codes: 46 steps 0 and 35 steps 1, which is exactly the planned rejections. The kernel lines match
the pins (H0 PASS). Steps over 60 s:
- floor_cert M=2 N=22, 101 s;
- floor_exact_K M=3 N=12: 202 s, 235 s and 171 s;
- bx_XB_M4, 344 s of its 1200 s.

No step came within 50% of its timeout. Controls printed:
- PF_LB1: endpoint 0.57412923475555, E <= 2.956e-13, so the gap 3.05e-13 is within E + 2e-14 = 3.156e-13;
- PF_GL2: endpoint 0.41683949949358, E <= 1.746e-13, so the gap 1.75e-13 is within 1.946e-13;
- PF_EK: enclosure [0.41683949949375568152 +/- 4.50e-21], which meets [0.416839499493755, +1e-15];
- NA nulls (a = 1/3) print 0.918292966411, 0.620364260370 and 0.454375077767, all below the K = 3 claims.

**Planted-error run.** dev/planted2_seal/ is a copy of seal/ with two planted errors. dev/run_planted2.sh is
seal/run_gl3b.sh with only `G3=` and `OUT=` changed. The errors (dev/plant.py):
- (1) one h value of the Us_M5 certificate raised by 2^56/1000 (about 1e-3);
- (2) inputs/M5_a861.txt deleted.

The driver ran all 81 steps and wrote verdict.out and verdict.json. Score 70/75, FAILED. The failures:
- X Us_M5: A REJECTS, rc 1;
- X L_M5 and N5 L_M5: Traceback, input missing;
- SEP C5<C4: its ceiling item failed;
- SEP C6<C5: its floor item failed.

Every other item passed. That includes N1 Us_M5 and N2 Us_M5: a corrupted certificate still rejects the lowered
claim and the perturbed law, so those nulls cannot see this plant. It also includes N4 L_M5, which uses the
fair-coin input, not the deleted file. The H0 and kernel-line checks still passed, since the plants do not touch the
kernel.

**Changes after REFEREE-GL3B (<LAB>/REFEREE-GL3B.md), all before dev/fresh2. No claim or certificate
value changed.**
- 1(a) "exact" now reads "rigorous arb enclosure" for floor_exact_K (Sec. 3, Sec. 1 table).
- 1(b) New scored PC PF_EK: floor_exact_K at K=2, M=2, a=11/14, N=10, target 0.416839499493755.
- 1(c) New wrong-input nulls NA L_K3M* (a = 1/K at the planned N).
- 1(d) Sec. 3 states the true |H| and the log2 K term, and notes that no finite-n item is scored.
- 2(a) New seal/THEOREM-A-K.md, the K-general Theorem A. PROOF-GL2 is not edited. The BAR's "stated for any K" line
  is corrected.
- 2(b) New ceiling Us_K3M2 = c_M2K3_k4.json (k=4, 0.765368898786, S4 runs), now the ceiling for SEP C(2,3)<C(1,3).
  It is scored with X and N1. The margin is 0.213.
- 3(a) The (102) locator is now :1802-1809.
- 3(b) The heading now reads "Answer for the listed pairs", with the :1707 open-question quote.
- 3(c) SEP C2<C1 now uses the in-bar PF_LB1 re-run, taken as the floor 0.574129234755. The cited published floor is
  now context only.
- 3(d) A doctrine-#23 line names what repeats GL2/TD2C and what is new.
- 4(a) The PC floor window is now E + 2e-14, with E parsed from the transcript.
- 4(b) The text says that N2 covers only the five K=2 Us rows.
- 4(c) N4 now runs at the planned N.
- 4(e) Automaton vs hidden-chain state counts are now given in Sec. 1.
- 4(f) The HSP citation is dropped, replaced by our own k=1 run (dev/c_M1K2_k1.json).
- 5) cert_backward2.py and trapcommon.py are in hashes.txt and pinned (full sha256) in the plan. New item H0. Every
  floor_cert transcript's kernel line is checked against the pin.
- 5) bx_XB_M4 timeout is now 1200 s. I also gave bx_XB_M2 1200 s: under another seat's load it ran for more than
  8 min in dev/fresh1, against 52 s alone.

**Instrument change.** floor_cert.py now prints the kernel error bound E rounded UP ("E <= 2.956e-13 (rounded
UP)"), where it used to print float nearest. The verdict reads E from that line, which the PC window needs. The
L_comp diagnostic line is marked `# nearest-ok: diagnostic`. No bound changed.

**Verdict selftest.** The good set holds at 75/75. All 14 bad sets fail exactly their items. Five bad sets are new:
- kernel sha changed;
- hashes pin mismatch;
- PC floor drift of 2e-13;
- wrong-input null accepted;
- PF_EK off target.

json bools are real bools, and there is no `default=str`.

**Seal-lint pre-check** (lab.lint_bar plus lab.lint_seal_fields on this BAR): 0 errors, hard and soft checklists
complete. The only warnings are bare `assert` lines in files this seat may not edit: the published cert_backward2.py
(10) and trapcommon.py (6), and the sealed ref_ceil.py (2). Every run calls `py -3.11` without `-O`, so those asserts
execute.

## Run and score (for the lead, after sealing)

0. Seal (from <LAB>): `py -3.11 <MEMCAP> 1 py -3.11 <POCKETLAB>/lab/tools/lab.py seal-file` on BAR-GL3B.md, THEOREM-A-K.md, run_gl3b.sh, verdict_gl3b.py, plan_gl3b.json, floor_cert.py, floor_exact_K.py, and every file in seal/certs and seal/inputs, `--tag TRAPDOOR-GL3B`.
1. `lab.py launch-check <LAB>/ladder/gl3b/seal/BAR-GL3B.md`
2. `bash <LAB>/ladder/gl3b/seal/run_gl3b.sh` (about 35 min (dev/fresh2, one process; longer if another heavy job shares the machine); it ends by running the verdict).
3. Read gl3b_runs/verdict.out and verdict.json; settle the seal with the item outcomes.

## Not reached / owed

- MISSED: widths <= 1e-3 at every row except K=2 M=2 (Disclosure 3). Levers not pulled: ceiling order k >= 13 (over the 10-minute
  step budget for the float optimiser), floor depth N >= 23, richer test laws on output automata (counter Q-graphs;
  needs a new verifier), a float certified kernel for K = 3 (ERROR-LEMMA2 would need re-proof for three terms).
- M = 5, 6 not squeezed past k = 8 / N = 21 (dropped to fit the lead's 90-minute budget).
- No blind replicator, no referee on floor_cert's reuse of ERROR-LEMMA2 for grabbag rows, no prior-art gate on the
  ternary trapdoor.
