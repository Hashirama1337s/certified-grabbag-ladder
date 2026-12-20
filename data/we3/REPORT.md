# WE-3 REPORT: how far is the median-split (Horstein bisection) rule from feedback capacity on the grabbag channel?

2026-12-20. Under SC1 2733be48f7. Prediction sealed first: PREDICTION.md, sha256
121dad78ae0c6fbdf4f521f06a482722b6a22c85cdc84ee35b200ed97125e06e.

## Short answer

Bisection does NOT reach capacity, not even at M = 1 (Blackwell's trapdoor channel). On the belief lattice, the
median rule's certified rate levels off about 0.011-0.0135 bit below capacity at M = 1, 2, 3 and stays there as the
grid gets finer. At M = 1 the plateau is 0.6807494 bit against log2 phi = 0.6942419, a miss of 0.01349 bit (about 1.9%).

What is certified and what is not:
- CERTIFIED (two-sided): each finite-R median lattice scheme. Its long-run rate sits between `certified_lower` and
  `residual_max_upper` (Odoni bounds, min and max of the rigorous Poisson residual). Those two numbers agree to
  about 1e-15, so each scheme's rate is pinned. Every tested scheme is certified strictly below capacity, because its
  upper value is below the release bracket's certified FLOOR. The gap column below is therefore a certified lower bound
  on that scheme's shortfall from capacity.
- NUMERICAL ONLY: the R -> infinity limit (the "true" unsnapped Horstein rule). It is backed by the plateau in R and by
  an independent unsnapped Monte Carlo (unsnapped.py, written from the channel definition, not from sc1gen or cert). No
  certified CEILING on the unsnapped rule's own rate exists here, so "the Horstein rule itself is suboptimal" is a
  strong numerical finding, NOT a certified theorem.

## Tools and controls

- Builder: ladder/sc1/sc1gen.py, policy `median` (and the planted `antimedian`), D = 2^30, r = 1.0 (default, unused by median).
- Scorer: fastcert v3, exact_pi_limit 0. Driver: we3/sweep.sh. Rows: we3/runs/table.tsv. Certificates: we3/runs/*.fc.json.
- cert.py cross-check (pinned ladder/gl3a/floor/cert.py) on 5 schemes. All 12-decimal floors are bit-identical to fastcert:
  median M1 R200 0.680712452485, M2 R40 0.529967321717, M2 R160 0.530890336145, M3 R20 0.433258153959;
  antimedian M2 R320 0.073898142772 (we3/runs/x_*.cert.json).
- Antimedian control (must certify far lower): M1 R1600 0.211001, M2 R320 0.073898, M3 R80 0.036984. PASS (0.40-0.47 bit below median).
- Lattice and certifier positive control at M = 1: the release M = 1 scheme (a different, optimised policy, R = 16000)
  certifies 0.694241912910 with the same certifier. The machinery reaches log2 phi, so the M = 1 shortfall belongs to the rule.
- Memory: every step ran under memcap 3 GB, one job at a time. Peak was 2.78 GB (gen M3 R280).

## Table (bits)

Bracket: M=1 [0.694241912910, 0.694241913632] (log2 phi = 0.694241913631); M=2 [0.542469330153, 0.542481386712];
M=3 [0.450084610960, 0.450586845460] (PAPER.md T1 / CLAIMS.md A1, A2).
"gap >= (cert)" = bracket floor - residual_max_upper (a certified lower bound on capacity minus this scheme's rate).
"gap to ceiling" = bracket ceiling - certified floor (the most it can be).

| M | R | points | certified floor | gap >= (cert) to bracket floor | gap to bracket ceiling |
|---|---|---|---|---|---|
| 1 | 50 | 51 | 0.680508818974 | 0.013733093935 | 0.013733094658 |
| 1 | 100 | 101 | 0.680716548060 | 0.013525364849 | 0.013525365572 |
| 1 | 200 | 201 | 0.680712452485 | 0.013529460424 | 0.013529461147 |
| 1 | 400 | 401 | 0.680741818086 | 0.013500094823 | 0.013500095546 |
| 1 | 800 | 801 | 0.680747093305 | 0.013494819604 | 0.013494820327 |
| 1 | 1600 | 1601 | 0.680749242665 | 0.013492670244 | 0.013492670967 |
| 1 | 3200 | 3197 | 0.680749292138 | 0.013492620771 | 0.013492621494 |
| 1 | 6400 | 6387 | 0.680749412723 | 0.013492500186 | 0.013492500909 |
| 1 | 12800 | 12779 | 0.680749407839 | 0.013492505070 | 0.013492505793 |
| 1 | 25600 | 25565 | 0.680749403260 | 0.013492509649 | 0.013492510372 |
| 2 | 20 | 217 | 0.528302970960 | 0.014166359192 | 0.014178415752 |
| 2 | 40 | 815 | 0.529967321717 | 0.012502008435 | 0.012514064995 |
| 2 | 80 | 3156 | 0.530677875699 | 0.011791454453 | 0.011803511013 |
| 2 | 160 | 12383 | 0.530890336145 | 0.011578994007 | 0.011591050567 |
| 2 | 320 | 49210 | 0.530901218317 | 0.011568111835 | 0.011580168395 |
| 2 | 640 | 195954 | 0.530899745961 | 0.011569584191 | 0.011581640751 |
| 2 | 1280 | 782378 | 0.530896600434 | 0.011572729718 | 0.011584786278 |
| 2 | 2560 | 3126249 | 0.530892948522 | 0.011576381630 | 0.011588438190 |
| 3 | 10 | 265 | 0.419070710014 | 0.031013900945 | 0.031516135446 |
| 3 | 20 | 1578 | 0.433258153959 | 0.016826457000 | 0.017328691501 |
| 3 | 40 | 10960 | 0.437655404263 | 0.012429206696 | 0.012931441197 |
| 3 | 60 | 35195 | 0.438392181359 | 0.011692429600 | 0.012194664101 |
| 3 | 80 | 81748 | 0.438497181773 | 0.011587429186 | 0.012089663687 |
| 3 | 100 | 157351 | 0.438579023280 | 0.011505587679 | 0.012007822180 |
| 3 | 120 | 269454 | 0.438669913429 | 0.011414697530 | 0.011916932031 |
| 3 | 160 | 631327 | 0.438769742258 | 0.011314868701 | 0.011817103202 |
| 3 | 200 | 1224477 | 0.438850456867 | 0.011234154092 | 0.011736388593 |
| 3 | 240 | 2106167 | 0.438880114927 | 0.011204496032 | 0.011706730533 |
| 3 | 280 | 3333899 | 0.438831019890 | 0.011253591069 | 0.011755825570 |
| 1 | 1600 anti | 1453 | 0.211000934091 | (control) | 0.483240979541 |
| 2 | 320 anti | 641 | 0.073898142772 | (control) | 0.468583243940 |
| 3 | 80 anti | 241 | 0.036984428684 | (control) | 0.413602416776 |

(Gaps are floored or ceiled at 12 decimals in the safe direction. Points = reachable lattice beliefs.)

## R -> infinity (NUMERICAL extrapolation, not certified)

The floor does NOT follow the SC2 law "deficit x R ~ 0.29-0.31". That law measured the distance to a smooth policy's
Monte Carlo rate at M = 8-10. Here the median floor converges quickly to its OWN limit, which sits below capacity.
- At M = 1, between R = 800 and R = 25600 the floor moves by only about 2.6e-6, and by about 1.7e-7 from R = 1600 on.
- At M = 2 and 3, the snapping makes the floor non-monotone in R (it peaks at R = 320 for M = 2 and at R = 240 for M = 3).

| M | limit estimate (band) | unsnapped MC (seed 1, rough, SE ~1e-4) | gap to capacity (band) |
|---|---|---|---|
| 1 | 0.6807494 +- 3e-7 | 0.680607 (200k steps) | 0.0134925 +- 3e-7 below log2 phi |
| 2 | 0.53088 +- 5e-5 (slow drift down after R = 320) | 0.530856 (400k) | 0.01159 +- 5e-5 below the bracket floor (bracket width 1.2e-5) |
| 3 | 0.43900 +- 2.5e-4 (a + b/R fit on R = 120..240 gives 0.4391; R = 280 dips) | 0.439038 (400k) | 0.0111 +- 2.5e-4 below the bracket floor (0.0116 +- 2.5e-4 to the ceiling) |

The unsnapped orbit is infinite at M = 1, 2, 3 (it exceeds 20000 / 2000 beliefs), so no exact unsnapped value was computed.

## M = 7 (descriptive only)

The SC1 sealed median scheme M7A (R = 24, cert.py) certifies 0.265762803759 (residual upper 0.265762803759227).
Against the joint bracket [0.270008538990, 0.283599151130] it sits 0.004245735231 below the floor (that floor is a
polished route-B policy) and 0.017836347371 below the ceiling. The gap is ARITHMETIC on certified numbers. Because the
M = 7 bracket is wide, this says little about capacity.

## Prediction scoring (PREDICTION.md, thresholds unchanged)

- P1 (M = 1 reaches log2 phi within 1e-4): **FAILED**. Plateau 0.0135 below. The WE-3 entry assumed bisection would hit
  log2 phi at M = 1 ("else the rule or the lattice is wrong"). The lattice is cleared by the release M = 1 scheme and by
  the unsnapped MC, so the rule is what misses.
- P2 (M = 2 plateaus below the bracket floor by 1e-4 .. 1e-2): **FAILED** on the upper threshold. It does plateau below,
  but by 0.0116 > 1e-2.
- P3 (M = 3, plateau below by 1e-4 .. 2e-2): **PASS** (about 0.011).
- P4 (antimedian at least 0.05 bit below median): **PASS**.

## Conclusion in plain words

The 1963 rule ("send the half that holds the most belief") is NOT the best strategy for a bag of balls. With 1, 2 or 3
hidden balls it loses about 0.011-0.0135 bit per use, about 2-2.5% of capacity, and a finer lattice does not close
that gap. For every finite lattice we ran, the shortfall is certified (the scheme's certified UPPER rate is below
capacity's certified FLOOR). For the ideal unsnapped rule it is numerical: the plateau in R plus an independent Monte
Carlo. The statement "Horstein bisection is strictly suboptimal" for the unsnapped rule would need a certified upper
bound on that rule's own rate, which we do not have. It is NOT shown as a theorem. This answers WE-3 negatively for
capacity-achievement, but a near-constant gap of about 0.011-0.013 bit across M = 1..3 is itself a curious regularity
(UNTESTED).

Possible next step (UNTESTED): at M = 1 the belief is one-dimensional. A certified upper bound on the unsnapped median
rule's rate could come from a monotone or interval enclosure of its belief chain. That would turn the M = 1 gap into a
theorem.
