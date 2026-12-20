# The Pocket Lemma: the grabbag capacity is nonincreasing in the bag size

Moki & Julio, 2026. Release version of the proof. The lab notes it was assembled from (three dated versions, with
their working history) are kept unchanged in `proofs/lab-notes/`; where their numbers differ from this file (the
sparse-drop thresholds 513 and 768, computed with a stale M = 8 floor and with Chen and Sakai's nats constant read as
bits, and the Corollary G1 crossing 1.3 x 10^8, computed with their eq. (21) missing its factor gamma), this file
supersedes them. Referee reports: `referees/REFEREE-POCKET-LEMMA.md`
(Lemma 1 and Theorem 1) and `referees/REFEREE-POCKET-COMPANIONS.md` (Lemma 2, Lemma F, Lemma G, Corollary H).

All locators below refer to J. Chen and Y. Sakai, "The asymptotic capacity of the grabbag channel with and without
feedback", arXiv 2611.24700v1 (18 November 2026), by section, equation, definition and theorem number.

**Attribution.** The question is Chen and Sakai's: "it is open whether both capacities are nonincreasing in M"
(Sec. VI). The proof follows the template of their Proposition 1 (merging colours, Sec. II-C, proof in Sec. IV-C):
simulate one channel by causal post-processing of another and apply data processing. The ingredient we add is a
one-ball "pocket" with coin probability 1/(M+2), which turns the M-ball bag into the (M+1)-ball bag exactly. Their
proof of Lemma 4 (App. A-A) already writes the bag as slots with a uniform index; the pocket is one more slot.

## In plain words

A bag of M+1 balls is a bag of M balls plus a pocket that holds one ball. After the small bag gives out its ball,
spin a spinner that says "swap" once in every M+2 turns on average. No swap: pass the ball on. Swap: give out the
pocket ball instead, and keep the new ball in the pocket. From outside, this machine behaves exactly like the bigger
bag, whatever the sender does, with or without feedback. So the receiver of the small bag can build the big bag
himself, and anything that can be sent through the big bag can be sent through the small one. Adding a ball never
raises the capacity.

The pocket loses no colour: the ball swapped in at one swap comes out at the next. Only when balls come out is
lost. That is why the companions below (Proposition T, Lemma F) reduce the question "is each step a strict drop?" to
one quantity: how much a good code for the bigger bag reveals about the swap times.

**Status.** Theorem 1 (non-strict monotonicity, every M >= 1, every K >= 2, with and without feedback): PROVED, hand
proof, re-derived by a hostile referee seat and found correct. Strict decrease for every M: OPEN (certified for
K = 2, M = 1..9 in the main tables of this release).

## 1. Setting

Fix integers K >= 2 and M >= 1 (Sec. II-B). The state s lies in S_{M,K}, the K-colour compositions of M, which has
|S_{M,K}| = binom(M+K-1, K-1) elements. At each use the input colour x is inserted, one of the M+1 balls is drawn
uniformly, its colour is the output y, and the next state is s + e_x - e_y. So, given state s and input x,

    P(Y = y | s, x) = (s_y + 1{x = y}) / (M+1)                                   (Chen-Sakai eq. (12))

Codes, error criteria and capacities are those of Chen-Sakai Defs. 1-2 (Sec. II-B): C_{M,K} without feedback and
C^fb_{M,K} with feedback, both under the worst-initial-state criterion (their eq. (14)). C^{fb,known}_{M,K}(s) is
the feedback capacity when the initial state s is known to both ends (App. A-B, eq. (104)).

**The composite channel P_M.** Run the M-bag channel, with output Y'_t and state S_t in S_{M,K}. A pocket holds one
colour h_t, starting at a fixed h_0. Coins B_t are i.i.d. Bernoulli(1/(M+2)), independent of everything else.
- B_t = 0: output Y_t := Y'_t, and the pocket keeps h_t := h_{t-1}.
- B_t = 1: output Y_t := h_{t-1}, and the pocket takes h_t := Y'_t.

Put T_t := S_t + e_{h_t}, which lies in S_{M+1,K}.

## 2. Lemma 1 (the pocket law)

**Lemma 1.** Take any feedback encoder X_t = f_t(Q, Y^{t-1}), any law of the message Q, any s in S_{M,K} and any
h_0. The joint law of (Q, Y^n) under the composite P_M started at (s, h_0) equals the joint law of (Q, Y^n) on the
(M+1)-bag started at s + e_{h_0}.

*Proof.* Condition on the past, on (S_{t-1}, h_{t-1}) and on X_t = x, and put z := S_{t-1} + e_x.
- (a) Output law: P(Y_t = i) = (M+1)/(M+2) * z_i/(M+1) + 1{h_{t-1} = i}/(M+2) = (T_{t-1,i} + 1{x = i})/(M+2). This
  is eq. (12) for the (M+1)-bag in state T_{t-1}.
- (b) State update. If B_t = 0, then T_t = T_{t-1} + e_x - e_{Y_t}. If B_t = 1, then
  T_t = S_{t-1} + e_x = T_{t-1} + e_x - e_{h_{t-1}} = T_{t-1} + e_x - e_{Y_t}.
- So T_{t-1} is the same function of (T_0, x^{t-1}, y^{t-1}) as the state of the (M+1)-bag, and the step law
  depends on the hidden split (S_{t-1}, h_{t-1}) only through T_{t-1}.
- Average over the hidden split and induct on t: the joint law of (Q, Y^t) is the (M+1)-bag law at every t. ∎

## 3. Theorem 1 (Pocket Lemma)

**Theorem 1.** For every K >= 2 and M >= 1:
- C_{M+1,K} <= C_{M,K};
- C^fb_{M+1,K} <= C^fb_{M,K};
- C^{fb,known}_{M+1,K}(s + e_h) <= C^{fb,known}_{M,K}(s) for every s in S_{M,K} and every colour h.

*Proof.*
1. Fix h_0 := 1 and a coin string u in {0,1}^n. The map G_u : y'^t -> y^t that the composite applies is
   deterministic and causal (it needs only the pocket colour, which is a function of h_0, u and y'^{t-1}).
2. From an (M+1)-bag code (f_t, phi) with n uses and J messages, build the M-bag code C_u: encoder
   x_t = f_t(q, G_u(y'^{t-1})), decoder phi o G_u. This is a legal feedback encoder; a nonfeedback code stays a
   nonfeedback code. Same n, same J.
3. By Lemma 1, for every s in S_{M,K}, averaging over U ~ Bernoulli(1/(M+2))^n,
   E_U Pe_M(s; C_U) = Pe_{M+1}(s + e_1) <= epsilon, where epsilon is the worst-state error of the (M+1)-bag code.
4. Remove the randomness: sum over s gives E_U [sum_s Pe_M(s; C_U)] <= |S_{M,K}| epsilon, so some u has
   max_s Pe_M(s; C_u) <= binom(M+K-1, K-1) epsilon. The factor does not depend on n.
5. Hence every rate achievable for the (M+1)-bag under the worst-state criterion is achievable for the M-bag
   (Def. 2), with and without feedback.
6. Known-state case: take h_0 := h; a single initial state needs no factor, and the same steps give the third line. ∎

**Remark (M = 0).** Chen-Sakai fix M >= 1 (Sec. II-B). With M = 0 the "bag" is the noiseless channel, and adding a
fair-coin pocket (1/(M+2) = 1/2) gives exactly Blackwell's trapdoor channel, Chen-Sakai's Example 1 with M = 1.

**Remark (draw-before-insert variant, Sec. V-E).** Without feedback Chen-Sakai match the b-ball draw-before-insert
store to M = b - 1 after a one-use shift, so the nonfeedback monotonicity carries over in b. The feedback case there
needs its own comparison, as they say; it is not claimed.

**Corollary 1 (positivity).** C_{M,K} > 0 and C^fb_{M,K} > 0 for every M >= 1 and K >= 2.
*Proof.* Take M' = max(M, 2^16). Then C_{M,K} >= C_{M',K} > 0 by Theorem 1 and Chen-Sakai Thm 2, eq. (21), which
Remark 1 (Sec. II-C) shows to apply for every M' >= 2^16 (their derivation needs (M'+1)^(1/3) >= 36, which holds
there). Feedback capacities are at least the nonfeedback ones. ∎

**Sparse strict drops.** Chen and Sakai work in nats (Sec. II-A). Their converse for K = 2, eq. (19) (Sec. II-C),
gives C^fb_{M',2} <= U (M'+1)^(-2/3) nats for every M' >= 1, with U = 4 * 12^(1/3) + 2^(8/3) = 15.507318148..., that is
U_bits = U/ln 2 = 22.372330990... bits. Any certified floor L (in bits) at a fixed M then forces a strict drop below it
for all M' with M'+1 > (U_bits/L)^(3/2):
- with the certified no-feedback floor L = 0.184866068947 at M = 8 (Table T2): (U_bits/L)^(3/2) = 1331.315..., so
  C^fb_{M'} < C_8 for every M' >= 1331;
- with the certified feedback floor L = 0.245060990681 at M = 8 (Table T1): (U_bits/L)^(3/2) = 872.279..., so
  C^fb_{M'} < C^fb_8 for every M' >= 872;
- from eq. (25) alone (both sides from Chen-Sakai in nats, valid for M >= 2^16): C^fb_{M'} < C_M whenever
  M >= 2^16 and M'+1 > (U/0.0253)^(3/2) (M+1) = 15174.84 (M+1).
An asymptotic hybrid that would make every step strict from Chen-Sakai's constants is impossible: one step would need
((M+1)/(M+2))^(2/3) >= U/0.0253 = 612.94 (both constants in nats).

## 4. Lemma 2 (Flush): the worst start equals the one-colour known start

**Lemma 2.** For every K >= 2, M >= 1 and colour c: C^fb_{M,K} = C^{fb,known}_{M,K}(M e_c).

*Proof.* "<=" is stated by Chen-Sakai below eq. (104) (App. A-B): a code that meets the worst-state criterion works
when the start is known. For ">=", prefix any known-state code for M e_c with error epsilon by T = T_n uses of the
input c, where T_n -> infinity and T_n = o(n).
- During the prefix the number of balls of colours other than c never rises. While it is positive, it falls at the
  next use with probability at least 1/(M+1), whatever happened before.
- So, uniformly in the unknown start s_0, P(S_T != M e_c) <= P(Bin(T, 1/(M+1)) <= M-1) -> 0.
- On the event S_T = M e_c the code runs exactly as from the known state, so the worst-state error is at most
  epsilon + P(Bin(T, 1/(M+1)) <= M-1). The rate is multiplied by n/(n+T) -> 1. ∎

No Dabora-Goldsmith argument and no state-independence result is used. The same prefix works for nonfeedback codes.

## 5. Proposition T (the pocket forgets only timing)

**Proposition T.** Fix h_0. Then Y^n = G_U(Y'^n), and Y'^n = R(Y^n, U^n, h_n), where at each swap time t, Y'_t is
the output at the next swap time, or h_n if there is none. So (Y'^n, U^n) and (Y^n, U^n, h_n) determine each other.

*Proof.* At a swap time t the ball Y'_t enters the pocket and leaves it at the next swap time, as that use's output;
if no later swap happens it is still in the pocket at time n. At other times Y_t = Y'_t. ∎

**Consequence without feedback.** Take any input law P_{X^n} without feedback and any s. U is independent of
(X^n, Y'^n), so by Lemma 1 and Proposition T

    I_M(X^n; Y'^n | s) = I(X^n; Y'^n, U^n) = I(X^n; Y^n, U^n, h_n)
                      = I_{M+1}(X^n; Y^n | s + e_{h_0}) + I(X^n; U^n | Y^n) + theta_n,   0 <= theta_n <= log K.

With Chen-Sakai eq. (102) (App. A-A; the limit does not depend on s), this gives
C_M - C_{M+1} >= limsup (1/n) I(X^n; U^n | Y^n) along any input sequence whose rate tends to C_{M+1}. (Eq. (102) is
cited, not re-derived; Chen-Sakai base it on Gallager 1968, Theorems 4.6.4 and 5.9.2.)

## 6. Lemma F (the feedback version)

**Lemma F.** Take K >= 2, M >= 1, s in S_{M,K} and a colour h. Take any sequence of (M+1)-bag feedback strategies
(Q, f_t), with any law of Q, at known initial state s + e_h, such that (1/n) I(Q; Y^n) -> C^{fb,known}_{M+1}(s + e_h).
Then

    C^{fb,known}_M(s) - C^{fb,known}_{M+1}(s + e_h) >= limsup (1/n) I(Q; U^n | Y^n),

where I(Q; U^n | Y^n) is taken in the composite started at (s, h). It is a property of the strategy run through the
composite, not of the (M+1)-bag strategy alone.

*Proof.*
1. Run the composite from (s, h). By Lemma 1, (Q, Y^n) has the (M+1)-bag law from s + e_h.
2. Fix u. The map q -> (x_t = f_t(q, G_u(y'^{t-1}))) is an M-bag feedback strategy with message Q, and each X_t and
   S_{t-1} is a function of (Q, Y'^{t-1}). The sum in Chen-Sakai eq. (104) (App. A-B), evaluated at the induced
   causal law, equals I(Q; Y'^n | U = u, S_0 = s) (the identity stated below (104); Thm 1 allows every law of the
   message). That sum is at most V_n, the maximum in (104) at M. Either reading of the conditioning in (104) gives
   the same maximum, because the induced law reproduces every per-t joint law of (X_t, S_{t-1}, Y'^t).
3. U is independent of Q, so I(Q; Y'^n | U) = I(Q; Y'^n, U^n). By Proposition T this equals
   I(Q; Y^n, U^n, h_n) = I(Q; Y^n) + I(Q; U^n | Y^n) + theta_n, with theta_n = I(Q; h_n | Y^n, U^n) in [0, log K].
4. Average step 2 over u: V_n >= I(Q; Y^n) + I(Q; U^n | Y^n). Divide by n and let n -> infinity, using (104) at M
   and the hypothesis at M+1. ∎

**Corollary F1.** Take s = M e_c and h = c, so s + e_h = (M+1) e_c. By Lemma 2 both sides are Chen-Sakai's
worst-state feedback capacities: C^fb_M - C^fb_{M+1} >= limsup (1/n) I(Q; U^n | Y^n), with the composite started at
(M e_c, c), along any sequence of (M+1)-bag strategies at known state (M+1) e_c whose rates tend to C^fb_{M+1}.

In words: with feedback too, the only thing a bigger bag hides is when the swaps happened. This is an identity, not
positivity; strictness with feedback still needs I(Q; U^n | Y^n) to grow linearly for near-optimal strategies.

## 7. Lemma G (each no-feedback step is small)

**Lemma G.** For K >= 2 and M >= 1: 0 <= C_M - C_{M+1} <= h_b(1/(M+2)), in the log base of the capacities.

*Proof.* Without feedback, U is independent of (X^n, Y'^n). By Proposition T,
I_M(X^n; Y'^n | s) = I(X^n; Y^n, U^n, h_n) <= I_{M+1}(X^n; Y^n | s + e_1) + H(U^n) + log K
= I_{M+1} + n h_b(1/(M+2)) + log K. Maximise over input laws, divide by n, and apply eq. (102) at M and at M+1. ∎

With feedback this argument fails (an M-optimal feedback strategy cannot simply be fed the (M+1)-bag outputs); the
feedback analogue of Lemma G is open.

**Corollary G1.** For fixed K, with Chen and Sakai's lower bound, C_{M+1}/C_M -> 1 as M -> infinity.
*Proof.* h_b(p) <= p ln(e/p) nats, and C_M >= (gamma/18)(ln K)(M+1)^(-2/3) nats for M >= 2^16, with
gamma = 11/12 - H_b(1/12)/ln 2 = 0.502849816... (Chen-Sakai Thm 2, eq. (21), and their eq. (15)). So the relative step
is O(M^(-1/3) log M). ∎

Lemma G is a regularity statement, not a numerical tool: h_b(1/(M+2)) = 0.9183, 0.8113, 0.7219, 0.6500, 0.5917,
0.5436, 0.5033, 0.4690, 0.4395 bits for M = 1..9, and for K = 2 the bound first falls below Chen and Sakai's lower
bound (gamma/18)(ln 2)(M+1)^(-2/3) nats near M = 1.5 x 10^9 (computed 1.49 x 10^9).

## 8. Corollary H (the tower of pockets)

Write Pi_p for a one-ball pocket with coin p, acting on a stream of balls.

**Corollary H.** Bag_M = Pi_{1/(M+1)} o ... o Pi_{1/3} o Pi_{1/2} applied to the input stream, with the noiseless
channel as Bag_0, for every encoder (feedback allowed) and every law of the message. Starting states match: the
pockets' starting colours together form the starting bag.

*Proof.* Induction on M. Lemma 1 at M = 0 is the base case: a fair-coin pocket on a clean wire is the 1-ball bag.
Suppose the tower of m pockets equals the m-bag for every encoder and every message law. Add the outer pocket
Pi_{1/(m+2)}. An encoder that reads the outer outputs is an inner encoder whose message is (Q, U), U being the outer
coins; the induction hypothesis gives the law of (Q, U, Y'), and Lemma 1 at m finishes. ∎

So a bag of M balls is a clean wire followed by M pockets with coins 1/2, 1/3, ..., 1/(M+1); Blackwell's trapdoor
channel is a clean wire, one pocket and a fair coin. A single pocket with a biased draw is what Chen and Sakai call
the chemical channel (Sec. V-E); we did not open their refs. [31], [32], so the match of parametrisation is not
verified. Observation (exact check, n <= 5, K = 2, not proved in general): from a one-colour start the order of the
coins cannot be read off the output law.

## 9. Why strictness is a real question

With the initial state known, Wu and Anastasopoulos (ISIT 2016, as reported in Chen-Sakai Sec. V-E) prove that the
feedback capacity of the binary chemical channel is constant on an interval of drawing probabilities, equal to the
feedback capacity of the uniform trapdoor. By Corollary H the bag is a tower of such stages, so a capacity can stay
exactly flat while a draw parameter moves in a neighbouring model. Proposition T and Lemma F reduce strictness, with
and without feedback, to one statement: some capacity-approaching (M+1)-bag strategy reveals the swap times at a
positive rate. A first-order perturbation argument for this is obstructed inside the support of an optimal input law
(lab note "Remark K", `proofs/lab-notes/POCKET-LEMMA-lab-v3.md`, Sec. 5).

## 10. Machine checks (guards, not part of the proof)

`code/pocket/check_pocket_v2.py` (output `code/pocket/check_pocket_v2.out`) uses exact rationals and exits 1 on any
failure:
- A, law equality, composite against the (M+1)-bag, joint law of (Q, Y^n) with J = 3 messages and random feedback
  encoders: K in {2, 3}, M in {0, 1, 2, 3}, n = 5 (K = 2) or 4 (K = 3), every s and h_0: 240 cases.
- B, the derandomised codes C_u built literally (the encoder sees Y' and recomputes Y = G_u(Y')), mixed over U, and
  the error identity of step 3 with a random decoder: 14 cases.
- Negative controls, each detected in all 14 cases: coin 1/(M+1); wrong target state; encoder fed the raw Y'.
- C, Proposition T on 20,000 random paths.

The referee seats added exact checks of Lemma F (K = 2, M in {1, 2}, n in {4, 5}, 40 cases, identity to 5e-80
nats, with a wrong-coin control and a planted bug both detected) and of Corollary H (M = 2, n in {3, 4}); see
`referees/REFEREE-POCKET-COMPANIONS.md`. The finite identities (a) and (b) of Lemma 1 are also checked in Lean
(`code/lean/pocket/`).
