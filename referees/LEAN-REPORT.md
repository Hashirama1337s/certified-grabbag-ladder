# Lean report: zero-error feedback recursion N*, Theorem B, Fix F, and C_J(2,1) >= 4/11 (2026-12-20)

Lean 4 v4.36.0-rc2 with Mathlib (project <LEAN>). Run: `memcap 12 python lab.py lean <file> --tag ZE-LEAN-1220b` (rerun 12-20 after the STATEMENT-MATCH fixes; the first run, tag ZE-LEAN-1220, was e9d02b4a06 / 0af9b022b7 / a722dd9a1c and is superseded). Peak memory was about 9 GB and each file took about 21 s. No sorry, admit, axiom or native_decide was used. `code_check` uses `decide +kernel`, a kernel-only check that rests on the propext axiom.

| File | sha256 (first 16) | Theorems | lab.py lean |
|---|---|---|---|
| NstarRecursion.lean | 663e28b9da5a0612 | 34 | **PASS lean 15660435f0** |
| ConcatFekete.lean | a400834842608dda | 26 | **PASS lean ce3de1f7ab** |
| ZeroErrorTeeth.lean (control) | 13c5acf1806b3b4b | 4 (3 teeth + copied `mem_reach`) | **FAIL lean 42c23fc44d**, as intended (3 errors, one per tooth) |

Every PASS theorem uses only the standard axioms (propext, Classical.choice, Quot.sound).

**Status.** The statements below are PROVED *as written in Lean*. The second-seat statement match is STATEMENT-MATCH-2026-12-20.md (verdict CORRECT WITH FIXES). Its fixes are applied here: the `ze_wrong` tooth, the `not_ZE_00_11` anti-vacuity lemma, and `lambda_exists` with unconditional Theorem B and Fix F.

## NstarRecursion.lean (PROVED as written; source PROOF-C1-2026-12-19-v2.md, Section 1)

| Lean theorem | Note line it matches |
|---|---|
| `IsNstar` (structure), `Nstar` (concrete def), `Nstar_isNstar`, `IsNstar.unique` | Definition: "N*(u) = 1 for 0 <= u <= M. For u >= M+1, N*(u) = min over a+b = M+2, a,b >= 1, of N*(u-a)+N*(u-b)". The min is written as two clauses: "<= every split" plus "= some split". Unique, and the concrete definition satisfies it. |
| `IsNstar.one_le`, `IsNstar.monotone` | Lemma 2 (i): "N* is nondecreasing and >= 1" |
| `IsNstar.propP` | Lemma 2 (ii), property (P): "N*(u) <= N*(u-a') + N*(u-b') whenever a', b' >= 1, a'+b' <= M+2, and u-a', u-b' >= 0" |
| `IsNstar.le_lam_pow` | Theorem B upper bound: N(T) <= lambda^T, for any lambda > 1 with lambda^-a0 + lambda^-b0 = 1, where a0 = M/2+1 and b0 = (M+1)/2+1 |
| `IsNstar.lam_pow_le` | Theorem B lower bound: "lambda^(T-M) <= N(T)", stated as lambda^T <= lambda^M * N(T) (the same inequality multiplied by lambda^M > 0) |
| `split_ge` (with `exch`) | Theorem B proof: "over integers its minimum is at a0" |
| `IsNstar.tendsto_rate` | Theorem B "Hence C0F(M) = log2 lambda_M": log2 N*(T)/T tends to log2 lambda |
| `rate_even` | "For even M this is 2/(M+2)" |
| `lambda_exists` | Existence of lambda_M, by the intermediate value theorem on [1,2] (holds for every M) |
| `thmB_uncond` | Theorem B, unconditional: lambda_M exists, lambda^(T-M) <= N*(T) <= lambda^T, and log2 N*(T)/T -> log2 lambda_M |
| `fixF_uncond` | Fix F, unconditional: for every M >= 1, lambda_M exists and log2 lambda_M > 1/(M+1) |
| `fixF_pow`, `fixF` | Fix F: "log2 lambda_M > 1/(M+1), i.e. lambda_M > 2^(1/(M+1))", for every M >= 1. Proved by AM-GM: if lambda^(M+1) <= 2 then lambda^(M+2) < 4, which forces (lambda^-a0 + lambda^-b0)^2 > 1. Same statement as the note; this is not the note's Jensen step. |
| `rate_gt_of_pow`, `thmC_M2` .. `thmC_M6` | Theorem C arithmetic: "log2(96)/15 > 1/3; log2(49)/16 > 1/4; log2(27)/18 > 1/5; 4/18 > 1/6; log2(12)/20 > 1/7" |
| `thmU_M1` | Theorem U table: "log2(46)/10 = 0.5524 ... above 1/2" (only > 1/2 is proved) |
| `table_M1` .. `table_M5` | N* values equal the game tables in ZERO-ERROR-2026-12-19.md:46-51 (M=1 at T<=14, M=2 at T<=15, M=3 at T<=16, M=4 at T<=18, M=5 at T<=18) |
| `table_M4` | Also covers the sealed values "N(19..24) = 32, 43, 54, 64, 86, 107" |
| `table_M6` | M=6 for T<=20; the note quotes only "10 12 at T=19,20" |
| `M4_T20_only_24split` | "N(20) = 43 is attained only by the (2,4) split ... 2N(17) = 44" (also N(19)+N(15) = 46) |
| `M4_T21_tie` | "The two splits tie at T = 21 (54 = 54)" |

The tables are N* values computed from the recursion. They are not game values.

## ConcatFekete.lean (PROVED as written; source NOTE-CONCAT-2026-12-20.md and ZERO-ERROR P5b)

Channel model: `step` and `run`, with state j = number of colour-1 balls among M, input x, output y, new state j+x-y. This is the transition list in PROOF-C1 v2, Section 0.

| Lean theorem | Note line it matches |
|---|---|
| `ZE M n C` (definition) | "for every pair of distinct words x != x' and every pair of start states s, s', the output sets Y(s, x) and Y(s', x') are disjoint" |
| `code_check`, `mem_reach`, `code_ZE`, `code_card` | The 16-word, length-11 code of lead_ak/lead_check.py is all-start zero-error for M=1. The check runs in the kernel over a pair-state search; `mem_reach` proves that search sound against `run`. |
| `run_append`, `ZE_prod`, `card_prod` | Steps 1-3 (causality, block decoding, induction): the product of two all-start zero-error codes is all-start zero-error, and has \|C\|\|D\| words |
| `alpha`, `alpha_supermul`, `alpha_pos`, `alpha_le` | "alpha_{m+n} >= alpha_m alpha_n (supermultiplicative)". alpha_n is the size of the largest all-start code of length n; 1 <= alpha_n <= 2^n. |
| `fekete_alpha` | "By Fekete's lemma, lim (log2 alpha_n)/n exists and equals sup_n". Proved form: the limit exists and is >= log2(alpha_n)/n for every n >= 1, via Mathlib `Subadditive.tendsto_lim` and `lim_le_div` applied to -log2 alpha_n. |
| `alpha_11_ge_16`, `log2_16_div_11`, `CJ21_ge_4_11` | "So C_J(2,1) >= 4/11, with the limit taken along all lengths": there is an L with log2(alpha_n)/n -> L and L >= 4/11 |
| `not_ZE_00_11` | Anti-vacuity: `ZE` rejects the confusable code {00, 11} at M=1 (from start 1 with input 00, and from start 0 with input 11, both can output 10; lead_check.py:27) |
| `four_elevenths_gt_third` | 4/11 > 1/3, the value Ahlswede-Kaspi guessed |

## Teeth (ZeroErrorTeeth.lean, FAIL as required)

- `fixF_pow_noM`: Fix F with the hypothesis M >= 1 dropped. The claim is false at M = 0, where lambda = 2. It fails at the step that needs M+1 >= 2: "omega could not prove the goal".
- `table_M4_wrong`: the M=4 table with N(20) = 44 instead of 43. `decide` reports the proposition false.
- `ze_wrong`: claims `ZE 1 2 {00, 11}`, using the same proof route as `code_ZE` (the definitions are copied verbatim). `decide` proves the pair-search check false, so the definition can reject a confusable code.

## Not formalised (with reason)

- **Theorem A** (game value = N*, the window law), **Lemma 0/1** (chip-game reduction), **Lemma 3** (Bellman-Ford sender) and **Lemma 4** (adversary). All of these need a formal model of feedback codes as a game; none was built here. As a result, the statements "N(T) = N*(T)" and "C0F(M) = log2 lambda_M *as a capacity*" are not Lean-checked. What is checked: the N* bounds, the N* rate limit, and Fix F about lambda_M.
- **Theorem C chaining** (N(T1+T2) >= N(T1) N(T2) for feedback codes): game semantics. Only the arithmetic is checked.
- **alpha_11 = 16 (exact optimum, MILP)**: not in Lean; only alpha_11 >= 16. An exact upper bound needs an exhaustive search over codes, which is not cheaply decidable, so it is left out.
- **No-feedback value 1/(M+1)** (Ahlswede-Kaspi Theorem 1): cited, not proved. "Feedback strictly beats no feedback" therefore combines the Lean-checked Fix F with the cited AK value.
- **NOTE-CONCAT "alpha_n is nondecreasing"** (padding): not needed for Fekete, not formalised.
- **Fidelity of the zero-error definition**: `ZE` encodes the note's "disjoint output sets over all start-state pairs". Whether this matches Ahlswede-Kaspi's C_J(2,1) (unknown S0, varying per message) is a modelling claim for the referee seat.
- **Fix F numerical check for M <= 50** and **(M+1) log2 lambda_M -> 2**: not formalised. They are not needed, because Fix F is proved for all M >= 1.

## Release wording (adopted verbatim from STATEMENT-MATCH-2026-12-20.md)
- "Lean-checked (Lean 4 + Mathlib, kernel, standard axioms only): for the trapdoor channel with an initial state
  unknown to both ends and arbitrary per message (our formalisation of Ahlswede-Kaspi 1987, IV.2), the limit
  lim (1/n) log2 M(n) exists and is at least 4/11. Hence C_J(2,1) >= 4/11 > 1/3."
- "Lean-checked: the recursion N* satisfies lambda_M^(T-M) <= N*(T) <= lambda_M^T, so log2 N*(T)/T -> log2 lambda_M;
  and log2 lambda_M > 1/(M+1) for every M >= 1. That N* equals the feedback game value (Theorem A) is a hand proof,
  refereed, not Lean-checked."
- "Lean-checked: N*(19..24) = 32, 43, 54, 64, 86, 107 at M = 4 (the sealed predictions follow from the recursion)."
- Do NOT write: "C0F(M) = log2 lambda_M (Lean-checked)", "feedback beats no feedback (Lean-checked)" (also needs AK
  Thm 1, cited) or "alpha_11 = 16 (Lean-checked)".
