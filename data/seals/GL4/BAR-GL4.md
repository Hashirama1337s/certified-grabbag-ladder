# BAR-GL4 (DRAFT, NOT SEALED): the correction term of the grabbag capacities, K = 2 (rung 4 of the grabbag ladder)

Design seat, 2026-12-19; revised the same day after REFEREE-GL4 (<LAB>/REFEREE-GL4.md). UNSEALED: the lead
seals. Nothing published. No sealed file was edited; fit_gl4.py and PRED-GL4.json are unchanged. Units: bits per use.
Labels: **CERTIFIED** = sealed checker output; **PROBE** = float search value or a dev-setting certificate, not a scored
bound; **POST HOC** = seen after the predictions were fixed; **UNTESTED** = my reading, not checked.

## In plain words

Chen-Sakai (arXiv 2611.24700) prove that both capacities of the bag channel shrink like M^(-2/3) as the bag grows, and
say that a limit theorem for M^(2/3) C, and monotonicity in M, are open (src/arxiv-2611.24700.txt:1666-1667, :1684).
They prove the order only (upper bound (19) for every M, :520; the matching lower bound only for M >= 216, :146 and
:567). No 1/M series appears in the paper: **T below is the lead's conjectured form**, not a theorem.
Our rung-3 tables (sealed HOLD) pin C^fb_M for M = 1..5 and C_M for M = 1..6. If C_M = a M^(-2/3)(1 + b/M + ...),
the table should already know a and b, and so it should be able to say where the next, still uncomputed, values
lie. This bar writes those predictions down first, with the honest band that the certified brackets allow, puts
beside them two extrapolations that know nothing about M^(-2/3) (N1, N3), and scores new certificates computed with
the sealed rung-3 instruments, unchanged. After the hostile referee, the honest reading is narrower than the first
draft said: N1 and N3 contradict a proved fact (C_M -> 0, eq. (19)), so beating them shows only that the seen table
is not that particular shape. The live question is the correction structure inside the M^(-2/3) law: A3 (a series
in 1/M) against N2 (a series in M^(-1/3)). Sec. 3b measures how far that question is from this PC: on the feedback
side no outcome can favour A3 over N2(2..5) at all, and on the no-feedback side it needs brackets 9x-19x narrower
than planned. But fb N2 on 1..5 is INFEASIBLE (RIVAL-GL4.json "infeasible"; referee R2 confirms), so whether M = 1 belongs to the asymptotic regime decides A3 against N2 on feedback: with M = 1, N2 is already out (like A2); without it, no reachable bracket can favour A3.

**Magic-trick line.** Five certified feedback numbers, three of them pinned to better than 1e-3, fix the next three
to bands 3.2e-3 to 4.1e-3 wide under the lead's conjectured "M^(-2/3) times a series in 1/M" form (6e-4 to 8e-4 for
each of its two truncations); one theory-free null, a series in M^(-1/3) for C through all five numbers (N3(1..5)),
lands 2.8e-3 to 1.2e-2 BELOW those bands at M = 5, 6, 7. A certified floor can exclude that one null. It cannot
separate the conjectured form from its theorem-respecting rival N2 (Sec. 3b).

**Ceiling line (read before scoring, doctrine #24).** The best possible outcome of this bar is: new certified table
entries at fb M = 6, 7 and nofb M = 7, 8, 9, consistency with T, and the CONTROL "N3(1..5) excluded" at fb M = 5, 6, 7, the CERTIFICATION of strict decrease at fb 3->4 .. 6->7 and nofb 3->4 .. 6->7, and no certified increase at any step (nofb 7->8, 8->9 decrease reported if reached; Disclosure 5). E_fb_M7 stays scored as frozen, with its projected reach failure written down (Sec. 6).
A WIN on those E items excludes N3(1..5) only: N3(2..5), N3 + 1/M, N1 + 1/M^3 and N2 all overlap T at M = 5..7
(Sec. 3a, POST HOC), and fb M = 5 is in-sample for both T and N3 (an interpolation check, not a prediction). The E
items are decided by FEEDBACK FLOORS; the sealed floor instrument is a lattice DP whose cost grows like R^M; the
projected floors (Sec. 6) sit within about 1e-4 of the needed value at M = 5 and 6 (a coin flip each) and about 3e-3
short at M = 7 (expected UNRESOLVED -> FAILED). The no-feedback new points carry no evidence at any reachable width.
A3 versus N2 is not decidable here (Sec. 3b), nor is A2 versus A3 (width under 8.2e-4 at fb M = 4).

## 0. Disclosures (read before scoring)

1. **Predictions fixed before any new-M computation.** PRED-GL4.json (sha256 8995057f87aa40fa68a3c9c61d0660c1315bd3b08d3ce0082b6a352085d01e9c)
   was written by fit_gl4.py (sha256 6f0065586e19cdfc1430c1703d45e4625bb1a9eebdbe53aba61032b5e9a2928e) from the two
   sealed files only, and logged in <LAB>/LOG.md at 05:56 on 2026-12-19, before the first cost probe
   (05:56:45). The run re-derives it byte for byte (item FIT).
2. **Choices made on SEEN data (researcher degrees of freedom).** Before 05:56 I ran an earlier version of fit_gl4.py
   (output dev_fit0.json, sha256 f1a26a08..., kept) and a scratch variant sweep over fit sets {1..last, 2..last,
   3..last} for every model, on the sealed brackets only. The final choices below (A2 on M >= 2 because A2 is
   infeasible with M = 1; A3 on all M; nulls on the longest feasible suffix; T = hull of A2 and A3) were made after
   seeing those seen-data fits, never after any new-M number. The variant sweep showed that dropping M = 1 from A3
   widens every band by 3x-10x (e.g. fb M = 5: [0.33792, 0.34414] instead of [0.34311, 0.34390]).
3. **Probes after the hash (POST HOC; cost sizing only, ladder/gl4/probes/).** Their values were seen:
   - no feedback M = 9: ceil_opt k = 8, 206 s, 0.81 GB; Instrument A PASS, rho_up <= 0.187080854965 (2 s);
     floor_opt2 RL(8,6,1) 40 iterations 75 s, 3.0 GB; floor_cert N = 20 0.16872820069688 (51 s, 2.5 GB),
     N = 21 0.16930317764459 (103 s, 2.7 GB). So the M = 9 bracket is already [0.1693, 0.1871], containing T
     [0.17850, 0.18229] (consistent, non-evidential).
   - feedback M = 7: de Bruijn k = 10 float 0.284079 (32 s, 2.4 GB), k = 11 float 0.283599 (186 s, 3.0 GB);
     DP N = 8 0.243164 (40 s), N = 10 0.251772 (139 s, 0.7 GB). Feedback M = 6: DP N = 12 0.285656 (76 s).
     None of these is a certificate.
4. **Referee revision (POST HOC to REFEREE-GL4, 06:58).** PRED-GL4.json, the E items and their thresholds are
   FROZEN (lead, LOG 06:52) and relabelled CONTROL. Added after the referee: the descriptive rival fit
   fit_gl4_rival.py (sha256 8f73a046ed314c80533a5be2b838e6be4039d9c29383c84303aa563e118c7dc4) -> RIVAL-GL4.json
   (sha256 606fac7cb2ed66da6608ae80d775c039398d64415e07ff1f6906f9786a05bbd7), logged in LOG.md at 07:01 before any
   new-M number not already disclosed in item 3 or in the Sec. 8 dev runs; and verdict fixes 4(a)-(c) (Sec. 7, 8).
   Its sets and models were chosen after reading the referee's alternatives (seen data only).
5. **The MONO / NOINC items were added after the cost probes were seen** (lead decisions after REFEREE-GL4; they
   are certifications and a falsification, not predictions, and no fit enters them). The split, scored MONO only at
   fb 3->4..6->7 and nofb 3->4..6->7, nofb 7->8 and 8->9 DESCRIPTIVE ("certified if reached"), and a scored NOINC
   (no certified increase) at every step, was chosen AFTER seeing the projections below (nofb 7->8 a coin flip, 8->9
   projected short by ~3e-3): a reach failure says nothing about monotonicity. What the seen numbers already show, per step
   (projections UNTESTED, from Sec. 6 and the probe/dev gains):
   - fb 3->4, 4->5: already certified by the sealed rung-3 brackets (L_3 0.450084610960 > U_4 0.389115410535;
     L_4 0.384976321823 > U_5 0.344137028314); the new brackets can only keep them.
   - fb 5->6: the dev run's certified U_6 0.314484778174 is already below the sealed L_5 0.335408556844.
   - fb 6->7: probes are floats only: DP N = 12 at M = 6 gave 0.285656 (a floor value, uncertified), de Bruijn k = 11
     at M = 7 gave 0.283599 (a ceiling value, uncertified), margin ~2e-3 at a far smaller N than planned; projected
     L_6 ~0.2995 against U_7 ~0.2836: expected PASS.
   - nofb 3->4, 4->5, 5->6: already certified by the sealed rung-3 brackets (L_3 0.345541003226 > U_4 0.296025766263;
     L_4 0.292468482302 > U_5 0.262410943263; L_5 0.254096021261 > U_6 0.236814847514).
   - nofb 6->7: the dev run's certified U_7 0.221629556959 (k = 5) is already below the sealed L_6 0.225326042222.
   - nofb 7->8: dev values L_7 0.19180406900944 (N = 12), U_8 0.206039787881 (k = 5) do not certify it; the M = 9 probe
     gains (floor N 12 -> 21 +1.08e-2, ceiling k 5 -> 8 -6.8e-3) projected onto M = 7, 8 give L_7 ~0.202 vs U_8 ~0.199:
     a coin flip, margin ~3e-3.
   - nofb 8->9: the probe ceiling U_9 0.187080854965 (k = 8) needs L_8 above it; dev L_8 0.17348518235383 (N = 12) plus
     a ~1e-2 depth gain projects L_8 ~0.184: expected short by ~3e-3 (descriptive item; NOINC_nofb_8to9 is what is scored).
6. **Context not used (POST HOC, unsealed).** Seat C's feedback M = 3 ceiling 0.450512644354 (LOG 02:38; the lead's
   brief calls it seat D's: the LOG says seat C) and seat D's K = 3 floors. They enter no fit, band or item.
7. **Not blind on the instruments.** The instruments are the sealed rung-3 ones, unchanged; the new search settings
   were chosen from the probes above and from the rung-3 cost curves.

## 1. Object and question

- Channel: Chen-Sakai grabbag, K = 2, M retained balls; W(y=1|x,s) = (s+x)/(M+1), s' = s+x-y (src/arxiv-2611.24700.txt:398-405, eq. (12)).
- Proved facts used to judge the nulls: C^fb_{M,2} < 15.51 (M+1)^(-2/3) for every M >= 1 (:520, eq. (19)), so C_M -> 0;
  0.0253 (M+1)^(-2/3) <= C_{M,2} for M >= 216 (:567, eq. (25)).
- C_M: no feedback, worst initial state (criterion (14)); C^fb_M: noiseless strictly causal feedback, worst initial state.
- Scaled capacity t_M = M^(2/3) C_M. The lead's form C_M = a M^(-2/3)(1 + b/M + ...) gives
  (M + c)^(2/3) C_M = a (1 + (b + 2c/3)/M + ...), so the crossover shift is c* = -3b/2.
- Seen data (sealed): feedback M = 1..5 from <LAB>/ladder/gl3a/pred_gl3a.json (seal eece89e8b1); no feedback
  M = 2..6 from <LAB>/ladder/gl3b/seal/plan_gl3b.json (seal af12da87d9), M = 1 from the same plan (PF_LB1
  floor 0.574129234755, published ceiling 0.574968285761).

## 2. Predictions (PRED-GL4.json; every number printed by code, lower ends ROUND_FLOOR, upper ends ROUND_CEILING)

Method (fit_gl4.py:137-168): set-membership fit. For a model linear in theta and a fit set S, P = {theta : L_M <=
f_theta(M) <= U_M for all M in S} by exact vertex enumeration in rationals; band(M') = [min, max] of f_theta(M') over
P. Scaled bounds are outward (40-digit rational enclosures of M^(2/3)), and every band is widened by 1e-15.

| model | form | fit set |
|---|---|---|
| A2 | t_M = a + d/M | M >= 2 (infeasible with M = 1) |
| A3 | t_M = a + d/M + e/M^2 | all M |
| **T** | hull(A2 band, A3 band): the lead's conjectured form "M^(-2/3) times a series in 1/M with one or two correction terms" | - |
| N1 (theory-free) | C_M = p0 + p1/M + p2/M^2 | longest feasible suffix: fb 2..5, nofb 2..6 (both infeasible on 1..last) |
| N3 (theory-free) | C_M = q0 + q1 M^(-1/3) + q2 M^(-2/3) | longest feasible suffix: fb 1..5, nofb 2..6 (nofb infeasible on 1..6) |
| N1L3, N3L3 | the same, through the last three seen brackets only (doctrine #23 literal form) | descriptive |
| N2 (rival correction) | t_M = a + e M^(-1/3) + f M^(-2/3) | fb 2..5 (infeasible on 1..5), nofb 1..6; descriptive |

Fitted parameters (theta ranges over the polytope, outward 9 dp):

| fit | set | vertices | theta ranges |
|---|---|---|---|
| fb:A2 | 2..5 | 4 | a [1.086370106, 1.089542454]; d [-0.456852137, -0.450469165] |
| fb:A3 | 1..5 | 8 | a [1.115540592, 1.120318252]; d [-0.610731129, -0.596321595]; e [0.175022915, 0.184654790] |
| fb:N1 | 2..5 | 8 | [0.109467625, 0.131832051]; [1.221675697, 1.338066160]; [-0.944125502, -0.800754051] |
| fb:N3 | 1..5 | 8 | [-0.520790113, -0.507430428]; [1.788772549, 1.819038016]; [-0.604005991, -0.587100207] |
| nofb:A2 | 2..6 | 4 | a [0.799112596, 0.811445144]; d [-0.267464047, -0.241075037] |
| nofb:A3 | 1..6 | 10 | a [0.807158434, 0.825398359]; d [-0.340310883, -0.281304225]; e [0.048275025, 0.089880810] |
| nofb:N1 | 2..6 | 8 | [0.068443563, 0.101297046]; [0.893481752, 1.075221453]; [-0.716487108, -0.482249637] |
| nofb:N3 | 2..6 | 8 | [-0.334799091, -0.101035580]; [0.493382288, 1.149173395]; [-0.238694203, 0.217336334] |

**Two facts the table does not hide.** (i) A2 is already refuted by the seen data at M = 1 (infeasible on 1..5 and
1..6), yet its band sits inside the scored T; it sets only T's low end, which matters only for the P items.
(ii) N1 and N3 contradict the proved C_M -> 0 (eq. (19), :520): the N3 constant q0 is in [-0.5208, -0.5074] (fb), so
N3 predicts C <= 0 near M ~ 31 (referee, rough), and N1 has p0 ~ 0.11 > 0. They test the seen-data shape only.
fit_gl4.py:117-118 uses the LOWER 40-digit enclosure of M^(-1/3) and M^(-2/3) as the model basis (its docstring
calls the method outward; for the basis it is not). Bound: fit_gl4_rival.py solves every model with an irrational
feature twice, with the lower and with the upper enclosure, and every band end moves by at most 1e-30
(RIVAL-GL4.json "perturbation", including the PRED models fb:N3:1..5 and nofb:N3:2..6), far below the 1e-15
widening; the referee's exact-basis run agrees to 15 digits. This is an empirical bound over the two enclosure ends,
not a proof; fit_gl4.py is not edited because its sha is in the PRED provenance.

**Crossover shift c* = -3d/(2a)** (descriptive; the lead's target; PRED-GL4.json "cstar", 6 dp outward [ROUND_FLOOR, ROUND_CEILING]): feedback A2 [0.621983, 0.628960], A3 [0.801837,
0.817712]; no feedback A2 [0.452517, 0.494422], A3 [0.522767, 0.618449]. The seen data do NOT pin c*: the two
correction structures that both fit give disjoint c* ranges for feedback. Rung 3 already shows c* in (0, 1) for both
channels (c = 0 rises, c = 1 falls or peaks); a sharper number needs the A2/A3 decision below.

**Feedback bands, C^fb_M** (M = 4, 5 are narrowing targets inside the sealed brackets; M = 6, 7 are new):

| M | T (scored) | A2 | A3 | N1 | N3 | N1L3 | N3L3 | N2 |
|---|---|---|---|---|---|---|---|---|
| 4 | [0.386434060890, 0.388586409593] | [0.386434060890, 0.387059736637] | [0.387881100268, 0.388586409593] | [0.384976321822, 0.387487358639] | [0.385432094822, 0.386434794238] | [0.384976321822, 0.389115410536] | [0.384976321822, 0.389115410536] | [0.384976321822, 0.388614573762] |
| 5 | [0.340721692861, 0.343896073131] | [0.340721692861, 0.341370031139] | [0.343115972670, 0.343896073131] | [0.339315837627, 0.344137028315] | [0.336422629537, 0.337864657952] | [0.335408556843, 0.344137028315] | [0.335408556843, 0.344137028315] | [0.337287986585, 0.344137028315] |
| 6 | [0.306273226620, 0.310018650677] | [0.306273226620, 0.306911798629] | [0.309218020551, 0.310018650677] | [0.306252943992, 0.313201499036] | [0.297339798960, 0.299163729403] | [0.292468432118, 0.316297091256] | [0.288637671272, 0.316252151137] | [0.301196401014, 0.310752409715] |
| 7 | [0.279292699190, 0.283343206394] | [0.279292699190, 0.279910437633] | [0.282546409524, 0.283343206394] | [0.281352066903, 0.290015231114] | [0.265066216865, 0.267224330283] | [0.258301948449, 0.296110813902] | [0.247664721573, 0.296017904197] | [0.272903770244, 0.284502355356] |

**No-feedback bands, C_M** (M = 4..6 narrowing targets; M = 7, 8, 9 new):

| M | T (scored) | A2 | A3 | N1 | N3 | N1L3 | N3L3 | N2 |
|---|---|---|---|---|---|---|---|---|
| 4 | [0.293210371205, 0.296025766264] | [0.293210371205, 0.295486424107] | [0.293609495304, 0.296025766264] | [0.292468482301, 0.295869780426] | [0.292752074979, 0.296025766264] | [0.292468482301, 0.296025766264] | [0.292468482301, 0.296025766264] | [0.293890832870, 0.296025766264] |
| 5 | [0.256803363233, 0.260234883120] | [0.256803363233, 0.259216051877] | [0.257463756299, 0.260234883120] | [0.254828369612, 0.261358862009] | [0.254672871423, 0.261824112853] | [0.254096021260, 0.262410943264] | [0.254096021260, 0.262410943264] | [0.257999909706, 0.260832651844] |
| 6 | [0.229845592194, 0.233553470158] | [0.229845592194, 0.232248545814] | [0.230657828711, 0.233553470158] | [0.227744719185, 0.236814847515] | [0.225326042221, 0.236304211267] | [0.225326042221, 0.236814847515] | [0.225326042221, 0.236814847515] | [0.231384584691, 0.234668744313] |
| 7 | [0.208966773028, 0.212777199289] | [0.208966773028, 0.211306749095] | [0.209864215229, 0.212777199289] | [0.207424442203, 0.219095466371] | [0.200711078563, 0.216276716071] | [0.190487500654, 0.229698248922] | [0.186881275057, 0.232178669514] | [0.210726699938, 0.214308119630] |
| 8 | [0.192244554282, 0.196065971444] | [0.192244554282, 0.194503034305] | [0.193187425883, 0.196065971444] | [0.191651133939, 0.205447113819] | [0.180114056426, 0.199989647252] | [0.159792556528, 0.227219368617] | [0.149245207093, 0.234496341640] | [0.194144736470, 0.197923786140] |
| 9 | [0.178500424484, 0.182283680073] | [0.178500424484, 0.180673056809] | [0.179464639441, 0.182283680073] | [0.179067093867, 0.194619096386] | [0.162498749118, 0.186388749867] | [0.133212910830, 0.226985317203] | [0.113248545244, 0.240796345399] | [0.180487231859, 0.184397394510] |

**Feedback step signs of s_M = (M+1)^(2/3) C^fb_M** (range of s_{M+1} - s_M over each polytope, 9 dp):

| step | T (scored where certified) | A2 | A3 | N1 | N3 |
|---|---|---|---|---|---|
| 3->4 | undecided [-0.004202103, 0.000825852] | down [-0.004202103, -0.003638167] | **up** [0.000029066, 0.000825852] | down [-0.009730109, -0.001948296] | down [-0.007131870, -0.005465509] |
| 4->5 | down [-0.004901807, -0.000713739] | down | down | undecided [-0.005281384, 0.004124515] | down |
| 5->6 | down [-0.004290875, -0.001066796] | down | down | **up** [0.000276936, 0.009784603] | down |
| 6->7 | down [-0.003576571, -0.001080193] | down | down | **up** [0.004735120, 0.013960891] | down |

So the lead's possible peak: A2 puts it at M = 3 (s_4 < s_3), A3 at M = 4 (s_4 > s_3 by at most 8.3e-4). Both say
the scaled feedback sequence falls from M = 4 on; the theory-free N1 says it turns back up at M = 5.

## 3. Where the theory and the nulls differ by more than the band (doctrine #23; rescoped after REFEREE-GL4)

Gaps are between the bands, computed exactly (PRED-GL4.json "disjoint"), printed rounded DOWN (each is an "at least" gap):

| point | T vs N1(2..last) | T vs N3(1..5 fb, 2..6 nofb) | A2 vs A3 |
|---|---|---|---|
| fb M = 4 | overlap | overlap (by 7.3e-7: T low 0.386434060890 vs N3 high 0.386434794238) | gap 8.21e-4 |
| fb M = 5 | overlap | **gap 2.857e-3** | gap 1.745e-3 |
| fb M = 6 | overlap | **gap 7.109e-3** | gap 2.306e-3 |
| fb M = 7 | overlap | **gap 1.2068e-2** | gap 2.635e-3 |
| nofb M = 4..9 | overlap | overlap | overlap |

**Scored E items = CONTROL "N3(1..5) excluded" at feedback M = 5, 6, 7 (frozen; not evidence for T).** N3(1..5)
lies BELOW T at all three, so the item is decided by the certified FLOOR: WIN iff L_M > N3 high end (0.337864657952,
0.299163729403, 0.267224330283) and the bracket still meets T. A WIN shows the seen table is not a quadratic in
M^(-1/3) through M = 1; it is NOT evidence for the M^(-2/3) law over a theory-free extrapolation (referee Sec. 2).
fb M = 5 is in-sample (both T and N3 were fitted through the sealed M = 5 bracket). Every other point is consistency
only (P items). The literal "last three points" nulls (N1L3, N3L3) contain T at every new point and are reported only.

**3a. POST HOC context bands (fb, C^fb_M; RIVAL-GL4.json "context"; my code, the referee's alternatives):**

| model | fit set | M = 4 | M = 5 | M = 6 | M = 7 |
|---|---|---|---|---|---|
| N3 | 2..5 | [0.384976321822, 0.389115410536] | [0.335408556843, 0.344137028315] | [0.295393266130, 0.309182494345] | [0.262218016666, 0.280790610101] |
| N3 + 1/M | 1..5 | [0.385018362175, 0.388993865608] | [0.335408556843, 0.344137028315] | [0.295080126666, 0.310166038015] | [0.261469889663, 0.283140411587] |
| N1 + 1/M^3 | 1..5 | [0.384976321822, 0.388075862706] | [0.337789168587, 0.344137028315] | [0.302718987880, 0.312218941980] | [0.275788404219, 0.287952720677] |
| N2 | 2..5 | [0.384976321822, 0.388614573762] | [0.337287986585, 0.344137028315] | [0.301196401014, 0.310752409715] | [0.272903770244, 0.284502355356] |
| A4 = A3 + 1/M^3 | 1..5 | [0.384976321822, 0.388722934848] | [0.337524582662, 0.344137028315] | [0.301855650405, 0.310526172473] | [0.274066191697, 0.284033086506] |

Every one of these meets T at M = 5, 6, 7 (T = [0.340721692861, 0.343896073131], [0.306273226620, 0.310018650677],
[0.279292699190, 0.283343206394]); A4 also meets N3(1..5) at M = 5. These agree with the referee's bands to every
printed digit (ref_gl4.out). The no-feedback context bands are in RIVAL-GL4.json; all overlap T at every new M.

**3b. The live question: A3 versus N2 (DESCRIPTIVE, not scored; the widths a separate, later sealed floor bar would aim at).** N2,
t_M = a + e M^(-1/3) + f M^(-2/3), respects C -> 0 and differs from A3 only in the correction structure. Both are fitted
by the same set-membership method on the same fit set (RIVAL-GL4.json "rival"). They OVERLAP at every new M on every
common fit set. What a certified bracket [L, U] would need in order to exclude one of them while meeting the other
(an exclusive zone: the bracket must lie inside it, so its width must be at most the zone width):

| channel, fit sets | M | A3-only zone (excludes N2) | N2-only zones (exclude A3) |
|---|---|---|---|
| fb, A3(1..5) [the frozen T component] vs N2(2..5) | 4 | none (A3 nested in N2) | below w 2.905e-3 (U <= 0.387881100268); above w 2.8e-5 (L >= 0.388586409593) |
| | 5 | none | below w 5.828e-3 (U <= 0.343115972670); above w 2.41e-4 (L >= 0.343896073131) |
| | 6 | none | below w 8.022e-3 (U <= 0.309218020551); above w 7.34e-4 (L >= 0.310018650677) |
| | 7 | none | below w 9.643e-3 (U <= 0.282546409524); above w 1.159e-3 (L >= 0.283343206394) |
| fb, A3(2..5) vs N2(2..5) (same set; N2 infeasible on 1..5) | 4 | above w 1.17e-4 (L >= 0.388614573762) | none |
| | 5 | none | below w 6.35e-4 (U <= 0.337922800817) |
| | 6 | none | below w 1.476e-3; above w 2.79e-4 |
| | 7 | none | below w 2.322e-3 (U <= 0.275225818534); above w 5.68e-4 (L >= 0.283933974707) |
| nofb, A3(1..6) vs N2(1..6) (same set) | 4 | below w 2.81e-4 (U <= 0.293890832870) | none |
| | 5 | below w 5.36e-4 (U <= 0.257999909706) | above w 5.98e-4 (L >= 0.260234883120) |
| | 6 | below w 7.27e-4 (U <= 0.231384584691) | above w 1.115e-3 (L >= 0.233553470158) |
| | 7 | below w 8.62e-4 (U <= 0.210726699938) | above w 1.531e-3 (L >= 0.212777199289) |
| | 8 | below w 9.57e-4 (U <= 0.194144736470) | above w 1.858e-3 (L >= 0.196065971444) |
| | 9 | below w 1.023e-3 (U <= 0.180487231859) | above w 2.114e-3 (L >= 0.182283680073) |

Zone ends are the band ends of RIVAL-GL4.json (12 dp, outward); widths are differences of those printed ends,
rounded to 3-4 figures (UNTESTED rounding direction; they are targets, not bounds). Reading:
- **Feedback, against the frozen T: no outcome can favour A3 over N2(2..5).** But fb N2 on 1..5 is INFEASIBLE (RIVAL-GL4.json "infeasible"; referee R2 confirms), so whether M = 1 belongs to the asymptotic regime decides A3 against N2 on feedback: with M = 1, N2 is already out (like A2); without it, no reachable bracket can favour A3. The A3(1..5) band is
  nested inside N2(2..5) at every new M; a bracket can only refute A3 (lie wholly below its low end, e.g. U_7 <= 0.282546409524 with width under
  9.6e-3, or wholly above its high end, width under 1.2e-3).
- **Same fit set (2..5)**: A3 can win only at M = 4, with a floor L_4 >= 0.388614573762 (the sealed rung-3 bracket
  already holds C^fb_4; width under 1.2e-4).
- **No feedback (1..6)**: both directions exist; the smallest decisive widths are 2.8e-4 (M = 4) to 1.0e-3 (M = 9) for
  A3, 6.0e-4 to 2.1e-3 for N2. The planned no-feedback widths (3.3e-3 to 1.9e-2) are 9x-19x too wide (planned width / decisive zone width).
- So a separating measurement needs: (i) to FAVOUR A3 over N2 on the feedback side, only the same-set comparison at
  M = 4 can do it (floor L_4 >= 0.388614573762, bracket under 1.2e-4); (ii) to REFUTE A3 the feedback bracket must sit
  wholly outside the A3(1..5) band: under 5.8e-3, 8.0e-3, 9.6e-3 wide below it, or under 2.4e-4, 7.3e-4, 1.2e-3 above
  it, at M = 5, 6, 7; (iii) no feedback, either direction: under 2.8e-4 to 2.1e-3. Projected widths with the sealed
  rung-3 instruments (Sec. 6) are 6.4e-3 to 2.0e-2 (fb) and 2.6e-3 to 1.65e-2 (nofb): none of these is reachable here.
Step evidence: 5->6 and 6->7 separate T (down) from N1 (up), but only a certified step counts (Sec. 6 says none is
reachable).

## 4. Instruments (sealed rung-3, run in place, sha-pinned in plan_gl4.json "pins", checked by item PIN)

| role | file | sealed by |
|---|---|---|
| feedback ceiling checker | <LAB>/ladder/gl3a/qcert.py (re-run inside the verdict, two log engines) | eece89e8b1 |
| feedback ceiling search | gl3a/ceil_float.py, qg.py, primal.py, graphs.py, mkcert.py (untrusted; any graph is valid) | eece89e8b1 |
| feedback floor | gl3a/floor/dp.py (search) -> gl3a/floor/make_scheme.py (search) -> gl3a/floor/cert.py (checker, = gl1 cert.py sha ec57adf7...) | eece89e8b1, 8c92f1788e |
| feedback floor null | gl3a/null_r1.py (closed form, R = 1, u = 1/2) | eece89e8b1 |
| no-feedback ceiling | <LAB>/ladder/gl2/seal/verify_collapsed_gb.py (Instrument A); gl3b/ceil_opt.py + gbm.py (search) | a4af418dcf, af12da87d9 |
| no-feedback floor | <LAB>/ladder/gl3b/seal/floor_cert.py (+ published cert_backward2.py, trapcommon.py); gl3b/floor_opt2.py (search) | af12da87d9 |
| predictions | gl4/fit_gl4.py, gl4/PRED-GL4.json | this bar |
| rival / context bands (descriptive, POST HOC to the referee) | gl4/fit_gl4_rival.py, gl4/RIVAL-GL4.json (pinned, not re-run) | this bar |
| driver / helper / verdict | gl4/run_gl4.sh, gl4/gl4util.py, gl4/verdict_gl4.py, gl4/plan_gl4.json | this bar |

Seat C and seat D methods are cross-checks only and are not run by this bar. TRICKS: T12 (exact order-k ceiling)
and T13 (tie-system counter) were checked (`lab.py tricks --file BAR-GL4.md`, Sec. 9): both are exact small-order
cells (T12 stalls above field degree 64-96; T13 is conditional on the tight set) and do not move the large-order
widths that limit this bar. DECLINED for the main run; T12's order-k exact cells remain the right tool for a
separate "exact low-order ceilings at M = 7..9" side item.

## 5. Settings (sealed in run_gl4.sh; dev settings for the plumbing dry run only)

| target | search | certify | timeout |
|---|---|---|---|
| fb floors | dp.py M N levels refine = 4 48 3 3; 5 32 2 3; 6 24 2 3; 7 16 2 3 (lattice R = N, D = 2^30) | make_scheme.py (policy dp) -> cert.py, exact | 7200 s per DP |
| fb ceilings | M = 6, 7: de Bruijn order 11 (2048 nodes), Clarabel; M = 4, 5 keep the sealed rung-3 ceilings | mkcert.py QB 40 HB 46, qcert re-check in the verdict | 900 s |
| nofb ceilings | ceil_opt.py --tmax 540, warm start from the previous k: M = 4 k 12 (from sealed T k11); 5, 6 k 9, 10 (from k8); 7 k 8, 9, 10; 8, 9 k 8, 9 | Instrument A on every k, best accepted kept; N1 on every k | 900 s |
| nofb floors | M = 4, 5, 6: the sealed GL3B inputs at N = 24, 23, 23; M = 7, 8, 9: floor_opt2 RL(8,6,1) --nopt 15 --nrep 16 --maxit 80, warm start from the previous M, N = 22 | floor_cert.py | 1200 s |
| floor nulls (nofb) | M = 7: claim + 1e-10 (N5) and the fair-coin input at N = 22 (N4) must REJECT | | 1200 s |

## 6. Cost curve and reach (projections are UNTESTED; probes in Disclosure 3)

- **fb DP** (the wall). Time ~ (grid points)^1.12 (probe M = 7: 6435 -> 19448 points, 40 s -> 139 s; M = 6 N = 12,
  18564 points, 76 s). Grid = C(N+M, M). Projected: M = 4 N = 48 (270,725 points) ~26 min; M = 5 N = 32 (435,897)
  ~45 min; M = 6 N = 24 (593,775) ~62 min; M = 7 N = 16 (245,157) ~40 min. Memory 0.5-0.7 GB at the probed sizes
  (rung 3: 0.61 GB at 118,755 points); projected under 3 GB. The planned N was NOT probed (over the 5-minute probe cap):
  timeouts are 2x-3x the projection.
- **fb floor reach** (gap to the truth ~ R^(-p), p = 1.2..2.1 from rung-3 and probe sequences): M = 4 ~0.3864; M = 5
  ~0.3377-0.3380 against the E threshold 0.337864657952 (coin flip); M = 6 ~0.2995-0.3000 against 0.299163729403
  (coin flip); M = 7 ~0.264 against 0.267224330283 (expected short by ~3e-3: E_fb_M7 expected UNRESOLVED).
- **fb ceilings**: M = 7 order 11 float 0.283599 (probe), so U_7 ~0.2836; M = 6 order 11 projected ~0.3105.
- **nofb**: ceiling time ~2x per order (M = 9 k = 8 206 s); floor time 2x per depth (M = 9: N = 20 51 s, N = 21 103 s;
  N = 22 ~205 s), memory 2.5-3.0 GB. Floor gain per depth step ~5.7e-4 at M = 9.
- **Total main run**: fb ~3.0-3.5 h (four DPs) + nofb ~1.7 h; one process at a time. Heavy: daytime only with chunked
  progress alerts (progress.log per step), else evening.
- **Projected widths** (targets in plan_gl4.json, each with ~10-25% headroom over the projection, doctrine #116): fb
  M = 4 2.7e-3 (target 3.2e-3), M = 5 6.4e-3 (7.5e-3), M = 6 1.1e-2 (1.3e-2), M = 7 2.0e-2 (2.4e-2); nofb M = 4
  2.6-3.0e-3 (3.3e-3), M = 5 ~5e-3 (7.0e-3), M = 6 ~8e-3 (1.0e-2), M = 7 ~1.2e-2 (1.5e-2), M = 8 ~1.4e-2 (1.7e-2),
  M = 9 ~1.65e-2 (1.9e-2; the probe bracket is 1.78e-2 at k = 8, N = 21). A missed width is FAILED, not moved.

## 7. Scored items (verdict_gl4.py; HOLD iff every scored item passes)

| id | statement |
|---|---|
| PIN | every pinned file in plan_gl4.json matches the run's hashes.txt |
| FIT | PRED-GL4.json in the run has the planned sha256 and the fit re-run in the run folder reproduces it byte for byte |
| PC_FB_M1 | qcert VALID on the sealed GL3A M = 1 certificate; log2(phi) (arb) <= U_1 and U_1 - log2(phi) <= 1e-11 |
| PC_NF_M1 | Instrument A on the published trapdoor k = 15 certificate prints 15 dp 0.574968285760847, PASS |
| N4_FB_M6, N4_FB_M7 | cert.py on the R = 1, u = 1/2 scheme: exact-pi enclosure of width <= 1e-12 contains the closed form sum_s Binom(M,1/2)_s I_s (null_r1.py), Poisson floor <= it |
| PLAN | the plan is loaded from ladder/gl4/plan_gl4.json (not the run copy) and the run copy has the same sha256; the verdict prints the sha256 of verdict_gl4.py, run_gl4.sh and plan_gl4.json (VERDICT.json "settle") for the lead to compare with the seal |
| X_FB_FLOOR_M (4..7) | every entry of plan_gl4.json fb.floors[M] is scored. Kind gl3a_cert: cert.py JSON VALID, header M, R = the planned lattice N (48, 32, 24, 16), D = 2^30, the step's rc = 0; at M = 5, 6, 7 (the E-deciding floors) cert.py is RE-RUN inside the verdict on scheme_fb_M.json and its output must equal the JSON exactly. The plan lists only these rung-3 floors. The bracket floor is the MAX over the passing entries (the code also accepts a kind cmd entry, a pinned checker run inside the verdict; no such entry is planned) |
| X_FB_CEIL_M (6, 7) | qcert.check VALID (re-run here), M as planned; N1_FB_CEIL_M: the same certificate with rho = U - 1e-12 REJECTS |
| X_NF_CEIL_M (4..9) | at least one planned order k accepted by Instrument A (header M, K = 2, k; PASS; rc 0); U = min accepted exact rho_up; N1_NF_M_k: each accepted certificate REJECTS rho_up(12 dp) - 1e-12, rc 1 |
| X_NF_FLOOR_M (4..9) | floor_cert PASS, rc 0, header M and planned N, published-kernel line equal to the pins; L = the 14-dp endpoint |
| N5_NF_M7, N4_NF_M7 | floor claim + 1e-10 REJECTED; fair-coin input at N = 22 against the claim REJECTED |
| BR, W_ch_M | bracket = [max(new L, sealed L), min(new U, sealed U)], L <= U, width <= target (fb 3.2e-3, 7.5e-3, 1.3e-2, 2.4e-2; nofb 3.3e-3, 7.0e-3, 1.0e-2, 1.5e-2, 1.7e-2, 1.9e-2) |
| P_ch_M | the bracket meets the T band (Sec. 2) at every scored M: FAILED if disjoint |
| E_fb_M_vs_N3 (M = 5, 6, 7) | CONTROL "N3(1..5) excluded" (not evidence for T; frozen): WIN: bracket meets T and misses N3(1..5); LOSS, UNRESOLVED (meets both) and BOTH_EXCLUDED all FAIL |
| MONO_fb_M->M+1 (M = 3..6), MONO_nofb_M->M+1 (M = 3..6) | CERTIFICATION items (scored; NOT predictions, Disclosure 5): strict decrease C_M > C_{M+1}, decided by the exact comparison L_M > U_{M+1} of the combined brackets (sealed rung-3 bracket where M has no new one). These are finitely many K = 2 instances (M = 3..7) of the property Chen-Sakai call open for all M (src/arxiv-2611.24700.txt:1684); they do not settle it. 7 of 8 scored MONO steps are certified before sealing (sealed rung-3 brackets or the dev run, Disclosure 5); only fb 6->7 is open. A missed step is FAILED |
| MONO_nofb_7->8, MONO_nofb_8->9 | DESCRIPTIVE ("certified if reached"): the same comparison, reported, listed under expected_false when false; a miss is a reach failure and says nothing about monotonicity |
| NOINC_fb_M->M+1 (M = 3..6), NOINC_nofb_M->M+1 (M = 3..8) | FALSIFICATION (scored, every step): FAILED iff a certified increase L_{M+1} > U_M appears, or on a missing bracket (recorded as error "missing bracket"). Where MONO is scored, NOINC follows from MONO plus BR: NOINC is new only at nofb 7->8, 8->9. Doctrine #21: a NOINC FAIL with valid certificates is a finding (a certified increase at K = 2), not an instrument fault |
| S_fb_M->M+1 (M = 3..6) | scored ONLY when the step sign is certified from the brackets (outward (M+1)^(2/3)) and T predicts a sign (4->5, 5->6, 6->7 down); then it must equal T's sign. 3->4 (T undecided) is descriptive: a certified sign there decides A2 (down) against A3 (up) |
| descriptive | D_ch_M_model_excluded for A2, A3, N1, N3 at every M; c*; N1L3/N3L3/N2 bands; the A3-vs-N2 zones of Sec. 3b (read off the final brackets by hand at settle, not scored) |

Every item is wrapped: a missing or malformed file fails that item only; VERDICT.json is always written, with real
bools and no default=str; descriptive items are listed under "expected_false" when false. The verdict refuses -O.
The verdict label is prefixed "PLANTED-" when PLANTED.txt exists and "DEV-" for dev settings.

## 8. Dry runs, planted errors, selftest (all on the current files, none in a sealed folder)

The first three runs used the pre-referee files (verdict_gl4.py 10a1cdfc77ca3e33..., run_gl4.sh a66d1ad2f661f749...,
plan_gl4.json 60d966fdce10ce62...); the revised selftest and the revised planted run use verdict_gl4.py e73373e460104d35...,
run_gl4.sh 5af22e1b9b7a26da..., plan_gl4.json 6c529e453c531bf1...; the MONO selftest and run use verdict_gl4.py
bdf5334ff55bda0d..., plan_gl4.json 1762c8951d5edb3b..., same run_gl4.sh; the MONO-split/NOINC selftest and run use verdict_gl4.py
a1dfd0d9db774e46..., plan_gl4.json fa4e2edf92e08bec..., same run_gl4.sh; the final verdict_gl4.py d8e007ff3cdc4f11... differs from a1dfd0d9 only in the selftest (one added plant, the consistent increase), so its selftest was re-run and the planted dev run was not; gl4util.py abf53ca6e58cf708..., fit_gl4.py and
PRED-GL4.json as in Disclosure 1 throughout. The dev runs compute only plumbing values at tiny settings (lattice R = 4..8, de
Bruijn order 6, ceiling order 5..6, floor depth 12); none of their numbers is a result and the verdict labels itself DEV.

| run | folder | result |
|---|---|---|
| verdict selftest (revised verdict) | ladder/gl4/selftest.log | PASS: the good synthetic set passes all 34 scored items (incl. MONO_fb_3to4, MONO_fb_4to5, MONO_nofb_6to7, NOINC_fb_3to4, NOINC_fb_4to5, NOINC_nofb_6to7; a descriptive MONO miss at fb 5->6 leaves it HOLD and is listed in expected_false) (feedback M = 4 floor = a real dev cert.py JSON + scheme, re-checked by re-running cert.py, plus a kind-cmd extra floor 0.386; the bracket floor is checked to be the max over the two, 0.386000000000); 19 planted bad sets (new: nofb M = 7 ceiling raised to 0.23 -> MONO_nofb_6to7; nofb M = 7 floor set to 0.24 -> NOINC_nofb_6to7; consistent certified increase U_7 = 0.25, L_7 = 0.24 -> BR and W pass; NOINC_nofb_6to7 fails, plus necessarily MONO_nofb_6to7 and P_nofb_M7 (any increase over U_6 0.236814847514 lies above the T band at M = 7); the selftest also checks nothing else flips) each fail their item(s) (new: floor rc 1, floor R, floor D, floor JSON edited so the cert.py re-run disagrees, extra floor checker exits 1, run copy of the plan edited -> PLAN), plus only bracket items that depend on them; PLANTED.txt gives PLANTED-HOLD on the good set; a string gate is refused |
| dev dry run | <LAB>/gl4_runs/GL4-20261219-062408-DEV (12.5 min, 0.8 GB peak) | DEV-FAILED by design: every PIN, FIT, control, null and certificate item PASSES (PIN 29/29, FIT byte-identical, PC_FB_M1, PC_NF_M1 0.574968285760847, N4_FB_M6 and _M7, all 4 X_FB_FLOOR, both X_FB_CEIL and their N1, all 6 X_NF_CEIL and X_NF_FLOOR, 6 N1_NF, N5_NF_M7, N4_NF_M7, every P item); all 10 W items and the 3 E items FAIL (dev widths 3.6e-3 .. 9.1e-2; E outcomes UNRESOLVED); the 4 step items are not certified |
| planted-error run | <LAB>/gl4_runs/GL4-20261219-063752-DEV-PLANTED | plants (PLANTED.txt): fb_ceil_M7 rho - 1e-9; f_M8.out deleted; floor_fb_M5 certified_lower "(negative)". Against the clean dev run exactly X_FB_CEIL_M7 (REJECT), X_FB_FLOOR_M5 (InvalidOperation, caught), X_NF_FLOOR_M8 (FileNotFoundError, caught) flip to FAIL, plus the dependants with no sealed fallback (BR and P at fb M = 7 and nofb M = 8). Every other item unchanged; VERDICT.json written |
| planted-error run, revised files | <LAB>/gl4_runs/GL4-20261219-070804-DEV-PLANTED (7.5 min) | verdict PLANTED-DEV-FAILED (label fix 4(c)); PLAN passes (run copy = ladder/gl4 plan, sha 6c529e453c531bf1), PIN 31/31, FIT byte-identical; X_FB_FLOOR_M4, _M6, _M7 pass with rc 0, R = planned dev R, D = 2^30, and cert.py re-run equal at M = 6, 7; the same three plants flip X_FB_CEIL_M7, X_FB_FLOOR_M5, X_NF_FLOOR_M8 plus the dependants with no fallback (BR/P/W fb M = 7, nofb M = 8, E_fb_M7); W and E items fail as in the clean dev run; VERDICT.json carries "settle" |
| planted-error run, with MONO items | <LAB>/gl4_runs/GL4-20261219-071851-DEV-PLANTED (7.3 min) | PLANTED-DEV-FAILED; PLAN, PIN 31/31, FIT pass; the same three plants fail; MONO fb 3->4, 4->5, 5->6 and nofb 3->4 .. 6->7 PASS at dev settings (smallest margin nofb 6->7, 3.696485e-3); MONO_fb_6to7, MONO_nofb_7to8 and MONO_nofb_8to9 FAIL with "missing bracket" because the plants removed the fb M = 7 and nofb M = 8 brackets |
| planted-error run, MONO split + NOINC | <LAB>/gl4_runs/GL4-20261219-073013-DEV-PLANTED (7.2 min) | PLANTED-DEV-FAILED; PLAN, PIN 31/31, FIT pass; same three plants fail; scored MONO fb 3->4..5->6 and nofb 3->4..6->7 PASS; every NOINC with both brackets present PASSES; MONO_nofb_7to8 and _8to9 are descriptive and appear under expected_false; MONO_fb_6to7 and NOINC fb 6->7, nofb 7->8, 8->9 FAIL with "missing bracket" (the plants removed the fb M = 7 and nofb M = 8 brackets) |
| warm-start chain | ladder/gl4/probes/p_chain.log | ceil_opt --init on a k = 5 law saved by --saveT, lifted to k = 6 at M = 7: parses, starts at the k = 5 value 0.2216295565 and improves (the main run's k -> k+1 path, not exercised by the dev run) |

Parse check: the dev run executed every distinct command form the main run uses (dp.py with GL1_OUT, make_scheme.py,
cert.py with lim 0 and 100, null_r1.py make, ceil_float.py db, mkcert.py, ceil_opt.py with and without --init and with
--saveT, Instrument A with and without --claim, floor_cert.py with and without --claim, floor_opt2.py --init, gl4util.py
ceilnull / floorclaim / floornull / plant); all claims are plain decimals (no scientific notation reaches argparse).
`bash -n run_gl4.sh` passes. The driver has no `set -e`; each step has its own timeout and .rc file.
Lint (lab.lint_bar + lint_seal_fields): 0 errors; remaining warnings are float prints in the untrusted search tools
ceil_opt.py / floor_opt2.py and bare asserts in the published kernel (all sealed or published files this seat may not
edit; every run is plain `py -3.11`, never -O). numcheck against PRED-GL4.json: 251 OK, 0 WRONG-DIRECTION, 7
AMBIGUOUS (the gap column, printed rounded down). `lab.py tricks --file BAR-GL4.md`: T13, T12 matched, declined (Sec. 4).

## Seal fields

- formula_ref: <LAB>/src/arxiv-2611.24700.txt:1666-1667; <LAB>/src/arxiv-2611.24700.txt:1684; <LAB>/src/arxiv-2611.24700.txt:567; <LAB>/src/arxiv-2611.24700.txt:398-405; <LAB>/src/arxiv-2611.24700.txt:520; <LAB>/ladder/gl4/verdict_gl4.py:216-254; <LAB>/ladder/gl4/verdict_gl4.py:332-393; <LAB>/ladder/gl4/fit_gl4.py:112-168; <LAB>/ladder/gl4/fit_gl4.py:170-196; <LAB>/ladder/gl4/fit_gl4.py:243-244; <LAB>/ladder/gl3a/qcert.py:155-173; <LAB>/ladder/gl3a/BAR-GL3A.md:26-39; <LAB>/ladder/gl1/BAR-GL1.md:15-37; <LAB>/ladder/gl3a/floor/cert.py:1-19; <LAB>/ladder/gl3a/null_r1.py:1-8; <LAB>/ladder/gl2/seal/PROOF-GL2.md:47-117; <LAB>/ladder/gl2/seal/PROOF-GL2.md:119-172; <LAB>/ladder/gl3b/seal/THEOREM-A-K.md:16-53; <LAB>/ladder/gl2/seal/verify_collapsed_gb.py:1-31; <LAB>/ladder/gl3b/seal/floor_cert.py:1-16
- calibrated_on: eece89e8b1 (GL3A HOLD, the feedback brackets every fit uses and the forms of the M = 1 qcert control and the R = 1 closed-form null); af12da87d9 (GL3B HOLD, the no-feedback brackets and the forms of the Instrument A control, the rho - 1e-12 null, the fair-coin null and the claim + 1e-10 null)
- depends_on: eece89e8b1, af12da87d9, a4af418dcf (GL2: Instrument A and Theorem A), 8c92f1788e (GL1: the floor instrument cert.py and its theorem chain)
- null_not_symmetry: N1 and N3 are different function classes (polynomials in 1/M and in M^(-1/3) for C itself, no M^(-2/3) factor), fitted to the same certified brackets; they predict different values (gaps at least 2.8e-3 to 1.2e-2 at fb M = 5..7), so neither is a relabelling, sign flip or reparametrisation of T; but both violate the proved C_M -> 0 (Chen-Sakai eq. (19), src/arxiv-2611.24700.txt:520), so they test the seen-data shape only and the E items are a CONTROL (N3(1..5) excluded), not evidence for T; the theorem-respecting rival N2 is descriptive (Sec. 3b); the instrument nulls change the certificate data (rho - 1e-12, floor claim + 1e-10), the input law (fair coin) or the scheme (R = 1, u = 1/2 closed form)
- target_form: brackets [L, U] as exact rationals, printed 12 dp (L ROUND_FLOOR, U ROUND_CEILING; nofb floors 14 dp ROUND_FLOOR); bands [lo, hi] 12 dp outward from PRED-GL4.json; scoring by exact interval intersection (doctrine #99: the bracket must MEET the band, never contain it)
- parameters: K = 2 fixed (the question is K = 2 only, lead's framing); feedback M = 4, 5, 6, 7; no feedback M = 4, 5, 6, 7, 8, 9; two theory forms (A2, A3) and two theory-free nulls (N1, N3) per channel (N3 scored as a CONTROL only); one descriptive rival (N2) and five POST HOC context fits; strict-decrease certification steps fb 3->4..6->7 and nofb 3->4..6->7 (scored), nofb 7->8, 8->9 (descriptive); no-increase falsification at fb 3->4..6->7 and nofb 3->4..8->9; lattice R = 48, 32, 24, 16; de Bruijn order 11; ceiling orders k = 8..12; floor depths N = 22..24
- instruments: <LAB>/ladder/gl4/run_gl4.sh <LAB>/ladder/gl4/verdict_gl4.py <LAB>/ladder/gl4/plan_gl4.json <LAB>/ladder/gl4/fit_gl4.py <LAB>/ladder/gl4/PRED-GL4.json <LAB>/ladder/gl4/fit_gl4_rival.py <LAB>/ladder/gl4/RIVAL-GL4.json <LAB>/ladder/gl4/gl4util.py <LAB>/ladder/gl3a/qcert.py <LAB>/ladder/gl3a/qg.py <LAB>/ladder/gl3a/primal.py <LAB>/ladder/gl3a/graphs.py <LAB>/ladder/gl3a/ceil_float.py <LAB>/ladder/gl3a/mkcert.py <LAB>/ladder/gl3a/null_r1.py <LAB>/ladder/gl3a/floor/cert.py <LAB>/ladder/gl3a/floor/dp.py <LAB>/ladder/gl3a/floor/make_scheme.py <LAB>/ladder/gl2/seal/verify_collapsed_gb.py <LAB>/ladder/gl3b/ceil_opt.py <LAB>/ladder/gl3b/gbm.py <LAB>/ladder/gl3b/floor_opt2.py <LAB>/ladder/gl3b/seal/floor_cert.py <V1-FLOOR>/cert_backward2.py <V1-FLOOR>/trapcommon.py
- tolerances: widths (fb 3.2e-3, 7.5e-3, 1.3e-2, 2.4e-2; nofb 3.3e-3, 7.0e-3, 1.0e-2, 1.5e-2, 1.7e-2, 1.9e-2) each 10-25% above the Sec. 6 projection, never "as tight as possible" (#116); ceil_opt --tmax 540 per order inside a 900 s step; band widening 1e-15, at least 1e9 below every band gap (smallest scored gap 2.857e-3); N1 offsets 1e-12 and N5 1e-10 are one unit of the printed last digit; N4_FB exact-pi width 1e-12 (rung 3 observed ~1e-15); PC_FB 1e-11 (observed 1.4e-12); STEPS in fit_gl4.py is the list of feedback step indices 3..6, not a tolerance; float prints in ceil_opt.py and floor_opt2.py (lint warnings) are untrusted search diagnostics, never a scored bound, and those sealed rung-3 files are not edited
- ceiling: the MONO items certify only C_M > C_{M+1} (no prediction) and are scored only where reach is expected (fb 3->4..6->7, nofb 3->4..6->7); nofb 7->8 (coin flip) and 8->9 (projected short ~3e-3) are descriptive; 7 of 8 scored MONO steps are certified before sealing; only fb 6->7 is open; NOINC is new only at nofb 7->8, 8->9; NOINC fails on a certified increase or on a missing bracket, and a NOINC FAIL with valid certificates is a finding (a certified increase at K = 2), not an instrument fault (doctrine #21); E_fb_M7 is expected UNRESOLVED -> FAILED (Sec. 6); a WIN excludes N3(1..5) only; N3(2..5) and N2 overlap T at M = 5..7 (Sec. 3a), and fb M = 5 is in-sample; the E controls need feedback floors within ~4e-3 (M = 5), ~7e-3 (M = 6), ~1.2e-2 (M = 7) of the T band; projected reach meets M = 5 and M = 6 only marginally and misses M = 7 by ~3e-3 (Sec. 6); no new no-feedback point can be evidence at any width reachable here; A3 vs N2 needs widths 1.2e-4 to 2.1e-3 (Sec. 3b), not reachable; fb N2 on 1..5 is INFEASIBLE (RIVAL-GL4.json "infeasible"; referee R2 confirms), so whether M = 1 belongs to the asymptotic regime decides A3 against N2 on feedback: with M = 1, N2 is already out (like A2); without it, no reachable bracket can favour A3
- toy_model: M = 1 feedback (log2 phi, PCVW) through qcert (PC_FB_M1) and M = 1 no feedback (published trapdoor ceiling) through Instrument A (PC_NF_M1); the R = 1 closed form through cert.py at the new M = 6, 7 (N4_FB); for the predictor, the verdict selftest scores synthetic brackets whose T/N3 outcome is known

## 9. Not reachable on this PC, and owed before sealing

- Not reachable: feedback widths under ~2e-3 at M >= 5 (needs a floor beyond the R^M lattice DP: the seat-B Q-graph
  genie-split floor, generalised to M >= 3, is the lever, and it is a NEW instrument, so not in this bar); the A2/A3
  decision (needs width < 8.2e-4 at fb M = 4); any certified sign for the SCALED feedback step s_{M+1} - s_M from 4->5 on (needs ~1e-3 widths
  at two neighbouring M; the unscaled decrease C_M > C_{M+1} is a different, easier item, MONO); any no-feedback
  evidence point; probably the nofb 8->9 decrease (descriptive, Disclosure 5).
- Owed: the lead's seal. GL4 seals with the rung-3 instruments only (lead decision); a new feedback floor
  instrument, if built, gets its own sealed bar aimed at the Sec. 3b widths and is not part of this one. A full-setting probe of one large DP before
  the main run if the lead wants the far end confirmed (skill item 12: the planned N were not probed, Sec. 6).
  The hostile referee on the null design is DONE (REFEREE-GL4.md); its fixes are in this revision.
