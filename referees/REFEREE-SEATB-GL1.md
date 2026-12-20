# REFEREE-SEATB-GL1: seat-B grabbag feedback floor, K=2, M=2 (C^fb_2 >= 0.542469330153)

Referee seat (hostile, fair). 2026-12-19. Outputs: <LAB>/seatB_gl1/referee/. No seat-B file was edited.
Index disclosure: the auto-memory index was in my context. It carries no M=2 feedback number.

## In plain words
The floor holds. Seat B fixes a feedback encoder and then gives the receiver a little imaginary extra help. That help can only make the receiver's uncertainty smaller, so it can only lower the measured rate, never raise it. With the help in place, the whole system becomes a finite chain of 7,217,503 states, and the chain's long-run average can be checked line by line. I wrote my own checker from the channel definition. It imports none of seat B's code and builds the chain a different way (vectorised forward closure), and it lands on the same states and the same 12 digits. Three things need fixing, none of which blocks the number: the instrument's bare asserts (one of them really does carry weight), two source citations that say more than the sources do, and a wrong file path in the brief.

## Claim 1: theorem chain. CORRECT WITH FIXES
- (A) The scheme sets x_t ~ Ber(u[q_{t-1}][s_{t-1}]), with q a function of y^{t-1}. That is inside Permuter et al. Thm 1's class. OPENED arxiv-cs_0610047.txt l.242-252: "C_FB = sup_{p(x_t|s_{t-1},y^{t-1})} lim inf (1/N) sum I(X_t,S_{t-1};Y_t|Y^{t-1})", for "a strongly connected unifilar FSC when initial state s0 is known". Any one policy's liminf is at most the sup, so it is a valid lower bound on C^fb,known(0).
- Hypotheses. OPENED Chen-Sakai l.1623: "For each M, the grabbag channel is a strongly connected unifilar finite-state channel (Appendix A)". App. A.B (l.1832-1846) proves unifilarity and connectivity.
- (B) Worst unknown start. Def. 1 (l.427-435) takes Pe = max_s Pe(s), with the state "fixed but unknown to the encoder and the decoder". Seat B's flush is valid. With x=0, a state s >= 1 emits a 1 with probability s/3 >= 1/3 and then drops by one, while state 0 stays put. So P(S_L != 0) <= P(Bin(L,1/3) <= 1), uniformly in s_0. On the event S_L = 0, the post-prefix law is exactly the known-state-0 law, because the prefix does not depend on the message. With L = floor(sqrt n) the rate loss vanishes. The reported quantity really is a lower bound on worst-state C^fb_2 (also on C^fb,known(0)), not a best-state value.
- (C) Genie split. I re-derived it. Draw G_t = j with probability lambda_j v_j(S_t)/beta_t(S_t). Then P(G_t=j | past) = lambda_j, and the genie-conditioned posterior is v_{G_t}. X_t is independent of G^{t-1} given (S_{t-1}, Y^{t-1}). Then H(Y_t|Y^{t-1}) >= H(Y_t|Y^{t-1},G^{t-1}) = E h2(T1/Den). I checked the barycentric code at cert4 l.130-136: both triangles, and the face cases beta(s)=0, where the zero weights land only on face vertices. Correct.
- (D) Poisson telescoping is valid from the actual start, over the BFS-reachable set. My checker confirms independently that this set is closed (7,217,503 states, 998 BFS levels).
- Fixes:
  - REPORT.md says "Chen-Sakai App. A notes that connectivity makes C^fb,known(s) independent of s". I did not find that in l.1815-1866. The opened sentence (l.1851) is only "C^fb <= C^fb,known(s) for every s". Drop the claim or give a locator. The bound does not need it.
  - "not in either paper" (genie split): novelty NOT CHECKED, because the brief allowed no browser. Soften to "our formulation; prior-art check pending".
  - "Four separately written versions of the certifier agree" (RESULT.md): all four come from one seat. Say "four code paths by the same seat".

## Claim 2: arithmetic. CORRECT WITH FIXES
- The rewards are rigorous:
  - L1 is an arb enclosure at 128 bits, rounded down to a float (float_down, l.31-37, loops until f <= lower).
  - cz is an exact arb enclosure, used on the 'upper' side.
  - h enters as exact dyadics, and the sums use arb.
- The printed value comes from trunc12: floor(lower(R)*1e12) in exact integers, with no float formatting. The arb value is [0.542469330153252196749983854899 +/- 3.99e-31], printed as 0.542469330153, so the rounding goes outward.
- `python -O` on the main scheme at N=2048 (referee/cert4_O_main_2048.json) is byte-identical in every certifying field: H_rate_lower [0.934228143597373198018156076797 +/- 1.69e-31], HYXS_upper [0.391758813444121001268172221899 +/- 4.34e-31], rate 0.542469330153. On honest data, -O loses nothing.
- Which asserts carry weight:
  - **l.69 (0 <= u <= 1) does.** I planted u[0][2] = 16777217/16777216. Without -O: AssertionError. With -O: the Z certificate silently printed a NEGATIVE "upper bound" on H(Y|X,S), "cert upper [-3.2840829672626015284e-7 +/- 1.73e-27]". That would inflate R. The mesh build then never terminated, and I killed my PID (log: cert4_tamper_poor_M2_u_eps-O_KILLED_nonterminating.log). u = 3/2 and u = -1/4 crash under -O with IndexError at l.109, so they are caught by accident, not by a guard.
  - l.72, 145 and 155 are tautologies by construction.
  - l.86 and 120 (row sums) hold even for invalid u, so they guard nothing extra.
  - l.96: an overflow would also raise in array('q').
  - l.132 is a geometric impossibility.
  - No check enforces w > 0 (a w == 0 is just skipped), so non-negativity rests on l.69 alone.
- **Fix:** turn every assert into `if not ...: reject()`, add an explicit `w > 0` check and an `nxt` range check (a negative index wraps silently), then re-seal.

## Claim 3: independent re-check. CORRECT
- What the checker does (referee/ref_check.py, sha256 3aa4a852b08cf33369f5e0368d96519287450884374e7b41eeab98f47ac00fc6; the main N=2048 run used the version before I added the `u:<q>` tamper option, a change that touches only the tamper branch):
  - It rebuilds the (q,s) chain and the mesh chain from the scheme JSON alone. Integer weights must sum exactly to Den in every row.
  - Rewards: mpmath at 40 digits, pushed outward by 2 ulp. This is not interval arithmetic: the error budget leans on mpmath's accuracy.
  - Poisson solve: my own damped RVI, with h normalised by its mean.
  - Float residuals, minus a proven per-row error budget (2.85e-14 mesh side, 1.04e-14 Z side).
  - The 20 worst rows are re-evaluated exactly in Fractions: float min 0.9342281435973742, exact 0.9342281435973743.
- Main result (ref_main_2048.json):
  - States match seat B exactly: 14074 Z, 7217503 mesh.
  - gH_lower 0.9342281435973455, gX_upper 0.39175881344414054.
  - **rate 0.542469330153205, 12-digit floor 0.542469330153**. Seat B has 0.542469330153252, a difference of 4.7e-14, inside my budget.
- Second point at N=256: seat-B cert4 gives [0.542445101940818713882848069270 +/- 4.31e-31]; mine gives 0.5424451019407706.
- Controls:
  - Poor i.i.d. scheme, N=64: 0.3112781244591063, below the closed form 0.3112781244591329.
- Tampers:
  - (a) +1 on one transition weight of the start row: REJECT, "row 0 sums to 25769803777 != 25769803776".
  - (b) Drop one reachable state: REJECT, "closure: a successor is not in the certified state set".
  - (c) Node 190 (highest stationary mass, 0.0311) set to a coin flip, N=256: rate falls from 0.5424451019407706 to 0.5356534611707088, and gX rises to 0.39833261975960776. The value moves the right way.
  - (c') Node 0 set to a coin flip: no change (0.542469330153205). Node 0 is transient: its only in-edge is its own y=1 loop, and its stationary mass is 0.0. This is correct behaviour, not a dead instrument.
  - u outside [0,1] (three variants): REJECT.
- Budget overrun: a node-190 tamper run at N=2048 ran past 10 minutes in RVI. I killed it by PID (log ..._KILLED_overbudget.log) and replaced it with the N=256 pair above.

## Claim 4: consistency. CORRECT
- Below the ceiling: 0.542481386712 (ceil_M2.json, rho_needed 0.542481386711927, rounded up) - 0.542469330153 = **1.2056559e-5 > 0**.
- Above the sealed floor: 0.542469330153 - 0.542452403149 (gl1 cert_M2_R240.json) = **1.6927004e-5 > 0**.
- Width against the sealed floor: 2.8983563e-5.
- Path error: floor_M2_seatB.json does NOT exist at ladder/gl3a/floor/. It is at ladder/gl3a/runs/GL3A-20261219-004133/floor_M2_seatB.json. Its certifying fields and both sha256 values equal seatB_gl1/runs/c4_e7q1536_2048.json. Only "seconds" differs (137.1 vs 266.6).

## What blocks release
Nothing in the mathematics or the digits. Before the GL3A headline cites this floor:
1. Convert the asserts into explicit rejects, adding a w > 0 check and an nxt range check.
2. Seal that instrument together with the scheme hash 4b80a0d9...6bec5ff.
3. Fix the two citation lines and the "four versions" wording.
4. Correct the floor path in the brief and the BAR.

Until then, label the headline width "via the refereed, unsealed seat-B floor".

## Single next strike
Write cert5.py, which is cert4 with explicit rejects plus the w > 0 and nxt-range checks. Seal it with the scheme hash. Run it once normally and once under -O at N=2048. Both runs must print 0.542469330153, and the u_eps tamper must REJECT in both.
