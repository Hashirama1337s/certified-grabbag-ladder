import Mathlib

/-!
Teeth control for PocketLemma.lean: same output-law identity but with the WRONG pocket coin
1/(M+1) (the negative control of check_pocket_v2.py). Expected: lab.py lean FAILS.
-/

namespace PocketLemmaControl

def ind {K : ℕ} (a b : Fin K) : ℚ := if a = b then 1 else 0

theorem output_law_wrong_coin (K M : ℕ) (z : Fin K → ℕ) (_hz : ∑ j, z j = M) (x h i : Fin K) :
    ((M : ℚ) / (M + 1)) * (((z i : ℚ) + ind x i) / (M + 1)) + (1 / (M + 1)) * ind h i
      = (((z i : ℚ) + ind h i) + ind x i) / (M + 2) := by
  have h1 : (M : ℚ) + 1 ≠ 0 := by positivity
  have h2 : (M : ℚ) + 2 ≠ 0 := by positivity
  field_simp
  ring

end PocketLemmaControl
