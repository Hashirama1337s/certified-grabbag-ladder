# BAR-GL4 amendment 1 (line-number convention only; sealed before any main-run data)

Parent: db05975881 (BAR-GL4). Lead, 2026-12-19. Changes no prediction, item, threshold, instrument or setting.

## In plain words
The parent's formula_ref cites src/arxiv-2611.24700.txt by editor/grep line numbers (lines split at "\n" only). The lab's
seal tool counts lines with Python splitlines, which also splits at form feeds and other separators in this PDF text
dump, so its echo at seal time showed unrelated lines. The cited text is the one quoted in the parent; this amendment
records the equivalent splitlines numbers so either reader lands on it. Mapping computed by a scratch script that
searched each quoted phrase under both conventions.

| cited text | grep line (parent) | splitlines line |
|---|---|---|
| "it is open whether both capacities are nonincreasing in M" | 1684 | 1707 |
| "... calls for a limit theorem" | 1666-1667 | 1689-1690 |
| eq. (19), C^fb_{M,2} <= ... < 15.51 (M+1)^(-2/3) | 520 | 528 |
| eq. (25) | 567 | 575 |
| eq. (12), W(i given z, x) | 398-405 | 404-411 |

## Seal fields
- formula_ref: <LAB>/src/arxiv-2611.24700.txt:1707; <LAB>/src/arxiv-2611.24700.txt:1689-1690; <LAB>/src/arxiv-2611.24700.txt:528; <LAB>/src/arxiv-2611.24700.txt:575; <LAB>/src/arxiv-2611.24700.txt:404-411
- calibrated_on: none - numbering amendment, no thresholds
- depends_on: db05975881
- null_not_symmetry: none - numbering amendment, no nulls
- target_form: none - numbering amendment, no targets
- parameters: none - numbering amendment, no parameters
