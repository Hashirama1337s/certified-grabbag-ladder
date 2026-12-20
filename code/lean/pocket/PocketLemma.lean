import Mathlib

/-!
# Pocket Lemma (Lemma 1): the two one-step finite identities, all K and M

Source: <LAB>/proof-allM/PROOF-ALLM-2026-12-19-v3.md l.84-95 (Lemma 1),
proof text in PROOF-ALLM-2026-12-19-v2.md l.38-45, items (a) and (b).
Kernel (Chen-Sakai eq. (12)) for an M-bag: W(i | z, x) = (z_i + 1{x = i}) / (M + 1),
where z is the state (a composition of M into K parts) and x the input colour.

Composite: M-bag (output Y') + one-ball pocket h + coin B ~ Bernoulli(1/(M+2)).
  B = 0 : output Y = Y', pocket unchanged.
  B = 1 : output Y = h, pocket := Y'.
In both branches the M-bag state moves to z' = z + e_x - e_{Y'}.

Checked here (one step, conditional on the current hidden state):
 (1) output law of the composite = (M+1)-bag kernel at T = z + e_h;
 (3) that law sums to 1 over the output colour;
 (2) T' = z' + e_{h'} equals T + e_x - e_Y in both coin branches.
NOT checked here: the induction over n / averaging over the hidden split (joint law of (Q, Y^n)).
-/

open Finset

namespace PocketLemma

/-- Indicator 1{a = b} as a rational. -/
def ind {K : ℕ} (a b : Fin K) : ℚ := if a = b then 1 else 0

/-- Unit vector e_a in ℤ^K. -/
def e {K : ℕ} (a : Fin K) : Fin K → ℤ := fun j => if j = a then 1 else 0

/-- Chen-Sakai (12) for a bag of N balls: W_N(i | z, x) = (z_i + 1{x = i}) / (N + 1). -/
def W (N : ℕ) {K : ℕ} (z : Fin K → ℕ) (x i : Fin K) : ℚ :=
  ((z i : ℚ) + ind x i) / ((N : ℚ) + 1)

/-- (1) Output law, raw form: with chance (M+1)/(M+2) the coin is 0 and the output is the
M-bag draw (law W_M(i | z, x)); with chance 1/(M+2) the output is the pocket colour h. -/
theorem output_law (K M : ℕ) (z : Fin K → ℕ) (_hz : ∑ j, z j = M) (x h i : Fin K) :
    ((M + 1 : ℚ) / (M + 2)) * (((z i : ℚ) + ind x i) / (M + 1)) + (1 / (M + 2)) * ind h i
      = (((z i : ℚ) + ind h i) + ind x i) / (M + 2) := by
  have h1 : (M : ℚ) + 1 ≠ 0 := by positivity
  have h2 : (M : ℚ) + 2 ≠ 0 := by positivity
  field_simp
  ring

/-- (1') Output law, kernel form: the composite's output law equals the (M+1)-bag kernel
W_{M+1}(i | T, x) at T = z + e_h (T a composition of M+1). -/
theorem output_law_kernel (K M : ℕ) (z T : Fin K → ℕ) (hz : ∑ j, z j = M) (x h : Fin K)
    (hT : ∀ j, T j = z j + (if h = j then 1 else 0)) (i : Fin K) :
    ((M + 1 : ℚ) / (M + 2)) * W M z x i + (1 / (M + 2)) * ind h i = W (M + 1) T x i := by
  have hTi : (T i : ℚ) = (z i : ℚ) + ind h i := by
    rw [hT i]; unfold ind; split_ifs <;> simp
  unfold W
  rw [hTi, output_law K M z hz x h i]
  push_cast
  ring

/-- T = z + e_h is a composition of M+1. -/
theorem T_sum (K M : ℕ) (z T : Fin K → ℕ) (hz : ∑ j, z j = M) (h : Fin K)
    (hT : ∀ j, T j = z j + (if h = j then 1 else 0)) : ∑ j, T j = M + 1 := by
  rw [Finset.sum_congr rfl (fun j _ => hT j), Finset.sum_add_distrib, hz]
  simp

/-- (3) The composite's output probabilities sum to 1 over i. -/
theorem output_law_sums_to_one (K M : ℕ) (z : Fin K → ℕ) (hz : ∑ j, z j = M) (x h : Fin K) :
    ∑ i, ((((z i : ℚ) + ind h i) + ind x i) / (M + 2)) = 1 := by
  rw [← Finset.sum_div, Finset.sum_add_distrib, Finset.sum_add_distrib]
  have s1 : ∑ i, ind h i = 1 := by simp [ind]
  have s2 : ∑ i, ind x i = 1 := by simp [ind]
  have s3 : ∑ i, (z i : ℚ) = M := by exact_mod_cast hz
  rw [s1, s2, s3]
  have h2 : (M : ℚ) + 2 ≠ 0 := by positivity
  rw [div_eq_one_iff_eq h2]
  ring

/-- The (M+1)-bag kernel itself sums to 1 (sanity, kernel form). -/
theorem W_sums_to_one (K N : ℕ) (T : Fin K → ℕ) (hT : ∑ j, T j = N) (x : Fin K) :
    ∑ i, W N T x i = 1 := by
  unfold W
  rw [← Finset.sum_div, Finset.sum_add_distrib]
  have s2 : ∑ i, ind x i = 1 := by simp [ind]
  have s3 : ∑ i, (T i : ℚ) = N := by exact_mod_cast hT
  rw [s2, s3]
  have h1 : (N : ℚ) + 1 ≠ 0 := by positivity
  rw [div_eq_one_iff_eq h1]

/-- (2), coin 0: output y = y' (the M-bag draw), pocket unchanged h' = h, z' = z + e_x - e_{y'}.
Then T' = z' + e_{h'} equals T + e_x - e_y with T = z + e_h. -/
theorem state_update_coin0 (K : ℕ) (z z' : Fin K → ℤ) (x h h' y y' : Fin K)
    (hy : y = y') (hh : h' = h) (hz' : z' = z + e x - e y') :
    z' + e h' = (z + e h) + e x - e y := by
  subst hy hh hz'
  abel

/-- (2), coin 1: output y = h (the pocket ball), pocket := y', z' = z + e_x - e_{y'}.
Then T' = z' + e_{h'} equals T + e_x - e_y with T = z + e_h. -/
theorem state_update_coin1 (K : ℕ) (z z' : Fin K → ℤ) (x h h' y y' : Fin K)
    (hy : y = h) (hh : h' = y') (hz' : z' = z + e x - e y') :
    z' + e h' = (z + e h) + e x - e y := by
  subst hy hh hz'
  abel

end PocketLemma
