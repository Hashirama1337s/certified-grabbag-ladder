# Slot coupling: the no-feedback channel barely depends on its start, and the worst-start transfer of floors

Release version (2026-12-20). The lab note it was written from is kept unchanged in
`proofs/lab-notes/SLOT-COUPLING-lab.md`; this file states the same mathematics for a reader outside the lab.

## Status

| Statement | Status |
|---|---|
| S1 (slot model), S2 (path lemma), S3 (information lemma) | hand proofs, refereed CORRECT (`referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md`) |
| T1 (worst-start transfer of no-feedback floors) | proved here from S3 plus one CITED outside fact (G), from Gallager (1968), Secs. 4.6 and 5.9, which we did not open |

The release uses T1 only as an alternative to Chen and Sakai's eq. (102) for the no-feedback floors; either route
gives the same certified numbers.

## What is whose

The slot representation and the "same inputs, same indices" coupling are Chen and Sakai's (arXiv 2611.24700v1, proof
of their Lemma 4, App. A-A, eqs. (99)-(101)): they use it to merge the two copies' states. They also note that "the
coupling above makes Y_t and S_t agree in the two copies on the event E_{t-1}" (App. A-A, the paragraph after the proof
of Lemma 4), where E_{t-1} is the event that every slot has been selected by use t - 1. What is added here, to our
knowledge, is only:
- the count bound #{t : Y_t != Y'_t} <= d(s, s') on every path (matched filling, first-selection argument), and
- the resulting entropy bound on |I_Q(s) - I_Q(s')|.
No separate prior-art search was run on S3 or T1; hence "to our knowledge".

## Setting

Chen and Sakai's channel (Sec. II-B, eq. (12)): K >= 2 colours, bag size M >= 1, state z in S_{M,K} (the composition
of the M retained balls). Input x: the ball joins the bag, and one of the M + 1 balls is drawn uniformly; its colour is
the output y, and the state becomes z + e_x - e_y. A non-feedback code draws the input string X^n from a law Q on
[K]^n that does not look at outputs. I_Q(s) := I(X^n; Y^n | S0 = s), under their eq. (13).

Distance between starts: d(s, s') := (1/2) sum_i |s_i - s'_i| = M - sum_i min(s_i, s'_i), so 0 <= d <= M.

## S1. The slot model reproduces the channel law (exact)

Slots 1..M each hold one ball. At use t draw kappa_t uniform on {0, 1, ..., M}, independent of everything before and
of the input string. If kappa_t = 0, output the inserted ball x_t and leave the slots alone. If kappa_t = k >= 1,
output the ball in slot k and put x_t into slot k.

Claim: if the slots start with composition s and the inputs X^n ~ Q are independent of kappa^n, then (X^n, Y^n) has
law Q(x^n) * prod_t W(y_t | z_{t-1}, x_t), with z_t = z_{t-1} + e_{x_t} - e_{y_t}, z_0 = s.
Proof (Chen and Sakai's, written out). Condition on X^n = x^n and on kappa^{t-1}. These fix the slot contents at time
t - 1, hence their composition z_{t-1}, and z_{t-1} = s + sum_{tau<t}(e_{x_tau} - e_{y_tau}) is a function of s,
x^{t-1}, y^{t-1}. kappa_t is independent of the conditioning, so P(Y_t = i | ...) = (#balls of colour i in the slots,
plus 1{x_t = i}) / (M + 1) = W(i | z_{t-1}, x_t), which depends on the conditioning only through (z_{t-1}, x_t).
Multiply over t, then average over kappa^{t-1} given y^{t-1}. QED
The law depends only on the composition, not on which slot holds which ball, so we may choose the filling.

## S2. Path lemma (every sample path, no probability)

Fix s, s' in S_{M,K}. Fill copy 1 with s and copy 2 with s' **matched**: slots 1..m with m = sum_i min(s_i, s'_i) get
the same colours in both copies; the remaining d(s, s') = M - m slots (the *mismatched* slots) get the leftovers. Run
both copies on the same input string x^n and the same kappa^n. Then

    #{t <= n : y_t != y'_t} <= #{mismatched slots selected at least once by time n} <= d(s, s').

Proof. Invariant: at every time, slot k holds the same colour in both copies if k is matched or has been selected at
some earlier use. True at time 0. A selected slot receives x_t in both copies; the inputs are equal because the code
has no feedback, and this is the only place that is used. An unselected slot is untouched. At use t: if kappa_t = 0,
both copies output x_t; if kappa_t = k, both output the content of slot k, which agrees unless k is mismatched and has
never been selected before t. So a difference at t requires that t is the first selection of a mismatched slot, and
each slot has at most one first selection. QED
The bound is sharp as a path bound: select each mismatched slot once with all inputs equal. An exhaustive referee
check (770 cases) finds it attained in 546 of the 640 pairs with d > 0.

## S3. Information lemma

For every n >= 1, every input law Q on [K]^n (no feedback) and all s, s':

    |I_Q(s) - I_Q(s')|  <=  d(s,s') * log2(1 + n(K - 1))  <=  M (log2(n+1) + log2 K).

Proof. Build (X^n, Y^n, Y'^n) on one probability space: X^n ~ Q, kappa^n independent, Y^n from copy 1 and Y'^n from
copy 2 of S2. By S1, I(X^n; Y^n) = I_Q(s) and I(X^n; Y'^n) = I_Q(s'). Then

    I(X^n; Y^n) <= I(X^n; Y^n, Y'^n) = I(X^n; Y'^n) + I(X^n; Y^n | Y'^n) <= I(X^n; Y'^n) + H(Y^n | Y'^n).

Let E = {t : Y_t != Y'_t}. Y^n is a function of (Y'^n, E, Y_E). By S2, |E| <= d := d(s, s') surely, and on E each
Y_t is one of the K - 1 colours other than Y'_t. So

    H(Y^n | Y'^n) <= log2 #{(E, Y_E)} <= log2 sum_{j=0..d} C(n, j) (K-1)^j <= log2 (1 + n(K-1))^d,

using C(n, j) <= C(d, j) n^j for j <= d and the binomial theorem. Swap s and s'. Finally 1 + n(K-1) <= (n+1) K. QED
Corollary: with C_n(s) := max_Q I_Q(s), |C_n(s) - C_n(s')| <= M log2(1 + n(K-1)). So (1/n) C_n(s) has the same liminf
and limsup from every start, with no appeal to indecomposability.

Why feedback breaks it: with feedback, X_t depends on Y^{t-1}, so the copies' inputs differ after the first differing
output and the invariant of S2 fails (the negative control below finds 5 differing outputs at d = 1, M = 2). The
feedback side does not need S3: the Flush lemma (`proofs/POCKET-LEMMA.md`, Lemma 2) covers it.

## T1. Worst-start transfer of no-feedback floors

**Outside fact (G), CITED, not opened by us.** The channel fits Gallager's finite-state model, with kernel
P(y, s' | x, s) = W(y | s, x) 1[s' = s + e_x - e_y], finite alphabets and A = |S_{M,K}| = C(M+K-1, K-1) states. Chen
and Sakai cite "[12, Theorems 4.6.1, 4.6.2, 4.6.4 and 5.9.2]" (Gallager 1968) for this channel (App. A-A, the paragraph after the proof of Lemma 4).
If the state must be (S_t, Y_t), as in Blackwell, Breiman and Thomasian, log A becomes log(AK), which is harmless. T1
needs:

- **(G1)** C_lower := lim_N C_N_lower exists, where C_N_lower = (1/N) max_Q min_{s0} I(X^N; Y^N | s0); equivalently
  C_lower = sup_N [C_N_lower - (log2 A)/N]. The sup form alone is enough.
- **(G2)** For every R < C_lower and every large N there are non-feedback codes with at least 2^{NR} messages whose
  error probability tends to 0 uniformly over messages and initial states, which meets Chen and Sakai's criterion (14).

As cited by Chen and Sakai, these are Gallager's Thm 4.6.1 (G1) and Thm 5.9.2 (G2); we have not checked the theorem
numbers against the book, so we cite Sections 4.6 and 5.9. Indecomposability is needed only to identify C_lower with
the upper capacity, which floors do not need. Correction welcome.

**Theorem T1.** Suppose that for some sequence n -> infinity there are a start s*_n and a non-feedback law Q_n with
(1/n) I_{Q_n}(X^n; Y^n | S0 = s*_n) >= B_n, and B_n -> L. Then the worst-start non-feedback capacity C_M of
criterion (14) satisfies C_M >= L.

Proof. By S3 applied to the single law Q_n, min_{s0} I_{Q_n}(s0) >= I_{Q_n}(s*_n) - M log2(1 + n(K-1)). Hence
C_n_lower >= B_n - M log2(1 + n(K-1))/n, and so C_n_lower - (log2 A)/n >= B_n - o(1). By the sup form of (G1),
C_lower >= B_n - o(1) for every n in the sequence, so C_lower >= L. By (G2), every R < L is achievable under (14), so
C_M >= L. QED (CITED (G); the step from S3 to the bound on C_N_lower is proved here.)

**Use for the release's floors (scope: K = 2).** The no-feedback floor argument (Markov-input block-entropy bound,
step 5) uses E H(W) <= 1, which holds for binary output; for K > 2 replace 1 by log2 K. With that scope it gives
max_s a_n(s) >= B_n with B_n -> L_N, where a_n(s) = (1/n) C_n(s); the maximum over the finite state set and the compact
set of input laws is attained, so T1 applies with L = L_N, and C_M >= L_N. This replaces the use of eq. (102):
- the existence of a start-independent limit of a_n(s) is no longer needed;
- Chen and Sakai's Lemma 4 (indecomposability) is no longer needed;
- the identification of upper and lower capacity (Gallager 4.6.4) is no longer needed.
What remains cited is (G) alone, the same textbook source that (102) rests on, so this is a strict reduction. The
penalty M log2(1 + n(K-1))/n is O(log n / n); it vanishes in the limit and changes no certified number. Any finite-n
statement (none is made in this release) would have to include it, together with (log2 A)/n.

An alternative, not used: an input-only prefix of T uses of one colour c refills every selected slot with c, so any
start reaches M e_c except with probability at most M (1 - 1/(M+1))^T (the flush argument, which needs no feedback).
That still needs a coding theorem for the known start, so it saves nothing over (G).

## Sanity checks (controls, not part of the proof)

`python code/pocket/slotcoupling_check.py` (saved output `code/pocket/slotcoupling_check.out`; run in the quick tier
of `tools/reproduce.py`, which requires "ALL SANITY CHECKS PASS").
- S-a: 200000 random coupled paths (K = 2..4, M = 1..6, n <= 40). Differing outputs <= d(s, s') on every path, maximum
  excess 0, and the composition update matches the channel rule at every step.
- S-b: exact I(X^n; Y^n | s), K = 2, M = 2, 3, n = 1..7, i.i.d. uniform and Markov (flip 3/14) inputs, every start.
  The spread over starts is at most 0.173 bit against bounds of 2 to 9 bit: the bound holds and is loose at small n.
- S-c (negative control): with feedback inputs x_t = y_{t-1}, a path with 5 differing outputs at d = 1 exists, so the
  no-feedback hypothesis is load-bearing.

## In plain words

Picture the bag as M numbered pockets. Each time, you drop your ball in and a die picks a pocket (or your own ball) to
pull out. Run two bags that start with different contents, but feed them the same balls and roll the same dice. A
pocket that has been picked once holds the same ball in both bags from then on, so the two bags can disagree only the
first time each originally different pocket is picked: at most M disagreements in the whole run, however long. A
handful of wrong letters in a very long message costs at most a few times log n bits, so a rate that works from one
starting bag works from every starting bag, up to a loss that vanishes per letter. That lets the floors lean on one
textbook coding theorem instead of a borrowed equation. It only works without feedback: with feedback, the sender
reacts to the different outputs, and the two bags drift apart.
