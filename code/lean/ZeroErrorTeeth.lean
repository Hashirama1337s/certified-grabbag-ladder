import Mathlib

/-!
# Teeth (deliberately wrong controls). `lab.py lean` MUST FAIL on this file.

1. `fixF_pow_noM`: Fix F with the hypothesis M >= 1 dropped. It is false at M = 0 (a0 = b0 = 1 gives lam = 2,
   and lam^1 = 2 is not > 2), so the same proof must fail.
2. `table_M4_wrong`: the M = 4 N* table with N(20) = 44 (the true value is 43) must fail the kernel check.
-/

namespace ZeroErrorTeeth

theorem fixF_pow_noM (M : ℕ) {lam : ℝ} (hlam : 1 < lam)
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
  have hamgm : 4 * (lam⁻¹ ^ (M / 2 + 1) * lam⁻¹ ^ ((M + 1) / 2 + 1)) ≤
      (lam⁻¹ ^ (M / 2 + 1) + lam⁻¹ ^ ((M + 1) / 2 + 1)) ^ 2 := by
    nlinarith [sq_nonneg (lam⁻¹ ^ (M / 2 + 1) - lam⁻¹ ^ ((M + 1) / 2 + 1))]
  rw [hroot, hprod] at hamgm
  have hxl : lam⁻¹ ^ (M + 2) * lam ^ (M + 2) = 1 := by
    rw [← mul_pow, inv_mul_cancel₀ hl0.ne', one_pow]
  have hxp : 0 < lam⁻¹ ^ (M + 2) := pow_pos hxpos _
  nlinarith [mul_pos hxp (show (0:ℝ) < 4 - lam ^ (M + 2) by linarith)]

def LocalRec (M : ℕ) (L : List ℕ) : Prop :=
  ∀ u, u < L.length →
    (u ≤ M → L.getD u 0 = 1) ∧
    (M + 1 ≤ u →
      (∀ a, a < M + 2 → 1 ≤ a → L.getD u 0 ≤ L.getD (u - a) 0 + L.getD (u - (M + 2 - a)) 0) ∧
      ∃ a, a < M + 2 ∧ 1 ≤ a ∧ L.getD u 0 = L.getD (u - a) 0 + L.getD (u - (M + 2 - a)) 0)

theorem table_M4_wrong : LocalRec 4 [1, 1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27,
    32, 44, 54, 64, 86, 107] := by
  unfold LocalRec; decide


/-! 3. `ze_wrong` (STATEMENT-MATCH fix): the confusable code {00, 11} at M = 1 claimed all-start zero-error.
Definitions copied verbatim from ConcatFekete.lean; the proof is the same route as `code_ZE` there
(kernel search over start pairs), and its `decide` must find a common output. -/

def step (M j : ℕ) (x y : Bool) : Option ℕ :=
  if y then (if 1 ≤ j + x.toNat then some (j + x.toNat - 1) else none)
  else (if j + x.toNat ≤ M then some (j + x.toNat) else none)

/-- End state after inputs xs and outputs ys from start j; `none` if ys is impossible. -/
def run (M : ℕ) : ℕ → List Bool → List Bool → Option ℕ
  | j, [], [] => some j
  | _, [], _ :: _ => none
  | _, _ :: _, [] => none
  | j, x :: xs, y :: ys =>
    match step M j x y with
    | some j' => run M j' xs ys
    | none => none

def ZE (M n : ℕ) (C : Finset (List Bool)) : Prop :=
  (∀ w ∈ C, w.length = n) ∧
  ∀ w ∈ C, ∀ w' ∈ C, w ≠ w' → ∀ s s' : ℕ, s ≤ M → s' ≤ M → ∀ ys : List Bool,
    ¬ ((run M s w ys).isSome ∧ (run M s' w' ys).isSome)

/-- NOTE-CONCAT steps 1-3: the concatenation of all-start zero-error codes is all-start zero-error. -/
def pairStep (M : ℕ) (x x' : Bool) (p : ℕ × ℕ) : List (ℕ × ℕ) :=
  [false, true].filterMap (fun y =>
    match step M p.1 x y, step M p.2 x' y with
    | some a, some b => some (a, b)
    | _, _ => none)

/-- Pair states reachable from S along a common output string. -/
def reach (M : ℕ) : List (ℕ × ℕ) → List Bool → List Bool → List (ℕ × ℕ)
  | S, [], [] => S
  | _, [], _ :: _ => []
  | _, _ :: _, [] => []
  | S, x :: xs, x' :: xs' => reach M ((S.flatMap (pairStep M x x')).dedup) xs xs'

/-- Soundness of `reach`: a common output string from a start pair in S leaves its end pair in `reach`. -/
theorem mem_reach (M : ℕ) : ∀ (xs xs' ys : List Bool) (S : List (ℕ × ℕ)) (p : ℕ × ℕ) (a b : ℕ),
    p ∈ S → run M p.1 xs ys = some a → run M p.2 xs' ys = some b → (a, b) ∈ reach M S xs xs'
  | [], [], [], S, p, a, b, hp, h1, h2 => by
      simp [run] at h1 h2
      subst h1; subst h2
      simpa [reach] using hp
  | [], [], _ :: _, S, p, a, b, hp, h1, h2 => by simp [run] at h1
  | [], _ :: _, ys, S, p, a, b, hp, h1, h2 => by
      cases ys with
      | nil => simp [run] at h2
      | cons y ys => simp [run] at h1
  | _ :: _, [], ys, S, p, a, b, hp, h1, h2 => by
      cases ys with
      | nil => simp [run] at h1
      | cons y ys => simp [run] at h2
  | x :: xs, x' :: xs', [], S, p, a, b, hp, h1, h2 => by simp [run] at h1
  | x :: xs, x' :: xs', y :: ys, S, p, a, b, hp, h1, h2 => by
      simp only [run] at h1 h2
      cases hs1 : step M p.1 x y with
      | none => simp [hs1] at h1
      | some j1 =>
        cases hs2 : step M p.2 x' y with
        | none => simp [hs2] at h2
        | some j2 =>
          simp only [hs1] at h1
          simp only [hs2] at h2
          simp only [reach]
          apply mem_reach M xs xs' ys _ (j1, j2) a b _ h1 h2
          rw [List.mem_dedup, List.mem_flatMap]
          refine ⟨p, hp, ?_⟩
          simp only [pairStep, List.mem_filterMap]
          refine ⟨y, by cases y <;> simp, ?_⟩
          simp [hs1, hs2]

def starts : List (ℕ × ℕ) := [(0, 0), (0, 1), (1, 0), (1, 1)]

theorem ze_wrong : ZE 1 2 {[false, false], [true, true]} := by
  have hchk : ∀ w ∈ [[false, false], [true, true]], ∀ w' ∈ [[false, false], [true, true]], w ≠ w' →
      reach 1 starts w w' = [] := by decide
  constructor
  · intro w hw; simp at hw; rcases hw with rfl | rfl <;> rfl
  · intro w hw w' hw' hne s s' hs hs' ys hboth
    obtain ⟨h1, h2⟩ := hboth
    obtain ⟨a, ha⟩ := Option.isSome_iff_exists.mp h1
    obtain ⟨b, hb⟩ := Option.isSome_iff_exists.mp h2
    have hmem : (s, s') ∈ starts := by
      rcases (show s = 0 ∨ s = 1 by omega) with rfl | rfl <;>
      rcases (show s' = 0 ∨ s' = 1 by omega) with rfl | rfl <;> decide
    have := mem_reach 1 w w' ys starts (s, s') a b hmem ha hb
    rw [hchk w (by simpa using hw) w' (by simpa using hw') hne] at this
    simp at this

end ZeroErrorTeeth
