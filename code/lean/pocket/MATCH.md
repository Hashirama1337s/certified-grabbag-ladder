# MATCH: Pocket Lemma (Lemma 1) vs Lean statements

Lean file: PocketLemma.lean (sha256 db8bee7847626793...), `lab.py lean` PASS, ledger id **fed61844c0** (7 theorems,
axioms only propext / Classical.choice / Quot.sound; 450 s, peak 8.87 GB).
Teeth control: PocketLemmaControl.lean (pocket coin 1/(M+1) instead of 1/(M+2)), FAILED as required (lean **3e9a09feba**, "unsolved goals"); output in control.out.
Statement match written by the proving seat; per the lean-check skill a second seat should still confirm it.

## Source lines

v3 (PROOF-ALLM-2026-12-19-v3.md l.89-95):
> Run the M-bag with output Y'. The pocket holds h_t ... Coins B_t are i.i.d. Bernoulli(1/(M+2)). B = 0: output Y = Y'.
> B = 1: output Y = h, then set h := Y'.
> **Lemma 1.** For any feedback encoder, (Q, Y^n) has the (M+1)-bag law started at s + e_{h_0}. The proof is in v2: the
> output law follows (12), and the state T = S + e_h updates like the (M+1)-bag.

v2 (PROOF-ALLM-2026-12-19-v2.md l.40-45), the proof v3 points to:
> Condition on the past and on (S_{t-1}, h_{t-1}, X_t = x), and put z := S_{t-1} + e_x.
> (a) Output law: P(Y_t = i) = (M+1)/(M+2) * z_i/(M+1) + 1{h_{t-1}=i}/(M+2) = (T_{t-1,i} + 1{x=i})/(M+2). This is (12) at M+1.
> (b) State update, B=0: T_t = T_{t-1} + e_x - e_{Y_t}.
> (b) State update, B=1: T_t = S_{t-1} + e_x = T_{t-1} + e_x - e_{h_{t-1}} = T_{t-1} + e_x - e_{Y_t}.
> ... Average over the hidden split and induct on t. This gives (13) at M+1. QED.

## Side by side

| Proof step | Lean theorem (PocketLemma namespace) | Match |
|---|---|---|
| (a) left side: (M+1)/(M+2) * (z_i)/(M+1) + 1{h=i}/(M+2), with v2's z = S + e_x | `output_law`: z : Fin K -> Nat, sum z = M (Lean's z is the state S), x h i : Fin K; `((M+1)/(M+2)) * ((z i + [x=i])/(M+1)) + (1/(M+2)) * [h=i] = ((z i + [h=i]) + [x=i])/(M+2)` over Q | Exact. Notation only: v2's z_i = Lean's z i + [x=i]. |
| (a) "This is (12) at M+1" | `output_law_kernel`: with T j = z j + [h=j] (Nat), `((M+1)/(M+2)) * W M z x i + (1/(M+2)) * [h=i] = W (M+1) T x i`, where `W N z x i := (z i + [x=i])/(N+1)` is Chen-Sakai (12) | Exact; T = S + e_h. `T_sum` adds sum T = M+1, so T is a legal (M+1)-bag state. |
| (sanity) law sums to 1 | `output_law_sums_to_one` (composite law, uses sum z = M); `W_sums_to_one` (kernel, any N) | Exact. |
| (b) B=0 | `state_update_coin0`: z z' : Fin K -> Int; hyps y = y', h' = h, z' = z + e x - e y'; concl z' + e h' = (z + e h) + e x - e y | Exact (T_t = z' + e_{h'}). |
| (b) B=1 | `state_update_coin1`: hyps y = h, h' = y', z' = z + e x - e y'; same conclusion | Exact. |

Hypothesis notes:
- K and M are arbitrary naturals (no K >= 2, M >= 1 needed; M = 0 included, which covers the trapdoor remark).
- `output_law` keeps the hypothesis sum z = M for fidelity although the identity does not need it.
- The state update is proved in Z^K; it does not re-prove nonnegativity of z' (that y' is a ball actually present in
  z + e_x is part of the bag model, not of the identity).
- The M-bag draw law W_M(y' | z, x) is assumed as given (it is the definition of the channel, (12)); Lean does not model
  the random draw, only the arithmetic of mixing it with the coin.

## Gap (not in Lean)

These are the one-step identities only. NOT checked in Lean:
- the probabilistic modelling (conditioning on the past and on the hidden (S, h); coin independent of everything else);
- the step "the step law depends on the hidden (S, h) only through T", averaging over the hidden split, and the
  induction over t to the joint law of (Q, Y^n) (v2 l.44-45);
- everything after Lemma 1 (derandomisation over u, the binom(M+K-1, K-1) factor, capacity monotonicity).
So: Lemma 1's two finite identities (a), (b) are Lean-PROVED as stated above; Lemma 1 itself remains PROVED (refereed)
with the induction on paper, plus the exact-rational machine checks of check_pocket_v2.py.

## Second-seat match (lead, 2026-12-19)
Read PocketLemma.lean lines 34-102 against PROOF-ALLM v3 Lemma 1 and Chen-Sakai eq. (12) (arxiv-2611.24700.txt l.404: W(i|z,x) = (z_i + 1{i}(x))/(M+1)).
- `W N z x i = (z i + [x=i])/(N+1)` is eq. (12) for an N-bag: MATCH.
- `output_law_kernel`: coin-0 weight (M+1)/(M+2) times the M-bag law plus coin-1 weight 1/(M+2) times [h=i] equals the (M+1)-bag law at T = z + e_h: MATCH to Lemma 1 (a).
- `T_sum`: T is a valid (M+1)-state: MATCH.
- `state_update_coin0/1`: coin 0 (y = y', pocket kept) and coin 1 (y = h, pocket := y'), with the M-bag update z' = z + e_x - e_{y'}, both give T' = T + e_x - e_y: MATCH to Lemma 1 (b).
Confirmed: the Lean statements are the one-step identities of Lemma 1. Not covered (as MATCH.md says): the probabilistic induction over n, derandomisation, monotonicity.
