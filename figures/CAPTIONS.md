# CAPTIONS

All three figures are drawn by `figures/make_figures.py`. Figures 1 and 3 read `data/atlas.json` only (built by
`tools/make_atlas.py` from the shipped certificate outputs); no number is typed into them. Figure 2 is a schematic with
no data. The numbers follow the order in README.md and PAPER.md.

## figures/ladder.svg (Figure 1, hero)
- **Point.** Every rung lower than the one before, and feedback above no feedback, at every bag size 1 to 9.
- **Caption.** Shannon capacity of the bag with feedback (blue) and without (orange), as certified brackets for M = 1
  to 9 balls (two colours; the brackets are thinner than the marks for small M), and the exact zero-error capacities
  with feedback (green, log2 lambda_M) and without (dashed, 1/(M+1)). For M = 1 to 8 the green error-free feedback
  rate lies above the whole orange bracket (Table T4b). Data: `data/atlas.json`.
- **Alt text.** Certified brackets for bags of 1 to 9 balls, with and without feedback, and the zero-error capacities
  with and without feedback.
- **Series and sources.** Blue bars: `fb_floor.M.value` to `fb_ceiling.M.value`. Orange bars: `nofb_floor.K2.M.value`
  to `nofb_ceiling.K2.M.value`. Green: `zero_error.C0F_by_M.M.round_down`. Dashed: 1/(M+1) (Ahlswede-Kaspi 1987,
  computed in the script). Annotation: `steps.fb_step.8` (printed to 5 decimals, truncated).

## figures/pocket_tower.svg (Figure 2, schematic)
- **Point.** Corollary H: a bag of M balls is a clean wire followed by M one-ball pockets.
- **Caption.** Schematic, no data. The tower of pockets (Corollary H of `proofs/POCKET-LEMMA.md`): a ball goes in,
  passes a clean wire and then one-ball pockets whose swap chances are 1/2, 1/3, ..., 1/(M+1); the result has exactly
  the law of the M-ball bag, feedback included. One pocket with a fair coin is Blackwell's trapdoor channel.
- **Alt text.** Schematic: a wire followed by pockets with swap chances 1/2, 1/3, 1/4 and 1/(M+1).
- **Series and sources.** None (schematic); the coin values are the formula 1/(m+2) for the pocket added at size m.

## figures/zero_error_counts.svg (Figure 3)
- **Point.** The exact zero-error counts at M = 4 sit between the proved bounds, and the sealed predictions held.
- **Caption.** Four balls, feedback on, zero errors: the exact number of messages N(T) that T uses can carry, between
  the proved bounds lambda^(T-4) and lambda^T with lambda = 2^(1/3). Green diamonds: values sealed as predictions
  before an independent solver computed them. Data: `data/atlas.json`.
- **Alt text.** Exact zero-error message counts at M = 4 against the proved bounds; the last six were sealed predictions.
- **Series and sources.** Points: `zero_error.4.N_T` (T = 1..18 game tables, `data/zero_error/game_N_M4_long.txt`;
  T = 19..20 ZE4 and T = 21..24 ZE5 verdicts, `data/zero_error/ze4_verdict.txt`, `ze5_verdict.txt`). Bounds:
  lambda = 2^`zero_error.C0F_by_M.4.round_down`. Labels 86 and 107: `zero_error.4.N_T` at T = 23, 24.
