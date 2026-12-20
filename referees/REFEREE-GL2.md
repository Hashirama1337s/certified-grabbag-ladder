# REFEREE-GL2: hostile referee on LADDER-GL2-PROBE (s1 ceiling proof, s4 floor transfer)

Seat: referee, 2026-12-18. Files under review were not edited. Referee scripts (new, independent):
[a scratch folder on the lab machine, redacted], brute_d.py, periodic_d.py, ref_floor.py}`.
All runs via memcap 6 GB. **Verdict: FIXES THEN SEAL.**

## In plain words

The two halves are both right. The 3-ball ceiling of 0.3716 is a genuine certificate: my own code, written a
different way, gets the same number to 15 digits. A brute-force check over every input string also never breaks the
bound. The 2-ball floor of 0.41372 matches my own exact computation too, and its direction is right. But both
headline decimals are rounded the wrong way in their last digit, and the floor transfer needs one more written step.
The general "works for any unifilar channel" bound is already in print in belief-state form (1911.02113 Thm 3-4).

## Claim 1: generalised ceiling proof (s1). CORRECT WITH FIXES

I went through every step against `build-ub3/PROOF-COLLAPSE.md`. The brief's path `<LAB>/PROOF-COLLAPSE.md`
does not exist, and neither does `td2c/src/`. The text used is `<LAB>/src/arxiv-2611.24700.txt`.
- Fano + Step 2 + Step 3: these need only a fixed s0, a fixed x^n (no feedback) and unifilarity z' = z + x - y (OPENED
  Chen-Sakai eq. (12)-(13), lines ~397-430). A bound for every fixed s0 covers the worst-state criterion (14). OK.
- Replacing Lemma 0: correct. Lemma C1 needs only (J) under a fixed input, i.e. the Markov property of
  (Z_t, Y_t). It does not need a coin realisation. OK.
- Replacing Lemma L: conditioning on the first step with weights W(y|z,x) = (z_y+[x=y])/(M+1) is the right
  recursion. OK.
- Lemma K / C2 telescoping: verbatim. rho_cert is a max over all (M+1)2^k states, including every z. OK.
- **Fix 1a.** PROOF-COLLAPSE-GB must write out the first-k padding term K0 = k|r_max - rho| + span h. The s1 table
  omits it.
- **Fix 1b (prior art).** "Nothing in the argument uses the bag; it holds for any unifilar FSC" is not new.
  Huleihel-Sabag-Permuter-Kashyap-Shamai, arXiv 1911.02113 (OPENED, lab copy `src/arxiv-1911.02113.txt`): "Theorem 3.
  For any unifilar FSC and a graph-based test distribution R_{Y|Q} > 0 that are jointly indecomposable, the channel
  capacity is bounded as C <= lim max_{x^n} (1/n) sum_t sum_{q,s} z_{t-1}(q,s) D(P_{Y|X,S}(.|x_t,s) || R_{Y|Q}(.|q))"
  (lines ~315-322). Theorem 4 makes this a DP. Order-k Markov is a Q-graph. The lab's own content is the *collapse*
  to a finite (z, x-window) chain with a checkable Bellman-inequality certificate, which needs no indecomposability.
  Delete "may well be folklore" and cite this.

## Claim 2: the 16-state M=3, k=2 certificate. CORRECT WITH FIXES

My `ref_ceil.py` uses the closed-form kernel (no ball enumeration), forward propagation of the law of (Z, output
window), and D enclosed whole as arb balls (256-bit). It reads `probecert_M3_k2.json`:
`rho_up(ref, rounded up 15dp) = 0.371563749855404  argmax=(2, '11', 0)  max ball rad 5.9e-77`.
This agrees with exact_probe (0.37156374985540364) and with its argmax.

End-to-end check, no collapse used (direct Step-3 sums, all z0, all x^n):
- `n=12: max [sum_(t>k) E r_t - (n-k)rho - span h] = -0.105104`
- `n=16: -0.081651`
- Periodic inputs with p <= 10, plus a width-2000 beam, at n=300: `max slack -0.581233`. Best long-run rate
  `0.371273 pattern (0,)` against rho `0.371564`. The certificate is nearly tight on the constant input. No violation.
- The k=1 to k=2 drop (0.4262 to 0.3716) is large but internally consistent.
- **Fix 2a (overclaim, last digit).** The certified value is 0.371563749855404..., so the claimed "C_3 <=
  0.371563749855" sits *below* the certificate. It must read **C_3 <= 0.371563749856**. The cause is an instrument
  bug: exact_probe prints `float(rup):.12f`, which rounds to nearest, not up. Instrument A must print a ceil-rounded
  decimal (as verify_collapsed.py does).
- Fix 2b: the N1/N4 nulls as already planned. The current h-sabotage null cannot fail.

## Claim 3: L_8 floor and transfer (s4). CORRECT WITH FIXES

My `ref_floor.py` uses fmpq matrices A_y, a rank-checked unique pi, and words by matrix products. Output:
`pi=['31/104','9/52','3/104','3/104','9/52','31/104']`.
- N=4: `0.384240912538`; **N=8: `0.413717012566`**; N=10: `0.416839499493` (lower endpoints, rounded DOWN, 12dp).
- All three match the s2b table.
- Perturbed input f=1/4: `0.410204585687` (the instrument moves).

Direction: H(Y_N|Y^{N-1},H_0) <= the entropy rate (genie conditioning), and H(Y^n|X^n) <= n E_pi H(W) + H(H_0). So
L_N is a lower bound on the stationary information rate. Right way round.
- **Fix 3a (overclaim, last digit).** 0.413717012566 < 0.4137170126, so the claim must read **0.4137170125 <= C_2**.
  Same cause: `float(lo.mid()):.10f` rounds to nearest.
- **Fix 3b (transfer step).** In stationarity X^n and Z_0 are correlated, so the stationary joint start is not a
  non-feedback code. Write the chain:
  1. Condition on H_0 = (u0, z0). For fixed u0 the input law is independent of z0.
  2. Eq. (102) gives C >= lim (1/n) I(X^n;Y^n|H_0 = h) for every h. Chen-Sakai (OPENED, lines ~1777-1781): "for
     every s in S_{M,K}, C_{M,K} = lim (1/n) max_{P_{X^n}} I(X^n;Y^n|S0 = s), where the limit exists and does not
     depend on s".
  3. Average over pi, then use I(X;Y|H_0) >= I(X;Y) - H(H_0).
  The penalty is **log2(|U|(M+1)) = log2 6**, not log2(M+1) as s4 says.
  (102) rests on Chen-Sakai Lemma 4 and Gallager (NOT OPENED by me), so label it CITED.
- Fix 3c: the PROBE-EXACT floor table has no saved output file (floors.out holds no L_N ball lines). Save one.

## Claim 4: positive control at M=1. CORRECT (by referee instrument). Not yet run by the lab's instrument

`ref_ceil.py` with M=1 on the published certs reproduces the published verifier's 15-dp values and argmax:
- k3_opt `0.578638551235890`
- k4_cvx `0.576155708535299`
- k7 `0.575232734722443`
- k8_cvx `0.575133916824167`

M=1, k=1 gives 0.584963188652 against log2(3/2) = 0.5849625 (T snapped to 2^-20). The probe itself only
"brackets" U_2 and U_3. exact_probe cannot read published certs (it re-solves h from overwritten .npy files), so P1
is still owed by Instrument A.

## Claim 5: overclaims and scope. CORRECT WITH FIXES

- The two last-digit roundings (2a, 3a).
- The general-FSC prior art (1b).
- The scope line is fair. Chen-Sakai line 1684 (OPENED): "Finally, it is open whether both capacities are
  nonincreasing in M." This is one step (K=2, M=2->3, non-feedback), and only after seal and blind replication.
- Ladder-preview numbers are float PROBE. Rung 3's +6e-4 at k=2 is not a claim.

## What blocks sealing

Fixes 2a, 3a and 3b, and P1 run on Instrument A itself. None of them threatens the margin: 0.413717012566 -
0.371563749856 = 0.0421533.

**Next strike:** build Instrument A with ceil-rounded output. Run P1 on cert_col_k3_opt, k4, k7 and k8; the targets
are above. Then seal with the corrected decimals 0.371563749856 / 0.4137170125.
