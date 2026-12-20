# CLAIMS: every claim this release makes, one row each

## In plain words
This file lists each statement the release makes, how sure we are of it, and where to check it. "PROVED" means a
proof: either a Lean 4 + Mathlib check (the Lean file and theorem are named) or a hand proof that a hostile referee
re-derived (the referee report is named). "CERTIFIED" means a number fixed by exact or interval arithmetic in a
checker program, scored inside a pre-registered (sealed) test, and the checker is named. "COMPUTED EXACTLY" means an
exhaustive integer computation. "OBSERVATION" is something we saw and did not prove. "OPEN" is a question we leave open.
The prior-art column gives the status from our dated literature gates (2026-12-18 to 2026-12-20); "TAKEN" means someone
else published it first, and then we cite them. The last column is the final release gate (GATE-RELEASE2, 2026-12-20), which numbers its claims 1-10.

Conventions. Capacities are in bits per channel use. The bag holds M balls of K colours; the sender drops in one ball,
and one ball, chosen uniformly at random from the M + 1, falls out (Chen and Sakai's grabbag channel, arXiv 2611.24700;
M = 1, K = 2 is Blackwell's trapdoor channel). "fb" means with output feedback, "nofb" without. Shannon capacities are
in Chen and Sakai's worst-initial-state convention. Zero-error rows say which start convention they use.

Floors are rounded down and ceilings rounded up at 12 decimals; every tagged number (the certified values) is written by
`tools/fill_numbers.py` from `data/atlas.json`, which `tools/make_atlas.py` builds from the shipped certificate outputs.

## A. Shannon capacity with feedback (K = 2)

| # | Claim | Status | Checked by | Source files | Prior art (earlier gates) | Release gate 2026-12-20 |
|---|---|---|---|---|---|---|
| A1 | Certified floors on C^fb_M for M = 1..9 (table T1) | CERTIFIED | `cert.py` (exact rational average-reward bound of Odoni type, the minimum of the Poisson-equation residual, floored at 12 decimals); M = 2 by `cert5.py` (second-seat certifier, arb interval arithmetic, not exact rational); M = 9 (SC2) scored by `fastcert.py` v3 and equal to `cert.py` exactly; M = 7, 9 also by `gbcheck.py` (blind seat) with the same 12-decimal floor | `data/fb_floor/*.cert.json`, `data/fb_floor/schemes/` | number OPEN at M = 2 (GL1-A, 2026-12-18); certified floor from a belief-lattice policy OPEN (2026-12-19); the search method (point-based value iteration on a Lovejoy lattice) is TAKEN, its use for capacity OPEN (2026-12-19) | claims 2, 3 OPEN; method (claim 8) PARTIAL |
| A2 | Certified ceilings on C^fb_M for M = 1..9 (table T1) | CERTIFIED | `qcert.py` (Q-graph duality bound, two log engines: arb and mpmath intervals) | `data/fb_ceiling/fb_ceil_M*.json` | method TAKEN (Sabag-Permuter-Pfister 1604.01878; Huleihel et al. 2401.05102); numbers: M = 2 PARTIAL (TD2C-b), M >= 3 OPEN (GL3A, 2026-12-19) | claims 2, 3 OPEN |
| A3 | Strict feedback ladder: C^fb_1 > C^fb_2 > ... > C^fb_9, since each floor L_M exceeds the next ceiling U_{M+1}; smallest margin <!--n:steps.fb_step.8-->0.001599527124<!--/n--> bit at M = 8 to 9 | CERTIFIED (from A1, A2) | sealed comparisons for steps 1-5 (GL3A ORDER), 7-8 (GL5) and 8-9 (GL5B, a certification after the fact: its M = 8 floor is an earlier iterate of the GL5 search, whose value had been seen before the seal, so it is not counted as a prediction); steps 5-6 and 6-7 compare sealed certified bounds in `tools/make_atlas.py` (exact arithmetic on the printed decimals), not as a sealed item | `data/atlas.json` `steps.fb_step`; `data/seals/` | MONO-a OPEN (2026-12-19) | claim 2 OPEN |
| A4 | Feedback strictly raises Shannon capacity at M = 1..9: L^fb_M > U^nofb_M; smallest gap <!--n:steps.feedback_gain.9-->0.040080425500<!--/n--> bit at M = 9 | CERTIFIED (from A1, B2) | sealed at M = 9 (SC1 item V9 with the SC1 floor; SC2 item SANE with the SC2 floor); other M compare certified bounds in `tools/make_atlas.py` | `data/atlas.json` `steps.feedback_gain` | at M = 1 known (Permuter et al. 2008 against our earlier no-feedback window); M >= 2 covered by GL1-C/GL2-C (no published numeric bounds found) | claim 4 OPEN for M >= 2; M = 1 known start TAKEN (Permuter et al. 2008) |
| A5 | Control: at M = 1 the bracket contains log2 of the golden ratio, the known feedback capacity of the trapdoor channel | CERTIFIED control | `cert.py`, `qcert.py` | `data/fb_floor/M1_R16000.cert.json`, `data/fb_ceiling/fb_ceil_M1.json` | TAKEN: Permuter, Cuff, Van Roy, Weissman 2008 | TAKEN (7a, Permuter et al.) |
| A6 | Discrete convexity of C^fb_M at M = 2..5 (second differences, L_{M-1} - 2 U_M + L_{M+1} > 0) | CERTIFIED | GL5 items CONVEX_fb_c2..c5 (arithmetic on sealed certified bounds) | `data/seals/GL5/VERDICT.json` | not gated separately | not gated |
| A7 | Shape of the scaled brackets (table T5): (M+1)^(2/3) C^fb_M rises and then falls (scaled ceiling at M = 1 < scaled floor at M = 4 > scaled ceilings at M = 8, 9), and the gain ratio C^fb_M / C_M rises from M = 1 to M = 4 | CERTIFIED (arithmetic on A1, A2, B1, B2, outward-rounded); not explained | `tools/make_atlas.py` (exact checks of the rise, the fall and the gain-ratio rise) | `data/atlas.json` `comparisons.scaled_and_gain` | not gated | not gated |
| A8 | Certified M = 9 feedback floor <!--n:fb_floor.9.value-->0.224101184983<!--/n--> (sealed test SC2), above the earlier SC1 floor <!--n:fb_floor_earlier.9.value-->0.220009796735<!--/n--> | CERTIFIED | sealed scorer `fastcert.py` v3 (instrument change fixed in the seal) and the pinned `cert.py`, exact equality (item XCHK); `gbcheck.py` difference 0 (item GB) | `data/fb_floor/M9_R17B.cert.json`, `.fastcert.json`, `.gbcheck.json`; `data/seals/SC2/VERDICT.json`; scheme `data/fb_floor/schemes/M9_SC2_B17.scheme.json.xz` (reproduce step `fb_floor_M9_SC2`) | number OPEN (as A1) | claims 2, 3 OPEN |

Validity chain for A1. A floor is the average reward of one explicit, finite feedback scheme (a belief rounded to a lattice
with an encoder-side split onto lattice points). `cert.py` certifies its rate from every point-mass starting belief
delta_s, that is from every known start (`code/fb_floor/cert.py`, docstring items (1) and (4)); `cert5.py` does the
same for the M = 2 scheme. Permuter, Cuff, Van Roy and Weissman (2008, Thm 3) then give C^fb,known(s0) >= the floor
for every s0, and the Flush lemma (C5 below; Lemma 2 of `proofs/POCKET-LEMMA.md`, refereed) gives the
worst-initial-state C^fb. No Dabora-Goldsmith argument and no Chen-Sakai eq. (102) is used on the feedback side. The
feedback ceilings bound the known-start capacity, and the worst-start capacity is no larger (Chen-Sakai, App. A-B,
below eq. (104)).

Provenance of the A numbers. Most come from sealed tests whose verdict was HOLD. Some were certified as individual
items that PASSED inside sealed runs whose overall verdict was FAILED (on other items): the feedback floors at M = 4
and 6 (GL5, items RC4, RC6), at M = 7 (SC1, items GB_M7, V9) and at M = 9 (SC2, failed on its stretch item P230
only; core items XCHK, GB, IMP, SANE held); the feedback ceilings at M = 6, 7
(GL4, item X_FB_CEIL_M6 and M7) and M = 8, 9 (GL5, items CE8, CE9). The verdict of each run, and why it failed, is in
`SCORECARD.md`; per-number provenance is in the `sealed_in` and `run_verdict` fields of `data/atlas.json`.

## B. Shannon capacity without feedback

| # | Claim | Status | Checked by | Source files | Prior art (earlier gates) | Release gate 2026-12-20 |
|---|---|---|---|---|---|---|
| B1 | Certified floors on C_M (K = 2) for M = 2..9 (table T2) | CERTIFIED | `floor_cert.py` on the published kernel `cert_backward2.py` (our earlier trapdoor release; floating point with a proven rounding-error bound, printed endpoint rounded down) | `data/nofb_floor/K2_M*.floor.out`, inputs in `data/nofb_floor/inputs/` | GL2-C PARTIAL: no published numeric bound beyond the zero-error floor 1/(M+1) (2026-12-18) | claim 2 OPEN |
| B2 | Certified ceilings on C_M (K = 2) for M = 2..9 (table T2) | CERTIFIED | `verify_collapsed_gb.py` (collapsed feedforward dual, exact rational, rounded up) | `data/nofb_ceiling/K2_M*.cert.json`, `.verify.out` | collapsed dual PARTIAL (GL2-B; it extends 1911.02113 Sec. IV-B); numbers OPEN (GL2-A) | claim 2 OPEN |
| B3 | Strict no-feedback ladder: C_1 > C_2 > ... > C_9 (K = 2); smallest margin <!--n:steps.nofb_step_K2.8-->0.000845309464<!--/n--> bit at M = 8 to 9 | CERTIFIED (from B1, B2) | sealed: TD2C (1 to 2), GL2, GL3B, GL4 MONO_nofb_3to4..6to7, GL5 MONO_nofb_8to9; 7 to 8 compares sealed bounds in `tools/make_atlas.py` | `data/atlas.json` `steps.nofb_step_K2` | TD2C-a, GL2-A, MONO-b OPEN (2026-12-18/19) | claim 2 OPEN |
| B4 | Three colours: certified brackets for M = 1..3 and C_1 > C_2 > C_3 at K = 3 (table T3) | CERTIFIED | `floor_exact_K.py` (arb enclosure), `verify_collapsed_gb.py` | `data/nofb_floor/K3_M*.floor.out`, `data/nofb_ceiling/K3_M*` | K3TRAP OPEN (2026-12-19) | not in this gate (K3TRAP OPEN, 2026-12-19) |
| B5 | Discrete convexity of C_M at M = 2..4 (K = 2) | CERTIFIED | GL5 items CONVEX_nofb_c2..c4 | `data/seals/GL5/VERDICT.json` | not gated separately | not gated |

Validity chain for B. The ceilings bound the capacity from each fixed start by Fano's inequality
(`data/seals/GL2/PROOF-GL2.md`, step 1 and remark (iv)), so they need no transfer. Only the floors need one: Chen and
Sakai's eq. (102) (App. A-A, Gallager-based), or alternatively our slot-coupling bound (C8) plus Gallager's
finite-state coding theorem (Sec. 4.6, 5.9; not re-read by us).

Provenance of the B numbers. K = 2: M = 2, 3 from GL3B (af12da87d9, HOLD); M = 4..8 from GL4 (db05975881; items
X_NF_M4-9 PASS, run verdict FAILED on feedback items); the M = 9 floor from GL4 and the M = 9 ceiling from GL5
(39a67c221a; item NF_U9 PASS, run verdict FAILED on other items); M = 1 from our earlier release (Zenodo
10.5281/zenodo.24443962). K = 3: GL3B. The same is recorded per number in `data/atlas.json` (`sealed_in`).

## C. Every bag size: the Pocket Lemma

| # | Claim | Status | Checked by | Source files | Prior art (earlier gates) | Release gate 2026-12-20 |
|---|---|---|---|---|---|---|
| C1 | Pocket Lemma: an (M+1)-ball bag is exactly an M-ball bag followed by a one-ball pocket and a coin of bias 1/(M+2); the joint law of message and outputs matches, feedback included | PROVED (refereed hand proof); its one-step identities also Lean-checked | `referees/REFEREE-POCKET-LEMMA.md` (items 1-4 CORRECT); Lean `code/lean/pocket/PocketLemma.lean` (one-step identities only; a control file fails as intended); exact check `code/pocket/check_pocket_v2.py` | `proofs/POCKET-LEMMA.md` Sec. 2-3 | POCKET-b PARTIAL (same family as Aghajan-Duman 2611.36585 Lemma 1) | claim 1 OPEN; method 1m PARTIAL (template of Chen-Sakai Prop. 1) |
| C2 | Hence C_{M+1,K} <= C_{M,K} and C^fb_{M+1,K} <= C^fb_{M,K} for every M >= 1 and K >= 2 (non-strict) | PROVED (refereed hand proof) | as C1 | `proofs/POCKET-LEMMA.md` | POCKET-a OPEN (2026-12-19); answers the non-strict form of Chen-Sakai's question (their Sec. VI) | claim 1 OPEN |
| C3 | No-feedback step bound: C_M - C_{M+1} <= h_b(1/(M+2)) (Lemma G), so, with Chen and Sakai's lower bound (their Thm 2), C_{M+1}/C_M -> 1 | PROVED (refereed hand proof; uses eq. (102), cited) | `referees/REFEREE-POCKET-COMPANIONS.md` (Lemma G CORRECT) | `proofs/POCKET-LEMMA.md` Sec. 7 | not gated separately | not gated |
| C4 | Strict decrease for every M | OPEN | (the feedback version of Lemma G is a gap) | `proofs/POCKET-LEMMA.md` Sec. 9 | MONO-c OPEN | open (claim 2: strict for all M not claimed) |
| C5 | Flush lemma: C^fb_M = C^fb,known_M(M e_c) for every colour c; the worst start costs nothing with feedback | PROVED (refereed hand proof) | `referees/REFEREE-POCKET-COMPANIONS.md` | `proofs/POCKET-LEMMA.md` Sec. 4 (Lemma 2) | not gated separately | not gated |
| C6 | Proposition T and Lemma F: the pocket loses only timing; each step down, with or without feedback, is at least the rate at which a capacity-approaching strategy for the bigger bag reveals the coin times | PROVED (refereed hand proof; uses eq. (102), cited; identity checked exactly for K = 2, M = 1, 2, n = 4, 5) | `referees/REFEREE-POCKET-COMPANIONS.md` | `proofs/POCKET-LEMMA.md` Sec. 5-6 | not gated separately | not gated |
| C7 | Corollary H (tower of pockets): the M-ball bag is a clean wire followed by pockets with coins 1/2, 1/3, ..., 1/(M+1); M = 0 with one fair-coin pocket is Blackwell's trapdoor | PROVED (refereed hand proof) | `referees/REFEREE-POCKET-COMPANIONS.md` | `proofs/POCKET-LEMMA.md` Sec. 8 | not gated separately | not gated |
| C8 | Slot coupling: with Chen-Sakai's slot coupling and a matched filling, two starts give output strings differing in at most d(s,s') places on every path (no feedback); hence \|I_Q(s) - I_Q(s')\| <= d(s,s') log2(1 + n(K-1)) | PROVED (refereed hand proof, steps S1-S3); the transfer step T1 is CITED (Gallager 1968, not opened) | `referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md`; sanity checks `code/pocket/slotcoupling_check.py` | `proofs/SLOT-COUPLING.md` | coupling device TAKEN (Chen-Sakai Lemma 4, App. A-A) | not gated separately |

## D. Zero-error capacity with feedback (K = 2)

| # | Claim | Status | Checked by | Source files | Prior art (earlier gates) | Release gate 2026-12-20 |
|---|---|---|---|---|---|---|
| D1 | The min-sum recursion N*(u) = min over a + b = M + 2 of N*(u - a) + N*(u - b), N*(u) = 1 for u <= M, and its stretch-and-cut construction | TAKEN, cited | Ahlswede, Ye and Zhang 1990, Prop. 3 and eqs. (3.11)-(3.12) | `code/zero_error/nstar.py` | AK-d2 TAKEN | TAKEN (AYZ 1990) |
| D2 | Theorem A (window law): with feedback and a known starting bag, a position of live messages is winnable in T more uses exactly when every interval [i, k] of bag states holds at most N*(T + k - i) of them; in particular the most messages sendable with zero error in T uses is N(T) = N*(T), whatever the known starting bag | PROVED (refereed hand proof) | `referees/REFEREE-ZERO-ERROR-FEEDBACK.md` item 2 CORRECT; exhaustive game tables agree for M = 1..6 | `proofs/ZERO-ERROR-FEEDBACK.md` Sec. 1-2; `data/zero_error/game_N_M*.txt` | AK-d3 PARTIAL (AYZ Lemma 3 covers state sets only); window law for chip spreads not found (2026-12-20) | claim 7 PARTIAL (window law ours) |
| D3 | Theorem B: C0F(M) = log2 lambda_M, where lambda_M^-a + lambda_M^-b = 1, a = floor(M/2) + 1, b = ceil(M/2) + 1 (known start). The formula is the organizer rate of Ahlswede, Ye and Zhang 1990 (Thm 3); our part is the identity with the zero-error feedback capacity of the bag | PROVED (refereed hand proof) | `referees/REFEREE-ZERO-ERROR-FEEDBACK.md` item 3 CORRECT. Lean-checked only: the bounds lambda_M^(T-M) <= N*(T) <= lambda_M^T, hence log2 N*(T)/T -> log2 lambda_M (`code/lean/NstarRecursion.lean`) | `proofs/ZERO-ERROR-FEEDBACK.md` | AK-c/AK-c2 PARTIAL: formula TAKEN (AYZ 1990), M = 1 TAKEN (Permuter et al. 2007), identity for M >= 2 not found | claim 7 PARTIAL (formula TAKEN, AYZ 1990) |
| D4 | Even M: C0F(M) = 2/(M + 2) exactly (a = b); M = 1 gives log2 of the golden ratio, M = 3 log2 of the plastic number | PROVED (from D3; arithmetic) | `tools/make_atlas.py` checks the even case against the bisection | `proofs/ZERO-ERROR-FEEDBACK.md` Thm B; `data/atlas.json` | follows from AYZ's formula (M = 1: Permuter et al. 2007) | claim 7 PARTIAL |
| D5 | log2 lambda_M > 1/(M + 1) for every M >= 1 | PROVED (Lean-checked) | `code/lean/NstarRecursion.lean` (theorem fixF_uncond) | | | claim 7 PARTIAL |
| D6 | Feedback strictly raises the zero-error capacity of the bag for every M (known start): C0F(M) = log2 lambda_M > 1/(M + 1) = C0(M) | PROVED (D3 hand proof + D5 Lean + cited value) | C0(M) = 1/(M + 1) is Ahlswede-Kaspi 1987 Thm 1 (cited, opened) | `proofs/ZERO-ERROR-FEEDBACK.md` | AK-c PARTIAL (M = 1 TAKEN by Permuter et al.) | claim 7 PARTIAL |
| D7 | Sealed predictions at M = 4: N(19..24) = 32, 43, 54, 64, 86, 107, confirmed by an independent exact solver written from the game rules | COMPUTED EXACTLY (sealed; T = 19, 20 in ZE4, T = 21..24 in ZE5, both nulls refuted); the recursion values also Lean-checked | `code/zero_error/ze5.c`; Lean `NstarRecursion.lean` (table_M4) | `data/zero_error/ze5_verdict.txt`, `ze4_verdict.txt` | (predictions follow from D1) | claim 6 PARTIAL (AYZ recursion, no table; not in OEIS) |
| D8 | Window law reproduces the whole feasible set at M = 4: the 15 window inequalities give exactly the exhaustively computed set of winnable positions, <!--n:zero_error.window_law_M4.20.feasible_set_size-->37475383<!--/n--> positions at T = 20 (also T = 18, 19); both negative controls change the count | VERIFIED COMPUTATIONALLY (exact count; after the fact, not sealed; not Lean) | `code/zero_error/wl_check.py` | `data/zero_error/wl_check.out`, `ze5_crosscheck_log.txt` | as D2 | gating by the lead |
| D9 | Unknown start, Theorem U: 1/(M + 1) <= C0F_unk(M) <= log2 lambda_M; at M = 1, N_unk(10) = 46 gives C0F_unk(1) >= log2(46)/10 > 1/2 | PROVED (refereed hand proof; counts re-derived by the referee for M = 1, 2) | `referees/REFEREE-ZERO-ERROR-FEEDBACK.md` item 4 CORRECT WITH FIXES (fixes applied in v2) | `proofs/ZERO-ERROR-FEEDBACK.md` Sec. 3; `data/zero_error/unknown_unk_M*.txt` | not separately gated | not gated |
| D10 | Without feedback, unknown and varying start (Ahlswede-Kaspi's C_J(2,1), the permuting jammer channel): an explicit 16-word code of length 11 gives the bound; the limit of (1/n) log2 M(n) exists and is at least 4/11 > 1/3, so Ahlswede and Kaspi's 1987 guess C_J(2,1) = 1/3 is false | PROVED (Lean-checked, for our formalisation of their IV.2 setting) | `code/lean/ConcatFekete.lean` (theorems not_ZE_00_11, CJ21_ge_4_11); statement match in `referees/LEAN-STATEMENT-MATCH.md`; the 4/11 code by `code/zero_error/lead_check.py` | `proofs/CONCATENATION-NOTE.md`; `referees/REFEREE-CONCATENATION.md` | AK-a OPEN (2026-12-19; Chan 1993 read since, still OPEN) | claim 5 OPEN |
| D11 | At M = 4, N*(T + 3) - 2 N*(T) = -1 if T + 3 = 0 or 2 mod 6 and 0 otherwise, for every T >= 6 (the law fails at T = 1 and 3; small values in the exact table); the same for the game value N(T) through Theorem A, and checked on the game table for T = 6..21 | PROVED (consequence of D16, Theorem M4, whose closed forms are Lean-checked; earlier drafts listed this as an observation) | `proofs/CLOSED-FORMS.md` Sec. 3 (Consequences); `data/atlas.json` `zero_error.M4_doubling_observation` (exact table check) | `data/zero_error/` | as D16 | not gated |
| D12 | The value of C0F_unk(M) and of C_J(2,1); whether an unknown bag costs only a constant number of uses | OPEN | | `proofs/ZERO-ERROR-FEEDBACK.md` (Conjecture C3) | | open |
| D13 | Certainty against chance (table T4b): for M = 1..8 and every known starting bag, C0F(M) > C_M (the Shannon capacity without feedback from that start); smallest margin <!--n:comparisons.crossover_C0F_minus_nofb_ceiling.8.margin-->0.001020521735<!--/n--> bit at M = 8; undecided at M = 9 | PROVED from certified numbers: achievability half of D3 only (Lemma 3, Theorem C, Lean bound lambda^(T-M) <= N*(T)) against the B2 ceilings, which hold per fixed start (Fano) | `tools/make_atlas.py` (exact comparison, `comparisons.crossover_C0F_minus_nofb_ceiling`) | `data/atlas.json` | M = 1 TAKEN in substance (Permuter et al. ISIT 2007: log2 phi is also the zero-error feedback capacity; Huleihel et al. 2021: C_1 <= 0.584 bit); M = 2..8 to our knowledge not stated elsewhere; classical contrast: C0F <= C for memoryless channels and for the additive-noise class of Saberi-Farokhi-Nair 2006.00892 | claim 10 PARTIAL |
| D14 | The price of certainty with feedback: the certified feedback floor exceeds C0F(M) at every M = 2..9 (smallest margin <!--n:comparisons.price_of_certainty_fb_floor_minus_C0F.9-->0.041759576923<!--/n--> bit at M = 9); at M = 1 the two coincide (Permuter et al. 2008) | PROVED from certified numbers (A1 against D3) | `tools/make_atlas.py` (`comparisons.price_of_certainty_fb_floor_minus_C0F`) | `data/atlas.json` | not gated | not gated |
| D15 | Reversal for large bags: C_M > C0F(M) for every M >= 162,700 (K = 2), from Chen-Sakai eq. (20) and C0F(M) <= 2/(M+1); the crossing point between 9 and 162,700 is open | PROVED (two-line consequence of a cited bound) | arithmetic of the release gate (claim 10, Task B) | `PAPER.md` Sec. 2.4 | not stated by Chen-Sakai | claim 10 (reversal derived from published bounds) |
| D16 | Closed forms of the Ahlswede-Ye-Zhang recursion: lock-in lemma; M = 5: N*(u) = N*(u-3) + N*(u-4) for u >= 11; M = 6: N*(u) = 2N*(u-4) for u >= 18 (period-4 forms from u = 14); M = 4: N*(3k) = ceil(5·2^k/12), N*(3k+1) = 2^(k-1), N*(3k+2) = ceil(2^(k+1)/3), never locks in | PROVED: M = 4 forms Lean-checked (lab Lean run 1149863684, `code/lean/ClosedFormM4.lean`, for every k >= 1 and any N satisfying the M = 4 recursion, tied to N* by `nstar_isM4`; teeth control `ClosedFormM4Teeth.lean`, run 871e7f045e, FAILS as required); lock-in lemma and the M = 5, 6 forms: refereed hand proof plus exact finite checks. The M = 4 split-attainment table and Theorem A (N* = game value) are not in Lean | `referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md`; `code/zero_error/closedform/closedform_check.py`; `code/lean/ClosedFormM4.lab.txt` | `proofs/CLOSED-FORMS.md` | AYZ determine only the growth rate; the M = 5 recursion matches OEIS A164317 (another object); Hollmann-Vanroose 1995 not read | claim 9 (REL2-9) PARTIAL |

What Lean checked, and what it did not. Lean checked the N* recursion facts (D3 bounds, D5, the D7 table), the
4/11 bound (D10), the M = 4 closed forms (D16; the lock-in lemma and the M = 5, 6 forms are hand proofs) and the
one-step identities of the Pocket Lemma (C1). That N* equals the value of the feedback game (Theorem A), and therefore that C0F(M) = log2 lambda_M,
is a refereed hand proof, not a Lean result.

## E. Not claimed
- No exact value of any C_M or C^fb_M for M >= 2: only certified brackets.
- No claim that the floors are near-optimal beyond the bracket widths shown.
- No claim at bag sizes above 9 (Shannon capacity) or above 6 (zero-error tables).
- Method: feedback floors come from finite-state input schemes on a lattice of beliefs (a randomised-node variant of
  the Q-graph lower bound of Sabag-Permuter-Pfister / Sabag-Huleihel-Permuter, using belief splitting as in
  Kamenica-Gentzkow and grid ideas from Lovejoy), found by point-based value iteration (Pineau, Gordon and Thrun) and
  certified with an exact rational average-reward (Poisson-equation) bound of Odoni type (Hordijk and Tijms 1974). To
  our knowledge this combination has not been used to certify feedback-capacity floors; we do not claim a new method.
