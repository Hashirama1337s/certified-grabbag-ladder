# The grabbag ladder: certified capacities of the many-ball trapdoor channel, and its zero-error feedback capacity

Moki & Julio · 2026 · version 1.0

## In plain words

A bag holds M balls, black and white. Each use, the sender drops in one ball of a chosen colour, and one ball, picked
uniformly at random from the M + 1, falls out; the receiver sees only its colour. With M = 1 this is Blackwell's
trapdoor channel (1961). Chen and Sakai (arXiv 2611.24700, November 2026) named the general case the grabbag channel,
found how its capacity shrinks for very large bags, and left open whether a bigger bag always carries less. For bags
of 1 to 9 balls we give certified floors and ceilings on the capacity with and without feedback, and they show that
each step down the ladder is strict. We prove that a bigger bag never carries more, at every size, with a one-ball
pocket and a coin. With feedback and no errors allowed, we identify the exact capacity at every size: it is the
organizer rate of Ahlswede, Ye and Zhang (1990). Without feedback and with an unknown start, we show that Ahlswede and
Kaspi's 1987 guess of 1/3 bit is too low: the rate is at least 4/11.

## Abstract

For the grabbag channel with K = 2 colours and worst initial state, we certify, for every M = 1..9, a floor and a
ceiling on the feedback capacity C^fb_M and on the capacity C_M without feedback (Tables T1, T2), and brackets for
K = 3, M = 1..3 (Table T3). Certified bounds show C_{M+1} < C_M for M = 1..8 (bags of 1 to 9 balls), with and without feedback,
under the worst-initial-state criterion of Chen and Sakai; to our knowledge these are the first numerical capacity
values for any grabbag channel with M >= 2. At every M = 1..9 the certified feedback floor exceeds the certified
no-feedback ceiling (at M = 9: <!--n:fb_floor.9.value-->0.224101184983<!--/n--> against
<!--n:nofb_ceiling.K2.9.value-->0.184020759483<!--/n--> bit), so feedback strictly increases the worst-state capacity
there. Chen and Sakai show that for large bags feedback raises capacity by at most a constant factor, and note that
their results do not determine whether C^fb/C -> 1 (their Remark 2); to our knowledge no published bound decides
whether feedback helps at all at a given M >= 2 under the worst start. We prove that the capacity
is nonincreasing in M for every M >= 1 and K >= 2, with and without feedback, which answers in the non-strict form
the question Chen and Sakai leave open (their Sec. VI); the proof follows the template of their Proposition 1, with a
one-ball pocket and a coin of probability 1/(M+2) as the new ingredient. On the zero-error side (K = 2, known start),
the zero-error feedback capacity of the M-ball permuting jammer channel equals log2 lambda_M, the organizer rate
v(oo, M+1, 0) of Ahlswede, Ye and Zhang (1990, Prop. 3 / Thm 3); our contribution is the channel identity, a sender
strategy achieving it and a converse via a chip-spread window law. Since log2 lambda_M > 1/(M+1), the no-feedback
value of Ahlswede and Kaspi (1987, Thm 1), feedback strictly increases zero-error capacity for every M. Finally, an
explicit 16-word code of length 11 gives C_J(2,1) >= 4/11 for the permuting jammer channel with unknown initial
state, which disproves the value 1/3 guessed by Ahlswede and Kaspi (1987, Sec. IV.2). For M = 1..8 and every known
start, the zero-error feedback capacity exceeds the Shannon capacity without feedback (Table T4b).

## 1. Setting and conventions

- **Channel.** State s = (s_1..s_K), the colour counts of the M retained balls. Input x (a colour), the bag becomes
  s + e_x, an output y is drawn with probability (s + e_x)_y / (M + 1), and the state moves to s + e_x - e_y. M = 1,
  K = 2 is the trapdoor channel; the same box is Ahlswede and Kaspi's permuting jammer channel, and the many-ball model goes back to Toby Berger
  (as Chen and Sakai report in their introduction and acknowledgment; see Lineage).
- **Capacities.** C_M (no feedback) and C^fb_M (the encoder sees past outputs) are in Chen and Sakai's worst-initial-
  state convention: the initial state is fixed, unknown to both ends, and the worst case is taken (their Defs. 1-2).
  Units: bits per channel use.
- **Zero error.** C0(M) and C0F(M) are the zero-error capacities without and with feedback, K = 2, with the initial
  bag known to both ends unless stated ("known start"). C0F_unk(M): start unknown to both ends. C_J(2,1): Ahlswede and
  Kaspi's notation for the one-ball permuting jammer channel, start unknown and arbitrary per message, no feedback.
- **Rounding.** Floors are rounded down and ceilings rounded up at 12 decimals; margins are computed exactly on the
  printed decimals and rounded down (`tools/make_atlas.py`). Every table entry, and every number tagged in the source
  text, is written by `tools/fill_numbers.py` from `data/atlas.json`.

## 2. Results

### 2.1 Feedback (Table T1)

<!-- TABLE:fb -->
| M | certified floor (bits) | certified ceiling (bits) | bracket width | floor certified by | step: floor minus next ceiling |
|---|---|---|---|---|---|
| 1 | 0.694241912910 | 0.694241913632 | 0.000000000722 | cert.py | 0.151760526198 |
| 2 | 0.542469330153 | 0.542481386712 | 0.000012056559 | cert5 | 0.091882484693 |
| 3 | 0.450084610960 | 0.450586845460 | 0.000502234500 | cert.py | 0.060969200425 |
| 4 | 0.388140462302 | 0.389115410535 | 0.000974948233 | cert.py | 0.044003433988 |
| 5 | 0.340514948076 | 0.344137028314 | 0.003622080238 | cert.py | 0.029994716519 |
| 6 | 0.302574293220 | 0.310520231557 | 0.007945938337 | cert.py | 0.018975142090 |
| 7 | 0.270008538990 | 0.283599151130 | 0.013590612140 | cert.py + gbcheck | 0.008400166556 |
| 8 | 0.245060990681 | 0.261608372434 | 0.016547381753 | cert.py | 0.001599527124 |
| 9 | 0.224101184983 | 0.243461463557 | 0.019360278574 | cert.py + gbcheck | n/a (no M = 10 ceiling) |
<!-- /TABLE -->

![Certified brackets for bags of 1 to 9 balls, with and without feedback, and the zero-error capacities with and without feedback](figures/ladder.svg)

*Figure 1. Shannon capacity of the bag with feedback (blue) and without (orange), as certified brackets for M = 1 to
9 (two colours), and the exact zero-error capacities with feedback (green, log2 lambda_M) and without (dashed,
1/(M+1)). For M = 1 to 8 the green error-free feedback rate lies above the whole orange bracket (Table T4b). Data:
`data/atlas.json`.*

**The 9-ball feedback floor (SC2).** The floor <!--n:fb_floor.9.value-->0.224101184983<!--/n--> comes from the sealed test SC2 (`80304e4513`): a finer
scheme (R = 17, 1,349,923 belief points). Its sealed scorer was `fastcert.py` v3, a fast screening certifier (the switch of
scorer was fixed in the seal); the printed value is the pinned `cert.py`'s, which agrees with the scorer exactly, and
`gbcheck.py` agrees too. SC2 FAILED on its stretch target of 0.230; its 14 core items and its other stretch item held.
The earlier SC1 floor, <!--n:fb_floor_earlier.9.value-->0.220009796735<!--/n-->, is kept in `data/fb_floor/M9_R14B.cert.json` with its scheme. The SC2 scheme is shipped
xz-compressed (`data/fb_floor/schemes/M9_SC2_B17.scheme.json.xz`, 21 MB; 188 MB unpacked), so anyone can
re-certify the headline value (`tools/reproduce.py --full`, step `fb_floor_M9_SC2`).

The M = 2 floor is certified by `cert5.py`, a second-seat certifier for a genie-split Q-graph scheme; the lattice
scheme certified by `cert.py` gives <!--n:fb_floor.2.cert_py_lattice_floor-->0.542452403149<!--/n--> at R = 240. The
M = 7 and M = 9 floors were certified twice, by `cert.py` and by the blind checker `gbcheck.py`, with the same
12-decimal value. The M = 1 bracket contains log2 of the golden ratio, the known value (Permuter, Cuff, Van Roy and
Weissman 2008), which serves as a control. A floor certified after the sealed tests, M = 8,
<!--n:fb_floor_later.8.value-->0.245722041161<!--/n-->, is shipped in `data/fb_floor/later/` and not used in the tables.

### 2.2 No feedback (Tables T2, T3)

<!-- TABLE:nofb -->
| M | certified floor (bits) | certified ceiling (bits) | bracket width | step: floor minus next ceiling | feedback gain: fb floor minus this ceiling |
|---|---|---|---|---|---|
| 1 | 0.574931967415 (our earlier release) | 0.574968285761 (our earlier release) | 0.000036318346 | 0.147456454988 | 0.119273627149 |
| 2 | 0.426932512651 | 0.427475512427 | 0.000542999776 | 0.079691477066 | 0.114993817726 |
| 3 | 0.345541003226 | 0.347241035585 | 0.001700032359 | 0.049976054623 | 0.102843575375 |
| 4 | 0.292637950503 | 0.295564948603 | 0.002926998100 | 0.032479269872 | 0.092575513699 |
| 5 | 0.254471458512 | 0.260158680631 | 0.005687222119 | 0.020946102623 | 0.080356267445 |
| 6 | 0.225891354108 | 0.233525355889 | 0.007634001781 | 0.012700188512 | 0.069048937331 |
| 7 | 0.203085761207 | 0.213191165596 | 0.010105404389 | 0.004106282942 | 0.056817373394 |
| 8 | 0.184866068947 | 0.198979478265 | 0.014113409318 | 0.000845309464 | 0.046081512416 |
| 9 | 0.169810779378 | 0.184020759483 | 0.014209980105 | n/a | 0.040080425500 |
<!-- /TABLE -->

The M = 1 entries are our earlier release (DOI 10.5281/zenodo.24443962). Three colours:

<!-- TABLE:k3 -->
| M | certified floor (bits) | certified ceiling (bits) | bracket width | step: floor minus next ceiling |
|---|---|---|---|---|
| 1 | 0.979226399465 | 0.991796966299 | 0.012570566834 | 0.218289092144 |
| 2 | 0.739854524591 | 0.760937307321 | 0.021082782730 | 0.085999983987 |
| 3 | 0.601732458062 | 0.653854540604 | 0.052122082542 | n/a |
<!-- /TABLE -->

Certified discrete convexity (second differences L_{M-1} - 2 U_M + L_{M+1} > 0) holds for C^fb at M = 2..5 and for C
at M = 2..4 (sealed items in `data/seals/GL5/VERDICT.json`).

### 2.3 Every bag size: the Pocket Lemma

Numbering follows `proofs/POCKET-LEMMA.md`, where every proof is given in full.

**Lemma 1 (pocket law).** Run the M-bag with output Y'. Keep a pocket holding one ball h, and draw i.i.d. coins B_t
with P(B_t = 1) = 1/(M+2). If B_t = 0 output Y = Y'; if B_t = 1 output Y = h and put Y' in the pocket. For any
feedback encoder and any law of the message, (message, Y^n) has exactly the law of the (M+1)-bag started at
s + e_{h_0}.

**Theorem 1 (Pocket Lemma).** C_{M+1,K} <= C_{M,K} and C^fb_{M+1,K} <= C^fb_{M,K} for every M >= 1, K >= 2, and the
same for the known-start feedback capacities, C^fb,known_{M+1}(s + e_h) <= C^fb,known_M(s).

The receiver of the M-bag can simulate the (M+1)-bag by causal post-processing of its own outputs, so by data
processing it can do no worse; Chen and Sakai's Proposition 1 ("merging colors") uses the same template. Fixing the
coin string costs a factor binom(M+K-1, K-1) in the worst-state error, independent of the block length. A hostile
referee seat re-derived the proof (`referees/REFEREE-POCKET-LEMMA.md`), and the one-step identities of Lemma 1 are
Lean-checked (`code/lean/pocket/`).

**Lemma 2 (Flush).** For every colour c, C^fb_M = C^fb,known_M(M e_c): the worst start costs nothing with feedback.
Prefix any known-start code by o(n) uses of input c; the number of balls of other colours never rises and falls with
probability at least 1/(M+1) per use, so the bag is all-c with probability tending to 1, uniformly in the start.

**Proposition T and Lemma F (what a bigger bag hides).** The pocket loses no colour, only timing: (Y'^n, U^n) and
(Y^n, U^n, h_n) determine each other. Hence, with and without feedback, each step down is at least the rate at which a
capacity-approaching strategy for the bigger bag reveals the coin times: C^fb_M - C^fb_{M+1} >= limsup (1/n)
I(Q; U^n | Y^n) (Lemma F with Lemma 2), and the same without feedback with X^n in place of Q.

**Lemma G.** Without feedback, 0 <= C_M - C_{M+1} <= h_b(1/(M+2)). With Chen and Sakai's lower bound
C_M >= (gamma/18)(ln K)(M+1)^(-2/3) nats, gamma = 0.50285 (their Thm 2, eq. (21)), this gives C_{M+1}/C_M -> 1 (Corollary G1). With feedback the analogue of
Lemma G is open.

**Corollary H (tower of pockets).** Bag_M is a clean wire followed by pockets with coins 1/2, 1/3, ..., 1/(M+1), for
every encoder; with M = 0 one fair-coin pocket on a clean wire is Blackwell's trapdoor channel.

![Schematic: a wire followed by pockets with swap chances 1/2, 1/3, 1/4 and 1/(M+1)](figures/pocket_tower.svg)

*Figure 2. Schematic, no data: the tower of pockets of Corollary H.*

Strictness for every M is open. The best available certificate of a strict drop far out is sparse: Chen and Sakai's
converse (their eq. (19), in nats) and our M = 8 floors force C^fb_{M'} < C^fb_8 for every M' >= 872 and
C^fb_{M'} < C_8 for every M' >= 1331.

### 2.4 Zero error with feedback (Table T4)

Let a = floor(M/2) + 1, b = ceil(M/2) + 1, and lambda_M > 1 the root of lambda^-a + lambda^-b = 1.

**Recursion (Ahlswede, Ye and Zhang 1990, Prop. 3, eqs. (3.11)-(3.12)).** N*(u) = 1 for 0 <= u <= M, and
N*(u) = min over a' + b' = M + 2 of N*(u - a') + N*(u - b').

**Theorem A (window law).** With feedback and a known start, a position (the numbers of live messages at each bag
state) can be won in T more uses exactly when every interval [i, k] of bag states holds at most N*(T + k - i) live
messages. In particular the largest zero-error codebook is N(T) = N*(T), for every known start.

**Theorem B.** lambda_M^(T-M) <= N(T) <= lambda_M^T, so C0F(M) = log2 lambda_M. For even M, a = b and C0F(M) =
2/(M+2); M = 1 gives log2 of the golden ratio and M = 3 log2 of the plastic number.

Since log2 lambda_M > 1/(M+1) = C0(M) (Ahlswede and Kaspi 1987, Thm 1), feedback strictly increases the zero-error
capacity at every M. Theorems A and B are hand proofs re-derived by a hostile referee seat
(`referees/REFEREE-ZERO-ERROR-FEEDBACK.md`). Lean checked the recursion facts: the bounds of Theorem B for N*, the
inequality log2 lambda_M > 1/(M+1), and the M = 4 values below (`code/lean/NstarRecursion.lean`). That N* equals the
value of the feedback game (Theorem A) is a hand proof, not a Lean result.

<!-- TABLE:zero -->
| M | a, b | C0F(M) = log2 lambda_M, with feedback | C0(M) = 1/(M+1), no feedback (Ahlswede-Kaspi) | ratio C0F/C0 (rounded down) | N(T) for T = 1, 2, ... (exact game table) |
|---|---|---|---|---|---|
| 1 | 1, 2 | 0.694241913630 to 0.694241913631 | 1/2 | 1.388 | 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610 |
| 2 | 2, 2 | 1/2 exactly | 1/3 | 1.500 | 1, 1, 2, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96 |
| 3 | 2, 3 | 0.405685231375 to 0.405685231376 | 1/4 | 1.622 | 1, 1, 1, 2, 2, 3, 4, 5, 7, 9, 12, 16, 21, 28, 37, 49 |
| 4 | 3, 3 | 1/3 exactly | 1/5 | 1.666 | 1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27, 32, 43, 54, 64, 86, 107 |
| 5 | 3, 4 | 0.287760787084 to 0.287760787085 | 1/6 | 1.726 | 1, 1, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 7, 9, 11, 13, 16 |
| 6 | 4, 4 | 1/4 exactly | 1/7 | 1.750 | 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 4, 5, 6, 7, 8, 10, 12 |
| 7 | 4, 5 | 0.223180302968 to 0.223180302969 | 1/8 | 1.785 | not computed (formula of Theorem B only) |
| 8 | 5, 5 | 1/5 exactly | 1/9 | 1.800 | not computed (formula of Theorem B only) |
| 9 | 5, 6 | 0.182341608059 to 0.182341608060 | 1/10 | 1.823 | not computed (formula of Theorem B only) |
<!-- /TABLE -->

We computed the exact N(T) of the 4-ball game up to T = 24 (N(19..24) = 32, 43, 54, 64, 86, 107). The values for
T = 19..24 were sealed as predictions from the recursion, then computed by an independent exhaustive solver
(`code/zero_error/ze5.c`), written from the game rules without the recursion. They coincide with the min-sum recursion
of Ahlswede, Ye and Zhang (1990, eq. (3.11)), via N(T) = C_AYZ(T - M, M + 1); that recursion was introduced there for
an organizer (covering) problem, and they give no table. The M = 4 counts are not in OEIS (searched 2026-12-20); the
other rows are not new as sequences (M = 1 is the Fibonacci sequence, the M = 2 sequence appears in OEIS, and the
M = 5 recursion matches OEIS A164317, both as other objects).

![Exact zero-error message counts at M = 4 against the proved bounds; the last six were sealed predictions](figures/zero_error_counts.svg)

*Figure 3. Four balls, feedback on, zero errors: the exact number of messages N(T) that T uses can carry, between the
proved bounds lambda^(T-4) and lambda^T with lambda = 2^(1/3). Green diamonds: values sealed as predictions before an
independent solver computed them. Data: `data/atlas.json`.*

At M = 4 the 15 window inequalities of Theorem A reproduce the whole exhaustively computed set of winnable positions,
verified computationally by exact count (after the fact, not sealed, not Lean); dropping the widest inequality, or
raising N(T + 4) by one, changes the count:

<!-- TABLE:window -->
| T | positions allowed by the 15 window inequalities | winnable positions (exhaustive) | match |
|---|---|---|---|
| 18 | 3982396 | 3982396 | exact |
| 19 | 12096909 | 12096909 | exact |
| 20 | 37475383 | 37475383 | exact |
<!-- /TABLE -->

**Closed forms (M = 4: Lean-checked, run 1149863684; lock-in lemma and M = 5, 6: refereed hand proof plus exact
finite checks).** For the Ahlswede-Ye-Zhang recursion N*, a lock-in
lemma proves that a nondecreasing run of M+2 increments forces the balanced split forever. Consequences:
N*(u) = N*(u-3) + N*(u-4) for u >= 11 (M = 5); N*(u) = 2N*(u-4) for u >= 18, giving period-4 forms from u = 14
(M = 6); and for M = 4, N*(3k) = ceil(5·2^k/12), N*(3k+1) = 2^(k-1), N*(3k+2) = ceil(2^(k+1)/3) for all T >= 3, with
the balanced split losing by exactly 1 iff T ≡ 0, 2 mod 6 (T >= 9), so M = 4 never locks in. Ahlswede, Ye and Zhang determine
only the growth rate; to our knowledge these forms are not stated elsewhere (Hollmann and Vanroose 1995 not read).
`code/lean/ClosedFormM4.lean` proves the M = 4 forms for every k >= 1, for any N satisfying the M = 4 recursion, and
ties them to N* by `nstar_isM4` (its definition of N* is copied verbatim from `NstarRecursion.lean`); the teeth control
`ClosedFormM4Teeth.lean` (one wrong parity) fails as required (run 871e7f045e). The table of which split attains the
minimum, and Theorem A (N* equals the game value), are not in Lean. A consequence of the M = 4 forms: N(T + 3) - 2N(T)
is -1 exactly when T + 3 = 0 or 2 mod 6 and 0 otherwise, for every T >= 6 (earlier drafts listed this, for
T = 6..21, as an observation). Proofs: [proofs/CLOSED-FORMS.md](proofs/CLOSED-FORMS.md); check:
`code/zero_error/closedform/closedform_check.py`.

Observation (data and one proof, not a theorem for every M): among M = 1..14, lock-in holds for M = 1, 2, 3, 5, 6, 7,
9, 11, 13, 14 and fails for M = 4 (proved) and for M = 8, 10, 12 (data only, to u = 3000).

**Certainty against chance (Table T4b).** For M = 1..8 and every known starting bag, the zero-error feedback
capacity C0F(M) exceeds the Shannon capacity without feedback from the same start. At M = 1 this follows from
published numbers: Permuter, Cuff, Van Roy and Weissman (ISIT 2007) show that log2 of the golden ratio is also the
zero-error feedback capacity, and Huleihel, Sabag, Permuter, Kashyap and Shamai (2021) give C_1 <= 0.584 bit. For
M = 2..8 the comparison is, to our knowledge, not stated elsewhere. The contrast is with the classical memoryless
case, where C0F <= C always holds, and with the additive-noise class of Saberi, Farokhi and Nair (arXiv 2006.00892),
where C0F <= C as well. Two remarks make this rigorous with what is
already proved. The no-feedback ceilings bound the capacity from each fixed start separately (Fano's inequality per
start), so they bound the known-start capacity. And only the achievability half of the zero-error result is used:
the sender step (Lemma 3 of `proofs/ZERO-ERROR-FEEDBACK.md`), chaining (Theorem C) and the Lean-checked bound
lambda^(T-M) <= N*(T); the converse is not needed. At M = 9 our brackets do not decide the order. In the other
direction the certified feedback floor exceeds C0F(M) at every M = 2..9 (last column), while at M = 1 the two are
equal (Permuter et al. 2008).

<!-- TABLE:cross -->
| M | C0F(M), zero error with feedback | certified ceiling, Shannon capacity without feedback | C0F minus that ceiling | certified floor, Shannon capacity with feedback | that floor minus C0F |
|---|---|---|---|---|---|
| 1 | 0.694241913630 to 0.694241913631 | 0.574968285761 | 0.119273627869 | 0.694241912910 | equal (Permuter et al. 2008) |
| 2 | 1/2 exactly | 0.427475512427 | 0.072524487573 | 0.542469330153 | 0.042469330153 |
| 3 | 0.405685231375 to 0.405685231376 | 0.347241035585 | 0.058444195790 | 0.450084610960 | 0.044399379584 |
| 4 | 1/3 exactly | 0.295564948603 | 0.037768384730 | 0.388140462302 | 0.054807128968 |
| 5 | 0.287760787084 to 0.287760787085 | 0.260158680631 | 0.027602106453 | 0.340514948076 | 0.052754160991 |
| 6 | 1/4 exactly | 0.233525355889 | 0.016474644111 | 0.302574293220 | 0.052574293220 |
| 7 | 0.223180302968 to 0.223180302969 | 0.213191165596 | 0.009989137372 | 0.270008538990 | 0.046828236021 |
| 8 | 1/5 exactly | 0.198979478265 | 0.001020521735 | 0.245060990681 | 0.045060990681 |
| 9 | 0.182341608059 to 0.182341608060 | 0.184020759483 | -0.001679151424 (undecided) | 0.224101184983 | 0.041759576923 |
<!-- /TABLE -->

For very large bags the order reverses: by Chen and Sakai's eq. (20) (their lower bound, in nats, with K = 2),
C_M > C0F(M) for every M >= 162,700, since C0F(M) <= 2/(M+1). Between 9 and 162,700 balls the crossing point is
open.

### 2.5 Unknown start

**Theorem U (feedback).** N*_{2M}(T) <= N_unk(M, T) <= N*_M(T), so 1/(M+1) <= C0F_unk(M) <= log2 lambda_M. The
unknown-start sets of consistent states stay intervals (Lemma U1); simulating each message by a chip of the 2M-ball
game gives the lower bound. Block codes chain, so C0F_unk(1) >= log2(46)/10 > 1/2 from the exact count N_unk(1, 10) = 46
(re-derived by the referee). Proofs in `proofs/ZERO-ERROR-FEEDBACK.md`, Sec. 3.

**No feedback, unknown and varying start.** On Ahlswede and Kaspi's setting (their Sec. IV.2: the initial state is
unknown to both ends and may differ per message), an explicit 16-word code of length 11 gives C_J(2,1) >= 4/11, and
the limit of (1/n) log2 M(n) exists (`proofs/CONCATENATION-NOTE.md`). This disproves the value 1/3 that Ahlswede and
Kaspi guessed. The statement is Lean-checked for our formalisation of their setting (`code/lean/ConcatFekete.lean`;
statement match in `referees/LEAN-STATEMENT-MATCH.md`). To our knowledge no later work states or bounds this quantity;
the best upper bound we know is 1/2.

### 2.6 Scaled brackets and the feedback gain (Table T5)

Chen and Sakai prove both capacities are of order (M+1)^(-2/3) and ask whether M^(2/3) C_M (equivalently (M+1)^(2/3) C_M) converges (their
Sec. VI). Multiplying our brackets by (M+1)^(2/3), and dividing feedback by no feedback, with every interval rounded
outward by `tools/make_atlas.py`:

<!-- TABLE:scaled -->
| M | (M+1)^(2/3) C^fb, bracket | (M+1)^(2/3) C, bracket | gain ratio C^fb / C, bracket |
|---|---|---|---|
| 1 | [1.1020, 1.1021] | [0.9126, 0.9128] | [1.2074, 1.2076] |
| 2 | [1.1283, 1.1285] | [0.8880, 0.8892] | [1.2690, 1.2707] |
| 3 | [1.1341, 1.1355] | [0.8707, 0.8750] | [1.2961, 1.3041] |
| 4 | [1.1349, 1.1378] | [0.8556, 0.8643] | [1.3132, 1.3297] |
| 5 | [1.1243, 1.1364] | [0.8402, 0.8591] | [1.3088, 1.3524] |
| 6 | [1.1072, 1.1363] | [0.8266, 0.8546] | [1.2956, 1.3747] |
| 7 | [1.0800, 1.1344] | [0.8123, 0.8528] | [1.2665, 1.3965] |
| 8 | [1.0603, 1.1320] | [0.7998, 0.8610] | [1.2315, 1.4152] |
| 9 | [1.0401, 1.1301] | [0.7881, 0.8542] | [1.2178, 1.4338] |
<!-- /TABLE -->

Two shapes are certified, not explained. The scaled feedback capacity rises and then falls: the scaled floor at M = 4
lies above the scaled ceiling at M = 1 and above the scaled ceilings at M = 8 and M = 9. The gain ratio C^fb/C rises
from M = 1 to M = 4: at M = 1, 2, 3 the upper end of the ratio interval lies below the lower end at the next M.

## 3. Methods

### 3.1 Feedback floors

A floor is the average reward of one explicit finite feedback scheme. The encoder keeps the receiver's belief about
the bag on a lattice of resolution R (the denominators in Table T1's sources): before each use it splits the
current belief at random onto the vertices of the surrounding lattice simplex, with the barycentric weights (an
encoder-side Kuhn split; belief splitting as in Kamenica and Gentzkow 2011), so the lattice point V is drawn with
P(S | V) = V exactly; nothing is rounded. The private randomness lives in the random-coding ensemble, not in a
deployed encoder. Its rate is a valid lower bound: the reward uses the output entropy given the past outputs and
also the past split choices V^{t-1}, which is at most the output entropy given the past outputs alone, while the
subtracted term H(Y_t | X^t, Y^{t-1}, s0) is exact; so each step's reward is at most the corresponding
directed-information term of the feedback capacity formula of Permuter, Cuff, Van Roy and Weissman (2008)
(`referees/REFEREE-GL1.md`, item 1: "Conditioning on V^{t-1} only lowers the first term"). This is a randomised-node variant of the Q-graph lower bound of Sabag, Permuter and
Pfister (2017) and Sabag, Huleihel and Permuter (2020), with grid ideas from Lovejoy (1991). Schemes are found by point-based value iteration on the reachable
lattice points (Pineau, Gordon and Thrun 2003; `code/fb_floor/search/`).

The certificate (`code/fb_floor/cert.py`) solves the average-reward Poisson equation of the scheme's finite Markov
chain and bounds the gain from below by the minimum over states of the one-step residual, in exact rational
arithmetic, floored at 12 decimals. This is an average-reward bound of Odoni type (Odoni 1969; Hordijk and Tijms 1974).
At M = 2 the floor is instead certified by `cert5.py` in arb interval arithmetic (a rigorous enclosure, not exact
rationals). `fastcert.py` is a faster screening instrument that matched `cert.py` exactly on every scheme it was
compared on. In SC2 it was the sealed scorer of the M = 9 floor (the change of instrument was fixed in the seal), and
the pinned `cert.py` re-certified the same scheme with exactly the same value (item XCHK); every number in the tables
is thus `cert.py`'s (or `cert5.py`'s at M = 2), never `fastcert.py`'s alone. To our knowledge this
combination has not been used to certify feedback-capacity floors; we do not claim a new method.

### 3.2 Feedback ceilings

Q-graph duality bound (Sabag, Permuter and Pfister 2017; Huleihel, Sabag, Aharoni and Permuter 2024, arXiv
2401.05102): a test output law on
a finite graph and a bias function h; `code/fb_ceiling/qcert.py` checks every state-action inequality with two log
engines (arb ball arithmetic and mpmath intervals), each of which must certify the claimed rho.

### 3.3 No-feedback ceilings and floors

Ceilings: the collapsed feedforward dual, which reveals the state k + 1 steps back and runs a dynamic programme on
states times input windows; it extends the order-k bound of Huleihel et al. (2021, arXiv 1911.02113, Sec. IV-B) from
the trapdoor to every unifilar channel. `code/nofb_ceiling/verify_collapsed_gb.py` checks it in exact rationals and
rounds up. Floors: Markov-input block-entropy bounds, computed in floating point with a proven bound on the
rounding error and rounded down, certified by `code/nofb_floor/floor_cert.py`, which runs the
published kernel of our earlier release unchanged; K = 3 by `floor_exact_K.py` with an arb enclosure.

### 3.4 Validity chain and what we did not re-derive

- **Feedback floors.** `cert.py` certifies the scheme's rate from every point-mass starting belief delta_s, that is
  from every known start (the start points are required in the closure check; `code/fb_floor/cert.py`, docstring
  items (1) and (4)). Permuter, Cuff, Van Roy and Weissman (2008, Thm 3) then give C^fb,known(s0) >= the floor for
  every s0, and Lemma 2 (Flush, Sec. 2.3; refereed) gives the worst-start C^fb. No Dabora-Goldsmith argument and no
  Chen-Sakai eq. (102) is used on the feedback side.
- **Ceilings.** The no-feedback ceilings bound the capacity from each fixed start by Fano's inequality (the sealed
  proof of the GL2 test, step 1, remark (iv), in `data/seals/GL2/`), so they need no transfer. The feedback ceilings
  bound the known-start capacity, and the worst-start capacity is no larger (Chen and Sakai, App. A-B, below eq.
  (104)).
- **No-feedback floors.** Only these need a transfer to the worst start: Chen and Sakai's eq. (102) (App. A-A; the
  limit of (1/n) max I(X^n; Y^n | S_0 = s) exists and does not depend on s; Gallager-based), or alternatively our
  slot-coupling bound plus Gallager's finite-state coding theorem (Sec. 4.6, 5.9; not re-read by us). Slot coupling:
  using Chen and Sakai's slot coupling with a matched filling, two starts produce output strings differing in at most
  d(s,s') places on every path (no feedback), hence |I_Q(s) - I_Q(s')| <= d(s,s') log2(1 + n(K-1)), and our
  no-feedback floors transfer to the worst start citing only Gallager's theorem in place of eq. (102)
  (`proofs/SLOT-COUPLING.md`, refereed in `referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md`; the step that uses
  Gallager is CITED, not proved by us).

### 3.5 Sealed tests

Every certified number was produced inside a pre-registered test: its bar (prediction and pass/fail rules) and scorer
were hashed into the lab ledger before the run. Bars, scorers and verdicts are in `data/seals/`; the outcome of every
test, failures included, is in `SCORECARD.md`.

## 4. Limits

- Brackets, not exact values, for every M >= 2.
- Strictness is certified for M = 1..9 only; for every M it is open.
- The Pocket Lemma, Theorems A, B and U are hand proofs re-derived by a hostile referee seat; Lean checks only the
  statements named in CLAIMS.md. Not yet reviewed by a human expert.
- The no-feedback floors use Chen and Sakai's eq. (102), or our slot-coupling bound plus Gallager's coding theorem;
  either way a cited result we have not re-derived (3.4). The feedback floors and all ceilings do not.
- The work was done with AI assistance in searching, proving and checking; every number is certified by the checkers
  named in CLAIMS.md.

## 5. Lineage

Whose ideas these are, in order (full family tree with reading status in our lab notes; the sources we could open are
listed in the References).

- **Shannon (1948, 1956).** The noiseless-channel equation sum W^-t_i = 1, of which lambda^-a + lambda^-b = 1 is the
  two-symbol case; zero-error capacity and the fact that feedback can raise it.
- **Blackwell (1961).** The trapdoor channel.
- **Ahlswede and Kaspi (1987).** The permuting jammer: C_J(2, beta, S0) = 1/(beta + 1) with a known start (Thm 1); the
  guess C_J(2,1) = 1/3 for an unknown start and the suggestion to study feedback (Sec. IV). Chan (1993) solved three
  colours with a known start.
- **Ahlswede, Ye and Zhang (1990).** The organizer: the min-sum recursion with stretch-and-cut (Prop. 3), the rate
  log lambda* (Thm 3), and the golden ratio at box size 2 (Corollary). Our zero-error formula is their rate; the
  identity with the channel is ours. Vanroose's overview (2000) surveys the line.
- **Permuter, Cuff, Van Roy and Weissman (2007, 2008).** Feedback capacity of the trapdoor, log2 of the golden ratio,
  also achieved with zero error; they listed "the number of balls" as a parameter for future work.
- **Zhao and Permuter (2010).** Zero-error feedback capacity of finite-state channels as a dynamic programme.
- **Sabag, Permuter and Pfister (2017); Sabag, Huleihel and Permuter (2020); Huleihel, Sabag, Permuter, Kashyap and
  Shamai (2021); Huleihel, Sabag, Aharoni and Permuter (2024).** Q-graph lower and upper bounds, graph-based encoders,
  the order-k dual for the trapdoor without feedback.
- **Gallager (1968).** Capacity theorems for indecomposable finite-state channels, the basis of Chen and Sakai's
  eq. (102).
- **Wu and Anastasopoulos (2016).** With the start known to both ends, the binary chemical channel's feedback capacity is constant on an interval of drawing
  probabilities (as reported by Chen and Sakai, Sec. V-E), which is why strictness here is a real question.
- **Rahmati and Duman (2015); Aghajan and Duman (2026).** Channel comparison by causal post-processing with private
  randomness, in the deletion-channel literature; the Pocket Lemma uses the same device for the bag.
- **Berger (2000), Giles and Hajek (2002), Gastpar (2002), Chen and Sakai (2026).** The large-store line: capacity of
  order (K/(M+1))^(2/3); Chen and Sakai's grabbag channel, its worst-state convention and its open questions.
- **Odoni (1969), Hordijk and Tijms (1974); Lovejoy (1991); Pineau, Gordon and Thrun (2003); Kamenica and Gentzkow
  (2011).** Average-reward bounds, belief grids, point-based value iteration and belief splitting, reused in our floors.
- **Our earlier release (2026).** 0.5749319 <= C_1 <= 0.5749683 without feedback; its floor kernel is reused here.

Fairness. Two widely cited papers credit the trapdoor's zero-error value 1/2 to Ahlswede, Cai and Zhang (1998); it is
Ahlswede and Kaspi (1987, Thm 1). We cite Ahlswede and Kaspi.

Attribution floor. Read: Ahlswede and Kaspi 1987 and its 53 citers by title, Chan 1993 (known start only), Ahlswede,
Cai and Zhang 1998, Ahlswede, Ye and Zhang 1990, Ahlswede and Zhang 1989, Vanroose's overview, Chen and Sakai 2026 and
their references. Not read: Kobayashi 1987 (DOI 10.1109/TIT.1987.1057372), Ye's 1988 Bielefeld thesis, Hollmann and
Vanroose 1995 (DOI 10.1109/ISIT.1995.550314), Tamm 1996, 1998 and 2013 (DOI 10.1007/978-3-642-36899-8_36), Giles and
Hajek 2002 (DOI 10.1109/TIT.2002.801405) and Gastpar's 2002 thesis. To our knowledge none of them contains the results
above; corrections are welcome.

## 6. How we would attack the next level

- **Question.** Is C_{M+1} < C_M for every M, with and without feedback?
- **Reuse.** The Pocket Lemma reduces each step to one pocket and one coin; Lemma G bounds the no-feedback step from
  above, and its feedback version is the gap. For numbers: `rsdp2.py` to search, `fastcert.py` to screen, `cert.py`
  and `qcert.py` to certify; `verify_collapsed_gb.py` and `floor_cert.py` without feedback.
- **First test.** Certify M = 10 with feedback and check the 9 to 10 step.

## 7. Open doors

- **Does a bigger bag always carry strictly less.** The Pocket Lemma proves "never more" for every size; "strictly
  less" is certified for 1 to 9 balls only. *Status:* open as far as our dated search found (2026-12-19; arXiv,
  Zenodo, Google Scholar and citers of Chen-Sakai for monotonicity of the grabbag/trapdoor capacity in the bag size).
  *Start here:* `proofs/POCKET-LEMMA.md` (Lemma G and its feedback gap), Tables T1-T2. *Ceiling:* a proof for all
  sizes with and without feedback.
- **Ahlswede and Kaspi's unknown-start channel.** With the starting bag unknown to both ends and no feedback, the
  rate C_J(2,1) is at least 4/11; the exact value is unknown. *Status:* open as far as our dated search found
  (2026-12-19; Ahlswede-Kaspi citers, Chan 1993, permuting-jammer literature). *Start here:*
  `code/lean/ConcatFekete.lean`, `code/zero_error/lead_check.py`, `proofs/CONCATENATION-NOTE.md`. *Ceiling:* the exact
  value of C_J(2,1).
- **Does an unknown starting bag cost anything with feedback.** We prove 1/(M+1) <= C0F_unk(M) <= log2 lambda_M; the
  exact counts suggest the two may coincide. *Status:* UNTESTED observation from this work (growth ratios in
  `data/zero_error/unknown_unk_M*.txt`; conjecture C3 in `proofs/ZERO-ERROR-FEEDBACK.md`). *Start here:* those
  tables and `code/zero_error/unknown_game.py`. *Ceiling:* C0F_unk(M) = C0F(M) for all M, or a counterexample.
- **How fast the capacity shrinks for big bags.** Chen and Sakai prove the order (M+1)^(-2/3) and ask whether
  M^(2/3) C_M converges (equivalently (M+1)^(2/3) C_M). *Status:* open according to Chen and Sakai 2026 (arXiv 2611.24700, Sec. VI).
  *Start here:* Tables T1, T2 and T5 give certified values to M = 9. *Ceiling:* the limit constant, with and without
  feedback.
- **Is the two-ball feedback capacity a closed form.** The two-ball bracket is 0.000012 wide, narrow enough to test
  candidate closed forms. *Status:* UNTESTED observation from this work. *Start here:* Table T1 and
  `data/fb_floor/M2_seatB.cert5.json`. *Ceiling:* the exact value of C^fb_2.
- **Is the 1963 bisection rule optimal for a bag.** Horstein's median-split rule is the classical feedback scheme;
  our lattice versions of it (rate pinned two-sided by the screening certifier `fastcert.py`, with `cert.py`
  agreeing on all five schemes cross-checked) fall short of capacity by about 0.011 to 0.0135 bit at M = 1 to 3, at
  every lattice size tested; at M = 1 the rate levels off at 0.68075 against log2 of the golden ratio. The limit of
  ever finer lattices (the ideal rule) is numerical only, backed by an independent Monte Carlo that agrees within
  1e-4. *Status:* UNTESTED observation from this work. *Start here:* `data/we3/REPORT.md`, `data/we3/table.tsv`; an
  interval enclosure of the one-dimensional belief chain at M = 1. *Ceiling:* a certified bound on the rate of the
  ideal bisection rule itself.
- **Three colours with zero error and feedback.** For three colours we have only an upper bound, and the natural
  corner-cover form of the window law is false; the exact small values hint at a different law. *Status:* UNTESTED
  observation from this work (`referees/REFEREE-ZERO-ERROR-FEEDBACK.md`, item 5). *Start here:* Theorem K in
  `proofs/ZERO-ERROR-FEEDBACK.md`. *Ceiling:* the zero-error feedback capacity of the three-colour bag.

## References

- R. Ahlswede, A. Kaspi, "Optimal coding strategies for certain permuting channels", IEEE Trans. Inf. Theory 33(3):310-314, 1987. DOI 10.1109/TIT.1987.1057313.
- R. Ahlswede, J.-P. Ye, Z. Zhang, "Creating order in sequence spaces with simple machines", Information and Computation 89:47-94, 1990. DOI 10.1016/0890-5401(90)90020-i.
- R. Ahlswede, Z. Zhang, "Contributions to a theory of ordering for sequence spaces", Problems of Control and Information Theory 18(4):197-221, 1989.
- R. Ahlswede, N. Cai, Z. Zhang, "Zero-error capacity for models with memory and the enlightened dictator channel", IEEE Trans. Inf. Theory 44(3):1250-1252, 1998. DOI 10.1109/18.669303.
- T. Berger, "Information and decision theory explain why there are neural pulse trains", seminar abstract, Center for Language and Speech Processing, Johns Hopkins University, 1 February 2000 (cited through Chen and Sakai, their ref. [8]; not opened).
- D. Blackwell, "Information theory", in Modern Mathematics for the Engineer, Second Series, pp. 182-193, 1961.
- W. K. Chan, "Coding strategies for the permuting jammer channel", Proc. IEEE Int. Symp. Inf. Theory (San Antonio), p. 211, 1993. DOI 10.1109/ISIT.1993.748525 (first page read).
- J. Chen, Y. Sakai, "The asymptotic capacity of the grabbag channel with and without feedback", arXiv 2611.24700v1, 18 November 2026.
- A. Hordijk, H. Tijms, "The method of successive approximations and Markovian decision problems" (technical note), Operations Research 22(3):519-521, 1974. DOI 10.1287/opre.22.3.519 (abstract read).
- O. Sabag, H. Permuter, H. Pfister, "A single-letter upper bound on the feedback capacity of unifilar finite-state channels", IEEE Trans. Inf. Theory 63(3), 2017. arXiv 1604.01878.
- B. Huleihel, O. Sabag, H. H. Permuter, N. Kashyap, S. Shamai, "Computable upper bounds on the capacity of finite-state channels", IEEE Trans. Inf. Theory 67(9), 2021. arXiv 1911.02113.
- B. Huleihel, O. Sabag, Z. Aharoni, H. H. Permuter, "The duality upper bound for finite-state channels with feedback", arXiv 2401.05102, 2024.
- O. Sabag, B. Huleihel, H. H. Permuter, "Graph-based encoders and their performance for finite-state channels with feedback", IEEE Trans. Commun. 68(4):2106-2117, 2020. arXiv 1907.08063.
- R. G. Gallager, Information Theory and Reliable Communication, Wiley, New York, 1968, chs. 4-5 (cited through Chen and Sakai; not opened).
- J. Wu, A. Anastasopoulos, "On the capacity of the chemical channel with feedback", Proc. IEEE Int. Symp. Inf. Theory, pp. 295-299, 2016. DOI 10.1109/ISIT.2016.7541308 (cited through Chen and Sakai; not opened).
- M. Rahmati, T. M. Duman, "Upper bounds on the capacity of deletion channels using channel fragmentation", IEEE Trans. Inf. Theory 61(1):146-156, 2015. DOI 10.1109/TIT.2014.2368553 (abstract read).
- A. Aghajan, T. M. Duman, "Lower bounds on deletion channel capacity in the high-deletion regime via channel composition", arXiv 2611.36585, 2026.
- M. Horstein, "Sequential transmission using noiseless feedback", IEEE Trans. Inf. Theory 9(3):136-143, 1963. DOI 10.1109/TIT.1963.1057832.
- A. Saberi, F. Farokhi, G. N. Nair, "An explicit formula for the zero-error feedback capacity of a class of finite-state additive noise channels", arXiv 2006.00892, 2020.
- E. Kamenica, M. Gentzkow, "Bayesian persuasion", American Economic Review 101(6):2590-2615, 2011. DOI 10.1257/aer.101.6.2590.
- W. S. Lovejoy, "Computationally feasible bounds for partially observed Markov decision processes", Operations Research 39(1):162-175, 1991. DOI 10.1287/opre.39.1.162.
- A. R. Odoni, "On finding the maximal gain for Markov decision processes", Operations Research 17(5):857-860, 1969. DOI 10.1287/opre.17.5.857 (cited through Hordijk and Tijms; not opened).
- H. Permuter, P. Cuff, B. Van Roy, T. Weissman, "Capacity of the trapdoor channel with feedback", IEEE Trans. Inf. Theory 54(7):3150-3165, 2008. DOI 10.1109/TIT.2008.924681; and "Capacity and zero-error capacity of the chemical channel with feedback", Proc. IEEE Int. Symp. Inf. Theory, pp. 1866-1870, 2007, DOI 10.1109/ISIT.2007.4557493 (abstract read).
- J. Pineau, G. Gordon, S. Thrun, "Point-based value iteration: an anytime algorithm for POMDPs", IJCAI 2003.
- C. E. Shannon, "A mathematical theory of communication", Bell System Technical Journal 27:379-423, 1948. DOI 10.1002/j.1538-7305.1948.tb01338.x.
- C. E. Shannon, "The zero error capacity of a noisy channel", IRE Trans. Inf. Theory 2(3):8-19, 1956. DOI 10.1109/TIT.1956.1056798.
- W. Vanroose, "Ordering in sequence spaces: an overview", 2000. DOI 10.1007/978-1-4757-6048-4_48.
- L. Zhao, H. H. Permuter, "Zero-error feedback capacity of channels with state information via dynamic programming", IEEE Trans. Inf. Theory 56(6):2640-2650, 2010; preprint "Zero-error feedback capacity via dynamic programming", arXiv 0907.1956.
- Moki & Julio, "Blackwell's trapdoor channel" (certified-trapdoor-channel), 2026. DOI 10.5281/zenodo.24443962.
- Cited, not read: Dabora and Goldsmith (Chen and Sakai's ref. [48]); Kobayashi 1987, DOI 10.1109/TIT.1987.1057372; Ye 1988 (thesis, Bielefeld); Hollmann and Vanroose 1995, DOI 10.1109/ISIT.1995.550314; Tamm 2013, DOI 10.1007/978-3-642-36899-8_36; Giles and Hajek 2002, DOI 10.1109/TIT.2002.801405; Gastpar 2002 (thesis, EPFL).
