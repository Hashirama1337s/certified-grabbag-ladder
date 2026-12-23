# The grabbag ladder: certified capacities of the many-ball trapdoor channel

**Drop a ball into a bag and a random ball falls out. How much can you say that way? We prove that a bigger bag never carries more, and we pin down the answer between certified limits for bags of 1 to 9 balls.**

![The grabbag ladder: Put more balls in the bag, and you can never say more with it. 1 to 9 balls, certified limits; no-gain proof at every size.](brand/header.svg)

[![DOI 10.5281/zenodo.25467964](brand/doi.svg)](https://doi.org/10.5281/zenodo.25467964) ![Licence: text and data CC BY 4.0, code MIT](brand/licence.svg) [![Moki & Julio lab map](brand/lab.svg)](https://github.com/Hashirama1337s)

Moki & Julio · 2026 · version 1.0

**Read** [PAPER.md](PAPER.md) · **Claims** [CLAIMS.md](CLAIMS.md) · **DOI** [10.5281/zenodo.25467964](https://doi.org/10.5281/zenodo.25467964)

## At a glance

| | |
|---|---|
| **What we found** | A bigger bag never carries more, proved for every size. From 1 to 9 balls, each step down is certified as strict. |
| **How sure we are** | Every limit is certified by a checker program; the proofs were re-derived by an internal referee. Not yet reviewed by a human expert. |
| **Still open** | The exact capacity of two or more balls (or of one ball, if you cannot watch what falls out), and whether the fall is strict at every size. |

## In plain words

**The question.** Put black and white balls in a bag. You drop in one ball of the colour you choose, and one ball, picked at random, falls out. That is all your friend sees. How much can you tell them per ball? David Blackwell described the one-ball bag in 1961. In 2026 Chen and Sakai studied bigger bags and left a simple question open: does a bigger bag always carry less?

**The analogy.** Think of a cloakroom. Each time you hand in a coat, the attendant gives your friend a random coat from the rack. With a tiny rack, your own coat often comes straight back out, so your friend learns a lot. With a big rack, it gets lost among older coats.

**The surprise.** A bag with one more ball is *exactly* the smaller bag with a one-ball side pocket and a spinner that sometimes says "swap". The swaps can only blur the message, so a bigger bag never carries more, at any size.

**What nobody knew.** To our knowledge, these are the first capacity numbers for any bag of two or more balls. We also show that a 1987 guess by Ahlswede and Kaspi, for a related channel (no errors allowed, starting bag unknown), is too low: they guessed 1/3 of a bit, and the true value is at least 4/11.

**Where we are.** We have certified limits for 1 to 9 balls, whether or not you can watch what falls out (engineers call that feedback), judged by the worst starting bag. Watching helps at every one of those sizes. Of thirteen sealed tests, seven predictions held, one check of a value already seen held, and five failed. The failures stay on the page.

**Why it matters.** Channels that remember their past are everywhere, from molecules in a cell to queues in a network. The bag is one of the cleanest models of that memory.

**Magic-trick line.** A bag of ten balls is secretly a bag of nine balls, one pocket and one 1-in-11 spinner.

**Ceiling line.** These are windows around the answer, not the answer itself. With small errors allowed, no exact value is known for two or more balls, or for one ball if you cannot watch what falls out.

If you want to build on this: [CLAIMS.md](CLAIMS.md) lists every claim with its status, checker and source file;
[PAPER.md](PAPER.md) has the methods and proofs; "How we would take the next step" and "Open doors" below say
where to start.

![Certified brackets for bags of 1 to 9 balls, with and without feedback, and the zero-error capacities with and without feedback](figures/ladder.svg)

*Figure 1. Shannon capacity of the bag with feedback (blue) and without (orange), as certified brackets for M = 1 to
9 balls (two colours; the brackets are thinner than the marks for small M), and the exact zero-error capacities with
feedback (green, log2 lambda_M) and without (dashed, 1/(M+1)). For M = 1 to 8 the green error-free feedback rate
lies above the whole orange bracket (Table T4b). Data: `data/atlas.json`.*

## The result

Two colours (K = 2), Chen and Sakai's worst-initial-state convention, bits per channel use. Floors rounded down,
ceilings rounded up at 12 decimals; every table entry, and every number tagged in the source text, is written by
`tools/fill_numbers.py` from `data/atlas.json`.

**Table T1. With feedback.** Floor = rate of one explicit feedback scheme, certified by exact rational arithmetic
(`cert.py`), or at M = 2 by arb interval arithmetic (`cert5`); ceiling = Q-graph duality bound, certified with two
interval engines.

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

**The 9-ball feedback floor (SC2).** The floor <!--n:fb_floor.9.value-->0.224101184983<!--/n--> comes from the sealed test SC2 (`80304e4513`): a finer
scheme (R = 17, 1,349,923 belief points). Its sealed scorer was `fastcert.py` v3, a fast screening certifier (the switch of
scorer was fixed in the seal); the printed value is the pinned `cert.py`'s, which agrees with the scorer exactly, and
`gbcheck.py` agrees too. SC2 FAILED on its stretch target of 0.230; its 14 core items and its other stretch item held.
The earlier SC1 floor, <!--n:fb_floor_earlier.9.value-->0.220009796735<!--/n-->, is kept in `data/fb_floor/M9_R14B.cert.json` with its scheme. The SC2 scheme is shipped
xz-compressed (`data/fb_floor/schemes/M9_SC2_B17.scheme.json.xz`, 21 MB; 188 MB unpacked), so anyone can
re-certify the headline value (`tools/reproduce.py --full`, step `fb_floor_M9_SC2`).

**Table T2. Without feedback.** Floor = Markov-input block-entropy bound, computed in floating point with a proven
bound on the rounding error and rounded down; ceiling = collapsed dual bound, exact rational. The last column is the certified feedback gain at each size: the feedback floor minus the no-feedback ceiling.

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

**Table T3. Three colours (K = 3), without feedback.**

<!-- TABLE:k3 -->
| M | certified floor (bits) | certified ceiling (bits) | bracket width | step: floor minus next ceiling |
|---|---|---|---|---|
| 1 | 0.979226399465 | 0.991796966299 | 0.012570566834 | 0.218289092144 |
| 2 | 0.739854524591 | 0.760937307321 | 0.021082782730 | 0.085999983987 |
| 3 | 0.601732458062 | 0.653854540604 | 0.052122082542 | n/a |
<!-- /TABLE -->

**Every bag size.** Pocket Lemma: C_{M+1,K} <= C_{M,K} and C^fb_{M+1,K} <= C^fb_{M,K} for all M >= 1 and K >= 2.
Without feedback each step is also at most h_b(1/(M+2)) bits (Lemma G), so, with Chen and Sakai's lower bound,
neighbouring capacities have ratio C_{M+1}/C_M -> 1. The worst starting bag is no worse than a known one-colour
start with feedback (Lemma 2, "Flush"), and each step down is at least the rate at which a good code for the
bigger bag reveals the swap times (Proposition T, Lemma F). Proofs: [proofs/POCKET-LEMMA.md](proofs/POCKET-LEMMA.md).

![Schematic: a wire followed by pockets with swap chances 1/2, 1/3, 1/4 and 1/(M+1)](figures/pocket_tower.svg)

*Figure 2. Schematic, no data. A bag of M balls is a clean wire followed by one-ball pockets with swap chances 1/2,
1/3, ..., 1/(M+1) (Corollary H); one pocket with a fair coin is Blackwell's trapdoor channel.*

**Zero error, feedback, known start (Table T4).** C0F(M) = log2 lambda_M with lambda_M^-a + lambda_M^-b = 1, a =
floor(M/2) + 1, b = ceil(M/2) + 1: the equation Shannon wrote in 1948 for a telegraph whose two symbols take a and b
uses of the line, and the organizer rate of Ahlswede, Ye and Zhang (1990). Without feedback the zero-error capacity is 1/(M+1) (Ahlswede and Kaspi 1987), so
feedback strictly raises it at every M. The game tables are exact; at M = 4 the values N(19..24) were sealed as
predictions and confirmed by an independent solver. For M = 7 to 9 only the formula is evaluated.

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

These counts coincide with the min-sum recursion of Ahlswede, Ye and Zhang (1990, eq. (3.11)), via N(T) =
C_AYZ(T - M, M + 1); that recursion was introduced there for an organizer (covering) problem, and they give no table.
The M = 4 counts are not in OEIS (searched 2026-12-20); the other rows are not new as sequences: M = 1 is the
Fibonacci sequence, the M = 2 sequence appears in OEIS, and the M = 5 recursion matches OEIS A164317, both as other
objects. Our contribution on the zero-error side is the channel identity: a sender strategy that
achieves log2 lambda_M and a converse through the window law.

**Closed forms (M = 4: Lean-checked, run 1149863684; lock-in lemma and M = 5, 6: refereed hand proof plus exact
finite checks).** For the Ahlswede-Ye-Zhang recursion N*, a lock-in
lemma proves that a nondecreasing run of M+2 increments forces the balanced split forever. Consequences:
N*(u) = N*(u-3) + N*(u-4) for u >= 11 (M = 5); N*(u) = 2N*(u-4) for u >= 18, giving period-4 forms from u = 14
(M = 6); and for M = 4, N*(3k) = ceil(5·2^k/12), N*(3k+1) = 2^(k-1), N*(3k+2) = ceil(2^(k+1)/3) for all T >= 3, with
the balanced split losing by exactly 1 iff T ≡ 0, 2 mod 6 (T >= 9), so M = 4 never locks in. Ahlswede, Ye and Zhang determine
only the growth rate; to our knowledge these forms are not stated elsewhere (Hollmann and Vanroose 1995 not read).
The Lean file `code/lean/ClosedFormM4.lean` proves the M = 4 forms for every k >= 1, for any N satisfying the M = 4
recursion, and ties them to N* (its teeth control, with one wrong parity, fails as required); which split attains the
minimum, and Theorem A (N* equals the game value), are not in Lean. One consequence: at M = 4, N(T + 3) - 2N(T) is -1
exactly when T + 3 = 0 or 2 mod 6 and 0 otherwise (T >= 6), which earlier drafts listed only as an observation.
Proofs: [proofs/CLOSED-FORMS.md](proofs/CLOSED-FORMS.md); check: `code/zero_error/closedform/closedform_check.py`.

At M = 4 the window law (every interval [i, k] of bag states holds at most N(T + k - i) live messages) reproduces
the entire exhaustively computed set of winnable positions, verified computationally by exact count (after the fact,
not Lean):

<!-- TABLE:window -->
| T | positions allowed by the 15 window inequalities | winnable positions (exhaustive) | match |
|---|---|---|---|
| 18 | 3982396 | 3982396 | exact |
| 19 | 12096909 | 12096909 | exact |
| 20 | 37475383 | 37475383 | exact |
<!-- /TABLE -->

**Table T4b. Certainty against chance.** For each known starting bag and M = 1 to 8, the error-free feedback rate
C0F(M) is larger than the Shannon capacity without feedback from that same start, which allows small errors (fourth
column > 0). At M = 9 our brackets do not decide it. This uses only the achievability half of the zero-error result
(the sender step, chaining, and the Lean-checked bound lambda^(T-M) <= N*(T)), and the no-feedback ceilings hold for
every fixed start (Fano's inequality per start). At M = 1 it follows from published numbers: Permuter, Cuff, Van Roy
and Weissman (ISIT 2007) show that log2 of the golden ratio is also the zero-error feedback capacity, and Huleihel et
al. (2021) give C_1 <= 0.584 bit. For M = 2 to 8 the comparison is, to our knowledge, not stated elsewhere. For a
memoryless channel C0F <= C always (and Saberi, Farokhi and Nair, arXiv 2006.00892, show C0F <= C for a class of
additive-noise channels with memory), so here the bag's memory turns the usual order around. In the other direction, the certified feedback floor (errors allowed) is above
C0F(M) at every M = 2 to 9 (last column): with feedback, certainty has a price, while at M = 1 the two are equal.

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

**Table T5. Scaled brackets and the feedback gain ratio.** Chen and Sakai prove that both capacities are of order
(M+1)^(-2/3) and ask whether M^(2/3) C converges (the same question as for (M+1)^(2/3) C). The table multiplies our brackets by (M+1)^(2/3) and divides
feedback by no feedback; every interval is rounded outward. Two shapes are certified, not explained: the scaled
feedback capacity rises and then falls (the scaled floor at M = 4 is above the scaled ceiling at M = 1 and above the
scaled ceilings at M = 8 and 9), and the gain ratio C^fb/C rises from M = 1 to M = 4 (each upper end below the next
lower end).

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

**Unknown start.** With feedback: 1/(M+1) <= C0F_unk(M) <= log2 lambda_M (proved). Without feedback, on Ahlswede and
Kaspi's 1987 setting (start unknown to both ends and arbitrary per message), the limit rate exists and is at least
4/11 > 1/3 (Lean-checked for our formalisation), so their guess C_J(2,1) = 1/3 is false.

![Exact zero-error message counts at M = 4 against the proved bounds; the last six were sealed predictions](figures/zero_error_counts.svg)

*Figure 3. Four balls, feedback on, zero errors: the exact number of messages N(T) that T uses can carry, between the
proved bounds lambda^(T-4) and lambda^T with lambda = 2^(1/3). Green diamonds: values sealed as predictions before an
independent solver computed them. Data: `data/atlas.json`.*

## Limits

- **Brackets only.** No exact Shannon capacity is claimed for any bag of two or more balls.
- **How each kind of bound reaches the worst-start capacity.**
  - *Feedback floors:* `cert.py` certifies the scheme's rate from every point-mass starting belief delta_s, that is
    from every known start. Permuter, Cuff, Van Roy and Weissman (2008, Thm 3) then give C^fb,known(s0) >= the floor for
    every known start s0, and our Flush lemma (Lemma 2 of `proofs/POCKET-LEMMA.md`, refereed) gives the worst-start
    C^fb. No Dabora-Goldsmith argument and no Chen-Sakai eq. (102) is used on the feedback side.
  - *Ceilings:* the no-feedback ceilings bound the capacity from each fixed start by Fano's inequality, so they need
    no transfer; the feedback ceilings bound the capacity with a known start, and the worst-start capacity is
    no larger (Chen and Sakai, below eq. (104)).
  - *No-feedback floors:* only these need a transfer to the worst start: Chen and Sakai's eq. (102) (App. A-A,
    Gallager-based), or alternatively our slot-coupling bound plus Gallager's finite-state coding theorem (Sec. 4.6,
    5.9; not re-read by us). Using Chen and Sakai's slot coupling with a matched filling, two starts produce output
    strings differing in at most d(s,s') places on every path (no feedback), so |I_Q(s) - I_Q(s')| <= d(s,s')
    log2(1 + n(K-1)) ([proofs/SLOT-COUPLING.md](proofs/SLOT-COUPLING.md), refereed). Correction welcome.
- **Proof status.** The Pocket Lemma, Theorem A (window law) and Theorem B (zero-error feedback capacity) are hand
  proofs, each re-derived by a strict referee seat, not by a human expert, and not Lean-checked except where
  [CLAIMS.md](CLAIMS.md) says so (the recursion facts, the M = 4 closed forms, the 4/11 bound and the one-step
  identities of the Pocket Lemma). Not yet reviewed by a human expert.
- **Strictness.** The strict fall is certified for 1 to 9 balls only; for every size it is open.
- **Method.** Feedback floors come from finite-state input schemes on a lattice of beliefs (a randomised-node variant
  of the Q-graph lower bound of Sabag, Permuter and Pfister and of Sabag, Huleihel and Permuter, using belief splitting as in Kamenica and Gentzkow and
  grid ideas from Lovejoy), found by point-based value iteration (Pineau, Gordon and Thrun), and certified with an
  exact rational average-reward (Poisson-equation) bound of Odoni type (Odoni 1969; Hordijk and Tijms 1974). To our knowledge
  this combination has not been used to certify feedback-capacity floors; we do not claim a new method. The searches,
  proofs and checks were run with AI assistance; every number is certified by the checkers named in CLAIMS.md.
- **What we read, and what we could not.** Read: Ahlswede and Kaspi 1987 and its 53 citers by title, Chan 1993
  (known start only), Ahlswede, Cai and Zhang 1998, Ahlswede, Ye and Zhang 1990, Ahlswede and Zhang 1989, Vanroose's
  overview, Chen and Sakai 2026 and their references. Unread: Kobayashi 1987 (DOI 10.1109/TIT.1987.1057372), Ye's 1988
  Bielefeld thesis, Hollmann and Vanroose 1995 (DOI 10.1109/ISIT.1995.550314), Tamm 1996, 1998 and 2013 (DOI
  10.1007/978-3-642-36899-8_36), Giles and Hajek 2002 (DOI 10.1109/TIT.2002.801405) and Gastpar's 2002 thesis. To our
  knowledge none of them contains these results; corrections welcome.

## Scorecard

![Scorecard: of thirteen sealed tests, eight held (seven predictions and one certification after the fact) and five failed](SCORECARD.svg)

Every pre-registered test behind this release, failures included, is in [SCORECARD.md](SCORECARD.md). FAILED rows
are results, not deletions: GL4 (the M = 6 and 7 feedback floors could not be built at full size; memory ran out), GL5 (one search went backwards at M = 8),
SC1 (the sealed 9-ball target of 0.23 was missed; the certified floor was 0.2200), SC2 (a finer grid raised the floor
to 0.2241 with all 14 core items held, but the 0.23 stretch target was missed again), ZE4 (it did not reach T = 21 in
time; ZE5 then did, with a new solver). GL5B is a certification after the fact: an earlier iterate of the GL5 search,
whose value had been seen, was sealed and certified; it is counted as held but not as a prediction. The sealed bars, scorers and verdicts are in `data/seals/`.

## Reproduce

See [REPRODUCE.md](REPRODUCE.md). `python tools/check_pins.py` checks every shipped file against its pin;
`python tools/make_atlas.py && python tools/fill_numbers.py --check` rebuilds every tagged number (the certified
values, from the shipped certificate outputs); `python tools/reproduce.py` re-runs the checkers on the shipped certificates.

## Fairness

- Two widely cited papers credit the trapdoor's zero-error value 1/2 to Ahlswede, Cai and Zhang 1998; that paper does
  not contain it, and Ahlswede and Kaspi 1987 (Theorem 1) does. We cite Ahlswede and Kaspi.
- The zero-error feedback formula is Ahlswede, Ye and Zhang's 1990 organizer rate (their Theorem 3), and the min-sum
  recursion with its stretch-and-cut construction is theirs (Prop. 3). Our part is the identity with the zero-error
  feedback capacity of the bag and the window law. At one ball the value, log2 of the golden ratio, is Permuter, Cuff,
  Van Roy and Weissman's (2007/2008).
- The bag channel, its worst-start convention and the monotonicity question are Chen and Sakai's (arXiv 2611.24700).

## The longer story

The short version above leaves out details, credits and exact search dates. Here they are in full.

**The claim in full.** Drop a ball into a bag and a random ball falls out: how much can you say that way? With feedback, and judged by the worst starting bag, the two-ball bag carries at least 0.54246 and at most 0.54249 bit per ball. For bags of 1 to 9 balls we fence in the answer, with and without the sender seeing what came out, between proven floors and ceilings, and every rung of the ladder sits strictly below the one before. A short exact argument (one extra pocket and a spinner) shows a bigger bag can never do better, for every size. With feedback and zero errors (two colours, known starting bag), the exact answer for every bag size is log2 of the root of a two-term equation written by Ahlswede, Ye and Zhang in 1990 for a different problem; and Ahlswede and Kaspi's 1987 guess of 1/3 bit for a related unknown-start channel is not the true value: it is at least 4/11.

**The surprise.** A bag with one more ball is *exactly* the smaller bag with a one-ball side pocket and a spinner
that says "swap" once in every M + 2 turns on average: when it says swap, the ball falling out of the small bag goes
into the pocket and the pocket ball comes out instead. The outputs have exactly the same statistics, feedback
included. So a bigger bag can never carry more, for every size at once (the "Pocket Lemma"; the proof follows the
template of Chen and Sakai's own Proposition 1, and the pocket is the ingredient we add). Stack the trick and a bag
of M balls is a clean wire followed by M pockets with spinners 1/2, 1/3, ..., 1/(M+1); Blackwell's trapdoor channel
is a clean wire, one pocket and a fair coin. The pocket never loses a colour, only *when* balls come out, and each
step down in capacity is at least the rate at which a good code for the bigger bag gives those swap times away (an
inequality, with and without feedback). A second surprise: if errors are not allowed at all and the sender sees the
outputs, the best rate for every bag size has an exact formula, one that Ahlswede, Ye and Zhang found in 1990 for a
different, tidy-up problem. For an even number of balls it is simply 2/(M+2) bits. For bags of 1 to 8 balls this
error-free rate is even higher than the best rate a blind sender can reach while accepting small errors.

**What nobody knew.** To our knowledge (dated searches 2026-12-18 to 2026-12-20), these are the first numerical
capacity values for any bag of 2 or more balls. Chen and Sakai leave open whether capacity is nonincreasing in the bag
size; they show that for big bags feedback raises capacity by at most a constant factor, and leave open whether the
ratio of the two capacities tends to 1. To our knowledge no published bound decides whether feedback helps at all
for a bag of 2 or more balls under the worst start. To our knowledge, no work
after Ahlswede and Kaspi's 1987 guess of 1/3 for the unknown-start channel states or bounds it.

**Where we are.** Every floor and ceiling above is certified (exact rational or interval arithmetic, or floating point
with a proven error bound) by a checker
program, run inside a test whose pass/fail rules were hashed before it ran. With feedback, each bag size carries more than the
next by at least <!--n:steps.fb_step.8-->0.001599527124<!--/n--> bit (the narrowest step, 8 to 9 balls); without
feedback, by at least <!--n:steps.nofb_step_K2.8-->0.000845309464<!--/n--> bit. At every size from 1 to 9 the
certified feedback floor exceeds the certified no-feedback ceiling, so feedback strictly helps there. The Pocket
Lemma (every size, not strict) and the zero-error results are hand proofs that a strict referee seat re-derived;
the recursion facts behind the zero-error formula, the four-ball closed forms and the 4/11 bound are checked in Lean.
Of the thirteen sealed tests, seven predictions held, one held as a certification of a value already seen (GL5B), and
five FAILED. The misses stay on the record: two feedback floors could not be built at full size; one search went
backwards; the 9-ball floor twice missed a stretch target of 0.23 (at 0.2200, then at 0.2241, the second time with
every core item held); one exact count did not finish in time. The strict fall for *every* size is still open.

## How we would take the next step

- **The next question.** Is the fall strict at every bag size? The no-feedback step is already bounded above by
  h_b(1/(M+2)) (Lemma G); the missing piece is a matching lower bound on each step, and Lemma G with feedback.
- **Engines and lemmas to reuse.** The Pocket Lemma (it turns each step into a statement about one pocket and one
  coin); `cert.py` and `qcert.py` for any unifilar channel with a finite belief lattice; `verify_collapsed_gb.py` for
  no-feedback ceilings; `ze5.c` and the window law for zero-error games.
- **The first test.** Certify M = 10 with feedback (floor from `rsdp2.py`, screened with `fastcert.py`, certified by
  `cert.py`; ceiling by `qcert.py`) and check whether the step 9 to 10 is still positive; the 8 to 9 margin is
  already small.

## Open doors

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
- **Three colours with zero error and feedback.** For three colours we have only bounds, and the natural
  corner-cover form of the window law is false; the exact small values hint at a different law. *Status:* UNTESTED
  observation from this work (`referees/REFEREE-ZERO-ERROR-FEEDBACK.md`, item 5). *Start here:* Theorem K in
  `proofs/ZERO-ERROR-FEEDBACK.md`. *Ceiling:* the zero-error feedback capacity of the three-colour bag.

## Related projects

- [certified-trapdoor-channel](https://github.com/Hashirama1337s/certified-trapdoor-channel): the one-ball case
  without feedback, 0.5749319 <= C <= 0.5749683 (DOI 10.5281/zenodo.24443962); its floor kernel is reused here.

## How to cite

Moki & Julio (2026). The grabbag ladder: certified capacities of the many-ball trapdoor channel. Version 1.0.
DOI [10.5281/zenodo.25467964](https://doi.org/10.5281/zenodo.25467964) (all versions; v1.0 is 10.5281/zenodo.25467965).

## License

Text, data and figures: CC BY 4.0 (LICENSE). Code: MIT (LICENSE-CODE).
