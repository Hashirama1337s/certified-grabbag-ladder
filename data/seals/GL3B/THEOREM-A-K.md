# THEOREM-A-K: Theorem A of PROOF-GL2 restated for any number of colours K

GL3B seat, 2026-12-19. This is an amendment note for BAR-GL3B. It does NOT edit ladder/gl2/seal/PROOF-GL2.md
(sealed, a4af418dcf). That note fixes K = 2 in Sec. 0 ("C_M := C_{M,2}"), and its Steps 4-5 write {0,1}, 2^k and
a in {0,1}. REFEREE-GL3B 2(a) asked for a K-general statement before the K = 3 ceilings are claimed. Labels as in
PROOF-GL2: PROVED, CITED. Line numbers are Python splitlines() numbers.

## Objects (CITED)

The channel is Chen-Sakai arXiv:2611.24700, eq. (12) (src/arxiv-2611.24700.txt:404-408). Colours are [K] = {1..K}.
The state z is in S_{M,K}, the compositions of M balls into K colours. The output law is
W(i|z,x) = (z_i + [x = i])/(M+1), and the next state is z' = z + e_x - e_i. The channel is unifilar, and
(M+1) W is a non-negative integer. C_{M,K} is the non-feedback capacity under the worst-initial-state
criterion (14) (src/arxiv-2611.24700.txt:443-450).

## Statement

**Theorem A_K (PROVED).** Take any M >= 1, K >= 2 and k >= 1. Take any test law T(.|q) on [K] for q in [K]^k, with
every entry strictly positive (the open (K-1)-simplex). Take any real h on the collapsed states
w = (z, x_1..x_k) in S_{M,K} x [K]^k. Then

  C_{M,K} <= rho_cert(T,h) := max over w and a in [K] of [ G(w,a) + (P_a h)(w) - h(w) ],

where
- G(w,a) := E[ D(W(.|Z_k,a) || T(.|Y_1..Y_k)) | Z_0 = z, inputs x_1..x_k ];
- (P_a h)(w) := sum_{i in [K]} W(i|z,x_1) h(z + e_{x_1} - e_i, x_2..x_k, a).

The bound holds for every initial state, and therefore under criterion (14).

## Proof

The proof is PROOF-GL2 Steps 1-5 (ladder/gl2/seal/PROOF-GL2.md:47-117) word for word, with these substitutions:
- {0,1} becomes [K];
- 2^k becomes K^k;
- z + x - y becomes z + e_x - e_y;
- "a in {0,1}" becomes "a in [K]".

Here is where each step uses binary, and why it is not needed:
- **Step 1 (Fano):** alphabet-free.
- **Step 2 (dual bound):** holds for any output law R > 0 on [K]^n. R is a product of T entries, so R > 0
  because T is in the open simplex.
- **Step 3 (chain rule):** uses only unifilarity. z_{t-1} is a function of (s0, x^{t-1}, y^{t-1}), because
  z' = z + e_x - e_y.
- **Step 4 (Lemma C1):** uses only that (Z_t, Y_t) is a finite Markov chain under a fixed input.
- **Step 5 (Lemma K, telescoping, start-up term):**
  - Lemma K reads K(z'|x,z) = sum_i W(i|z,x)[z' = z + e_x - e_i].
  - The start-up constant K0 = k |r_max - rho_cert| + span h is finite, because r_max is a max of finitely many
    finite divergences (T > 0).
  - The max runs over all |S_{M,K}| K^{k+1} state-actions, every z included.

Step 6 and the rounding argument (PROOF-GL2.md, the paragraphs after Theorem A) also carry over. The recursion
conditions on the first output i in [K]. Its weights (M+1) W are non-negative integers for every K. The per-entry
upper rounding of -log2 T and of sum_i W log2 W does not depend on K.

## Implementation check (COMPUTED, not part of the proof)

Instrument A (ladder/gl2/seal/verify_collapsed_gb.py) reads a general T_num table for K >= 3 and enumerates all
state-actions. Its self-tests S1 and S3 run at K = 3 on every call. S4 (certificate against path enumeration) ran
and PASSED on U_K3M1, Us_K3M2 and U_K3M3; it is skipped on U_K3M2 (k = 5, too large). REFEREE-GL3B Sec. 2 confirmed
that code path.
