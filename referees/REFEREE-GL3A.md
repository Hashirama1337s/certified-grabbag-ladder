# REFEREE-GL3A: hostile referee on BAR-GL3A (draft, unsealed)

Referee seat, 2026-12-19. No file under review was edited. My scripts and logs are in `<LAB>/ladder/gl3a/referee/`: indep_check.py, tamper.py, null_R1.py, widths.py, and the logs indep_check.log, tamper.log, null_R1.log, third_headline.log. Every run went through memcap at 6 GB and took under 1 min. **Verdict: FIXES THEN SEAL.** The mathematics and the instruments are sound. The fixes are in the bar text, the scorer and the pins.

## In plain words
All five ceilings are real. I wrote my own checker without the lab's code and it agrees with all five. Seat B's checker also agrees with all five; until now it had been run on only two of them. The checker rejected every tampered certificate I planted. The sealed floor instrument works for any M: I ran it on a test case with a known pencil-and-paper answer at M = 3, 4 and 5 and it reproduced that answer exactly. Three things need fixing. The text claims belief graphs need about 100x fewer nodes than de Bruijn graphs, and the bar's own table contradicts that. The M = 2 width of 1.2e-5 rests on a floor that no referee has checked. One scoring item has no headroom and does not follow from any theorem.

## 1. Ceiling validity: CORRECT
- The chain is Fano, then conditioning on s0, then unifilarity, then Gibbs with Q(.|z_{t-1}) where z is a deterministic function of y^{t-1}, then telescoping. The inequality is required at every (s, node, x), so it holds for any start node, any start state and any encoder, randomised encoders included. The worst-state step is OPENED in Chen-Sakai src/arxiv-2611.24700.txt l.1852: "Cfb M,K <= CM,K fb,known(s) for every s, because a code that meets the criterion (14) can be used when the initial state is revealed to both terminals."
- qcert.py reads only the `next` table. Snapping, belief labels and the reference policy never enter it, and every `next` table is a deterministic graph by construction. Nothing depends on the snapped belief being the true belief.
- Limit case M = 1: U_1 - log2(phi) = 1.4e-12 > 0, as any valid ceiling must be.

## 2. Checker soundness: CORRECT
- qcert.py takes the ceiling of the upper ball endpoint for -log Q and the floor of the lower endpoint for -log W. Spot check: log2 3 * 2^46 = 111531820744437.62, up = ...438 and low = ...437 from both engines. All five ceilings pass in both directions.
- int64 headroom: the largest |T| is below 2^58.1 at M <= 12 (guard |h| < 2^52, QB <= 40), so nothing overflows.
- The loop covers every s and x, vectorised over all nodes. No pair can be skipped.
- My independent arb checker (prec 256, no qcert import) gives the following:

| M | min slack | at (s,c,x) | rho_needed upper |
|---|---|---|---|
| 1 | 7.6265086e-13 | (0,3,0) | 0.69424191363123734914 |
| 2 | 8.9197395e-14 | (2,8509,1) | 0.54248138671191080261 |
| 3 | 3.9652623e-13 | | 0.45058684545960347377 |
| 4 | 7.2089651e-13 | | 0.38911541053427910349 |
| 5 | 6.0194152e-13 | | 0.34413702831339805848 |

  All five are VALID. Seat B's certify.py on the headline M = 2..5 certificates also gives VALID, with the same minimum margins (third_headline.log).
- My own tamper plants on M = 1, 2 and 5 were all REJECTED (tamper.log, 20/20 each):
  - h at the binding point lowered by 1e-11, and the successor's h raised by 1e-11;
  - one node's column dropped from h, one state row dropped, one pa entry dropped;
  - pa nudged by 2^-20 in either direction;
  - M as bool, rho NaN / Inf / float, h = 2^60, next as float, negative or a triple, pa = 2^QB, QB = 41, HB = 49, M - 1;
  - rho - 1e-12.
- I re-ran the selftest on the current qcert.py (bf07c602...) and it PASSES.

## 3. Floors for M >= 3: CORRECT
- sha256 of floor/cert.py = ec57adf720ee..., byte-identical to gl1/cert.py and to the cert.py in the scored GL1 run GL1-20261218-211336 (seal 8c92f1788e).
- Nothing in it is fixed to M = 2. split() handles general M and checks the barycentre identity exactly, and the reward and filter are written for general M.
- Strong connectivity for every M is OPENED, Chen-Sakai l.1623: "For each M, the grabbag channel is a strongly connected unifilar finite-state channel (Appendix A)."
- New null (null_R1.log): an R = 1 lattice with u = 1/2 has the closed form sum_s Binom(M,1/2)_s I_s.

| M | exact-pi bracket | closed form | Poisson floor at h = 0 = min_s I_s |
|---|---|---|---|
| 3 | [0.071077550764056, 0.071077550764057] | 0.07107755076405639 | 0.048794940695 |
| 4 | [0.041823247627537, 0.041823247627538] | 0.04182324762753783 | 0.029049405545 |
| 5 | [0.026975563672318, 0.026975563672319] | 0.02697556367231825 | 0.020720839623 |

  A wrong W convention or an M hard-coded anywhere would move these numbers. **Fix:** add this as null N4 on the sealed copy (it runs in seconds).

## 4. The bar: CORRECT WITH FIXES
- The headline numbers match the certificate and floor JSONs exactly. Widths: 7.22e-10, 1.2056559e-5, 5.022345e-4, 4.139088712e-3, 8.72847147e-3. ORDER margins: 0.1518, 0.0919, 0.0610, 0.0408.
- **(a) WRONG claim.** "belief graphs beat de Bruijn by about 100x ... 4096 [de Bruijn] nodes is matched by 171 belief nodes." The bar's own table refutes it: R = 100, k = 0 gives 0.5428376, which is worse than the de Bruijn k = 12 value of 0.5426111. **Fix:** "794 belief nodes (0.5425295) beat the 4096-node de Bruijn k=12; 171 beat the 256-node k=8." That is about 5x, not 100x.
- **(b) Tolerances text is wrong.** It says "W3-W5 about 1.06x-1.2x". The actual bar/observed ratios are 1.195 for W3, 1.015 for W4 and 1.008 for W5. **Fix:** state these ratios.
- **(c) N3 lower edge.** The test rho_rebuilt >= U_M does not follow from any theorem, and at M = 1 it is a tie: 0.694241913632 = U_1 in the dry run. The M = 1 rebuild uses the same graph as the headline, R = 1000 with k = 0, yet the bar calls it "a different, smaller graph". **Fix:** replace the edge with rho_rebuilt >= L_M, which any valid ceiling must satisfy, and correct the wording.
- **(d) F2 scoring.** The bar says scheme_M2_R240 "must give 0.542452403149", but verdict_gl3a.py checks only the maximum of the two floors. **Fix:** score that sub-value explicitly (doctrine #18).
- **(e) M = 2 provenance.** L_2 = 0.542469330153 comes from seat B's cert4.py. That floor is unsealed and unrefereed: I found no referee file and no LOG entry for it, and cert4.py uses bare asserts at l.69, 72, 86, 96, 120, 132, 145 and 155. The width against the sealed floor is 2.90e-5, which exceeds the 2e-5 target. **Fix:** put both widths in the headline and write "W2 is met only via the unrefereed seat-B floor".
- **(f) Weak N1 items.** h - 1e-3 and the extreme Q flip would also be caught by a float checker, so they are not strict catches (#101). **Fix:** use h at qcert's argmax - 1e-11 and pa +- 2^-20, as I did.
- **(g) Structure conjecture.** "So no finite Q-graph reaches C^fb_M exactly" does not follow from an infinite belief set. P(y | belief) is linear in the belief and may take finitely many values. **Fix:** label it as a separate conjecture or drop it. The 4-point set at M = 1 is OPENED in PCVW src/arxiv-cs_0610047.txt l.1027: "the following four values of z, {b1 ..., b4}".

## 5. Process: CORRECT WITH FIXES
- bash -n run_gl3a.sh passes. There is no `set -e`, so later steps still run when one fails.
- The dry run used the old qcert (0b99ddbe...). The only difference is that the formatting changed from `str` to `format(...,"f")`, and pred now pins bf07c602.... The dry run therefore does not cover the current pin. **Fix:** re-run before sealing, as the bar already says.
- **Pins missing.** seatB_gl1/cert4.py (944181df...), seatB_gl1/poisson_iter.py (80769147...) and seatB_td2c/certify.py (3ed0509c...) run in place without a hash check. **Fix:** add them to pred.sha, and have the verdict compare floor_M2_seatB.json "cert_sha256" and "scheme_sha256".
- **Crash paths.** A missing certs/ceil_M*.json or a non-dict rebuilt JSON crashes the verdict (no VERDICT.json). So does a "(negative)" string from trunc12. **Fix:** wrap each in try and score it FAIL.
- **Coverage.** N2 covers only ceil_M1 and the rebuilt M = 2. **Fix:** run certify.py on all five headline certificates; it takes seconds.

## 6. Claims language: CORRECT WITH FIXES
- There is no "first" anywhere. "New" in l.44 means newly computed, which is fine.
- Prior art for belief-window Q-graphs: NOT CHECKED (the gate is running separately). Chen-Sakai l.1625-1628 (OPENED) cites learned Q-graphs built from input processes (Tsur-Aharoni-Goldfeld-Permuter). Keep the method as "standard duality bound on a chosen graph".

## Blocks release
Fixes (a), (c), (d) and (e), the missing pins, and a fresh dry run on the current qcert.

## Next strike
A referee pass on seatB_gl1/cert4.py. The headline W2 rests on it alone.
