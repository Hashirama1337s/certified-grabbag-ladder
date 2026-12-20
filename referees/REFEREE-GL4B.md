# REFEREE-GL4B (hostile referee, 2026-12-19; unsealed build, no BAR yet)

Read: THEORY-GL4B.md, RESULTS-GL4B.md, cert_gl4b.py (full), sealed gl3a/floor/cert.py (full), controls.sh,
tamper_route2.py, rsdp.py (structure only), dev/ outputs. blind/ NOT opened. No downloads, no browser.

## In plain words
Route 2's two headline floors are real: I re-ran the sealed checker myself on both scheme files and got exactly
0.450206643154 (M=3) and 0.387935272976 (M=4). Both sit under the sealed ceilings. The search code cannot fake a floor,
because the checker works out for itself which beliefs can be reached, rejects any missing one, and certifies only what
it builds. Route 1's checker is sound as far as I read it, but its controls barely test the hard part (the genie split
at M >= 3). The write-up claims as new a general-M cell split that the lab's own sealed gl1 checker already has.

## Claim 1: route 2 certified by the sealed checker. CORRECT WITH FIXES
- Checker identity: sha256 of gl3a/floor/cert.py = gl1/cert.py =
  ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972 (byte-identical, checked).
- Re-run (under memcap 6, from the scratch folder, gl3a/floor/cert.py):
  rs_M3_R300.json (sha 3327a797...): VALID, points 94399, reachable 94399, certified_lower 0.450206643154, peak 0.25 GB.
  rs_M4_R80.json (sha d51f5a02...): VALID, points 125806, reachable 125806, certified_lower 0.387935272976, peak 0.38 GB.
  Margins under the GL3A ceilings: 0.450586845460 - 0.450206643154 = 3.802e-4; 0.389115410535 - 0.387935272976 = 1.180e-3.
- Is validity carried entirely by cert.py? On the computing side, yes. cert.py does a BFS from all M+1 point masses with
  its own exact-Fraction filter and Kuhn split. It REJECTs any positive-weight vertex not in the list ("closure fails"),
  checks that each row's probabilities sum to exactly 1, and takes the minimum Poisson residual over the set it built
  itself. Points the search adds but never reaches are ignored. Any h is allowed. So a bad search can only lower the
  value or cause a REJECT. On the maths side, validity rests on the sealed GL1 proof chain (HOLD 8c92f1788e), which I
  did not re-referee here (including the PCVW Thm 3 step with randomised inputs).
- Fix 1 (sealing gap): cert.py takes M, R and D from the scheme file. A scheme built for the wrong M still comes back
  VALID, but for a different channel. The sealed scorer must check output M == target M, pin each scheme file's sha256
  in the run record, and score only the cert.py JSON.
- Fix 2: RESULTS says "the scheme is deterministic given those (... bicgstab and numpy sort are deterministic)". This
  was never tested (no run was done twice to compare the files byte for byte), and threaded floating-point sums can
  change the last bits. Either run it twice and compare, or drop the sentence and rely on the pinned scheme sha.

## Claim 2: route 1 (cert_gl4b.py). CORRECT, M=2 parity checked from files only
- What I checked by reading the code. Bayes numerators over Den = N*D*(M+1) are integers (overflow guards
  N*Den < 2^62 and the key bound are present). Kuhn weights are ws_0 = T - r_max, then differences, then r_min. Exact
  checks: ws >= 0, sum ws = T, sum ws_j v_j == N*cumA, vertices monotone and inside [0,N]. Transition weight ws_j over
  Den, so each row sums to Den, and this is checked. All weights > 0. Closure: every successor index is below n,
  because the state list is built by BFS from (0, delta_0). The certificate (RI*den + sum num (H_k - H_a)) / (den 2^E)
  is computed in exact integers. Rewards use floor/ceil of arb endpoints. liminf(a - b) >= liminf a - limsup b covers
  the two separate chains. The genie argument (decoder-only, conditioning reduces entropy) is sound.
- M=2 parity: final_M2_e7_N2048.json is VALID with 0.542469330153 and mesh_states 7217503, scheme_sha256 4b80a0d9...
  (= e7_q1536.json, checked). This equals the GL3A table value for cert5. I did NOT re-run it (4 GB, and the sealed run
  is using the PC). It is not a fully independent check, since cert_gl4b generalises cert5.
- Weak spot: at M >= 3 no control has a known answer and also exercises a split with non-trivial weights (see Claim 3).

## Claim 3: controls. CORRECT WITH FIXES (partly empty)
- Have content (they can fail where the honest run passes):
  - M=1 below log2 phi, 2.77e-8 under.
  - Closed forms. I recomputed I(X;Y|S) for u=1/2 under the Binomial(M,1/2) stationary law: M=3..7 give 0.071077550764,
    0.041823247628, 0.026975563672, 0.018686880458, 0.013683663495. Certified M=4 is 0.041823247627, which is the floor
    rounding, consistent. For M=2: 3/2 - (3/4)log2 3 = 0.311278124459133.
  - Route 2 drop_point (closure REJECT).
- Little content: the six malformed schemes, num>D, wrong_M and not_composition only hit the input parser. --claim+1e-10
  only tests one comparison. None of them reaches an internal arithmetic reject ("barycentre is not the exact Bayes
  posterior", "row does not sum"). Those paths have never fired.
- Gap: the N=1 controls use only point-mass vertices, so the split is trivial there. M=2 at N=256 is the only
  known-answer split test.
- Fixes:
  - (a) Add i.i.d. u=1/2 controls at M=3..5 with N a multiple of 2^M. The binomial law is then a lattice point, and the
    floor should equal 1 - E_pi H(Y|X,S). (POST HOC reasoning: under fair i.i.d. inputs every ball in the bag is fair
    and independent, so Y is i.i.d. fair. This matches the observed M=2 equality to 12 digits.)
  - (b) Cross-check route 1 against cert.py on the same object: one node with u=1/2 versus a cert.py scheme with
    num = D/2 at every point and R = N. The two chains are the same, so the values must agree.
  - (c) One mutation control on a scratch copy of each checker, e.g. an off-by-one Kuhn weight, which must REJECT.
  - (d) tamper_route2.py starts cert.py through subprocess without memcap. Wrap it in memcap.

## Claim 4: wording. CORRECT WITH FIXES
- RESULTS already states that route 2 is "the gl1 bound with a better search, not a new bound". Good.
- Overclaim: THEORY "New here: the general-M Freudenthal split in cumulative coordinates with exact integer barycentres".
  The sealed gl1 cert.py split() already does exactly this for any M (cumulative t_i, floors, remainders sorted
  descending, exact barycentre check). Prior art outside the lab (from memory, NOT OPENED): Freudenthal triangulation
  of the belief simplex for POMDP bounds, Lovejoy 1991. Fix: "new here: applying the gl1 split to the decoder-only
  genie on a (Q-node x lattice) chain at M >= 3, with a vectorised exact build". Add Lovejoy and point-based POMDP
  methods to the pending prior-art check.
- THEORY title "every M": the input check enforces M <= 16, and certified values exist only for M = 1..4. Say so.
- RESULTS "At M=4 gl1 at R=32 (7k states) beats route 1": 7,119 points is rsdp (route 2, 0.384956843214). The gl1
  full-DP value is 0.384976321823 on 6,314 points. Name which one is meant.
- "Route 1 is not viable at M >= 5 under 8 GB" and "reachable ~ R^(M-1)" are projections from two values of M. Label
  them projected. The "genie randomness is wasted" story is an interpretation. Label it so.

## Blocks release
Nothing published is affected. Before sealing route 2: Fix 1 (target-M check plus pinned scheme sha in the scorer).
Before using route 1 numbers at M >= 3: controls (a) or (b).

## Next strike
Run control (b): route 1 one-node u=1/2 versus cert.py with constant num = D/2, M=3, N=R=48 (small and cheap). If the
two checkers agree to 1e-12, route 1's general-M split is independently confirmed on a split with non-trivial weights.
