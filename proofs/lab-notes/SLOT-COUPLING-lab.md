# PROOF-SLOTCOUPLING: no-feedback start-insensitivity of the grabbag channel, and the worst-start transfer of floors
(proof seat, 2026-12-20)

**Referee 2026-12-20: fixes applied** (referee/REFEREE-CLOSEDFORM-SLOT-2026-12-20.md: S1-S3 CORRECT, T1 CORRECT WITH
FIXES conditional on (G); fixes: S2 sharpness control replaced, T1 labelled CITED (G) with (G1)/(G2) stated, plug-in
scoped to K = 2 or log2 K, n0 caveat added, credit sentence cut back).

Status: **Lemmas S1-S3 PROVED (refereed 2026-12-20, CORRECT)**, self-contained. **Transfer T1: CITED (G).** It is
correct conditional on the outside fact (G) = (G1) + (G2) below, from Gallager 1968 Secs. 4.6 and 5.9, NOT OPENED by
this seat or the referee. Its exact theorem numbers and wording must be checked against the book before printing.

Channel (Chen-Sakai arXiv 2611.24700, Sec. II-B, l.392-409, eq. (12)): K >= 2 colours, bag size M >= 1, state
z in S_{M,K} (the composition of the M retained balls). Input x: the ball joins the bag, and one of the M + 1 balls is
drawn uniformly. Its colour is the output y, and the state becomes z + e_x - e_y. Non-feedback code: the input string
X^n is drawn from a law Q on [K]^n that does not look at outputs. I_Q(s) := I(X^n; Y^n | S0 = s) under (13).

Distance between starts: d(s, s') := (1/2) sum_i |s_i - s'_i| = M - sum_i min(s_i, s'_i). So 0 <= d <= M.

## Credit, stated first

The slot representation and the "same inputs, same indices" coupling are Chen-Sakai's: the proof of their Lemma 4
(l.1762-1792) uses them to merge the two **states**. Agreement of the **outputs** is also theirs: l.1797-1798 say
the coupling "makes Yt and St agree in the two copies on the event Et-1". What is added here, to our knowledge, is
only:
- the count bound #{t : Y_t != Y'_t} <= d(s, s') on every path (matched filling, first-selection argument), and
- the resulting entropy bound on |I_Q(s) - I_Q(s')|.
No prior-art search was run on S3 or T1; keep "to our knowledge". The review (COMPLETENESS-REVIEW 3e)
used M + 1 slots with a "free slot". That is the same model: Chen-Sakai's index 0 is the free slot.

## S1. The slot model reproduces the channel law (exact)

Slots 1..M each hold one ball. At use t draw kappa_t uniform on {0, 1, ..., M}, independent of everything before and
of the input string. If kappa_t = 0, output the inserted ball x_t and leave the slots alone. If kappa_t = k >= 1, output
the ball in slot k and put x_t into slot k.

Claim: if the slots start with composition s and the inputs X^n ~ Q are independent of kappa^n, then (X^n, Y^n) has
law Q(x^n) * prod_t W(y_t | z_{t-1}, x_t), with z_t = z_{t-1} + e_{x_t} - e_{y_t}, z_0 = s. That is (13) for a
non-feedback code.
Proof (Chen-Sakai's, l.1766-1769, written out). Condition on X^n = x^n and on kappa^{t-1}. These fix the slot
contents at time t - 1, so they fix their composition z_{t-1}. Also z_{t-1} = s + sum_{tau<t}(e_{x_tau} - e_{y_tau}),
a function of s, x^{t-1}, y^{t-1}: in both branches the multiset of balls in slots and hand gains x_tau and loses
y_tau. kappa_t is independent of the conditioning, so P(Y_t = i | ...) = (#balls of colour i in slots, plus
1{x_t = i}) / (M + 1) = W(i | z_{t-1}, x_t). This depends on the conditioning only through (z_{t-1}, x_t). Multiply
over t, then average over kappa^{t-1} given y^{t-1}. QED
The law does not depend on **which** slot holds which ball, only on the composition. So we may choose the filling.

## S2. Path lemma (every sample path, no probability)

Fix s, s' in S_{M,K}. Fill copy 1 with s and copy 2 with s' **matched**: slots 1..m with m = sum_i min(s_i, s'_i) get
the same colours in both copies (min(s_i, s'_i) balls of colour i). The remaining d(s, s') = M - m slots get the
leftovers. Call those slots *mismatched*. Run both copies on the **same** input string x^n and the **same**
kappa^n. Then

    #{t <= n : y_t != y'_t} <= #{mismatched slots selected at least once by time n} <= d(s, s').

Proof. Invariant: at every time, slot k holds the same ball colour in both copies if k is matched or if k has been
selected at some earlier use. True at time 0. A selected slot receives x_t in both copies; the inputs are equal
because the code has no feedback, and this is the only place that is used. An unselected slot is untouched. Now look
at use t. If kappa_t = 0, both copies output x_t. If kappa_t = k, both output the content of slot k, which agrees
unless k is mismatched and has never been selected before t. So a difference at t requires that t is the **first**
selection of a mismatched slot. Each slot has at most one first selection. QED
The bound is sharp as a path bound. By hand: take inputs all equal, and select each mismatched slot once with
kappa; each such first selection outputs the two different original colours. Referee check R1 (exhaustive, 770 cases)
finds the bound attained in 546 of the 640 pairs with d > 0. (This seat's S-a figure "max(diff - d) = 0" does not
show attainment, because it includes the pairs s = s'.)

## S3. Information lemma

For every n >= 1, every input law Q on [K]^n (no feedback) and all s, s':

    |I_Q(s) - I_Q(s')|  <=  d(s,s') * log2(1 + n(K - 1))  <=  M (log2(n+1) + log2 K).

Proof. Build (X^n, Y^n, Y'^n) on one probability space: X^n ~ Q, kappa^n independent, Y^n from copy 1 and Y'^n from
copy 2 of S2. By S1, (X^n, Y^n) has the channel law from s and (X^n, Y'^n) the channel law from s'. So
I(X^n; Y^n) = I_Q(s) and I(X^n; Y'^n) = I_Q(s'). Then

    I(X^n; Y^n) <= I(X^n; Y^n, Y'^n) = I(X^n; Y'^n) + I(X^n; Y^n | Y'^n) <= I(X^n; Y'^n) + H(Y^n | Y'^n).

Let E = {t : Y_t != Y'_t}. Y^n is a function of (Y'^n, E, Y_E). By S2, |E| <= d := d(s, s') surely, and on E each
Y_t is one of the K - 1 colours other than Y'_t. So

    H(Y^n | Y'^n) <= log2 #{(E, Y_E)} <= log2 sum_{j=0..d} C(n, j) (K-1)^j <= log2 (1 + n(K-1))^d.

The last step: C(n, j) <= n^j <= C(d, j) n^j for j <= d, then the binomial theorem. Swap s and s'. Finally,
1 + n(K-1) <= (n+1) K. QED
Corollary: with C_n(s) := max_Q I_Q(s), |C_n(s) - C_n(s')| <= M log2(1 + n(K-1)) as well. So (1/n) C_n(s) has the
same liminf and limsup from every start, with no appeal to indecomposability.

Why feedback breaks it: with feedback, X_t depends on Y^{t-1}, so the copies' inputs differ after the first differing
output, and the invariant of S2 fails. The negative control S-c finds a path with 5 differing outputs at d = 1, M = 2.
The feedback side does not need S3: POCKET-LEMMA Sec. 2 (Flush lemma) already covers it.

## T1. Worst-start transfer of no-feedback floors

**Outside fact (G), CITED, NOT OPENED.** The channel fits Gallager's finite-state model, with kernel
P(y, s' | x, s) = W(y | s, x) 1[s' = s + e_x - e_y], finite alphabets and A = |S_{M,K}| = C(M+K-1, K-1) states.
Chen-Sakai cite the same theorems for this channel (l.1795-1796). If the state must be (S_t, Y_t), as in
Blackwell-Breiman-Thomasian, log A becomes log(AK), which is harmless. Without any indecomposability assumption, (G)
must state:

- **(G1)** C_lower := lim_N C_N_lower exists, where C_N_lower = (1/N) max_Q min_{s0} I(X^N; Y^N | s0); equivalently
  C_lower = sup_N [C_N_lower - (log2 A)/N]. The sup form alone is enough for T1.
- **(G2)** For every R < C_lower and every large N there are non-feedback codes with at least 2^{NR} messages whose error
  probability tends to 0 uniformly over messages and initial states. This is at least criterion (14) (Chen-Sakai
  l.435, l.441).

As cited by the lab and by Chen-Sakai, these are Gallager Thm 4.6.1 (G1) and Thm 5.9.2 (G2). If the uniform statement
for R < C_lower sits in a different numbered result of Sec. 5.9, cite the section, not "Thm 5.9.2". Indecomposability is
needed only to identify C_lower with the upper capacity, which floors do not need.

**Theorem T1.** Suppose that for some sequence n -> infinity there are a start s*_n and a non-feedback law Q_n with
(1/n) I_{Q_n}(X^n; Y^n | S0 = s*_n) >= B_n, and B_n -> L. Then the worst-start non-feedback capacity C_M of
criterion (14) satisfies C_M >= L.

Proof. By S3 applied to the single law Q_n,
min_{s0} I_{Q_n}(s0) >= I_{Q_n}(s*_n) - M log2(1 + n(K-1)). Hence
C_n_lower >= B_n - M log2(1 + n(K-1))/n, and so C_n_lower - (log2 A)/n >= B_n - o(1). By the sup form of (G),
C_lower >= B_n - o(1) for every n in the sequence, so C_lower >= L. By (G2), every R < L is achievable under (14), so
C_M >= L. QED (CITED (G); the step from S3 to the bound on C_N_lower is proved here.)

**Plugging in the lab's floor (scope: K = 2).** PROOF-GL2 Lemma WS step 5 uses E H(W) <= 1, which holds for binary
output only. For K > 2, replace 1 by log2 K there; nothing else changes. With that scope, Lemma WS steps 1-5 give max_s a_n(s) >= B_n with B_n -> L_N, where
a_n(s) = (1/n) C_n(s). The max over the finite set S_{M,K} and the compact simplex of laws is attained, so the
hypothesis of T1 holds with L = L_N, and C_M >= L_N. Step 6's use of (102) is replaced by S3 + (G). Concretely:
- "the limit of a_n(s) exists and is the same for every s" is no longer needed;
- Chen-Sakai Lemma 4 (indecomposability) is no longer needed;
- the upper/lower identification Gallager 4.6.4 is no longer needed.
What remains cited is (G) alone. That one textbook citation is shared with (102) itself, so this is a strict reduction.
The penalty M log2(1 + n(K-1))/n is O(log n / n). It vanishes in the limit and does not touch any certified number.
It would matter only for a finite-n statement, and none is made. **n0 caveat:** PROOF-GL2 Remark (i)'s
n0 = 358 (rung 2) and 790 (rung 3) belong to the (102) route. Do not print them next to T1 unless they are recomputed
with the extra M log2(1 + n(K-1))/n + (log2 A)/n terms.

Alternative route, noted not used. An input-only prefix of T uses of one colour c refills every selected slot with c.
So in the slot picture any start reaches M e_c except with probability <= M (1 - 1/(M+1))^T; this is the flush
lemma, and it needs no feedback. That gives worst-start >= known-start at M e_c operationally. It still needs a
coding theorem for the known start, so it saves nothing over (G).

## Sanity checks (controls, not part of the proof)

`<LAB>/proof-allM/slotcoupling_check.py`, run via memcap 3; output `slotcoupling_check.out`, exit 0.
- S-a: 200000 random coupled paths (K = 2..4, M = 1..6, n <= 40). Differing outputs <= d(s, s') on every path, the
  maximum excess is 0, and the composition update matches the grabbag rule at every step.
- S-b: exact I(X^n; Y^n | s), K = 2, M = 2, 3, n = 1..7, i.i.d. uniform and Markov (flip 3/14) inputs, every start.
  The spread over starts is <= 0.173 bit against bounds of 2-9 bit. The bound holds, and it is loose at small n.
- S-c (negative control): with feedback inputs x_t = y_{t-1}, a path with 5 differing outputs at d = 1 exists. So the
  no-feedback hypothesis is load-bearing.

## What a hostile referee should attack

1. **(G) is not opened.** Check in Gallager 1968, Sec. 4.6 and 5.9:
   - that Thm 5.9.2 (or 5.9.3) is the uniform-over-s0 coding theorem for R < C_lower;
   - that Thm 4.6.1 gives the sup form;
   - that Gallager's FSC model allows the output to be drawn jointly with the next state (it does in the standard
     statement; the grabbag's next state is a function of (s, x, y)).
   If the theorem only gives R < C_n_lower - (log A)/n for a fixed n, T1 still goes through: that is exactly the form
   used.
2. S1's conditioning argument: kappa_t must be independent of X^n, not just of the past. This holds because Q does not
   look at kappa or outputs.
3. S2's invariant: the matched filling is the only place d(s, s') (rather than M) enters. Unmatched filling gives
   the weaker bound M.
4. S3's counting: Y^n is a function of (Y'^n, E, Y_E), and E is a random set. The bound H(E, Y_E | Y'^n) <= log of
   the support size is valid.
5. Whether the lab's floor really supplies a fixed (s*, Q_n) pair per n: Lemma WS step 1 conditions on the joint
   start (u0, z0). The input law P(. | u0) is non-feedback and fixed given u0, so it does.
6. Credit wording: the coupling is Chen-Sakai's (Lemma 4 proof). Only the output-count reading and the bound are
   claimed, "to our knowledge".

## In plain words

Picture the bag as M numbered pockets. Each time, you drop your ball in and a die picks a pocket (or your own ball) to
pull out. Now run two bags that start with different contents, but feed them the same balls and roll the same dice. A
pocket that has been picked once holds the same ball in both bags from then on. So the two bags can only disagree the
first time each originally-different pocket is picked: at most M disagreements in the whole run, however long it
is. A handful of wrong letters in a very long message costs at most a few times log n bits. So a code rate that works
from one starting bag works from every starting bag, up to a loss that vanishes per letter. That lets us drop one
borrowed equation (102), and lean on a single textbook coding theorem instead. It only works without feedback: with
feedback, the sender reacts to the different outputs, and the two bags drift apart.
