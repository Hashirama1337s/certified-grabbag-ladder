# REFEREE-GL4-R2 (hostile referee, round 2, UNSEALED draft BAR-GL4; 2026-12-19)

This seat saw every target value; it was not blind. File hashes match the brief and Sec. 8: BAR aa25b5ef, verdict a1dfd0d9, plan fa4e2edf, run 5af22e1b, gl4util abf53ca6, fit 6f006558, PRED 8995057f, rival script 8f73a046, RIVAL 606fac7c. My own script: [a scratch folder on the lab machine, redacted], with its output in r2_rival.out in the same folder. It runs at 50 digits with exact-basis powers (no rational enclosure), uses its own vertex enumeration, and imports no lab code.

## In plain words
Every round-1 fix is in, and I re-ran the selftest myself: it passes. I rebuilt the rival comparison (A3 against N2) with my own code, and every zone width in Sec. 3b matches to the printed digits. The new step items (MONO, NOINC) are exact and I found no way for them to pass falsely, but they deliver less than they sound like. Seven of the eight scored MONO steps are already certified before sealing, so only fb 6->7 is open. Four wording fixes remain. One is a wrong number ("3x-20x"). One is an omitted seen-data fact: on feedback, N2 is already infeasible on M = 1..5 while A3 is not. None of the fixes needs new code or a new run. After those edits it is ready to seal.

## 1. Round-1 fixes applied: CORRECT
- **CONTROL relabel.** Done in Sec. 3, in the Sec. 7 E row, and in the verdict role string (verdict_gl4.py:345). "Lead's conjectured form" is used throughout. A2 being refuted at M = 1 is stated (Sec. 2 (i)). The POST HOC context bands are in Sec. 3a.
- **Magic-trick and ceiling lines.** Both are rescoped ("can exclude that one null. It cannot separate ...", lines 25-29; "a WIN excludes N3(1..5) only", line 33, and seal field `ceiling`).
- **Verdict fixes.**
  - 4a: rc == 0, R == planned, and D == 2^30 are checked, and cert.py is re-run at M = 5, 6, 7. That is plan recheck = true, verdict_gl4.py:228-234.
  - 4b: the plan is loaded from HERE, the run copy's sha is compared (PLAN), and the settle hashes are printed.
  - 4c: the PLANTED- prefix is applied (line 395).
- **Line numbers.** Every grep line number resolves (Sec. 5).
- **Perturbation.** The statement is honest. RIVAL "1E-30" comes from dstr(..., ROUND_CEILING, 30), so it reads as "<= 1e-30". It is labelled empirical, not a proof.
- **Selftest re-run.** I re-ran it myself under memcap 4: "selftest good: HOLD (34/34 scored items pass)", all 18 plants FAILED with their expected items, then "planted label: PLANTED-HOLD", "SELFTEST PASS", peak 0.42 GB. This is identical to selftest.log.
- **Weak plant (not blocking).** The `increase` plant sets the nofb L_7 = 0.24, above U_7, so BR_nofb_M7 fails too. It never tests a *consistent* certified increase. Fix: add a plant that sets U_7 = 0.25 and L_7 = 0.24, with BR passing and only NOINC_nofb_6to7 (plus W) failing.

## 2. RIVAL (A3 vs N2): CORRECT WITH FIXES
**Independent recomputation** (r2_rival.out), from a fresh fit of both models:
- fb A3(1..5) band at M = 4..7: [0.387881100268767, 0.388586409592663], [0.343115972670695, 0.343896073130683], [0.309218020551504, 0.310018650676135], [0.28254640952485, 0.283343206393501].
- fb N2(2..5) band at M = 4..7: [0.384976321823, 0.38861457376131], [0.337287986585328, 0.344137028314], [0.301196401014255, 0.310752409714846], [0.272903770244267, 0.284502355355676].
- At every M, the A3 band lies inside the N2 band ("A3 inside N2: True").

**Zone widths** (my value, then the bar's):

| M | below zone | bar | above zone | bar |
|---|---|---|---|---|
| 4 | 0.00290477844576666 | 2.905e-3 | 2.81641686469497e-5 | 2.8e-5 |
| 5 | 0.00582798608536684 | 5.828e-3 | 0.000240955183317198 | 2.41e-4 |
| 6 | 0.00802161953724873 | 8.022e-3 | 0.000733759038711471 | 7.34e-4 |
| 7 | 0.00964263928058285 | 9.643e-3 | 0.00115914896217508 | 1.159e-3 |

- Same fit set (2..5), M = 4: the A3-only zone above is 0.000117462769931986 (bar 1.17e-4).
- nofb (1..6): the favour-A3 zone at M = 4 is 0.000281337565703419 (bar 2.81e-4). The N2 zones from M = 5 to 9 run from 0.000597768723419904 to 0.00211371443678946 (bar 5.98e-4 to 2.114e-3).

**"On feedback, data can only refute A3."** This is true for the *frozen* bands. But I confirm that **fb N2 on 1..5 is INFEASIBLE** (no vertex; RIVAL "infeasible" agrees). So the seen certified data already favour A3 over N2 once M = 1 is admitted. The asymmetry comes entirely from fitting N2 without M = 1. The honest reading: "whether M = 1 belongs to the asymptotic regime decides A3 against N2 on feedback; with M = 1, N2 is already out (like A2); without it, no reachable bracket can favour A3."
- Fix, lines 22 and 238: add that sentence.
- Fix, lines 22 and 244: "3x-20x" is wrong. The planned widths divided by the decisive zone widths give 9.0x (M = 6, 9) to 18.6x (M = 9, A3 zone). Write "9x-19x".

## 3. MONO / NOINC: CORRECT WITH FIXES
- **Logic.** Both comparisons are exact Fractions on combined brackets. MONO is strict (L_M > U_{M+1}), so a tie FAILS. NOINC is `not (L_{M+1} > U_M)`. The sealed brackets are outward 12-dp strings, and the new bounds come from the sealed checkers' outward strings or exact rationals.
- **No false pass found.** An inverted bracket is stored in `br` before the raise (line 320, then 323), but BR is scored, so the run FAILS anyway. A missing bracket raises inside `guarded`, and the scored item FAILS. Dev settings cannot give a plain HOLD (DEV- label, and planned R, N and k are checked).
- **Content (doctrine #23).** These steps are already certified before sealing:
  - fb 3->4 and 4->5 (sealed);
  - fb 5->6 (dev U_6 0.314484778174 < L_5 0.335408556844);
  - nofb 3->4, 4->5 and 5->6 (sealed);
  - nofb 6->7 (dev margin 0.003696485).

  Only **fb 6->7** is open among the scored MONO items. Wherever MONO is scored, NOINC follows from MONO plus BR, so NOINC carries new content only at nofb 7->8 and 8->9. Disclosure 5 lists each step but never sums them up. Fix: add to Sec. 7 and the `ceiling` field: "7 of 8 scored MONO steps are certified before sealing; only fb 6->7 is open; NOINC is new only at nofb 7->8, 8->9."
- **Post-probe split.** It is disclosed honestly enough. Disclosure 5 and LOG 07:26 to 07:37 show that nofb 7->8 and 8->9 were scored in rev 3 and demoted after the projections, before any seal.
- **NOINC failing on a missing bracket.** This is the right rule: it is conservative and changes no verdict, because X/BR/P already fail. But the `ceiling` field says "NOINC can only fail on a certified increase", which contradicts Sec. 7 line 323. Fix: "NOINC fails on a certified increase or on a missing bracket (recorded as error 'missing bracket')". Add one line under doctrine #21: a NOINC FAIL with valid certificates is a finding (a certified increase at K = 2), not an instrument fault.

## 4. False-HOLD routes and overclaiming: CORRECT WITH FIXES
- I found no false-HOLD route beyond the round-1 ones that are now closed. The new floors at M = 4 are not re-run in the verdict (recheck false). They can only raise L_4, and MONO fb 4->5 is already sealed-certified, so this is acceptable.
- **Overclaim, Sec. 7 line 321.** "This is the monotonicity Chen-Sakai call open" is wrong as written. Replace it with: "finitely many K = 2 instances (M = 3..7) of the property Chen-Sakai call open for all M (:1684); they do not settle it."
- **Citations (OPENED, src/arxiv-2611.24700.txt).**
  - :1684 reads "Finally, it is open whether both capacities are nonincreasing in M."
  - :520 reads "CM,2 fb ≤ 4 · 12^(1/3) + 28/3 (M + 1)^(-2/3) < 15.51 (M + 1)^(-2/3) (19)", with "for every M ≥ 1" at :522.
  - :1666-1667: "Whether M^(2/3) C_{M,K} and M^(2/3) C^fb_{M,K} converge ... calls for a limit theorem".
  - :567: eq. (25).
  - :398: eq. (12).

  The bar's readings are faithful. Strict decrease is stronger than "nonincreasing", which is fine.

## 5. Seal-field lint: CORRECT
- All ten fields are one line each (BAR-GL4.md:363-372).
- Every formula_ref file:line resolves, and each lands on the intended text:
  - arxiv :1666-1667, :1684, :567, :398-405, :520;
  - verdict_gl4.py:216-254 (floors) and :332-393 (E, MONO, NOINC, S);
  - fit_gl4.py:112 (`def phi`), :170 (`def step`), :243-244 (T hull);
  - qcert.py:155 (`def check`);
  - the GL3A, GL1, GL2 and THEOREM-A-K section headers;
  - the cert.py, null_r1.py, verify_collapsed_gb.py and floor_cert.py docstrings.
- Every path in `instruments` exists.

## What blocks the seal
Wording only, with no code and no fit changes:
1. "3x-20x" becomes "9x-19x" (lines 22, 244).
2. State that fb N2(1..5) is infeasible, so M = 1 decides A3 against N2 (lines 22, 238).
3. Rescope the MONO "monotonicity" sentence (line 321), and add the "7 of 8 already certified; only fb 6->7 open" line.
4. Fix the contradiction between the `ceiling` field's NOINC wording and line 323.

After these edits it is **ready to seal**. The consistent-increase plant (Sec. 1) is recommended but does not block.

## Single next strike
Settle the M = 1 question that decides A3 against N2. Seal a short descriptive item that fits both forms on fb 1..5, 2..5 and 3..5 and reports which survives on each. Then aim the later rung-4b floor bar at the same-set M = 4 zone (L_4 >= 0.388614573762, width < 1.17e-4). That is the one place where feedback data could favour A3 without leaning on M = 1.
