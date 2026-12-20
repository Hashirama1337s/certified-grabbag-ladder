# REFEREE-FASTCERT (hostile referee, 2026-12-20)

Scope: fastcert.py 54b33bd3..., dd.py ea7b17a7..., selftest.py 203ef70c..., against pinned cert.py ec57adf7... (hashes re-verified). Nothing in fastcert/ was edited. My tests are in fastcert/referee/ (fuzz.py 22902b2e..., ddattack.py 46f00913..., unsup.py 699593e8...). Every run was memcapped (peak 0.41 GB) and used small schemes only.

## In plain words
The maths of fastcert holds up. I checked the double-double error bookkeeping line by line, and 252,000 adversarial checks against exact fractions found no violations. The rule "the true minimiser is always a candidate" is correct. The copied cert.py code really is verbatim. Across 230 fuzzed full-lattice schemes with hostile policies and h values, every VALID output matched cert.py field for field. There is one real hole: the built-in test hook (`--sabotage`), combined with two legal options, produces a **false VALID** certificate that leaves no trace in the output. There are also two crash and wording issues that need small fixes.

## Verdict: SOUND WITH FIXES (one BLOCKER for adoption as a scoring instrument; trivially fixable)

### BLOCKER
**B1. The test hook can emit an unsound VALID.** (fastcert.py:446-447, 478-503, 505-507, 596-597)
- `--sabotage=1 --cap=-1 --selfcheck=0` on gl4b/dev/rs_M3_R36.json gives `verdict: VALID` with certified_lower_exact **449038258111/1000000000000**. The true value, which cert.py and a clean fastcert both report, is **449038257111/1000000000000**. That is 1e-9 too high.
- Cause: with no candidates evaluated and no samples, the self-check set is empty. The options used are not written into the output JSON, so the output carries the normal instrument sha256.
- Fix:
  - (a) If `sabotage` is set, the verdict can never be VALID. Force FAULT at the end.
  - (b) Write every option (exact_pi_limit, cap, selfcheck, chunk, sabotage) into the `fastcert` block.
  - (c) Reject `cap < 0` and `selfcheck < 1`, or require the self-check set to be non-empty before VALID.

### FIX
**F1. The "non-finite dd routes to the exact path" design crashes instead.** (fastcert.py:527)
- `dd_floor = Fr(ref) + Fr(float(np.min(lo)))` raises an OverflowError whenever any reachable point has lo = -inf. In my fuzz this happened on every `ovf` case in exact mode.
- In all of those cases cert.py also crashed: Decimal InvalidOperation, because |values| > ~1e188 is beyond its prec-200 quantize. So no wrong certificate came out.
- Still, the advertised path never completes. Fix: take the minimum over `lo[ok]` only, and the same at lines 466-467.

**F2. The runtime self-check is weaker than it reads.** (fastcert.py:516)
- A FAULT fires only if the dd and arb enclosures are disjoint. Soundness needs dd_lo <= true <= dd_hi.
- Arb balls are about 2^-150 wide, far narrower than the dd widths, so the right test is `lo_a <= le and ue <= hi_a`. Raise FAULT on any failure; today `midout` is only counted. The observed midout is 0 on 20,002 x 2 bigcheck points, so the stronger test costs nothing.

**F3. Overclaim: "typical enclosure width about 2e-30".**
- That holds near the minimum. The recorded `max_dd_width` reaches **1.1102230246251565e-15** (M5_R32, rs_M3_R36, rs_M4_R64, rs_M4_R80), **1.3322676295501878e-15** (M5_R20, M6_R16) and **8.881784197001252e-16** (M7_R12).
- Cause: float quantisation of (value - ref) at points far from ref. This is harmless for the candidate step and explains the dd-only residual_max_upper drift. Reword.

**F4. Platform self-test is not wired in.** selftest.py is never invoked by fastcert.py. Fix: run a startup probe of about 1k TwoSum/TwoProd/ln cases (milliseconds) and record `probe: pass` in the output. A broken split (FMA contraction, x87) would then FAULT. I agree numpy ufuncs cannot contract across calls, so this is a guard, not a known bug.

### Claim-by-claim
1. **dd.py bookkeeping: CORRECT.**
   - add: two TwoSums are exact, and the two roundings of `c` and `c2` are charged U|.|.
   - mul: the dropped al*bl is charged with UP; propagation is aa*eb + bb*ea + ea*eb.
   - div_exact: d1 is exact (Sterbenz) but is charged anyway.
   - The tiny-product branch charges 4(aa+ea)(bb+eb). My bound on garbage Dekker output plus the true value is <= 4*aa*bb plus cross terms, so it is adequate, though only just, and only below 2^-590.
   - ETA = 2^-1000 is far larger than 8 x 2^-1075 per op. UP = 1+2^-40 is far larger than (1+u)^10.
   - lower_rel and upper_rel: a 4u margin plus nextafter covers the three roundings and the final subtraction, including at powers of two.
   - const: the rounding is directed with nextafter; arb radius is added (arb_to_dd).
   - ln: the true |t| <= 2^-9 (|256f - j| <= 1/2); the code tests 2^-8. REM = 2^-115 >= 2^-112/13.945. The alternating-series tail bound is valid for both signs.
   - Empirical check, ddattack.py: **0 violations in 252,000 corner checks**. Coverage: subnormal x normal, subnormal x subnormal, products in [2^-700, 2^-560], unnormalised lo, cancellation, div by integers up to 2^53 with subnormal numerators, directed conversion at |x| up to 2^300, and const across 2^-1100..2^900.
2. **Candidate argument: CORRECT.**
   - Soundness: lo(v*) <= res(v*) <= res(w) <= hi(w) for every w, so lo(v*) <= Ustar compares exact floats.
   - Bit-identity with cert.py additionally needs the arb radius of cert's argmin to be < (lo - Ustar)/2. This is not checked at run time; arb radius scales like 2^-160*|h|. Fix: flag `identity_guaranteed = max|h| < 2^40`.
   - Tie-break: the strict `<` over ascending original index matches `sorted(seen)`.
3. **Verbatim replica: CORRECT.** `diff` shows only the removed docstrings, the added `Unsupported` class, the index lookup (with an equality re-check, :381), and renamed locals c->cc and trans[i]->out.
4. **int64 safety and UNSUPPORTED: CORRECT.**
   - B <= 2Q; X, bary and R*B are <= R*Q < 2^62/(M+2).
   - Active vertices have digits in [0,R], since an active vertex implies rem > 0 implies base < R. Inactive keys are < 2^63.
   - unsup.py: Q = 2^61 and Q = 2^53 give UNSUPPORTED (cert.py VALID). Q = 2^53-2 and Q ≈ 3.4e15 give identical VALID outputs.
5. **Every cert.py check present: CORRECT WITH NOTES.**
   - Reachable-only closure, starts, duplicates, types and h finiteness are all present.
   - Divergences that never produce a false VALID:
     - REJECT reason strings and which row is named: fastcert checks all points before all policies (cert.py goes row by row), and uses BFS where cert.py uses DFS.
     - UNSUPPORTED is raised before the duplicates check.
     - An int h beyond float range gives REJECT where cert.py crashes.
   - Fuzz result over 396 runs (seeds 1-4, M=1..6, D in {1,2,3,7,1000,2^30}; policies random, extreme, 0, D, half, mirror-symmetric; h zero, random, 1e12, 1e290, 1.7e308, subnormal, ints up to 2^70, mixed, 2^110):
     - Exact mode: **230 VALID/VALID, 0 differing fields**. The other 34 were CRASH/CRASH.
     - dd-only (`cap=1`): 115 VALID/VALID with **0 cases of fastcert > cert.py**. 4 had a lower certified_lower: 3 with h ints > 2^53 (he = 1, so loose but sound), and 1 with h = 0 where cert.py gives 0 and fastcert -1/1000000000000 (a floor step). argmin and residual_max_upper differ as documented.
6. **Platform: CORRECT WITH FIX F4.** FTZ/DAZ would be covered by ETA. selftest's TwoProd test would catch a broken split, but it has to be run.

NOT CHECKED: the timing table (60-70x), runs at M=9/M=10 scale, and a constructed counterexample to bit-identity (claim 2). I argue that one needs |h| >~ 2^105 on a closed class; I did not build it.

## What blocks release
Only B1, before fastcert replaces cert.py in any sealed or scored run (per SPEEDUP-SC1 this is its own sealed instrument change). F1-F4 are small fixes.

## Single next strike
Apply B1 + F1 + F2 in a new file version. Then re-run run_controls.sh and the referee fuzz (`fuzz.py 1..4`), and add a `--sabotage` + `--cap=-1` + `--selfcheck=0` control that must end in FAULT.

## Round 2 (v2, fastcert.py 3d433af2..., v1 = fastcert_v1.py 54b33bd3...; dd.py ea7b17a7... unchanged)

Scope: only the v1->v2 diff. Hashes re-verified. Nothing outside fastcert/referee/ edited. New tests: referee/r2attack.py (a4d55156...), referee/r2b.py (26979037...), the CLI file referee/r2_singular.json -> r2_cli_sab.json, and a re-run of fuzz seed 1 (referee/fuzz_v2r2_s1.md). Every run was memcapped at 3 GB, peak 0.40 GB.

### In plain words
The v2 fixes do what they claim on the paths they touch. Non-finite points can no longer crash the run or drop out of a minimum that soundness depends on. The new high-precision self-check catches planted errors smaller than the 160-bit ball, and when it cannot decide, the verdict is FAULT. One hole survives. When the small-scheme stationary solve fails, an early `return out` skips the new "sabotage forces FAULT" line, so `--sabotage=1` still yields VALID. The value it prints is correct, so this is a broken guarantee about the test hook, not a wrong certificate.

### Per item
- **B1: FIXED for soundness, NOT FIXED for the stated guarantee.** The new issue is N1 below.
  - Option checks work through run(): `cap=True`, `selfcheck=1.0`, `sabotage=False` and `exact_pi_limit=None` all give FAULT. Negative and huge sabotage values give FAULT. Options are recorded on every path through run().
  - The empty self-check guard (:608) is reachable only as a backstop. In exact mode, the min-upper point is always a finite candidate. In dd-only mode, any non-finite point already gives UNSUPPORTED.
- **F1: FIXED.**
  - Points flagged nf get lo = -inf and hi = +inf. They are therefore always min/max candidates and go through the exact path.
  - dd-only mode raises UNSUPPORTED if any point is nf (:561 and :575). The `lo[ok]` minima only feed diagnostics and `rho_minus_dd_lower`, which soundness does not depend on.
  - One theoretical gap: a finite Rd whose `hi - ref` overflows to NaN is not flagged nf. I could not reach it. 480/480 runs with |h| between 4e307 and 1.2e308 gave UNSUPPORTED ("no reachable point has a finite dd bound"), because dd overflows first. If it were reached, `np.min(hi)` would give NaN, the candidate set would be empty, and the run would crash at `best[0]`. A crash, not a VALID.
- **F2: FIXED.**
  - The containment test is correct.
  - residual_hp recomputes H2, `A()` and ln 2 at ctx.prec, so the constants really are recomputed. The precision is restored in a `finally`.
  - It cannot create a VALID from an unsound case. It only replaces the self-check's ball with a narrower ball of the same real number; rho and the cache keep the 160-bit cert.py values.
  - Undecided after 2560 bits gives a violation, which gives FAULT.
  - Positive controls with h = 2^110, where the 160-bit radius is about 8.9e-16:
    - unshifted: VALID with 7 refinements.
    - Rhi shifted by 3e-16 (inside the 160-bit radius), 5e-16, 2e-15 or 1e-12: FAULT every time.
    - small h with lo shifted by 1e-29: FAULT.
  - Fuzz seed 1 re-run: 30 VALID/VALID, 0 FAST>CERT, 6 cert CRASH vs fast UNSUPPORTED. The 8 DIFFER rows are the documented ones (6 verdict/reason, plus 1 residual_max_upper and 1 argmin_point in cap=1 mode).
- **F3: FIXED** in Design item 3. However, REPORT.md:70 (Design item 6) still says the arb ball "must intersect". That is stale v1 wording; change it to "must be contained in".
- **F4: FIXED as a platform guard, with a coverage NOTE.**
  - Breaking two_prod (error term zeroed) gives FAULT: "probe failed in 1204 cases".
  - The ln part covers only **130 of 257** reduction buckets (205 random m). A +1e-25 corruption of table entry j = 100 passed the probe, and the run gave VALID on a scheme that never used that bucket. That is a table fault, not a platform fault, so it is out of F4's stated scope. Cheap fix: add one m per bucket to the probe (:465).
- **identity_guaranteed: CORRECT.**
  - With |h| < 2^40 and he = 0, cert.py's arb radius is about 2S·2^-160·2^40 ≈ 2^-114, which is below 2^-101.
  - The float comparison `lo <= Ustar + 2^-100` still admits cert's argmin. If ulp(Ustar) >= 2^-100, no float lies in (Ustar, Ustar + 2rad]. Otherwise the rounded margin is >= 2^-101.
  - Observed: rand, big (9.2e11) and mix give True; ints (8.7e20) and pow2big give False. The flag is conservative because hmax is taken over all points, not just reachable ones.

### New issues
- **N1 (FIX, must land before any sealed use): the sabotage guard is bypassed by an early return** (fastcert.py:640 returns before :650-651).
  - r2attack section A found 48 small schemes (h = 2^60+1, so he = 1 and the dd enclosure is wide) where the fmpq solve raises ZeroDivisionError. On every one of them, **`sabotage=1` gives VALID**.
  - The same happens from the CLI: `fastcert.py r2_singular.json 400 --sabotage=1` gives `"verdict": "VALID"`, certified_lower_exact `0`, exact_pi `ok: false`, with instrument sha 3d433af2....
  - The value equals the clean run's, because in small mode every point is exact. So this is not an unsound bound, but the REPORT claim "whatever else happens" is false.
  - Fix: in `run()`, after `certify` returns, `if kw.get('sabotage'): v = dict(verdict='FAULT', reason='SABOTAGE CONTROL ACTIVE', fastcert=v.get('fastcert', {}))`. Add the r2_singular control to out/guard.md.
- **N2 (NOTE): a non-integer positional exact_pi_limit crashes** (:687). `fastcert.py r2_singular.json abc` gives a ValueError traceback with no JSON, so "No fastcert CRASH remains" is too wide. Route it to FAULT the same way as `--options`.
- **N3 (NOTE): probe ln coverage** is 130 of 257 buckets (see F4).

### Verdict: SOUND WITH FIXES
I found no option combination, overflow path or refinement path that yields a VALID with a wrong bound. N1 must be fixed before fastcert replaces cert.py in any sealed run, because the sabotage control is the instrument's declared positive control. N2 and N3 are small.

### What blocks release
N1 only, as a one-line fix in run() plus the r2_singular control.

### Single next strike
Patch N1 and N2 into v3, add a 257-bucket ln probe, then re-run out/guard.md with r2_singular.json `--sabotage=1` (it must give FAULT) and fuzz seeds 1-4.
