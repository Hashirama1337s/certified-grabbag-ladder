import Mathlib

/-!
# Zero-error feedback recursion N* for the binary grabbag / permuting jammer (K = 2, known start)

Source: <LAB>/zeroerror/PROOF-C1-2026-12-19-v2.md, Section 1.

Note line (Definition): "Let N*(u) = 1 for 0 <= u <= M. For u >= M+1, let N*(u) = min over a+b = M+2,
a,b >= 1, of N*(u-a) + N*(u-b)."
  -> `IsNstar` (the defining equations, min written as "<= every split" and "= some split"),
     `Nstar` (a concrete definition), `Nstar_isNstar`, `IsNstar.unique`.

Note line (Lemma 2): "(i) N* is nondecreasing and >= 1. (ii) Property (P): N*(u) <= N*(u-a') + N*(u-b')
whenever a', b' >= 1, a'+b' <= M+2, and u-a', u-b' >= 0."
  -> `IsNstar.one_le`, `IsNstar.monotone`, `IsNstar.propP`.

Note line (Theorem B): "Let a0 = floor(M/2)+1, b0 = ceil(M/2)+1, and let lambda = lambda_M > 1 solve
lambda^-a0 + lambda^-b0 = 1. Then lambda^(T-M) <= N(T) <= lambda^T for all T >= 0. Hence C0F(M) = log2 lambda_M.
For even M this is 2/(M+2)."
  -> `IsNstar.le_lam_pow` (upper), `IsNstar.lam_pow_le` (lower, written lambda^T <= lambda^M * N(T), which is
     lambda^(T-M) <= N(T) multiplied by lambda^M > 0), `IsNstar.tendsto_rate` (log2 N*(T) / T -> log2 lambda),
     `rate_even` (even M: log2 lambda = 2/(M+2)).
  Here N is N*; the identification N(T) = N*(T) with the game value is Theorem A, NOT formalised.
  ceil(M/2) is written (M+1)/2 (natural division); lambda^-a is written lambda⁻¹ ^ a.

Note line (Fix F): "Claim: log2 lambda_M > 1/(M+1), i.e. lambda_M > mu := 2^(1/(M+1))." (for every M >= 1)
  -> `fixF_pow` (2 < lambda^(M+1)) and `fixF` (1/(M+1) < log2 lambda). The proof here is algebraic
     (AM-GM on lambda^-a0, lambda^-b0), not the note's Jensen step; the statement is the same.

Note line (Theorem C, arithmetic only): "M=2 log2(96)/15 = 0.4390 > 1/3; M=3 log2(49)/16 = 0.3509 > 1/4;
M=4 log2(27)/18 = 0.2642 > 1/5; M=5 4/18 = 0.2222 > 1/6; M=6 log2(12)/20 = 0.1792 > 1/7"
  -> `rate_gt_of_pow` and `thmC_M2` .. `thmC_M6`. The chaining N(T1+T2) >= N(T1) N(T2) is game semantics,
     NOT formalised here.

Note lines (tables, ZERO-ERROR-2026-12-19.md:46-51 and PROOF-C1 v2 Section 2): N* reproduces the game tables
M=1..5 and the M=4 sealed values "N(19..24) = 32, 43, 54, 64, 86, 107"; "N(20) = 43 is attained only by the
(2,4) split ... 2N(17) = 44"; "The two splits tie at T = 21 (54 = 54)".
  -> `table_M1` .. `table_M6`, `M4_T20_only_24split`, `M4_T21_tie`. These prove the N* values, not the game values.
-/

namespace ZeroError

/-- The defining equations of N* for bag size `M`: base `N u = 1` for `u ≤ M`; for `u ≥ M+1`, `N u` is the
minimum over splits `a + b = M + 2`, `a, b ≥ 1` (so `a ∈ [1, M+1]`, `b = M + 2 - a`) of `N (u-a) + N (u-b)`. -/
structure IsNstar (M : ℕ) (N : ℕ → ℕ) : Prop where
  base : ∀ u, u ≤ M → N u = 1
  le_split : ∀ u, M + 1 ≤ u → ∀ a, 1 ≤ a → a ≤ M + 1 → N u ≤ N (u - a) + N (u - (M + 2 - a))
  eq_split : ∀ u, M + 1 ≤ u → ∃ a, 1 ≤ a ∧ a ≤ M + 1 ∧ N u = N (u - a) + N (u - (M + 2 - a))

/-- A concrete N* (the min is `Finset.inf'` over `a ∈ [1, M+1]`; for such `a`, `(u-1)-(a-1) = u-a` and
`(u-1)-(M+1-a) = u-(M+2-a)`, written this way so that termination is evident). -/
def Nstar (M : ℕ) (u : ℕ) : ℕ :=
  if h : u ≤ M then 1 else
    (Finset.Icc 1 (M + 1)).inf' ⟨1, Finset.mem_Icc.mpr ⟨le_refl 1, by omega⟩⟩
      (fun a => Nstar M ((u - 1) - (a - 1)) + Nstar M ((u - 1) - (M + 1 - a)))
termination_by u
decreasing_by all_goals omega

theorem Nstar_isNstar (M : ℕ) : IsNstar M (Nstar M) where
  base u hu := by rw [Nstar]; simp [hu]
  le_split u hu a ha1 ha2 := by
    rw [Nstar, dif_neg (by omega)]
    have := Finset.inf'_le (fun a => Nstar M ((u - 1) - (a - 1)) + Nstar M ((u - 1) - (M + 1 - a)))
      (Finset.mem_Icc.mpr ⟨ha1, ha2⟩)
    beta_reduce at this
    rw [show (u - 1) - (a - 1) = u - a by omega,
      show (u - 1) - (M + 1 - a) = u - (M + 2 - a) by omega] at this
    exact this
  eq_split u hu := by
    obtain ⟨a, ha, heq⟩ := Finset.exists_mem_eq_inf' (s := Finset.Icc 1 (M + 1))
      ⟨1, Finset.mem_Icc.mpr ⟨le_refl 1, by omega⟩⟩
      (fun a => Nstar M ((u - 1) - (a - 1)) + Nstar M ((u - 1) - (M + 1 - a)))
    have h' := Finset.mem_Icc.mp ha
    refine ⟨a, h'.1, h'.2, ?_⟩
    rw [Nstar, dif_neg (by omega), heq]
    beta_reduce
    rw [show (u - 1) - (a - 1) = u - a by omega,
      show (u - 1) - (M + 1 - a) = u - (M + 2 - a) by omega]
namespace IsNstar

variable {M : ℕ} {N : ℕ → ℕ}

/-- Lemma 2 (i), first half: N* >= 1. -/
theorem one_le (h : IsNstar M N) : ∀ u, 1 ≤ N u := by
  intro u
  induction u using Nat.strong_induction_on with
  | _ u ih =>
    by_cases hu : u ≤ M
    · rw [h.base u hu]
    · obtain ⟨a, ha1, ha2, he⟩ := h.eq_split u (by omega)
      have := ih (u - a) (by omega)
      omega

theorem le_succ (h : IsNstar M N) : ∀ u, N u ≤ N (u + 1) := by
  intro u
  induction u using Nat.strong_induction_on with
  | _ u ih =>
    by_cases hu : u + 1 ≤ M
    · rw [h.base u (by omega), h.base (u + 1) hu]
    · by_cases hu' : u ≤ M
      · rw [h.base u hu']; exact h.one_le _
      · obtain ⟨a, ha1, ha2, he⟩ := h.eq_split (u + 1) (by omega)
        have h1 := ih (u - a) (by omega)
        have h2 := ih (u - (M + 2 - a)) (by omega)
        have e1 : u - a + 1 = u + 1 - a := by omega
        have e2 : u - (M + 2 - a) + 1 = u + 1 - (M + 2 - a) := by omega
        rw [e1] at h1
        rw [e2] at h2
        have := h.le_split u (by omega) a ha1 ha2
        omega

/-- Lemma 2 (i): N* is nondecreasing. -/
theorem monotone (h : IsNstar M N) : Monotone N := monotone_nat_of_le_succ h.le_succ

/-- Lemma 2 (ii), property (P): N*(u) <= N*(u-a') + N*(u-b') for a', b' >= 1, a'+b' <= M+2, u-a', u-b' >= 0. -/
theorem propP (h : IsNstar M N) (u a' b' : ℕ) (ha : 1 ≤ a') (hb : 1 ≤ b') (hab : a' + b' ≤ M + 2)
    (_hau : a' ≤ u) (_hbu : b' ≤ u) : N u ≤ N (u - a') + N (u - b') := by
  by_cases hu : u ≤ M
  · rw [h.base u hu]
    have := h.one_le (u - a')
    have := h.one_le (u - b')
    omega
  · have hle := h.le_split u (by omega) (M + 2 - b') (by omega) (by omega)
    have e : M + 2 - (M + 2 - b') = b' := by omega
    rw [e] at hle
    have hm := h.monotone (show u - (M + 2 - b') ≤ u - a' by omega)
    omega

/-- The defining equations determine N* uniquely. -/
theorem unique (h : IsNstar M N) {N' : ℕ → ℕ} (h' : IsNstar M N') : N = N' := by
  funext u
  induction u using Nat.strong_induction_on with
  | _ u ih =>
    by_cases hu : u ≤ M
    · rw [h.base u hu, h'.base u hu]
    · obtain ⟨a, ha1, ha2, he⟩ := h.eq_split u (by omega)
      obtain ⟨a', ha1', ha2', he'⟩ := h'.eq_split u (by omega)
      have l1 := h.le_split u (by omega) a' ha1' ha2'
      have l2 := h'.le_split u (by omega) a ha1 ha2
      have e1 := ih (u - a) (by omega)
      have e2 := ih (u - (M + 2 - a)) (by omega)
      have e3 := ih (u - a') (by omega)
      have e4 := ih (u - (M + 2 - a')) (by omega)
      omega

end IsNstar

/-! ## Theorem B and Fix F (real analysis on lambda) -/

lemma pow_sub_eq {lam : ℝ} (hne : lam ≠ 0) {a T : ℕ} (ha : a ≤ T) :
    lam ^ (T - a) = lam ^ T * lam⁻¹ ^ a := by
  rw [pow_sub₀ _ hne ha, inv_pow]

/-- Exchange step: for 0 <= x <= 1 and p <= q, x^(p+d) + x^q <= x^p + x^(q+d). -/
lemma exch {x : ℝ} (hx0 : 0 ≤ x) (hx1 : x ≤ 1) (p q d : ℕ) (hpq : p ≤ q) :
    x ^ (p + d) + x ^ q ≤ x ^ p + x ^ (q + d) := by
  have h1 : x ^ q ≤ x ^ p := pow_le_pow_of_le_one hx0 hx1 hpq
  have h2 : x ^ d ≤ 1 := pow_le_one₀ hx0 hx1
  rw [pow_add, pow_add]
  nlinarith [mul_nonneg (sub_nonneg.mpr h1) (sub_nonneg.mpr h2)]

/-- Note: "f(a) = lambda^-a + lambda^-(M+2-a) is convex and symmetric about (M+2)/2, so over integers its
minimum is at a0". Here with x = lambda⁻¹ in [0,1]. -/
lemma split_ge {x : ℝ} (hx0 : 0 ≤ x) (hx1 : x ≤ 1) (M a : ℕ) (ha1 : 1 ≤ a) (ha2 : a ≤ M + 1) :
    x ^ (M / 2 + 1) + x ^ ((M + 1) / 2 + 1) ≤ x ^ a + x ^ (M + 2 - a) := by
  by_cases hc : a ≤ M / 2 + 1
  · have := exch hx0 hx1 a ((M + 1) / 2 + 1) (M / 2 + 1 - a) (by omega)
    rw [show a + (M / 2 + 1 - a) = M / 2 + 1 by omega,
      show (M + 1) / 2 + 1 + (M / 2 + 1 - a) = M + 2 - a by omega] at this
    exact this
  · have := exch hx0 hx1 (M + 2 - a) ((M + 1) / 2 + 1) (M / 2 + 1 - (M + 2 - a)) (by omega)
    rw [show M + 2 - a + (M / 2 + 1 - (M + 2 - a)) = M / 2 + 1 by omega,
      show (M + 1) / 2 + 1 + (M / 2 + 1 - (M + 2 - a)) = a by omega] at this
    linarith

namespace IsNstar

variable {M : ℕ} {N : ℕ → ℕ}

/-- Theorem B, upper bound: N(T) <= lambda^T. -/
theorem le_lam_pow (h : IsNstar M N) {lam : ℝ} (hlam : 1 < lam)
    (hroot : lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1) : ∀ T, (N T : ℝ) ≤ lam ^ T := by
  intro T
  induction T using Nat.strong_induction_on with
  | _ T ih =>
    by_cases hT : T ≤ M
    · rw [h.base T hT]; push_cast; exact one_le_pow₀ hlam.le
    · have hs := h.le_split T (by omega) (M / 2 + 1) (by omega) (by omega)
      have e : M + 2 - (M / 2 + 1) = (M + 1) / 2 + 1 := by omega
      rw [e] at hs
      have i1 := ih (T - (M / 2 + 1)) (by omega)
      have i2 := ih (T - ((M + 1) / 2 + 1)) (by omega)
      have hne : lam ≠ 0 := (show (0:ℝ) < lam by linarith).ne'
      rw [pow_sub_eq hne (show M / 2 + 1 ≤ T by omega)] at i1
      rw [pow_sub_eq hne (show (M + 1) / 2 + 1 ≤ T by omega)] at i2
      have hs' : (N T : ℝ) ≤ N (T - (M / 2 + 1)) + N (T - ((M + 1) / 2 + 1)) := by exact_mod_cast hs
      calc (N T : ℝ) ≤ N (T - (M / 2 + 1)) + N (T - ((M + 1) / 2 + 1)) := hs'
        _ ≤ lam ^ T * lam⁻¹ ^ (M / 2 + 1) + lam ^ T * lam⁻¹ ^ ((M + 1) / 2 + 1) := add_le_add i1 i2
        _ = lam ^ T := by rw [← mul_add, hroot, mul_one]

/-- Theorem B, lower bound: lambda^(T-M) <= N(T), written as lambda^T <= lambda^M * N(T). -/
theorem lam_pow_le (h : IsNstar M N) {lam : ℝ} (hlam : 1 < lam)
    (hroot : lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1) :
    ∀ T, lam ^ T ≤ lam ^ M * (N T : ℝ) := by
  intro T
  induction T using Nat.strong_induction_on with
  | _ T ih =>
    have hl0 : (0:ℝ) < lam := by linarith
    by_cases hT : T ≤ M
    · rw [h.base T hT]; push_cast; rw [mul_one]; exact pow_le_pow_right₀ hlam.le hT
    · obtain ⟨a, ha1, ha2, he⟩ := h.eq_split T (by omega)
      have i1 := ih (T - a) (by omega)
      have i2 := ih (T - (M + 2 - a)) (by omega)
      rw [pow_sub_eq hl0.ne' (show a ≤ T by omega)] at i1
      rw [pow_sub_eq hl0.ne' (show M + 2 - a ≤ T by omega)] at i2
      have hx0 : 0 ≤ lam⁻¹ := inv_nonneg.mpr hl0.le
      have hx1 : lam⁻¹ ≤ 1 := inv_le_one_of_one_le₀ hlam.le
      have hs := split_ge hx0 hx1 M a ha1 ha2
      rw [hroot] at hs
      have he' : (N T : ℝ) = N (T - a) + N (T - (M + 2 - a)) := by exact_mod_cast he
      rw [he', mul_add]
      have hpos : 0 ≤ lam ^ T := by positivity
      nlinarith [mul_le_mul_of_nonneg_left hs hpos]

/-- Theorem B, "Hence C0F(M) = log2 lambda_M": log2 N*(T) / T -> log2 lambda. -/
theorem tendsto_rate (h : IsNstar M N) {lam : ℝ} (hlam : 1 < lam)
    (hroot : lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1) :
    Filter.Tendsto (fun T : ℕ => Real.logb 2 (N T) / T) Filter.atTop (nhds (Real.logb 2 lam)) := by
  have hl0 : (0:ℝ) < lam := by linarith
  have hN : ∀ T, (0:ℝ) < N T := fun T => by
    have := h.one_le T
    exact_mod_cast (show 0 < N T by omega)
  set l := Real.logb 2 lam with hl
  have hup : ∀ T : ℕ, 1 ≤ T → Real.logb 2 (N T) / T ≤ l := by
    intro T hT
    have hT' : (0:ℝ) < T := by exact_mod_cast hT
    have := Real.logb_le_logb_of_le (b := 2) (by norm_num) (hN T) (h.le_lam_pow hlam hroot T)
    rw [Real.logb_pow] at this
    rw [div_le_iff₀ hT']
    linarith [mul_comm (T:ℝ) l]
  have hlo : ∀ T : ℕ, 1 ≤ T → l - (M * l) / T ≤ Real.logb 2 (N T) / T := by
    intro T hT
    have hT' : (0:ℝ) < T := by exact_mod_cast hT
    have := Real.logb_le_logb_of_le (b := 2) (by norm_num) (by positivity) (h.lam_pow_le hlam hroot T)
    rw [Real.logb_mul (by positivity) (hN T).ne', Real.logb_pow, Real.logb_pow] at this
    have e : l - (M * l) / T = ((T:ℝ) * l - M * l) / T := by
      rw [sub_div, mul_div_cancel_left₀ _ hT'.ne']
    rw [e]
    gcongr
    linarith
  have hlow : Filter.Tendsto (fun T : ℕ => l - (M * l) / T) Filter.atTop (nhds l) := by
    have := (tendsto_const_nhds (x := l)).sub (tendsto_const_div_atTop_nhds_zero_nat ((M:ℝ) * l))
    simpa using this
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le' hlow tendsto_const_nhds
    (Filter.eventually_atTop.mpr ⟨1, hlo⟩) (Filter.eventually_atTop.mpr ⟨1, hup⟩)

end IsNstar

/-- Theorem B, even M: "For even M this is 2/(M+2)". -/
theorem rate_even (M : ℕ) (hM : M % 2 = 0) {lam : ℝ} (hlam : 1 < lam)
    (hroot : lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1) :
    Real.logb 2 lam = 2 / ((M:ℝ) + 2) := by
  have e : (M + 1) / 2 + 1 = M / 2 + 1 := by omega
  rw [e] at hroot
  have hx : lam⁻¹ ^ (M / 2 + 1) = 1 / 2 := by linarith
  have hp : lam ^ (M / 2 + 1) = 2 := by
    rw [inv_pow] at hx
    rw [← inv_inv (lam ^ (M / 2 + 1)), hx]
    norm_num
  have hk : ((M / 2 + 1 : ℕ) : ℝ) = ((M:ℝ) + 2) / 2 := by
    have h2 : (M / 2 + 1) * 2 = M + 2 := by omega
    have h3 : (((M / 2 + 1) * 2 : ℕ) : ℝ) = ((M + 2 : ℕ) : ℝ) := by rw [h2]
    push_cast at h3
    push_cast
    linarith
  have := congrArg (Real.logb 2) hp
  rw [Real.logb_pow, Real.logb_self_eq_one (by norm_num), hk] at this
  rw [eq_div_iff (by positivity)]
  linear_combination 2 * this

/-- Fix F: lambda_M > 2^(1/(M+1)), written lambda^(M+1) > 2, for every M >= 1. -/
theorem fixF_pow (M : ℕ) (hM : 1 ≤ M) {lam : ℝ} (hlam : 1 < lam)
    (hroot : lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1) : 2 < lam ^ (M + 1) := by
  by_contra hcon
  push_neg at hcon
  have hl0 : (0:ℝ) < lam := by linarith
  have h2 : lam ^ 2 ≤ lam ^ (M + 1) := pow_le_pow_right₀ hlam.le (by omega)
  have hlt2 : lam < 2 := by nlinarith
  have e : lam ^ (M + 2) = lam ^ (M + 1) * lam := by ring
  have h4 : lam ^ (M + 2) < 4 := by rw [e]; nlinarith
  have hxpos : 0 < lam⁻¹ := inv_pos.mpr hl0
  have hprod : lam⁻¹ ^ (M / 2 + 1) * lam⁻¹ ^ ((M + 1) / 2 + 1) = lam⁻¹ ^ (M + 2) := by
    rw [← pow_add]; congr 1; omega
  have hxl : lam⁻¹ ^ (M + 2) * lam ^ (M + 2) = 1 := by
    rw [← mul_pow, inv_mul_cancel₀ hl0.ne', one_pow]
  have hamgm : 4 * (lam⁻¹ ^ (M / 2 + 1) * lam⁻¹ ^ ((M + 1) / 2 + 1)) ≤
      (lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1)) ^ 2 := by
    nlinarith [sq_nonneg (lam⁻¹ ^ (M / 2 + 1) - lam⁻¹ ^ ((M + 1) / 2 + 1))]
  rw [hroot, hprod] at hamgm
  have hxp : 0 < lam⁻¹ ^ (M + 2) := pow_pos hxpos _
  nlinarith [mul_pos hxp (show (0:ℝ) < 4 - lam ^ (M + 2) by linarith)]

/-- Fix F, as in the note: log2 lambda_M > 1/(M+1) for every M >= 1. -/
theorem fixF (M : ℕ) (hM : 1 ≤ M) {lam : ℝ} (hlam : 1 < lam)
    (hroot : lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1) :
    1 / ((M:ℝ) + 1) < Real.logb 2 lam := by
  have hp := fixF_pow M hM hlam hroot
  have h1 : Real.logb 2 2 < Real.logb 2 (lam ^ (M + 1)) :=
    Real.logb_lt_logb (by norm_num) (by norm_num) hp
  rw [Real.logb_self_eq_one (by norm_num), Real.logb_pow] at h1
  push_cast at h1
  rw [div_lt_iff₀ (by positivity)]
  linarith [mul_comm (Real.logb 2 lam) ((M:ℝ) + 1)]

/-- Existence of lambda_M (intermediate value theorem on [1, 2]): g(x) = x^-a0 + x^-b0 is continuous there,
g(1) = 2 and g(2) <= 1, so some lambda in (1, 2] has g(lambda) = 1. -/
theorem lambda_exists (M : ℕ) :
    ∃ lam : ℝ, 1 < lam ∧ lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1 := by
  set g : ℝ → ℝ := fun x => x⁻¹ ^ (M / 2 + 1) + x⁻¹ ^ ((M + 1) / 2 + 1) with hg
  have hsub : Set.Icc (1:ℝ) 2 ⊆ {0}ᶜ := by
    intro x hx
    exact Set.mem_compl_singleton_iff.mpr (ne_of_gt (by linarith [hx.1]))
  have hcont : ContinuousOn g (Set.Icc 1 2) :=
    ((continuousOn_inv₀.mono hsub).pow _).add ((continuousOn_inv₀.mono hsub).pow _)
  have h1 : g 1 = 2 := by norm_num [hg]
  have hk : ∀ k : ℕ, (2:ℝ)⁻¹ ^ (k + 1) ≤ 1 / 2 := by
    intro k
    calc (2:ℝ)⁻¹ ^ (k + 1) ≤ (2:ℝ)⁻¹ ^ 1 :=
          pow_le_pow_of_le_one (by norm_num) (by norm_num) (by omega)
      _ = 1 / 2 := by norm_num
  have h2 : g 2 ≤ 1 := by
    have := hk (M / 2)
    have := hk ((M + 1) / 2)
    simp only [hg]
    linarith
  obtain ⟨c, hc, hgc⟩ := intermediate_value_Icc' (show (1:ℝ) ≤ 2 by norm_num) hcont
    ⟨h2, by rw [h1]; norm_num⟩
  have hc1 : 1 < c := lt_of_le_of_ne hc.1 (fun h => by rw [← h, h1] at hgc; norm_num at hgc)
  exact ⟨c, hc1, hgc⟩

/-- Theorem B, unconditional: lambda_M exists, the N* bounds hold for it, and log2 N*(T)/T -> log2 lambda_M. -/
theorem thmB_uncond (M : ℕ) : ∃ lam : ℝ, 1 < lam ∧ lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1 ∧
    (∀ T, (Nstar M T : ℝ) ≤ lam ^ T ∧ lam ^ T ≤ lam ^ M * (Nstar M T : ℝ)) ∧
    Filter.Tendsto (fun T : ℕ => Real.logb 2 (Nstar M T) / T) Filter.atTop (nhds (Real.logb 2 lam)) := by
  obtain ⟨lam, hl, hr⟩ := lambda_exists M
  have h := Nstar_isNstar M
  exact ⟨lam, hl, hr, fun T => ⟨h.le_lam_pow hl hr T, h.lam_pow_le hl hr T⟩, h.tendsto_rate hl hr⟩

/-- Fix F, unconditional: for every M >= 1 lambda_M exists and log2 lambda_M > 1/(M+1)
(`fixF` holds for every root, so for the root given here). -/
theorem fixF_uncond (M : ℕ) (hM : 1 ≤ M) : ∃ lam : ℝ, 1 < lam ∧
    lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1) = 1 ∧ 1 / ((M:ℝ) + 1) < Real.logb 2 lam := by
  obtain ⟨lam, hl, hr⟩ := lambda_exists M
  exact ⟨lam, hl, hr, fixF M hM hl hr⟩

/-! ## Theorem C arithmetic: log2 N / T > 1/(M+1) from 2^T < N^(M+1) -/

theorem rate_gt_of_pow (N T M : ℕ) (hT : 0 < T) (h : 2 ^ T < N ^ (M + 1)) :
    1 / ((M:ℝ) + 1) < Real.logb 2 N / T := by
  have hN : 0 < N := Nat.pos_of_ne_zero (by rintro rfl; simp at h)
  have hr : (2:ℝ) ^ T < (N:ℝ) ^ (M + 1) := by exact_mod_cast h
  have h1 := Real.logb_lt_logb (b := 2) (by norm_num) (by positivity) hr
  rw [Real.logb_pow, Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at h1
  push_cast at h1
  have hT' : (0:ℝ) < T := by exact_mod_cast hT
  rw [div_lt_div_iff₀ (by positivity) hT']
  linarith [mul_comm (Real.logb 2 N) ((M:ℝ) + 1)]

/-- M=2: log2(96)/15 > 1/3. -/
theorem thmC_M2 : 1 / (((2:ℕ):ℝ) + 1) < Real.logb 2 ((96:ℕ):ℝ) / ((15:ℕ):ℝ) :=
  rate_gt_of_pow 96 15 2 (by norm_num) (by norm_num)
/-- M=3: log2(49)/16 > 1/4. -/
theorem thmC_M3 : 1 / (((3:ℕ):ℝ) + 1) < Real.logb 2 ((49:ℕ):ℝ) / ((16:ℕ):ℝ) :=
  rate_gt_of_pow 49 16 3 (by norm_num) (by norm_num)
/-- M=4: log2(27)/18 > 1/5. -/
theorem thmC_M4 : 1 / (((4:ℕ):ℝ) + 1) < Real.logb 2 ((27:ℕ):ℝ) / ((18:ℕ):ℝ) :=
  rate_gt_of_pow 27 18 4 (by norm_num) (by norm_num)
/-- M=5: log2(16)/18 = 4/18 > 1/6. -/
theorem thmC_M5 : 1 / (((5:ℕ):ℝ) + 1) < Real.logb 2 ((16:ℕ):ℝ) / ((18:ℕ):ℝ) :=
  rate_gt_of_pow 16 18 5 (by norm_num) (by norm_num)
/-- M=6: log2(12)/20 > 1/7. -/
theorem thmC_M6 : 1 / (((6:ℕ):ℝ) + 1) < Real.logb 2 ((12:ℕ):ℝ) / ((20:ℕ):ℝ) :=
  rate_gt_of_pow 12 20 6 (by norm_num) (by norm_num)
/-- Theorem U table, M=1 unknown bag with feedback: log2(46)/10 > 1/2. -/
theorem thmU_M1 : 1 / (((1:ℕ):ℝ) + 1) < Real.logb 2 ((46:ℕ):ℝ) / ((10:ℕ):ℝ) :=
  rate_gt_of_pow 46 10 1 (by norm_num) (by norm_num)

/-! ## Tables: N* values (not game values; the identification is Theorem A, not formalised) -/

def LocalRec (M : ℕ) (L : List ℕ) : Prop :=
  ∀ u, u < L.length →
    (u ≤ M → L.getD u 0 = 1) ∧
    (M + 1 ≤ u →
      (∀ a, a < M + 2 → 1 ≤ a → L.getD u 0 ≤ L.getD (u - a) 0 + L.getD (u - (M + 2 - a)) 0) ∧
      ∃ a, a < M + 2 ∧ 1 ≤ a ∧ L.getD u 0 = L.getD (u - a) 0 + L.getD (u - (M + 2 - a)) 0)

theorem eq_of_localRec {M : ℕ} {L : List ℕ} (hL : LocalRec M L) :
    ∀ u, u < L.length → Nstar M u = L.getD u 0 := by
  have h := Nstar_isNstar M
  intro u
  induction u using Nat.strong_induction_on with
  | _ u ih =>
    intro hu
    obtain ⟨hb, hr⟩ := hL u hu
    by_cases hM : u ≤ M
    · rw [h.base u hM, hb hM]
    · obtain ⟨hle, a, ha, ha1, he⟩ := hr (by omega)
      obtain ⟨a', ha1', ha2', he'⟩ := h.eq_split u (by omega)
      have l1 := h.le_split u (by omega) a ha1 (by omega)
      have l2 := hle a' (by omega) ha1'
      have e1 := ih (u - a) (by omega) (by omega)
      have e2 := ih (u - (M + 2 - a)) (by omega) (by omega)
      have e3 := ih (u - a') (by omega) (by omega)
      have e4 := ih (u - (M + 2 - a')) (by omega) (by omega)
      omega

/-- M=1 (Fibonacci), T=0..14: ZERO-ERROR-2026-12-19.md "M=1: 1 2 3 5 8 13 21 34 55 89 144 233 377 610". -/
theorem table_M1 : ∀ u, u < 15 →
    Nstar 1 u = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610].getD u 0 :=
  eq_of_localRec (M := 1) (L := [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610]) (by unfold LocalRec; decide)

/-- M=2, T=0..15: "M=2: 1 1 2 2 3 4 6 8 12 16 24 32 48 64 96". -/
theorem table_M2 : ∀ u, u < 16 →
    Nstar 2 u = [1, 1, 1, 2, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96].getD u 0 :=
  eq_of_localRec (M := 2) (L := [1, 1, 1, 2, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96]) (by unfold LocalRec; decide)

/-- M=3, T=0..16: "M=3: 1 1 1 2 2 3 4 5 7 9 12 16 21 28 37 49". -/
theorem table_M3 : ∀ u, u < 17 →
    Nstar 3 u = [1, 1, 1, 1, 2, 2, 3, 4, 5, 7, 9, 12, 16, 21, 28, 37, 49].getD u 0 :=
  eq_of_localRec (M := 3) (L := [1, 1, 1, 1, 2, 2, 3, 4, 5, 7, 9, 12, 16, 21, 28, 37, 49]) (by unfold LocalRec; decide)

/-- M=4, T=0..24: game table T<=18 plus the sealed values "N(19..24) = 32, 43, 54, 64, 86, 107". -/
theorem table_M4 : ∀ u, u < 25 →
    Nstar 4 u = [1, 1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27,
      32, 43, 54, 64, 86, 107].getD u 0 :=
  eq_of_localRec (M := 4) (L := [1, 1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27,
      32, 43, 54, 64, 86, 107]) (by unfold LocalRec; decide)

/-- M=5, T=0..18: "M=5: 1 1 1 1 1 2 2 2 3 3 4 5 6 7 9 11 13 16". -/
theorem table_M5 : ∀ u, u < 19 →
    Nstar 5 u = [1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 7, 9, 11, 13, 16].getD u 0 :=
  eq_of_localRec (M := 5) (L := [1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 7, 9, 11, 13, 16]) (by unfold LocalRec; decide)

/-- M=6, T=0..20: the note gives only "10 12 at T=19,20". -/
theorem table_M6 : ∀ u, u < 21 →
    Nstar 6 u = [1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 4, 5, 6, 7, 8, 10, 12].getD u 0 :=
  eq_of_localRec (M := 6) (L := [1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 4, 5, 6, 7, 8, 10, 12]) (by unfold LocalRec; decide)

/-- "N(20) = 43 is attained only by the (2,4) split (N(20) = N(18) + N(16) = 27 + 16 = 43, while
2N(17) = 44)"; the (1,5) split gives N(19) + N(15) = 46. -/
theorem M4_T20_only_24split :
    Nstar 4 20 = 43 ∧ Nstar 4 18 + Nstar 4 16 = 43 ∧ Nstar 4 17 + Nstar 4 17 = 44 ∧
      Nstar 4 19 + Nstar 4 15 = 46 := by
  have h := table_M4
  simp only [h 20 (by norm_num), h 18 (by norm_num), h 16 (by norm_num), h 17 (by norm_num),
    h 19 (by norm_num), h 15 (by norm_num)]
  decide

/-- "The two splits tie at T = 21 (N(21) = 54 = N(19) + N(17) = 2N(18))". -/
theorem M4_T21_tie :
    Nstar 4 21 = 54 ∧ Nstar 4 19 + Nstar 4 17 = 54 ∧ Nstar 4 18 + Nstar 4 18 = 54 := by
  have h := table_M4
  simp only [h 21 (by norm_num), h 19 (by norm_num), h 17 (by norm_num), h 18 (by norm_num)]
  decide

end ZeroError
