# BAR-GL1 (DRAFT, NOT SEALED): rigorous two-sided pin of the two-ball grabbag feedback capacity

Grabbag ladder, rung 1. Lab: Moki & Julio. Status: DRAFT after REFEREE-GL1 (FIXES THEN SEAL), with fixes (a)-(i) applied. Probes were run unsealed, so every number below is DISCLOSED. The predictions are reproduction bars plus content nulls, not blind predictions.

## Object
Grabbag channel (Chen-Sakai arXiv 2611.24700), K = 2 colours, M = 2 retained balls. State s = number of colour-1 balls; W(y=1|x,s) = (s+x)/(M+1); s' = s + x - y. Feedback is noiseless and strictly causal. Rates are in bits; nats are also quoted (Chen-Sakai uses nats).

## Claim to be tested
L_2 <= C^fb_2 <= U_2, where
- U_2 = 0.542611074085 bits (sealed HOLD 54848262bc, seat B, certs/cert_M2_k12.json; valid for every initial state), and
- L_2 = the certified lower bound of the scheme below:
  - headline P1b, R = 240: 0.542452403149 bits = 0.375999353830 nats (both rounded DOWN; 0.375999353831 would be a round-up); width 1.586709e-4 (rounded UP);
  - P1, R = 160: 0.542430757245 bits = 0.375984350033 nats (rounded DOWN); width 1.803168e-4 (rounded UP).

## The scheme and why its value is achievable
**Scheme ("lattice-snapped belief").**
- The encoder carries V_t, a point of the lattice K_R = {v on the simplex : R v integer}.
- It sends x = 1 with probability u_V(s) = num/D (rational). The encoder knows s: given s0, s_t is a deterministic function of the inputs and outputs (CITED, PCVW src/arxiv-cs_0610047.txt l.279-280; Chen-Sakai l.411-412).
- After output y it forms beta = filter(V, u_V, y). This is the posterior of the new state given (Y^t, V^{t-1}). It is NOT the decoder's posterior.
- It then draws V' = vertex i of the Kuhn simplex of K_R containing beta, with probability lambda_i v_i(s') / beta(s'), where s' is the true new state. By the barycentre identity these probabilities sum to 1, and P(S' = s', V' = v_i | Y^t, V^{t-1}) = lambda_i v_i(s'). By induction, P(S_t | Y^t, V^t) = V_t.

**Rate argument.**
1. Directed information: I(X^N -> Y^N | s0) = sum_t [H(Y_t|Y^{t-1}) - H(Y_t|X_t, S_{t-1})]. The second term is exact by unifilarity with s0 known.
2. Conditioning reduces entropy: H(Y_t|Y^{t-1}) >= H(Y_t|Y^{t-1}, V^{t-1}). Given (Y^{t-1}, V^{t-1}), the law of S_{t-1} is exactly V_{t-1}.
3. Hence (1/N) I >= (1/N) sum_t E r(V_{t-1}), where r(v) = h2(P(Y=1|v)) - sum_s v_s c(s, u_v). This is an exact function on a FINITE Markov chain: the reachable lattice points, with exact rational transitions.
4. Poisson certificate: for any function h, (1/N) sum_t E r(V_t) >= min_v [r(v) + (Ph)(v) - h(v)] - 2 max|h|/N. This holds from every start; irreducibility is not needed.
5. CITED, PCVW 2008 (IEEE T-IT 54(7)), eq. (11) and Theorem 3 (src/arxiv-cs_0610047.txt l.298-303, l.383-400): for an FSC whose initial state s0 is known at both ends, C_FB >= lim_N (1/N) max over p(x^N||y^{N-1}, s0) of min_{s0} I(X^N -> Y^N | s0). The input law may depend on s0 and on the causal past.
   - Our law, marginalised over the vertex draws, is a causal conditioning law in that class, because the channel sees only (x_t, s_{t-1}).
   - The draws are randomness of the INPUT LAW. In the coding theorem they live in the PCVW random-coding (code-tree) ensemble. The run-time encoder is deterministic, as in Chen-Sakai Definition 1 (l.405-407).
   - The scheme starts at V_0 = delta_{s0} for every s0.
   - Conditions: FSC with feedback, yes; s0 known at both ends, yes; strongly connected (for Theorem 3), yes, per Chen-Sakai Appendix A (src/arxiv-2611.24700.txt l.1833-1846).
   - Hence C^fb,known(s0) >= L_2 for every s0.
6. Unknown initial state (Chen-Sakai Definition 2, worst s0). This is the standard initial segment of Dabora-Goldsmith as described by Chen-Sakai (src/arxiv-2611.24700.txt l.1823-1828); it is not ours.
   - Prepend T uses of x = 0. Then s never rises and 0 is absorbing. P(S_T != 0) <= P(Bin(T, 1/(M+1)) <= M-1) -> 0 for every s0.
   - With T = o(n), this gives C^fb >= C^fb,known(0) >= L_2.
   - The reverse inequality C^fb <= C^fb,known(s) is Chen-Sakai l.1853.
   - So C^fb_{2,2} lies in [L_2, U_2], conditional on U_2 (seal 54848262bc).

**Checker cert.py.** It imports only fractions, decimal, math, json and flint.
- It re-derives every transition in exact rationals (filter; Kuhn split; barycentre, sum-to-one and outgoing-probability identities).
- Every failed identity, closure failure, off-simplex point, out-of-range numerator, non-finite h or malformed file is an explicit REJECT. There are no bare asserts.
- Logs are arb balls at prec 160.
- The Poisson minimum is an exact rational lower endpoint. Every printed bound is rounded OUTWARD with Decimal (floor for lower ends, ceiling for upper ends).
- Independently, when the chain is at most 5000 states, it solves the exact rational stationary law (fmpq_mat) and encloses sum pi r in arb.
- Both cert.py routes share cert.py's transition builder. The independent second formulation is the referee's code, copied unmodified into seal/ref/ with sha pins (REF.sha256). It uses its own triangulation, filter, rewards and solver (mpmath, or scipy for the large chains), plus a physical simulation mc.py. A blind seat is building its own floor and will be cross-checked separately.

## Disclosed before sealing (unsealed probes, 2026-12-18)
- M = 2:

  | R | Poisson bound | Points | exact pi agrees |
  |---|---|---|---|
  | 240 | 0.542452403149 | 1830 | yes |
  | 160 | 0.542430757245 | 1135 | yes |
  | 80 | 0.542317781762 | 535 | yes |
  | 40 | 0.541896382201 | 211 | yes |

  The referee's indep.py reproduces R = 40 to 25 digits. indepf.py gives 0.542317781762711, 0.542430757245642 and 0.542452403149430 for the larger chains.
- M = 1, R = 16000: 0.694241912910 on 4680 points. log2(phi) = 0.6942419136306, so the gap is 7.2e-10.
- Nulls:
  - half policy at M = 2, R = 80: 0.311278124459. Closed form 1 - (3/4) h2(1/3) = 0.311278124459133, and the exact-pi ball contains it.
  - policy "x = 1 iff s < 1": 0.
  - Tampering REJECTs.
  - Fake claims are REFUSED.
- Simulations (mc.py, R = 40):
  - seed 7, 200k steps: chi2 181.0 on about 192 dof; DI rate 0.54203.
  - seeds 11 / 12 / 13, 400k steps: rates 0.54119 / 0.54215 / 0.54282.
- Dry runs of run_gl1.sh (unsealed): runs/GL1-20261218-203318 (before the fixes) scored HOLD. runs/GL1-20261218-205159 (after the fixes) scored HOLD on all ten items. That run was stopped once at an M = 1 exact-pi solve that took more than 10 min (now removed from the bar), then finished by hand with the fixed verdict_gl1.py.

## Predictions (run_gl1.sh rebuilds everything from the DP in a fresh folder)
- **PC (positive control).** M = 1, R = 16000 (DP 21 levels, 9 refinements, D = 2^30): log2(phi) - 1e-8 <= L_1 <= log2(phi), with log2(phi) as an arb ball. Any certified value above log2(phi) FAILS the instrument.
- **P1.** M = 2, R = 160 (DP 11 levels, 5 refinements, D = 2^30): 0.54240 <= L_2 <= U_2 = 0.542611074085, and U_2 - L_2 <= 2.0e-4.
- **P1b (headline).** M = 2, R = 240 (DP 11 levels, 5 refinements, D = 2^30):
  - the certified lower bound equals exactly 0.542452403149 (12-decimal floor);
  - 0.54244 <= L_2 <= U_2;
  - U_2 - L_2 <= 1.60e-4.
- **P2 (exact-pi route).** At R = 160 and R = 240, the exact-rational-pi rate is >= the Poisson bound and within 1e-12 of it.
- **REF (second formulation, referee code, sha-pinned).**
  - indep.py (mpmath, 40 digits) on R = 40 gives the gain within 1e-20 of cert.py's exact-pi rate.
  - indepf.py on R = 160, R = 240 and the M = 1 PC (the only second route for the PC: its 4680-state exact-pi solve takes more than 10 min, so it is not run) gives gain - L in [-1e-14, 1.1e-12]. L is a 12-decimal floor; 1e-14 covers the referee's float print.
- **N1 (null, content).** The constant u = 1/2 policy at M = 2, R = 80 certifies within 1e-12 of the closed form 1 - (3/4) h2(1/3) (arb), and its exact-pi ball contains the closed form.
- **N2 (null, tampering).** The verdict builds four tampered copies of the P1 scheme itself: a reachable point deleted, a numerator set to D + 1, a point moved off the simplex, and NaN in h. All four must REJECT.
- **N3 (null, fake transcript).**
  - A transcript claiming 0.5427 (above U_2) must be REFUSED.
  - A transcript claiming 0.5425 (below U_2 but not supported by the recomputation) must be REFUSED.
  - The run's own cert_M2_R160.json must be ACCEPTED.
- **N4 (null, Poisson inflation).** The P1 scheme with h replaced by seeded random values (seed 20261218, uniform on [-5, 5]) must be VALID and certify at most the exact-pi rate upper end of the P1 chain.
- **N5 (null, physical simulation).** Run ref/mc.py on the R = 40 scheme with 400000 steps and seed 11. It must satisfy:
  - chi2 of P(S|V) = V at most dof + 4 sqrt(2 dof);
  - no visit to a state of zero belief;
  - simulated directed-information rate in [L_40 - 0.003, U_2 + 0.003], where 0.003 is about 3 sigma from the referee's seed spread of about 0.0008.

## Verdict
HOLD iff PC, P1, P1b, P2, REF, N1, N2, N3, N4 and N5 all pass; FAILED otherwise.
- Script: verdict_gl1.py RUN_DIR. It re-runs cert.certify on every scheme file and runs the pinned referee scripts after a sha check. It never trusts the logs.
- Selftest: verdict_gl1.py --selftest. It builds tiny schemes from scratch and covers:
  - acceptance and rejection paths;
  - a wrong closed form failing N1;
  - malformed input giving REJECT rather than a crash;
  - outward printing;
  - M = 1 schemes staying below log2(phi).
  It passed 2026-12-18.

## Labels (what is and is not claimed)
- POST HOC heuristic, not part of this bar: a power-law fit to the floors at R = 40, 80, 160 (exponent about 1.9; ref/ex.py) suggests the snapped family tends to about 0.54247. This is not evidence that the snapping loss tends to zero, nor that the DP policy is optimal.
- UNTESTED conjecture, not part of this bar: the mass of the SNAPPED, DP-approximate chain spreads over 99 / 189 / 435 / 607 points at R = 40 / 80 / 160 / 240. That is about proportional to R, while M = 1 stays bounded at 4-11 points. This suggests a one-dimensional belief set at M = 2. It describes the snapped chain only, not the optimal belief MDP; a large finite or fractal set would look the same.
- NOT CHECKED: prior art for the state-dependent snap. Nearest neighbours are the BCJR-invariant graph-based encoders of Sabag-Huleihel-Permuter (Chen-Sakai l.1622-1625). Gate on arXiv and Zenodo before calling the method new.

## Seal fields
- formula_ref: BAR-GL1.md:15-37, cert.py:1-19
- calibrated_on: none - PC reproduces the published value log2(phi) (PCVW 2008); the P1/P1b/P2/N1 windows were set on DISCLOSED unsealed probes, so this is a reproduction bar, not a blind prediction
- depends_on: 54848262bc
- null_not_symmetry: N1 changes the input law to u = 1/2, with a closed-form value about 0.23 lower; N2 changes the scheme data so that closure or range must fail; N3 changes the claimed number; N4 changes the bias function h, which may lower but never raise the bound; N5 replaces exact averaging by a physical simulation of the encoder with true state. None is a symmetry of the bound.
- target_form: exact rational lower endpoints, printed as 12-decimal floors (ROUND_FLOOR); widths printed as ceilings; [L_2, U_2] = [0.542452403149, 0.542611074085] bits
- parameters: R = 40, 80, 160, 240, 16000 (M = 2 at 40/80/160/240, M = 1 PC at 16000); M = 1, 2; D = 2^30 fixed - any D gives a valid bound, D only sets how finely the DP policy is rounded (selftest also runs D = 2, 4, 8); DP levels = 11, 21; refinements = 3, 5, 9; N5 seed = 11 fixed - one pre-registered draw, the referee's seeds 7, 11, 12, 13 are disclosed; N5 steps = 400000 fixed - the referee's disclosed spread was measured at this length
- instruments: dp.py make_scheme.py cert.py verdict_gl1.py run_gl1.sh seal/ref/indep.py seal/ref/indepf.py seal/ref/mc.py seal/ref/ex.py
- tolerances: PC_TOL = 1e-8 below log2(phi) and 0 above (target: the disclosed gap is 7.2e-10, so 14x headroom); P1_FLOOR = exact 5424/10000 (3.1e-5 headroom under [0.542430757245, 0.542430757246]); P1B_FLOOR = exact 54244/100000 plus an exact 12-decimal match (1.2e-5 headroom); P2 1e-12 (observed below 1e-14, so 100x margin); REF_TOL_HI = 1.1e-12 because L is a 12-decimal floor of the gain (needs at least 1e-12); REF_TOL_LO = 1e-14 bound on the referee's 15-decimal float print; N1_TOL = 1e-12 (observed below 1e-15); N5_RATE_TOL = exact 3/1000, about 3 sigma of the referee seed spread (about 8e-4); N5 chi2 bound dof + 4 sqrt(2 dof) (about 4 sigma). Known lint warnings: the referee's unmodified scripts carry 5 bare asserts and one 15-decimal float print. They are pinned as-is, deliberately. verdict_gl1.py runs them without -O (it refuses under -O), and uses their numbers only inside the REF/N5 windows above.
- ceiling: L_2 cannot exceed U_2 = 0.542611074085 (checked); P1 demands width <= 2.0e-4 and P1b demands <= 1.60e-4; disclosed width 1.586709e-4
- toy_model: M = 1 trapdoor (PC) through the same engine; there the optimal belief set is finite (4 points, PCVW 2008)
