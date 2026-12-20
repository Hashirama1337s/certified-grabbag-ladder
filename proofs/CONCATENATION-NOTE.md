# Note: why the length-11 code gives rate 4/11 at every length (lead, 2026-12-20)

## In plain words
A zero-error code that works for one block does not always work when blocks are glued end to end. The 2026
limited-permutation papers (Ben Shimon-Zabokritskiy, arXiv 2606.26905 and 2607.19566; read at ABSTRACT level
only) address this issue. Our channel avoids it for a simple reason: the output during a block depends only on the block's
own inputs and the bag at the block's start, and our code was checked against every pair of starting bags.

## Statement
Channel: the M = 1, K = 2 permuting jammer (trapdoor), with the start state unknown to the receiver (Ahlswede-Kaspi
1987, IV.2). Code U = 16 words of length 11 (zeroerror/lead_ak/lead_check.py). The check: for every pair of distinct
words x != x' and every pair of start states s, s', the output sets Y(s, x) and Y(s', x') are disjoint
(0 confusable pairs over all start-state pairs).

Claim: for every m >= 1, U^m (16^m words of length 11m) is zero-error from every start state.

## Proof
1. Causality: the output at time t is the ball released at time t, so it depends only on the state at the start of the
   block and the inputs of the block up to t. Hence the first 11 outputs of any transmission of x_1 x_2 ... x_m from
   start s lie in Y(s, x_1).
2. Block 1 decodes: if x_1 != x'_1, then Y(s, x_1) and Y(s', x'_1) are disjoint for all s, s', so the first 11
   outputs determine x_1. (The receiver does not need the start state.)
3. Induction: given that x_1 ... x_{k-1} are decoded, block k starts from some state the receiver does not know (it
   depends on the jammer's choices). Step 2 applies to block k unchanged, because the check covered every start state.
4. Lengths that are not multiples of 11: pad with a fixed tail of r < 11 symbols. The rate 4m/(11m + r) tends to 4/11.

So C_J(2,1) >= 4/11, with the limit taken along all lengths.

Remark (Fekete; padding not needed). Write alpha_n for the size of the largest unknown-start zero-error code at
length n. Appending any tail to every codeword keeps it zero-error (outputs are causal, so the prefixes already
separate), so alpha_n is nondecreasing in n. Products of codes are codes (steps 1-3), so alpha_{m+n} >= alpha_m alpha_n
(supermultiplicative). By Fekete's lemma, lim (log2 alpha_n)/n exists and equals sup_n (log2 alpha_n)/n, which is
>= log2(16)/11 = 4/11.

Earlier proof. This is a second, causality-based proof of ZERO-ERROR-2026-12-19.md:81 (P5b: "D restarts from 0 on
the suffix. So products of codes are codes"), which already gave C0_unk >= log alpha_n / n. The product property is
not new here; this note spells out the block-boundary argument for the release.

## Status
- Elementary. It rests on the all-start-pairs check, which the lead re-ran on 12-19. Positive controls:
  lead_check.py:27-28 ({00,11} and 0 vs 1 must be confusable; both return True). Consistency check of the claim
  (not a control): the 2-fold concatenation, 256 words at length 22, gave 0 confusable pairs, as the claim predicts.
- Refereed 2026-12-20 (REFEREE-CONCAT-LIMITL-2026-12-20.md): A1-A4 CORRECT, A5 CORRECT WITH FIXES (applied 12-20).
- Contrast for the release (prior art at ABSTRACT level only: arXiv 2606.26905, 2607.19566): in the limited permutation channel, block boundaries do not separate the errors (a swap
  can straddle two blocks), so all-length certification needs their extinction-depth criterion. In the permuting
  jammer, causality makes the block boundary a clean cut.
