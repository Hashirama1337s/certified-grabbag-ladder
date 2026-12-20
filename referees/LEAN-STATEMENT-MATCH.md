# STATEMENT-MATCH: Lean statements vs notes (lean-check step 5, second seat), 2026-12-20

Read only; no Lean runs. Files: NstarRecursion.lean (PASS e9d02b4a06), ConcatFekete.lean (PASS 0af9b022b7),
ZeroErrorTeeth.lean (FAIL a722dd9a1c, intended). Sources: PROOF-C1-2026-12-19-v2.md, NOTE-CONCAT-2026-12-20.md,
ZERO-ERROR-2026-12-19.md, BAR-ZE4.md, Ahlswede-Kaspi 1987 scans p1/p2/p5 (OPENED by me).

## In plain words
The Lean files say what the notes say, with two honest gaps the lean report already names. The 4/11 headline is
real: Lean's `alpha` is the true largest code (attained and an upper bound), the limit is proved to exist, and the
channel step matches both the note and Ahlswede-Kaspi's box model. What Lean does NOT check is that the N* recursion
equals the feedback game value (Theorem A), so "C0F(M) = log2 lambda_M" is Lean-checked only as a statement about
N*. One cheap fix is needed before the word "Lean-checked" goes on 4/11: a negative control showing the `ZE`
definition can fail, since a too-permissive channel model would also have let every Lean proof pass.

## Model fidelity (the decisive question)
- AK p310 (OPENED): "a new ball is thrown into the box by a person or a device I, and one of the beta + 1 balls now
  in the box is pulled out". Lean `step`: y=1 needs j+x >= 1 -> j+x-1; y=0 needs j+x <= M -> j+x. Same as PROOF-C1
  v2 Section 0 transitions. y ranges over Bool (both colours). MATCHES.
- AK p311 eq. (2.5): code iff "Y(u) intersect Y(u') = empty, for all u, u' in U with u != u'"; (2.6) M(n) = maximal M;
  (2.7) "C_J(alpha, beta, S0) = lim (1/n) log M(n)". AK p314 IV.2: "none of the participants knows S0 and ... S0 can
  vary arbitrarily from message to message". AK never writes C_J(2,1) as a formula; Lean `ZE` (disjoint for every
  start pair s, s' <= M, encoder state-blind since codewords are fixed words) is the natural reading of (2.5) under
  IV.2. MATCHES, labelled "our formalisation of AK's prose definition".
- Anti-vacuity (hand-checked by me, not in Lean): {00, 11} at M=1: from s=1, w=00 gives ys=[1,0]; from s'=0, w'=11
  gives ys=[1,0]. So `ZE 1 2 {00,11}` is false, as lead_check.py:27 requires. The definition is not vacuous, but no
  Lean tooth shows it.
- `alpha` = sSup of a nonempty set bounded by 2^n in N, with `alpha_spec` (attained) and `le_alpha` (every ZE code
  <= alpha). It is the true maximum, not a lower-bound object.

## Per-theorem table

| Lean theorem | Note claim | Verdict |
|---|---|---|
| `IsNstar`, `Nstar`, `Nstar_isNstar`, `unique` | N* definition (v2 Sec 1) | MATCHES (split range a in [1,M+1]; no natural-subtraction truncation since u >= M+1) |
| `one_le`, `monotone` | Lemma 2 (i) | MATCHES |
| `propP` | Lemma 2 (ii), property (P) | MATCHES (same hypotheses a',b' >= 1, a'+b' <= M+2, a',b' <= u) |
| `le_lam_pow`, `lam_pow_le` | Thm B bounds lambda^(T-M) <= N(T) <= lambda^T | WEAKER THAN NOTE: about N*, not the game N (Theorem A not formalised); lambda is a hypothesis (satisfiable: g is continuous, strictly decreasing from 2 to 0 on (1, inf); existence NOT in Lean) |
| `split_ge`, `exch` | "minimum at a0" | MATCHES |
| `tendsto_rate` | "Hence C0F(M) = log2 lambda_M" | WEAKER: proves log2 N*(T)/T -> log2 lambda; C0F as a capacity is not defined in Lean |
| `rate_even` | even M: 2/(M+2) | MATCHES as a statement about the root (conditional on lambda) |
| `fixF_pow`, `fixF` | Fix F, M >= 1 | MATCHES (AM-GM proof, same statement); tooth at M=0 correctly false (lambda=2) |
| `rate_gt_of_pow`, `thmC_M2..M6` | Thm C numbers > 1/(M+1) | WEAKER: pure arithmetic on literals 96,49,27,16,12; chaining N(T1+T2) >= N(T1)N(T2) and N=N* not in Lean; decimals 0.4390 etc. not proved (I recompute 0.4390, 0.3509, 0.2642, 0.2222, 0.1792) |
| `thmU_M1` | log2(46)/10 > 1/2 | WEAKER: arithmetic only; 46 is an unformalised game value |
| `table_M1..M6`, `eq_of_localRec` | N* = listed tables | MATCHES for N*. Lists equal fast_M1, fast_M2, fast_M3_long (to 49 at T=16), fast_M4_long, fast_M5, fast_M6 (I compared all). Index u = T. That the lists are GAME values is Python, not Lean |
| `table_M4` (u=19..24) | sealed "32, 43, 54, 64, 86, 107" | MATCHES BAR-ZE4.md P19-P24 exactly. This certifies the predictions were computed correctly from the recursion; it does not score the bar |
| `M4_T20_only_24split` | "only by the (2,4) split" | MATCHES: (1,5)=46, (2,4)=43, (3,3)=44 exhaust the unordered splits of 6; "only" is read off, not stated |
| `M4_T21_tie` | tie 54 = 54 | MATCHES |
| `step`, `run`, `run_append` | transitions, causality (step 1) | MATCHES |
| `ZE` | all-start disjointness | MATCHES (see fidelity) |
| `code_ZE`, `code_card`, `mem_reach`, `code_check` | 16-word length-11 code | MATCHES; Lean code equals lead_check.py word for word (16/16 checked); `decide +kernel`, no native_decide |
| `ZE_prod`, `card_prod` | steps 1-3 | MATCHES |
| `alpha_supermul`, `alpha_pos`, `alpha_le` | supermultiplicativity | MATCHES |
| `fekete_alpha` | lim exists, equals sup | WEAKER (harmless): proves existence and lim >= every term; "= sup" not stated (follows trivially). Padding monotonicity not formalised, not needed |
| `CJ21_ge_4_11` | C_J(2,1) >= 4/11 | MATCHES, under the ZE formalisation of AK IV.2. Uses AK's own (2.7) "lim" form; log base 2 consistent with AK Thm 1 |
| (none) | ZERO-ERROR "exact optimum code of length 11" (alpha_11 = 16) | NOT IN LEAN: only alpha_11 >= 16 |
| `four_elevenths_gt_third` | 4/11 > 1/3 | MATCHES (trivial) |

## Verdicts
1. NstarRecursion: CORRECT WITH FIXES. Fix: every release sentence about Theorem B / rate must say "for the
   recursion N*"; the game identity stays "PROVED (hand proof, refereed), not Lean-checked". Optional: add the IVT
   existence lemma for lambda_M so Theorem B / Fix F are unconditional in Lean.
2. ConcatFekete headline: CORRECT WITH FIXES. Fix before release: add a tooth to ZeroErrorTeeth.lean,
   `theorem ze_wrong : ZE 1 2 {[false,false],[true,true]}`, which must FAIL (and optionally a PASS lemma
   `¬ ZE 1 2 {...}`), so the channel definition is shown able to reject a confusable code.
3. Teeth: CORRECT for what they cover; they cover NstarRecursion only.

## Wording that may be used in a release
- "Lean-checked (Lean 4 + Mathlib, kernel, standard axioms only): for the trapdoor channel with an initial state
  unknown to both ends and arbitrary per message (our formalisation of Ahlswede-Kaspi 1987, IV.2), the limit
  lim (1/n) log2 M(n) exists and is at least 4/11. Hence C_J(2,1) >= 4/11 > 1/3."
- "Lean-checked: the recursion N* satisfies lambda_M^(T-M) <= N*(T) <= lambda_M^T, so log2 N*(T)/T -> log2 lambda_M;
  and log2 lambda_M > 1/(M+1) for every M >= 1. That N* equals the feedback game value (Theorem A) is a hand proof,
  refereed, not Lean-checked."
- "Lean-checked: N*(19..24) = 32, 43, 54, 64, 86, 107 at M = 4 (the sealed predictions follow from the recursion)."
- Do NOT write: "C0F(M) = log2 lambda_M (Lean-checked)", "feedback beats no feedback (Lean-checked)" (also needs AK
  Thm 1, cited) or "alpha_11 = 16 (Lean-checked)".

## What blocks release
Only the missing ZE tooth (about 5 minutes). Everything else is wording.

## Single next strike
Add `ze_wrong` (must FAIL) plus `lambda_exists` (IVT) to the Lean files, rerun `lab.py lean`, then formalise
Theorem C chaining for the known-start game, so that "feedback beats no feedback" becomes Lean-checked up to the cited AK value.
