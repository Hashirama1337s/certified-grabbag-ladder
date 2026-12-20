# PROOF-GL2: certified ceilings and worst-state floors for the binary grabbag channel, M = 2, 3, 4

Seal-prep seat, 2026-12-18. This note applies REFEREE-GL2.md (FIXES THEN SEAL) and the gate
gate/PRIOR-ART-GL2-2026-12-18.md. It supersedes Section 1 and Section 4 (floor transfer) of ladder/gl2/LADDER-GL2-PROBE.md.
That probe file is not edited.

Labels:
- **PROVED**: argued here in full.
- **CITED**: taken from a named source, with the line in the lab's text copy. Line numbers are Python `splitlines()`
  numbers, as lab.py counts them. They run a few lines above grep numbers because of form feeds.
- **COMPUTED**: an output of the sealed instruments (BAR-GL2).

Units: bits.

## In plain words

The bag holds M balls. Each use, the sender drops a ball in, and one of the M+1 balls falls out at random. We prove
that a bag of 3 lets strictly less through than a bag of 2, and a bag of 4 strictly less than a bag of 3. This holds
without feedback, and from the worst starting bag.

Each step needs two certificates:
- **A ceiling for the bigger bag.** We let the sender's worst case know the bag as it was k+1 uses ago. That gives a
  finite table you can check line by line.
- **A floor for the smaller bag.** A simple "repeat the last ball with probability 1 - f" source, measured exactly
  over N uses.

The ceiling is valid from every starting bag. The floor is first proved for a random starting bag, then moved to
every starting bag. That move costs log2(6) bits once, which is nothing per use over a long block.

## 0. Objects (CITED)

**Channel.** Chen-Sakai arXiv:2611.24700, eq. (12): `src/arxiv-2611.24700.txt:404-408`.
- K = 2 colours. z in {0..M} counts the colour-1 balls; the state space is S_{M,2}.
- Output law: W(y|z,x) = (z_y + [x = y])/(M+1), where z_1 = z and z_0 = M - z.
- Next state: z' = z + x - y. The channel is **unifilar**: z_t is a function of (z_{t-1}, x_t, y_t).
- At M = 1 this is Blackwell's trapdoor channel.

**Capacity.** C_{M} := C_{M,2}, Chen-Sakai Definitions 1-2, `src/arxiv-2611.24700.txt:411-424, 435, 443-450`.
- Non-feedback codes.
- Error criterion (14): P_e = max_s P_e(s), the worst initial state, unknown to both ends.

**Single-letter characterisation (CITED; it rests on Gallager, which we did not open).**
`src/arxiv-2611.24700.txt:1794-1810` (eq. (102)): "for every s in S_{M,K}, C_{M,K} = lim (1/n) max_{P_{X^n}}
I(X^n;Y^n|S_0 = s), where the limit exists and does not depend on s, and the maximum is over the laws of the input
string, chosen without feedback". Write a_n(s) := (1/n) max_P I(X^n;Y^n|S_0 = s).

## A. The ceiling (Instrument A: verify_collapsed_gb.py; second checker: ref_ceil.py)

**Test law.** Fix k >= 1 and T(y|q) for q in {0,1}^k, with 0 < T(y|q) < 1. Fix any start word for the first k
contexts. R(y^n) = prod_t T(y_t|q_{t-1}), where q_{t-1} = (y_{t-k}..y_{t-1}) for t >= k+1. Let r(x, z, q) :=
D(W(.|z,x) || T(.|q)). It is finite. Put r_max := max r.

**Step 1 (Fano; PROVED, textbook).** Take a code whose worst-state error tends to 0. Then the error from each fixed
s0 tends to 0. Fano and data processing give nR <= I(X^n;Y^n|S_0 = s0) + 1 + P_e(s0) nR. So it suffices to show
I(X^n;Y^n|S_0 = s0) <= n rho + K0 for every input law and every s0, with K0 independent of n.

**Step 2 (dual bound; PROVED).** For any R > 0:
  sum_x P(x) D(P_{Y|x,s0} || R) = I + D(P_{Y|s0} || R) >= I.
So I <= max_{x^n} D(P_{Y^n|x^n,s0} || R).

**Step 3 (chain rule; PROVED).** Fix x^n and s0. By unifilarity, z_{t-1} is a function of (s0, x^{t-1}, y^{t-1}).
So D(P_{Y^n|x^n,s0} || R) = sum_t E[r(x_t, Z_{t-1}, Q_{t-1})]. The expectation is under the law
prod_t W(y_t|z_{t-1}, x_t) (Chen-Sakai (13) with a non-feedback code).

**Step 4 (Lemma C1, reward through Z_{t-k-1}; PROVED).** Under a fixed input, (Z_t, Y_t) is a Markov chain:
P(z_{j+1..t}, y_{j+1..t} | z_j, past) = prod W. For t >= k+1 and j = t-k-1, the tower property over this finite chain
gives E[r_t] = E[g(Z_j; x_{j+1..t})], where
  g(z; x_1..x_k, a) := E[ r(a, Z_k, (Y_1..Y_k)) | Z_0 = z, inputs x_1..x_k ].
Only the Markov property is used. The trapdoor's fair-coin realisation (PROOF-COLLAPSE.md Lemma 0) is not needed.

**Step 5 (Lemma K and Lemma C2, telescoping; PROVED).**
- **Lemma K.** P(Z_j = z, Z_{j+1} = z') = P(Z_j = z) K(z'|x_{j+1}, z), with K(z'|x,z) = sum_y W(y|z,x)[z' = z + x - y].
- **Collapsed chain.**
  - States w = (z, x_1..x_k): (M+1) 2^k of them.
  - Actions a in {0,1}; reward G(w,a) = g(z; x_1..x_k, a).
  - (P_a h)(w) = sum_y W(y|z,x_1) h(z + x_1 - y, x_2..x_k, a).
  - rho_cert(T,h) := max over all w and a of [G + P_a h - h].
- For j = 0..n-k-1, put W_j = (Z_j, x_{j+1..j+k}) and a_j = x_{j+k+1}. Lemma C1 gives E r_{j+k+1} = E G(W_j, a_j).
  Lemma K gives E h(W_{j+1}) = E (P_{a_j} h)(W_j). The definition of rho_cert holds pointwise. Hence
  E r_{j+k+1} <= rho_cert + E h(W_j) - E h(W_{j+1}).
- Summing, the h terms telescope.
- **Start-up term (referee Fix 1a).** The first k rewards are each at most r_max. So, for every n, x^n and s0:
  D <= n rho_cert + K0,  with K0 := k |r_max - rho_cert| + span h.
  - Case n <= k: D <= n r_max <= n rho_cert + k |r_max - rho_cert|.
  - Case n >= k+1: D <= k r_max + (n-k) rho_cert + span h = n rho_cert + k (r_max - rho_cert) + span h.
- rho_cert is a max over **all** (M+1) 2^{k+1} state-actions, including every z. So the bound holds for every s0.

**Theorem A (PROVED from Steps 1-5).** For every M >= 1, k >= 1, every T in the open simplex and every real h:
C_M <= rho_cert(T,h). This holds for every initial state, so it holds in particular under the worst-state criterion (14).

**Step 6 (the recursion the verifier uses; PROVED).** Condition on the first step:
  V_m(z, y_1..y_m, x_{m+1}, x_{m+2..k}, a) = sum_y W(y|z,x_{m+1}) V_{m+1}(z + x_{m+1} - y, y_1..y_m, y, x_{m+2..k}, a),
starting from V_k(z, y_1..y_k, a) = r(a, z, y_1..y_k). Then V_0 = g. The weights are (M+1)W, which are non-negative
integers, so the verifier runs in integers scaled by (M+1)^(k+1) 2^64.

**Rounding (PROVED).**
- Every -log2 T(y|q), and every sum_y W log2 W, is replaced by an arb (256-bit) upper endpoint rounded up to a
  multiple of 2^-64. Dyadic values are kept exact.
- The weights are >= 0, so g_up >= g.
- The residuals g_up + P_a h - h are exact rationals, and rho_up := their max >= rho_cert.
- The printed decimal is rounded UP (Decimal ROUND_CEILING).

**Self-tests on every call.** S1: the kernel against ball-by-ball enumeration, and the 3-step joint law. S3: the
recursion against path enumeration on random tables. S4: the certificate's g_up against paths, when k <= 8.

**Prior art (CITED, wording fixed by the gate).**
- 1911.02113 Theorems 3-4 (`src/arxiv-1911.02113.txt:319-325`) give the non-feedback dual bound for any unifilar FSC
  as a dynamic program on a continuous belief over Q x S. It needs a joint indecomposability condition.
- Its Sec. IV-B "Special Case" (`src/arxiv-1911.02113.txt:384`, `:409-424`, eq. (13)) collapses this to the finite
  set X^k x S, but only for channels whose state depends on the input alone.
- **What we do:** this note extends the finite collapse of arXiv 1911.02113 Sec. IV-B (eq. 13) from input-driven to
  all unifilar channels, by revealing s_{t-k-1}. It is a relaxation of their Theorem 3. It is **not a new kind of
  bound**.
- Our own contribution is the finite collapse with a checkable integer certificate, and a proof that needs no
  indecomposability condition (Theorem A uses neither Lemma 4 nor (102)).
- Related published routes: delayed feedback (2303.18008, 2401.05102), and the delayed-state idea of Huang-Kavčić-Ma
  2012 (noncontrollable channels).

## B. The floor (Instrument B: cert_floor_gb.py; second checker: ref_floor.py)

**Source.** A stationary order-r Markov input with rational law theta(x|c), where c is the last r inputs. The
headline floors use r = 1 with P(X_t != X_{t-1}) = f:
- f = 3/14 at M = 2;
- f = 1/6 at M = 3.

The hidden chain is H_t = (C_t, Z_t), with |H| = 2^r (M+1) states: 6 at M = 2 and 8 at M = 3. It has a unique
stationary law pi. Both instruments check uniqueness (by rank), pi >= 0, sum pi = 1 and pi P = pi, exactly. Start
the joint process in pi.

**Lemma B1 (the finite-block number bounds the stationary rate from below; PROVED).** Put
a_m := H(Y_m | Y^{m-1}, H_0) and L_N := a_N - E_pi H(W(.|Z,X)).
1. **a_m is non-decreasing.** H(Y_{m+1}|Y^m, H_0) >= H(Y_{m+1}|Y^m, H_0, H_1) = H(Y_{m+1}|Y_2^m, H_1) by the Markov
   property of (H_t, Y_t). By stationarity this equals a_m.
2. **H(Y^n|H_0) >= (n-N+1) a_N.** H(Y^n|H_0) = sum_{t<=n} a_t, and a_t >= 0.
3. **H(Y^n|X^n, H_0) = n E_pi H(W).** Given H_0, X^t and Y^{t-1}, the state Z_{t-1} is determined (unifilar), and Y_t
   depends on the rest only through (Z_{t-1}, X_t). The input is independent of the channel noise. Each term is
   E H(W(.|Z_{t-1}, X_t)), and (Z_{t-1}, X_t) has the stationary law.

**Lemma WS (worst-state transfer, per pair; PROVED, using (102) CITED).** This is referee Fix 3b, done per pair.
1. **Condition on the starting pair h = (u0, z0).** Under H_0 = h, the input string has the law P(.|u0) of the Markov
   source started from context u0. This law does not depend on z0, and the channel starts in z0. So it is an
   admissible non-feedback input law for initial state z0. Hence
   (1/n) I(X^n;Y^n | H_0 = h) <= a_n(z0) <= max_s a_n(s).
2. **Average over pi.**
   (1/n) I(X^n;Y^n|H_0) = sum_h pi(h) (1/n) I(X^n;Y^n|H_0 = h) <= max_s a_n(s).
3. **Pay the penalty.** I(X;Y|H) >= I(X;Y) - H(H), because H(Y|H) >= H(Y) - H(H) and H(Y|X,H) <= H(Y|X). Also
   H(H_0) <= log2|H| = log2(2^r (M+1)).
   - This is **log2 6** at M = 2 (r = 1). The probe wrote log2(M+1), which pays for z0 only; the input state u0 must
     be paid for too.
   - It is log2 8 = 3 at M = 3.
4. **Bound I(X^n;Y^n) from below.** H(Y^n|X^n) <= H(Y^n|X^n,H_0) + H(H_0) <= n E_pi H(W) + log2|H|. With Lemma B1:
   I(X^n;Y^n) >= (n-N+1) a_N - n E_pi H(W) - log2|H| = (n-N+1) L_N - (N-1) E_pi H(W) - log2|H|.
5. **Combine.** Using E_pi H(W) <= 1 (binary output):
   **max_s a_n(s) >= B_n := [ (n-N+1) L_N - (N-1) - 2 log2|H| ] / n,  for every n >= N.**
6. **Take the limit.** Let n -> infinity. B_n -> L_N. By (102) the limit of a_n(s) exists and is the same for every
   s, and equals the worst-state operational capacity C_M of criterion (14). Therefore
   **C_M >= L_N.**

Remarks.
- **(i)** Every penalty is a constant, so it vanishes in the rate. BAR-GL2 item WS scores the finite arithmetic. It
  reads |H| from both floor checkers, checks the referee checker's exact pi on exactly those |H| pairs, and finds the
  first n0 at which B_n already exceeds the bigger bag's ceiling: n0 = 358 for rung 2 and n0 = 790 for rung 3 (dev
  run).
- **(ii)** A shorter route skips both log2|H| terms. It uses I(X^n;Y^n|H_0) = H(Y^n|H_0) - n E_pi H(W) >= (n-N+1)
  L_N - (N-1) E_pi H(W) directly in step 2. We state the referee's chain because it is the one that was refereed.
- **(iii)** Uniformity over s comes only from (102), which rests on Chen-Sakai Lemma 4 (indecomposability) and on
  Gallager Theorems 4.6.1-4.6.4 and 5.9.2. Those Gallager theorems are NOT OPENED; this step is CITED.
- **(iv)** The ceiling side of the claim needs no such citation.
- **(v)** Published floors (gate C1): the zero-error capacity 1/(M+1) bit (Chen-Sakai Sec. V-A,
  `src/arxiv-2611.24700.txt:1556-1558`, citing Ahlswede-Kaspi 1987) is the only published M >= 2 number. It is stated
  for a known initial composition. At 1/3 and 1/4 bit it lies below our ceilings 0.3716 and 0.3097, so it cannot
  separate either rung. Our own worst-state floor is required.

## C. Headline numbers (COMPUTED in dev by both checker pairs; scored by BAR-GL2)

| quantity | value, rounded the safe way | instrument inputs |
|---|---|---|
| C_3 ceiling (k = 2, 16 collapsed states) | **C_3 <= 0.371563749856** (exact 0.371563749855404..., UP) | certs/cert_M3_k2.json (copy of probecert_M3_k2.json) |
| C_2 floor (order-1, f = 3/14, N = 8, 6 hidden states) | **0.4137170125 <= C_2** (endpoint 0.413717012566314..., DOWN) | theta/theta_o1_f3_14.txt |
| C_4 ceiling (k = 3, 40 collapsed states) | **C_4 <= 0.309695905236** (exact 0.309695905235462..., UP) | certs/cert_M4_k3.json (built by dev/mkcert.py from ../T_M4_K2_k3.npy) |
| C_3 floor (order-1, f = 1/6, N = 10, 8 hidden states) | **0.332480967845 <= C_3** (endpoint 0.332480967845802..., DOWN) | theta/theta_o1_f1_6.txt |

The margins:
- rung 2: 0.4137170125 - 0.371563749856 = 0.042153262644, so **C_3 < C_2**;
- rung 3: 0.332480967845 - 0.309695905236 = 0.022785062609, so **C_4 < C_3**.

Both margins are at least 0.01, so the optional rung 3 was decided IN, under the rule set before writing the bar.

All floor outputs are saved in `floors/`:
- B_M2_f3_14_N{4,6,8,10}.out, ref_M2_f3_14_N{4,6,8,10}.out;
- B_M3_f1_6_N10.out, ref_M3_f1_6_N10.out;
- B_M1_LB1theta_N14.out.

**Scope (CITED).** Chen-Sakai `src/arxiv-2611.24700.txt:1707`: "Finally, it is open whether both capacities are
nonincreasing in M." This settles the K = 2 steps M = 2 -> 3 and 3 -> 4, non-feedback, with certified floors and
ceilings. It is **not** monotonicity in M.

## D. Trusted base

1. The channel coding: the closed form in each instrument, cross-checked against ball enumeration in every run.
2. python-flint arb `log`, which returns correct enclosures.
3. Python integers and `fractions`.
4. The recursion and residual loop in verify_collapsed_gb.py (about 60 lines), and the word enumeration in
   cert_floor_gb.py.
5. Steps 1-6 and Lemmas B1 and WS above.
6. Eq. (102) (CITED), for the floor's worst-state transfer only.
