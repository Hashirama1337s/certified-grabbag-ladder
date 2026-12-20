# REPRODUCE

## In plain words
Everything printed in this repository can be checked from the shipped files. There are three levels: check that the
files are the ones the lab used, rebuild every printed number from the shipped certificate outputs, and re-run the
checker programs on the shipped certificates.

## Requirements
Python 3.11 with numpy, scipy, python-flint, mpmath and matplotlib (figures only). Optional: gcc (the zero-error
solver), Lean 4 + Mathlib (the `.lean` files in `code/lean/`).

## 1. Files (seconds)
`python tools/check_pins.py` checks every file against `MANIFEST.sha256`, every pinned lab file against its ledger
sha256 (path-patched files are restored in memory first; see PATCHES.md), and lists the few files shipped with a
home-folder path or the owner's name removed (marked REDACTED).

## 2. Printed numbers (seconds)
`python tools/make_atlas.py` parses every certificate output in `data/` into `data/atlas.json` (floors rounded down,
ceilings up, margins down) and stops if any parsed value disagrees with the value its run printed.
`python tools/fill_numbers.py --check` then confirms that README.md, PAPER.md and CLAIMS.md print exactly those values.
`python figures/make_figures.py` redraws all three figures (Figures 1 and 3 from `data/atlas.json`; Figure 2 is a
schematic).

## 3. Checkers (`tools/reproduce.py`)

| Step | What it re-runs | Expected | Cost |
|---|---|---|---|
| fb_ceil_M1..M9 | `qcert.py` on `data/fb_ceiling/fb_ceil_M*.json` | VALID with the printed ceiling | seconds to minutes |
| nofb_ceil_K2_M2..M9, K3_M1..M3 | `verify_collapsed_gb.py --claim U` | claim ACCEPTED | seconds to minutes |
| nofb_floor_K3_M1..M3 | `floor_exact_K.py --claim L` | claim ACCEPTED | seconds |
| zero_error_recursion | `nstar.py`: recursion vs exhaustive game tables M = 1..6 | ALL TABLES MATCH | seconds |
| window_law_M4 | `wl_check.py`: window-law count vs exhaustive set size, T = 18..20, with two nulls | WINDOW-LAW CHECK PASS | about a minute |
| code_4_11 | `lead_check.py`: the 16-word length-11 code | 0 confusable pairs | seconds |
| pocket_lemma | `check_pocket_v2.py`: exact checks of the Pocket Lemma | ALL PASS | about a minute |
| slot_coupling | `code/pocket/slotcoupling_check.py`: coupled paths, exact start spreads, feedback negative control | ALL SANITY CHECKS PASS | about a minute |
| closed_forms | `code/zero_error/closedform/closedform_check.py`: lock-in certificates, M = 4, 5, 6 forms, exact to T = 3000 | ALL CHECKS PASS | seconds |
| (--full) nofb_floor_K2_M2..M9 | `floor_cert.py` on `data/nofb_floor/inputs/` | the printed 14-decimal floor | 2-3 min and up to 2.5 GB each |
| (--full) fb_floor_M1, M3..M9 | `cert.py` on the decompressed scheme (sha256 checked against `SCHEMES.json`) | VALID with the printed floor (M = 9: the earlier SC1 rung, 0.220009796735) | minutes each, several GB for M >= 4 |
| (--full) fb_floor_M9_SC2 | `cert.py` on `M9_SC2_B17.scheme.json.xz` (the headline M = 9 floor, sealed test SC2) | VALID, `certified_lower_exact` 224101184983/10^12 | about 21 min and 5.5 GB (sealed run: 1270 s, 5.47 GB) |
| (--full) fb_floor_M2_cert5 | `cert5.py` on the M = 2 genie-split scheme | the printed floor | about 4 GB |
| (--full) ze5_T24 | compile `ze5.c`, run to T = 24 (`lastonly`: full tables for T = 1..23, single piles at T = 24) | N(1..24) as in Table T4 | about 1 to 2 h on a desktop PC |

`python tools/reproduce.py` runs the quick tier; `--full` adds the heavy steps; `--only a,b` picks steps; `--work DIR`
sets the work folder. The work copy replaces the lab-path placeholders in the code by work-folder paths, so a
re-run `cert5.py` reports a different `cert_sha256` than the shipped output (the script hashes itself); the
certified values must agree exactly.

## The M = 9 feedback floor of SC2
The printed M = 9 floor comes from a scheme of 1,349,923 belief points, shipped xz-compressed as
`data/fb_floor/schemes/M9_SC2_B17.scheme.json.xz` (21 MB; 188 MB unpacked; sha256 of the unpacked file
`654f03cff999b1ad3093175eadbac7cbb85647da9bcb3cf6806af30bd2096ea4`, listed in `SCHEMES.json`). The full-tier step
`fb_floor_M9_SC2` unpacks it, checks that sha256, and runs `cert.py`, which must print VALID with
`certified_lower_exact` 224101184983/1000000000000 (about 21 minutes and 5.5 GB). Its certificate outputs are shipped
too (`data/fb_floor/M9_R17B.cert.json`, `.fastcert.json`, `.gbcheck.json`, with the search and re-solve logs
`.search.log`, `.reh.log`), and the sealed run's commands are in `data/seals/SC2/run_sc2.sh`. The earlier SC1 rung
(0.220009796735, `M9_R14B`) keeps its own scheme and step `fb_floor_M9`.

The search that found the scheme (route B17 of SC2; about an hour, up to about 6.3 GB) can be re-run from
`code/fb_floor/search/` in a work copy made by `tools/reproduce.py --work DIR` (which replaces the lab-path
placeholders; PATCHES.md): `python mkseed.py 9 6 median seed_B.npz`, `python rsdp2.py seed_B.npz 17 B17.raw.json
--iters 3`, `python reh.py B17.raw.json B17.scheme.json`. The search uses floating point, so a re-run on another
machine may give a different scheme; the shipped scheme is the one certified. Not re-run outside the lab.

## Search tools (not needed for checking)
`code/fb_floor/search/` (point-based value iteration on the belief lattice: `rsdp.py`, `rsdp2.py`, the SC1 drivers),
`code/fb_ceiling/search/` (Q-graph construction and the ceiling optimiser) and `code/nofb_ceiling/search/` are the
programs that found the schemes and certificates. They are shipped so the method can be re-used; their outputs are
not trusted without the checkers above.

## Lean
`code/lean/NstarRecursion.lean`, `ConcatFekete.lean`, `ClosedFormM4.lean` and `pocket/PocketLemma.lean` were checked
with Lean 4 + Mathlib (standard axioms only); the `.lab.txt` files are the lab's check records. `ZeroErrorTeeth.lean`
and `ClosedFormM4Teeth.lean` are negative controls with deliberately false statements, and their records show them
failing, as intended.
