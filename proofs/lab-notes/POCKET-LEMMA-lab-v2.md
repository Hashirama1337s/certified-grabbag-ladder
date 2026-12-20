# PROOF-ALLM v2, 2026-12-19: is the grabbag capacity nonincreasing in M for every M?

Seat: PROOF (Moki & Julio). v2 applies REFEREE-POCKET.md. v1 (PROOF-ALLM-2026-12-19.md) is kept unchanged for the record.
Source: Chen-Sakai arXiv 2611.24700, text at <LAB>/src/arxiv-2611.24700.txt.
**Line convention (one, throughout): Python `splitlines()` on the file read as latin-1.** Anchors used: "Fix integers" l.392; (12) l.404; Def. 1 l.411; (13) l.420; (14) l.435; Def. 2 l.443; Thm 1 l.493; (19) l.528; Thm 2 l.533; Remark 1 l.542-547; (25) l.573-577; Remark 2 l.584; Wu-Anastasopoulos l.1671-1673; open question l.1707; Lemma 4 slot proof l.1762-1769; (102) l.1805; Prop. 1 proof l.1381.
Novelty: NOT claimed. The prior-art gate is still running.

## In plain words

A bag of M+1 balls is the same thing as a bag of M balls plus a pocket that holds one ball. After the small bag gives out its ball, flip a coin that lands heads with chance 1/(M+2).
- Tails: pass the ball on.
- Heads: give out the pocket ball instead and keep the new ball in the pocket.

From outside, this machine behaves exactly like the bigger bag, whatever the sender does. So the receiver of the small bag can build the big bag himself. Anything that can be sent through the big bag can be sent through the small one, so adding a ball never raises the capacity. This holds with and without feedback, under the paper's worst-initial-state rule, for every K >= 2 and every M >= 1.

Second fact (v2): the pocket loses no colours at all. The ball swapped in at a heads comes out at the next heads. Only the timing is lost. So whether each step is a STRICT drop comes down to one question: do good codes for the bigger bag reveal the coin timing at a positive rate?

**Status.**
- The non-strict question at l.1707 ("nonincreasing") is PROVED for all M >= 1, for both capacities, for every K >= 2. A hostile referee found it CORRECT.
- STRICT decrease for all M is a GAP. Flat stretches occur in a nearby model, so strictness is a real question (see Flat stretches below).

Magic-trick line: one pocket and a biased coin turn a small bag into a big bag exactly, so the big bag can never carry more. The pocket forgets no colour, only when it swapped.

Ceiling line: this settles "nonincreasing" only. It gives no rate of decrease and no strictness. A step with C_{M+1} = C_M is not excluded.

## The Pocket Lemma - PROVED (referee: CORRECT)

The setup follows the paper (l.392-404, (12), (13), (14), Defs 1-2 at l.411 and l.443). The state s lies in S_{M,K}. The input x is inserted, one of the M+1 balls is drawn uniformly, its colour is the output y, and the next state is s + e_x - e_y. The paper fixes M >= 1 (l.392).

**Composite channel P_M.**
- Run the M-bag channel, with output Y'_t and state S_t in S_{M,K}.
- The pocket holds colour h_t, starting at a fixed h_0.
- The coins B_t are i.i.d. Bernoulli(1/(M+2)), independent of everything else.
- B_t = 0: Y_t := Y'_t and h_t := h_{t-1}.
- B_t = 1: Y_t := h_{t-1} and h_t := Y'_t.
- Put T_t := S_t + e_{h_t}, which lies in S_{M+1,K}.

**Lemma 1.** Take any feedback encoder X_t = f_t(Q, Y^{t-1}), any s in S_{M,K} and any h_0. The joint law of (Q, Y^n) under P_M started at (s, h_0) equals the joint law on the (M+1)-bag started at s + e_{h_0}.

Proof. Condition on the past and on (S_{t-1}, h_{t-1}, X_t = x), and put z := S_{t-1} + e_x.
- (a) Output law: P(Y_t = i) = (M+1)/(M+2) * z_i/(M+1) + 1{h_{t-1}=i}/(M+2) = (T_{t-1,i} + 1{x=i})/(M+2). This is (12) at M+1.
- (b) State update, B=0: T_t = T_{t-1} + e_x - e_{Y_t}.
- (b) State update, B=1: T_t = S_{t-1} + e_x = T_{t-1} + e_x - e_{h_{t-1}} = T_{t-1} + e_x - e_{Y_t}.
- So T_{t-1} is the same function of (T_0, x^{t-1}, y^{t-1}) as in the (M+1)-bag. The step law depends on the hidden (S, h) only through T.
- Average over the hidden split and induct on t. This gives (13) at M+1. QED.

Kinship (stated so the gate can weigh it): the paper's own proof of Lemma 4 (l.1762-1769) already writes the bag as M slots plus a uniform index in {0, ..., M}. The pocket is one more slot, hit with chance 1/(M+2). The paper used the slots to couple two initial states. It did not split off a slot to compare M with M+1. The colour-merging proof of Prop. 1 (l.1381ff) relabels outputs. It has no ball-removal device.

**Theorem.** For every K >= 2 and M >= 1:
- C_{M+1,K} <= C_{M,K};
- C^fb_{M+1,K} <= C^fb_{M,K};
- C^{fb,known}_{M+1,K}(s + e_h) <= C^{fb,known}_{M,K}(s) for every s and every h.

Proof.
1. Fix h_0 := 1 and a coin string u. G_u, the map y'^t -> y^t, is deterministic and causal.
2. Build the M-bag code C_u from an (M+1)-bag code (f_t, phi). Its encoder is f_t(q, G_u(y'^{t-1})), which is a legal feedback encoder; a nonfeedback code stays nonfeedback. Its decoder is phi o G_u. Same n, same J.
3. By Lemma 1, E_U Pe_M(s; C_U) = Pe_{M+1}(s + e_1) <= epsilon for every s.
4. Remove the randomness. Some u has max_s Pe_M(s; C_u) <= |S_{M,K}| epsilon, where |S_{M,K}| = binom(M+K-1, K-1) does not depend on n.
5. Hence every rate achievable for M+1 is achievable for M (Def. 2, l.443).
6. Known-state case: take h_0 := h. A single state needs no factor.
QED.

Remark (M = 0, outside the paper's definition, l.392 fixes M >= 1). With M = 0 the bag is the noiseless channel, with C = log K. Adding a fair-coin pocket (1/(M+2) = 1/2) gives exactly Blackwell's trapdoor channel (the paper's Example 1). So the lemma's limit case recovers the classical object.

Remark (Sec. V-E draw-before-insert model with b balls). For nonfeedback codes the paper matches it to M = b - 1 after a one-use shift (l.~1660-1668). The nonfeedback monotonicity therefore carries over in b. The feedback case there needs its own comparison, as the paper says, and it is NOT claimed.

Corollary (positivity, fixed per referee 5a). C_M > 0 and C^fb_M > 0 for every M >= 1. Reason: C_M >= C_{M'} > 0 with M' = max(M, 65536), by Thm 2 (l.533) in the range given by Remark 1 (l.542). The "216" in the text file is 2^16 with the superscript lost. Remark 1's own derivation needs (M+1)^{1/3} >= 36 (l.547), i.e. M+1 >= 46656. The paper's sufficient range is M >= 2^16 = 65536.

## Machine checks (guards, not part of the proof)

check_pocket_v2.py (sha256 prefix 353eb02ae5570c78) uses exact rationals and contains no bare asserts. Every check counts failures, and the script exits 1 on any failure.
- **A, law equality:** composite vs (M+1)-bag, joint law of (Q, Y^n), J = 3 messages, random feedback encoders. K in {2,3}, M in {0,1,2,3}, n = 5 for K=2 and 4 for K=3, every s and every h_0.
- **B, the derandomised codes C_u built literally:** the encoder sees Y' and recomputes Y = G_u(Y'). Mixed over U ~ Ber(1/(M+2))^n, compared with the target law. Also checks the error identity E_U Pe_M(s; C_U) = Pe_{M+1}(s + e_{h_0}) with a random decoder. K in {2,3}, M in {1,2}, n = 4.
- **Negative controls, each required to be detected in every case:** coin 1/(M+1); wrong target state s + e_{h'}; encoder fed raw Y'.
- **C, timing-only identity:** Y'^n is recovered from (Y^n, U^n, h_n) on random paths.

Recorded output (check_pocket_v2.out, memcap 4, exit 0, peak 0.01 GB):
```
A law equality (composite vs (M+1)-bag, J=3, feedback): 240 cases
B derandomised codes C_u (law + error identity): 14 cases
NEG detected: {'coin': 14, 'state': 14, 'raw': 14} of 14 each
C timing-only identity (Y' from Y, U, h_n): 20000 paths
ALL PASS
```
Independent referee check: referee/ref_pocket_derand.py (sha256 0d82f028...), a forward table, 28 cases, all three negative controls detected (REFEREE-POCKET.md item 6). v1's check_pocket.py is kept unchanged; it had bare asserts and a single negative control.

## Route status (v2)

- **R1, coupling: PROVED (non-strict).** The only limit is that it gives <=, not <.
- **R2, degradation: PROVED** as process-level degradation through a causal post-processor with private randomness, covering all initial states s + e_h. Single-letter "less capable" or "more noisy" orders are not needed and were not checked.
- **R3, convexity: GAP / CONJECTURE.** It is now a route to strictness: convex + nonincreasing + C_M -> 0 (Thm 1, l.493) + C_M > 0 gives strictness. Certified so far: fb centres 2..5 and nofb centres 2..4 (lab GL5 verdict). No structural argument.
- **R4, asymptotic hybrid: DEAD; there is no M0.** Write U for the constant in (19) (l.528): U = 4*12^{1/3} + 2^{8/3} = 15.507318148. One step needs U(M+2)^{-2/3} <= 0.0253(M+1)^{-2/3}, i.e. ((M+1)/(M+2))^{2/3} >= U/0.0253 = 612.94, which is impossible. (25) (l.573-577) needs M >= 2^16 = 65536.

Sparse strict drops (PROVED, corrected per referee):
1. From (25) alone: C^fb_{M'} < C_M whenever M >= 65536 and M'+1 > (U/0.0253)^{3/2} (M+1) = 15174.84 (M+1).
2. From U of (19) (valid for every M >= 1) and the lab floors at M = 8:
   - against the nofb floor L8 = 0.18486606894760: C^fb_{M'} < C_8 for M' >= 768 (M'+1 > 768.28);
   - against the fb floor L8 = 0.241763765600: C^fb_{M'} < C^fb_8 for M' >= 513 (M'+1 > 513.71).
   - The lab floors are lab-certified (GL5 39a67c221a) and were not re-checked by the referee.

| claim | status |
|---|---|
| C_{M+1,K} <= C_{M,K}, all M >= 1, all K | PROVED, referee CORRECT |
| C^fb_{M+1,K} <= C^fb_{M,K}, all M >= 1, all K | PROVED, referee CORRECT |
| known state, s+e_h vs s | PROVED |
| C_M, C^fb_M > 0 for all M >= 1 | PROVED (via M' = max(M, 65536)) |
| strict, K=2: nofb steps 1->9, fb steps 1->8 | lab-certified numerics; fb 8->9 under re-check f4b83a4224 |
| sparse strict drops | PROVED: M >= 65536 with ratio > 15174.84; M' >= 768 (nofb) and M' >= 513 (fb) vs M = 8 |
| strict, all M | GAP |
| convexity, all M | CONJECTURE |

## Flat stretches: why strictness is a real question

With the initial state known, Wu and Anastasopoulos prove that the feedback capacity of the binary chemical channel is "constant on an interval of drawing probabilities" (l.1671-1672). That constant equals the feedback capacity of the uniform trapdoor (l.1672-1673). The chemical channel is the one-ball relative of this bag, with non-uniform draws. So a capacity can stay exactly flat while a draw parameter moves, in a neighbouring model. The pocket coin is also a draw parameter. Monotone does not imply strictly monotone here, and we treat strictness as open, not as a formality.

## Strictness, sharpened

**Proposition T (timing only) - PROVED.** Fix h_0. Then:
- Y^n = G_U(Y'^n);
- Y'^n = R(Y^n, U^n, h_n), where at each heads time t, Y'_t is the output at the next heads time, or h_n if there is none.

So (Y'^n, U^n) and (Y^n, U^n, h_n) determine each other. The pocket throws away no colour identity. The swapped-in ball reappears at the next heads. Check C confirms this on 20000 paths.

Consequence (nofb). Take any input law P_{X^n} without feedback. U is independent of (X^n, Y'^n). By Lemma 1, (X^n, Y^n) has the (M+1)-bag law from s + e_{h_0}. Then

I_M(X^n; Y'^n | s) = I(X^n; Y'^n, U^n) = I(X^n; Y^n, U^n, h_n)
                  = I_{M+1}(X^n; Y^n | s + e_{h_0}) + I(X^n; U^n | Y^n) + theta_n,  with 0 <= theta_n <= log K.

With (102) (l.1805: C_{M,K} = lim (1/n) max I(X^n; Y^n | S_0 = s), for every s), this gives:

**C_M - C_{M+1} >= limsup_n (1/n) I(X_n; U^n | Y^n) for ANY sequence of input laws P_n with (1/n) I_{M+1}(P_n) -> C_{M+1}.** (PROVED.)

So, for nonfeedback codes, strictness at step M -> M+1 follows if some capacity-approaching input sequence of the (M+1)-bag reveals the coin times to an observer who sees the outputs, at a positive rate.

What does an explicit delta_M need? A number delta_M > 0 and a capacity-approaching sequence P_n with (1/n) I(X^n; U^n | Y^n) >= delta_M.
- The difficulty is that the optimal inputs are unknown.
- One way: a uniform bound over all P_n whose rate is within eta of C_{M+1}. This is stronger than needed.
- Another way: a perturbation argument. Take any near-optimal P_n and mix in a small dither that buys timing information at a first-order gain while costing only second-order rate. CONJECTURE; this is the analytic crux.
- Where the coin is invisible: heads is visible in principle only when the pocket colour differs from Y'_t. Inputs that keep the bag one colour, which carry almost no information, reveal nothing. So the bound must use rate > 0.
- Feedback: the same identity holds with directed information, and the coin string is shared with the encoder in C_u. A causal-conditioning version is needed. GAP; not attempted.

Is there a cheaper route? The "identity thrown away" route in the brief does not exist: Proposition T shows no identity is thrown away, only timing. Timing is the whole gap, and nothing cheaper comes out of data processing.

**Single best next strike (sealable).** Prediction: for each M in 1..8, the coin-revelation rate of a fixed good (M+1)-bag input law P is positive and at most U_M - I_{M+1}(P).
- **What to compute:** pick concrete Markov input laws for the (M+1)-bag, for example the lab's best nofb policies. Compute, as certified two-sided bounds, the hidden-Markov rates I_{M+1}(P) and (1/n) I(X; U | Y).
- **Proved consequence:** C_M >= I_{M+1}(P) + coin(P), a NEW floor on C_M built from an (M+1)-bag input. It can tighten our own brackets.
- **Pass:** coin(P) > 0 is certified at each M. Every value satisfies coin(P) <= U_M - I_{M+1}(P), as the identity requires; a value above that bound falsifies the identity or the instruments.
- **What a pass shows:** coin revelation is positive for real inputs. It does not prove strictness, which needs the optimizer or a perturbation argument.
- **Analytic sequel:** prove the dither lemma from the list above.

Also still owed from the referee:
- A Lean check of the finite identities (a) and (b) of Lemma 1 (lab:lean-check).
- The strongest-tier prior-art gate (Scholar cited-by on 2611.24700 and on Giles-Hajek [9], Zenodo "grabbag"), with the Lemma 4 slot kinship above put to the gate explicitly.

## Files
- <LAB>/proof-allM/PROOF-ALLM-2026-12-19-v2.md (this file)
- <LAB>/proof-allM/check_pocket_v2.py, check_pocket_v2.out
- <LAB>/proof-allM/PROOF-ALLM-2026-12-19.md, check_pocket.py (v1, unchanged)
- <LAB>/proof-allM/REFEREE-POCKET.md, referee/ref_pocket_derand.py
