# PROOF-ALLM 2026-12-19: is the grabbag capacity nonincreasing in M for every M?

Seat: PROOF (Moki & Julio). Source: Chen-Sakai arXiv 2611.24700, text at <LAB>/src/arxiv-2611.24700.txt (line numbers = splitlines). The question is posed open at l.1707: "Finally, it is open whether both capacities are nonincreasing in M."

## In plain words

A bag of M+1 balls is the same thing as a bag of M balls plus a pocket that holds one ball. Each turn, after the small bag gives out its ball, flip a coin that lands heads with chance 1/(M+2). Tails: pass the ball on. Heads: give out the ball in the pocket and put the new ball in the pocket. From outside, this machine behaves exactly like the bigger bag, ball for ball and probability for probability, whatever the sender does.

So the receiver of the small bag can build the big bag himself by bolting a pocket and a coin onto his own output. Anything that can be sent through the big bag can be sent through the small one at the same rate. Hence the capacity cannot go up when a ball is added. This holds with and without feedback, under the paper's worst-initial-state rule, for every number of colours K and every M.

**Status: the non-strict question (l.1707, "nonincreasing") is PROVED for all M, both capacities, all K >= 2.** The strict version (C_{M+1} < C_M at every step) is NOT proved for all M. It is certified numerically for the first steps (nofb 1->9, fb 1->8). For all M it is a GAP.

Magic-trick line: one pocket and a biased coin turn a small bag into a big bag, exactly, so the big bag can never carry more.

Ceiling line: this settles "nonincreasing" only. It gives no rate of decrease and no strictness. A step where C_{M+1} = C_M is not excluded by anything here.

## The Pocket Lemma (route R1/R2) - PROVED

Setup (paper l.398-404, (12), (13) l.414-421): state s in S_{M,K} (counts, sum M); input x is inserted; one of the M+1 balls is drawn uniformly; its colour is the output y; next state s + e_x - e_y. The capacities C_{M,K}, C^fb_{M,K} use the worst initial state, unknown to both ends, error averaged over messages (Def. 1-2, l.410-440, (14)).

**Composite channel P_M.** Run the M-bag channel; call its output Y'_t and its state S_t in S_{M,K}. A post-processor holds one ball of colour h_t (the pocket), starting at a fixed colour h_0, and uses coins B_1, B_2, ... i.i.d. Bernoulli(1/(M+2)), independent of everything else. At use t:
- B_t = 0: Y_t := Y'_t, h_t := h_{t-1};
- B_t = 1: Y_t := h_{t-1}, h_t := Y'_t.

The visible output is Y_t. Define T_t := S_t + e_{h_t}, which lies in S_{M+1,K}.

**Lemma 1 (pocket).** For any (feedback) encoder whose input X_t is a function of the message and Y^{t-1}, and any s in S_{M,K} and any h_0 in [K], the joint law of (Q, Y^n) under P_M started at (s, h_0) equals the joint law of (Q, Y^n) on the (M+1)-bag channel started at s + e_{h_0}, with the same encoder.

Proof. Condition on the whole past and on (S_{t-1}, h_{t-1}, X_t = x). Write z := S_{t-1} + e_x (M+1 balls).
(a) Output law. P(Y_t = i) = (M+1)/(M+2) * z_i/(M+1) + 1/(M+2) * 1{h_{t-1} = i} = (z_i + 1{h_{t-1}=i})/(M+2) = (T_{t-1,i} + 1{x=i})/(M+2). This is the (M+1)-bag kernel W_{M+1}(i | T_{t-1}, x) of (12). (Uses only that B_t is independent of the M-bag draw and of the past.)
(b) State update. If B_t = 0: T_t = S_{t-1} + e_x - e_{Y'} + e_{h_{t-1}} = T_{t-1} + e_x - e_{Y_t}. If B_t = 1: T_t = (S_{t-1} + e_x - e_{Y'}) + e_{Y'} = S_{t-1} + e_x = T_{t-1} + e_x - e_{h_{t-1}} = T_{t-1} + e_x - e_{Y_t}. Same rule as the (M+1)-bag.
By (a)-(b), T_{t-1} is the same deterministic function of (T_0, x^{t-1}, y^{t-1}) as in the (M+1)-bag, and P(Y_t = y_t | Q = q, Y^{t-1} = y^{t-1}, hidden (S_{t-1}, h_{t-1})) = W_{M+1}(y_t | t_{t-1}, f_t(q, y^{t-1})) does not depend on the hidden refinement. Averaging over the hidden refinement and inducting on t gives P(Y^n = y^n | Q = q) = prod_t W_{M+1}(y_t | t_{t-1}, x_t), which is (13) for M+1 with initial state s + e_{h_0}. QED.

This is the ball-side analogue of the paper's colour-merging coupling (Prop. 1, proof l.1362-1381): there colours are merged by a relabel; here one ball is moved out of the bag into a pocket.

**Theorem (monotonicity in M).** For every K >= 2 and M >= 1 (and M = 0, where the channel is noiseless): C_{M+1,K} <= C_{M,K} and C^fb_{M+1,K} <= C^fb_{M,K}. Also C^{fb,known}_{M+1,K}(s + e_h) <= C^{fb,known}_{M,K}(s) for every s in S_{M,K}, h in [K].

Proof. Take a feedback code (f_t, phi) for the (M+1)-bag of length n, J messages, worst-state error Pe_{M+1} = epsilon. Fix h_0 := 1. For a coin string u in {0,1}^n, the map y'^t -> y^t (pocket rule with coins u, start h_0) is deterministic and causal. Define the M-bag code C_u: encoder x_t = f_t(q, y^{t-1}(y'^{t-1}, u)) (this needs only past y', so it is a legal feedback encoder; if the original code is nonfeedback, so is C_u); decoder phi(y^n(y'^n, u)). Same n, same J.
By Lemma 1, for each s in S_{M,K}: E_U[Pe_M(s; C_U)] = Pe_{M+1}(s + e_{h_0}) <= epsilon, with U i.i.d. Bernoulli(1/(M+2)).
Derandomise: E_U[sum_s Pe_M(s; C_U)] <= |S_{M,K}| epsilon, so some u has max_s Pe_M(s; C_u) <= sum_s Pe_M(s; C_u) <= |S_{M,K}| epsilon, with |S_{M,K}| = binom(M+K-1, K-1), independent of n.
So a sequence of (M+1)-codes with Pe -> 0 and rate R gives M-codes with Pe -> 0 and the same rate R (Def. 2, l.432-440). Every rate achievable on M+1 is achievable on M, with and without feedback. For the known-state version, use h_0 := h and the code for initial state s + e_h; no derandomisation over s is needed beyond picking a good u (Markov). QED.

Corollaries (immediate): C_{M+k} <= C_M for all k; combined with Chen-Sakai Thm 2 (l.525-531, valid M >= 216 by Remark 1 l.535-540) every C_M, C^fb_M with M >= 1 is > 0 (since C_M >= C_{M'} > 0 for any M' >= max(M, 216)); for K=2 the certified values give C_M <= C_9 for all M >= 9.

Machine check (not part of the proof, a guard on it): <LAB>/proof-allM/check_pocket.py (sha256 prefix bc4b2cfc74f3d5ee), exact rational arithmetic, random feedback codes, K in {2,3}, M in {0,1,2,3}, n = 5 (K=2) / 4 (K=3), every initial state and every pocket colour: output laws of the composite and of the (M+1)-bag are equal in all 320 cases. Negative control: coin 1/(M+1) instead of 1/(M+2) gives different laws (detected). Run: memcap 4, exit 0, peak 0.01 GB.

What the brief warned about, and why it does not bite: single-letter degradation of kernels does not order capacities of channels with memory. Lemma 1 is not single-letter. It is a degradation of the whole output PROCESS by a causal finite-state post-processor with private i.i.d. randomness, valid for adaptive inputs, and with the (M+1)-bag's initial-state set covered (every s + e_h). These three properties are exactly what the transfer needs: causality (for feedback), process-level equality (memory), and initial-state cover (worst-state criterion, finite state set for derandomisation).

## Route status

**R1 (coupling / simulation) - PROVED (non-strict).** The encoder needs no change. The decoder of the smaller bag emulates the larger bag with a pocket + coin. With feedback, the encoder emulates the post-processed feedback by sharing the coin string u (fixed in the code after derandomisation). Nothing breaks. The paper's own coupling (Prop. 1, l.1362-1381) acts on colours, not balls, and cannot do this. Where the argument stops: it gives <= only.

**R2 (degradation) - PROVED in the process sense; this is the same proof.** The precise notion that suffices: Y^{(M+1)} = G(Y^{(M)}, U) with G causal, U independent of the message and of the channel, and every initial law of the bigger channel produced from some initial law of the smaller one (here s + e_h, h fixed). Whether the (M+1)-bag is "less capable"/"more noisy" in the single-letter sense was not needed and not checked.

**R3 (convexity) - GAP.** No structural reason for convexity of M -> C_M found. M is a channel parameter, not a resource, so time-sharing gives nothing. The Pocket Lemma does not iterate into a second-difference inequality. Its role has changed. Monotonicity no longer needs convexity. Convexity would now give STRICTNESS: if C_M = C_{M+1} with C convex and nonincreasing, then C is constant from M on, which contradicts C_M -> 0 (Thm 1, l.486-520) and C_M > 0 (above). Certified convexity (lab, GL5 verdict 39a67c221a): fb centres 2..5, nofb centres 2..4. Not decidable at fb centre 6 or nofb centre 5 with current brackets. All-M convexity: CONJECTURE, no route.

**R4 (asymptotic hybrid) - DEAD as briefed: no M0 exists.** The explicit bounds are (25), l.567: 0.0253 (M+1)^{-2/3} <= C_{M,2} <= C^fb_{M,2} <= 15.51 (M+1)^{-2/3}, for M >= 216. The constant is 4*12^{1/3} + 2^{8/3} = 15.50732, from (19), l.520. To get one step C_{M+1} <= C_M you need 15.51 (M+2)^{-2/3} <= 0.0253 (M+1)^{-2/3}. That means ((M+1)/(M+2))^{2/3} >= 612.94, which is false for every M. The ratio of constants (~613, l.570) can never be beaten by a one-step ratio that tends to 1. The bounds even leave the leading constant open (Remark 2, l.576-578). A one-step hybrid would need the asymptotics with error o(M^{-5/3}), which nobody has.
What R4 does give (PROVED, from (25) alone): coarse strict decrease, C^fb_{M',2} < C_{M,2} whenever M >= 216 and (M'+1) > 15174.85 (M+1) (= 612.94^{3/2}). With lab certified floors: C^fb_{M'} <= 15.51 (M'+1)^{-2/3} < L8_nofb = 0.18486606894760 <= C_8 once M'+1 > 768.28. The same holds with fb floor L8_fb = 0.241763765600 for M'+1 > 513.71. Both are now superseded for the non-strict question by the Pocket Lemma. They remain useful as sparse strict drops.

## Where we are on the full question

| claim | status |
|---|---|
| C_{M+1,K} <= C_{M,K}, all M, all K (nofb, worst state) | PROVED (Pocket Lemma) |
| C^fb_{M+1,K} <= C^fb_{M,K}, all M, all K | PROVED |
| same for known initial state (s+e_h vs s) | PROVED |
| strict, K=2: nofb steps 1->9, fb steps 1->8 | certified numeric (lab GL3B/GL4/GL4B/GL5); fb 8->9 under re-check (f4b83a4224) |
| strict, K=2, all M | GAP |
| strict along sparse jumps (ratio > 15175 for M >= 216; M' >= 768 vs M=8) | PROVED from (25) + lab floors |
| convexity in M, all M | CONJECTURE (certified fb c2..c5, nofb c2..c4) |

## Single best next strike

1. **Gate + referee the Pocket Lemma now** (cheap, decisive). The proof is short and the paper calls the statement open (l.1707). Run a hostile referee on this file plus check_pocket.py, and a strongest-tier prior-art gate on the method: "urn / bag channel, one-ball buffer degradation, capacity monotone in memory size". Query arXiv, Zenodo, Scholar and the Berger-Zhang lineage refs [8]-[10]. The proof is simple, so an existing published version must be ruled out before any "new". Optional sealable piece: a Lean check of the two algebraic identities in Lemma 1 (a) and (b). They are finite identities on integers/rationals and fit lab:lean-check.
2. **Strictness: sealable formulation.** Quantify the loss of the pocket. Target: C^fb_{M+1} <= C^fb_M - delta_M with explicit delta_M > 0. Candidate (UNTESTED): a receiver that sees Y' instead of Y gains I(Q; Y'^n | Y^n, U), and in each use with B_t = 1 the output reveals the pocket colour instead of the fresh draw. A per-use lower bound on that gain, uniform over near-capacity codes, would give strictness for all M. Pass-fail check against our certified steps: delta_M must be <= the certified gaps (e.g. nofb 8->9 margin 0.000845309465).

## Files
- <LAB>/proof-allM/PROOF-ALLM-2026-12-19.md (this report)
- <LAB>/proof-allM/check_pocket.py (exact check + negative control)
