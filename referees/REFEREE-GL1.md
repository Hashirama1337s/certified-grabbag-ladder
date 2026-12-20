# REFEREE-GL1 (hostile referee seat, 2026-12-18) — VERDICT: FIXES THEN SEAL

Reviewed: ladder/gl1/BAR-GL1.md (draft), cert.py, make_scheme.py, verdict_gl1.py, run_gl1.sh, cert_M*_R*.json, dry run runs/GL1-20261218-203318. The referee's own code is in [a scratch folder on the lab machine, redacted] (indep.py, indepf.py, mc.py, ex.py). The referee saw the targets.

## In plain words
The scheme works. The encoder really does know the bag state, the state-dependent snap really does make P(S|V) = V, and the number is a lower bound on a directed-information rate that the cited theorem turns into an achievable rate. I rebuilt the chain with my own code, using my own triangulation, filter, rewards and solver. Every disclosed value came back to 12 or more digits. A physical simulation of the encoder confirms P(S|V) = V. The main defect is a mismatch: the headline L_2 = 0.542452403149 (R = 240) is not the number the bar seals (P1 is R = 160, 0.542430757245). There is also a short list of checker and wording fixes. Neither overclaim is supported as stated.

## Verdicts

**1. State-dependent randomised snap: CORRECT WITH FIXES.**
- The encoder knows S. The state update is s' = s + x - y (Chen-Sakai, OPENED, src/arxiv-2611.24700.txt l.411-412: "st := st-1 + ext - eyt"). PCVW state this explicitly (OPENED, src/arxiv-cs_0610047.txt l.279-280: "This assumption allows the encoder to know the state of the channel at any time t because st is a deterministic function of the previous state, input and output").
- P(S|V) = V holds by induction on the conditioning (Y^t, V^t). Given S' = s', the draw probabilities lambda_i v_i(s')/beta(s') sum to 1 by the barycentre identity. So P(S'=s', V'=v_i | Y^t, V^{t-1}) = lambda_i v_i(s').
- Physical check, mc.py, R = 40, 200k steps at seed 7: chi2 181.0 on ~192 dof. At 400k steps: seed 11 gave 215.1/~208, seed 12 gave 198.0/~212, seed 13 gave 232.2/~206. Top cell V = (4,8,28): empirical [0.1, 0.199, 0.7] against v [0.1, 0.2, 0.7].
- Steps 1-4 are sound. H(Y_t|X^t,Y^{t-1},s0) is exact. Conditioning on V^{t-1} only lowers the first term. The Poisson telescoping gives sum E r >= N rho - 2 max|h| from every start in the reachable set.
- The PCVW citation is correct. Eq. (11) (l.298-303) is the max over p(x^N||y^{N-1},s0) of min over s0, so the law may depend on s0. The marginal over the draws is a causal-conditioning law, because the channel sees only (x_t, s_{t-1}).
- Fix (a): Chen-Sakai Def. 1 codes are deterministic, f_t(q, y^{t-1}) (l.405-407). State that the private randomness lives in the code-tree ensemble of the PCVW random-coding proof, not in the run-time encoder.
- Fix (b): "exact posterior" should read "posterior given (Y^t, V^{t-1})". It is not the decoder's posterior.
- Fix (c): rates are in bits and Chen-Sakai uses nats (l.322). Print L_2 in nats too: 0.542452403149 bits = 0.375999353831 nats.

**2. Unknown-s0 preamble: CORRECT (folklore).**
- Under x = 0 (the other colour), s never rises and 0 is absorbing, so Pe(s) <= P(Bin(T,1/(M+1)) <= M-1) + Pe_known(0) for every s, with T = o(n). This matches Def. 2 (worst s, deterministic codes, l.424-445).
- The same idea is the initial segment of Dabora-Goldsmith (as described by Chen-Sakai, OPENED, l.1825-1828). Label it standard, not ours.
- The reverse direction C^fb <= C^fb,known(s) is Chen-Sakai l.1853 (OPENED).
- Strong connectivity plus PCVW Thm 3 also make C^fb,known(s) the same for every s.
- The claim C^fb_{2,2} in [L_2, U_2] is CORRECT conditional on U_2 (54848262bc, not refereed here).

**3. Checker: CORRECT WITH FIXES.**
- Independent recomputation (my own up/down triangulation, own filter, mpmath at 40 digits). R = 40: gain 0.5418963822010831314232056, residual min = max to 25 digits, 211 points, closure holds. This matches the disclosed 0.541896382201.
- Float route (indepf.py):

  | Chain | Gain | Disclosed |
  |---|---|---|
  | R = 80 | 0.542317781762711 | 0.542317781762 |
  | R = 160 | 0.542430757245642 | 0.542430757245 |
  | R = 240 | 0.542452403149430 | 0.542452403149 |
  | M = 1, R = 16000 | 0.694241912910473 | 0.694241912910 |

- Rounding: certified_lower is floor(rho*1e12) applied to an exact rational. Its 12-decimal float print is safe, since the double error is far below 5e-13.
- Fix (d): exact_pi rate_lo/rate_hi and residual_max are printed round-to-nearest (`.15f`). Label them, or round them outward.
- Fix (e): the barycentre, sum-to-one and probability identities in cert.py are bare `assert` statements, which vanish under `python -O`. split() raises ValueError instead of returning REJECT, and NaN in h would crash. Make them explicit REJECTs.
- Fix (f): "two independent routes" overstates it. Both routes share cert.py's transition builder, and only the averaging differs. The PC has no exact-pi route (limit 0, though 4680 <= 5000). Name my indep.py as the second formulation, or run a blind seat (doctrine #31).

**4. Positive control and nulls: CORRECT WITH FIXES.**
- PC: 0.694241912910 against log2 phi = 0.6942419136306, a gap of 7.2e-10 under a 1e-8 tolerance. The control can fail. M = 1 is the trapdoor (Chen-Sakai l.42).
- N1 is weak. A far-lower value cannot detect inflation. But the half policy has a closed form: 1 - (3/4) h2(1/3) = 0.311278124459133, which my code reproduces exactly (mass sits on one point). Fix (g): make N1 "equals 1 - (3/4)h2(1/3) to 1e-12". That tests content.
- N2 and N3 test serialisation and strings only.
- Fix (h): add N4, random h, which must certify <= the exact-pi rate. This tests that the Poisson minimum cannot inflate.
- Fix (h, continued): add N5, a physical simulation (mc.py-style): a chi2 test of P(S|V)=V, plus a simulated directed-information rate >= L - 3 sigma. My simulated rates were 0.54203 (seed 7, 200k steps), then 0.54119 / 0.54215 / 0.54282 (seeds 11-13, 400k steps). All are consistent with being >= 0.541896.

**5. Overclaims.**
- (i) **Headline mismatch: WRONG as written.** The brief's L_2 = 0.542452403149 is R = 240. The bar's P1 seals R = 160 = 0.542430757245, and R = 240 appears only as a disclosed probe. Fix (i): either headline 0.542430757245 (width 1.803168e-4), or add a sealed P1b at R = 240 (DP about 6 min, under 10 min) with floor 0.54244 and width 1.586709e-4.
- (ii) Bar typo: the ceiling field says "target width is about 2e-3", but P1 demands 2.0e-4.
- (iii) **"C_2 is probably about 0.5425": CORRECT WITH FIXES.**
  - Proved: [0.542452403149, 0.542611074085], i.e. 0.54253 +/- 0.00008.
  - Fitting the floors 40/80/160 gives exponent p = 1.899. That fit predicts L240 = 0.54245298 (actual 0.54245240) and an extrapolated limit of about 0.54247-0.54248 for the snapped family.
  - Stated as fact this is a heuristic. Label it POST HOC extrapolation. It is not evidence that snapping loss tends to 0, nor that the DP is optimal.
- (iv) **"The optimum is an infinite 1-D belief set": WRONG as a claim; acceptable only as UNTESTED conjecture.**
  - Evidence: the snapped chain needs 99, 189, 435, 607 points for 99% of the mass at R = 40/80/160/240, which grows about R^1.0.
  - Control: M = 1 stays bounded at 10, 4, 9 points (R = 120/1000/16000), consistent with PCVW's 4 points. So the diagnostic can tell the two cases apart.
  - But this describes the snapped, DP-approximate chain, not the optimal belief MDP. A large finite or fractal set would mimic it.
- (v) **Prior art for the scheme: NOT CHECKED** (no web this seat). The nearest neighbours are the Q-graph / BCJR-invariant graph-based encoders (Sabag-Huleihel-Permuter, cited by Chen-Sakai, OPENED, l.1622-1625: "Their lower-bound problem yields graph-based encoders from admissible BCJR-invariant input distributions"). Gate it (arXiv + Zenodo) before calling the state-dependent snap new.

## What blocks the seal
Fix (i), the headline/P1 mismatch, and fix (e), the asserts made into REJECTs. Fixes (a)-(d), (f)-(h) and the (ii) typo are text or cheap additions. Put them in before sealing. None changes a number.

## Single next strike
Add P1b (R = 240) plus N1-closed-form, N4 and N5 to the draft, then seal and run run_gl1.sh. That makes 0.542452403149 a sealed, independently reproduced floor.
