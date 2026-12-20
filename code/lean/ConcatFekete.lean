import Mathlib

/-!
# C_J(2,1) >= 4/11: the trapdoor / permuting jammer with unknown start state, no feedback

Sources: <LAB>/zeroerror/NOTE-CONCAT-2026-12-20.md and ZERO-ERROR-2026-12-19.md (P5b).

Channel (ZERO-ERROR-2026-12-19.md, P1; PROOF-C1 v2 Section 0 "Transition"): bag of M balls, state j = number of
colour-1 balls; input x is added; output y is any ball present; new state j + x - y.
  -> `step`, `run` (end state of a run, `none` when the output string is impossible).

Note line (Statement): "for every pair of distinct words x != x' and every pair of start states s, s', the output
sets Y(s, x) and Y(s', x') are disjoint (0 confusable pairs over all start-state pairs)."
  -> `ZE M n C` (all-start zero-error code of length n), `code_ZE` (the 16-word length-11 code of
     zeroerror/lead_ak/lead_check.py, decided in the kernel through the pair-state search `reach`,
     proved sound in `mem_reach`).

Note line (Claim / Proof steps 1-3): "for every m >= 1, U^m (16^m words of length 11m) is zero-error from every
start state." -> `ZE_prod` (the product of two all-start zero-error codes is one), `card_prod`.

Note line (Remark, Fekete): "Products of codes are codes (steps 1-3), so alpha_{m+n} >= alpha_m alpha_n
(supermultiplicative). By Fekete's lemma, lim (log2 alpha_n)/n exists and equals sup_n (log2 alpha_n)/n, which is
>= log2(16)/11 = 4/11."
  -> `alpha` (largest all-start zero-error code), `alpha_supermul`, `fekete_alpha` (limit exists and is >= every
     log2 alpha_n / n, n >= 1), `CJ21_ge_4_11`, `log2_16_div_11`, `four_elevenths_gt_third`.
  The note's monotonicity "alpha_n is nondecreasing" is not needed for Fekete and is not formalised.
-/

open Filter Topology

namespace ZeroError

/-- One channel use: state j (colour-1 balls in a bag of M), input x, output y. -/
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

theorem step_le {M j : ℕ} {x y : Bool} {j' : ℕ} (h : step M j x y = some j') (hj : j ≤ M) : j' ≤ M := by
  have hx : x.toNat ≤ 1 := by cases x <;> decide
  unfold step at h
  split_ifs at h <;> simp at h <;> omega

theorem run_le (M : ℕ) : ∀ (j : ℕ) (xs ys : List Bool) (j' : ℕ), run M j xs ys = some j' → j ≤ M → j' ≤ M
  | j, [], [], j', h, hj => by simp [run] at h; omega
  | j, [], _ :: _, j', h, _ => by simp [run] at h
  | j, _ :: _, [], j', h, _ => by simp [run] at h
  | j, x :: xs, y :: ys, j', h, hj => by
      simp only [run] at h
      cases hs : step M j x y with
      | none => simp [hs] at h
      | some k =>
        simp only [hs] at h
        exact run_le M k xs ys j' h (step_le hs hj)

theorem run_length (M : ℕ) : ∀ (j : ℕ) (xs ys : List Bool), (run M j xs ys).isSome → xs.length = ys.length
  | j, [], [], _ => rfl
  | j, [], _ :: _, h => by simp [run] at h
  | j, _ :: _, [], h => by simp [run] at h
  | j, x :: xs, y :: ys, h => by
      simp only [run] at h
      cases hs : step M j x y with
      | none => simp [hs] at h
      | some k =>
        simp only [hs] at h
        simp [run_length M k xs ys h]

/-- Causality (NOTE-CONCAT step 1): a run over a concatenation is the run over the first block followed by
the run over the second block from the state reached. -/
theorem run_append (M : ℕ) : ∀ (j : ℕ) (x1 y1 x2 y2 : List Bool), x1.length = y1.length →
    run M j (x1 ++ x2) (y1 ++ y2) = (run M j x1 y1).bind (fun j' => run M j' x2 y2)
  | j, [], [], x2, y2, _ => by simp [run]
  | j, [], _ :: _, _, _, h => by simp at h
  | j, _ :: _, [], _, _, h => by simp at h
  | j, x :: xs, y :: ys, x2, y2, h => by
      simp only [List.cons_append, run]
      cases hs : step M j x y with
      | none => simp
      | some k => simpa using run_append M k xs ys x2 y2 (by simpa using h)

/-- All-start zero-error code of length n: for distinct words and ANY start states s, s' <= M, no output string
is possible for both. -/
def ZE (M n : ℕ) (C : Finset (List Bool)) : Prop :=
  (∀ w ∈ C, w.length = n) ∧
  ∀ w ∈ C, ∀ w' ∈ C, w ≠ w' → ∀ s s' : ℕ, s ≤ M → s' ≤ M → ∀ ys : List Bool,
    ¬ ((run M s w ys).isSome ∧ (run M s' w' ys).isSome)

/-- NOTE-CONCAT steps 1-3: the concatenation of all-start zero-error codes is all-start zero-error. -/
theorem ZE_prod {M n m : ℕ} {C D : Finset (List Bool)} (hC : ZE M n C) (hD : ZE M m D) :
    ZE M (n + m) ((C ×ˢ D).image (fun p => p.1 ++ p.2)) := by
  constructor
  · intro w hw
    obtain ⟨⟨u, v⟩, hp, rfl⟩ := Finset.mem_image.mp hw
    rw [Finset.mem_product] at hp
    simp [hC.1 u hp.1, hD.1 v hp.2]
  · intro w hw w' hw' hne s s' hs hs' ys hboth
    obtain ⟨h1, h2⟩ := hboth
    obtain ⟨⟨u, v⟩, hp, rfl⟩ := Finset.mem_image.mp hw
    obtain ⟨⟨u', v'⟩, hp', rfl⟩ := Finset.mem_image.mp hw'
    rw [Finset.mem_product] at hp hp'
    simp only at h1 h2 hne
    have hu := hC.1 u hp.1
    have hu' := hC.1 u' hp'.1
    have hlen := run_length M s _ _ h1
    simp only [List.length_append] at hlen
    have htl : (ys.take n).length = n := by rw [List.length_take]; omega
    have h1' : (run M s (u ++ v) (ys.take n ++ ys.drop n)).isSome := by rwa [List.take_append_drop]
    have h2' : (run M s' (u' ++ v') (ys.take n ++ ys.drop n)).isSome := by rwa [List.take_append_drop]
    rw [run_append M s u (ys.take n) v (ys.drop n) (by omega)] at h1'
    rw [run_append M s' u' (ys.take n) v' (ys.drop n) (by omega)] at h2'
    cases hr : run M s u (ys.take n) with
    | none => simp [hr] at h1'
    | some j =>
      cases hr' : run M s' u' (ys.take n) with
      | none => simp [hr'] at h2'
      | some j' =>
        simp only [hr, Option.bind] at h1'
        simp only [hr', Option.bind] at h2'
        by_cases huu : u = u'
        · have hvv : v ≠ v' := by intro h; apply hne; rw [huu, h]
          exact hD.2 v hp.2 v' hp'.2 hvv j j' (run_le M s u _ j hr hs) (run_le M s' u' _ j' hr' hs')
            (ys.drop n) ⟨h1', h2'⟩
        · exact hC.2 u hp.1 u' hp'.1 huu s s' hs hs' (ys.take n) ⟨by simp [hr], by simp [hr']⟩

/-- The product code has |C| |D| words (words of C all have length n, so concatenation is injective). -/
theorem card_prod {M n m : ℕ} {C D : Finset (List Bool)} (hC : ZE M n C) (_hD : ZE M m D) :
    ((C ×ˢ D).image (fun p => p.1 ++ p.2)).card = C.card * D.card := by
  rw [Finset.card_image_of_injOn, Finset.card_product]
  rintro ⟨u, v⟩ huv ⟨u', v'⟩ huv' heq
  have huv := Finset.mem_product.mp (Finset.mem_coe.mp huv)
  have huv' := Finset.mem_product.mp (Finset.mem_coe.mp huv')
  simp only at heq
  obtain ⟨h1, h2⟩ := List.append_inj heq (by rw [hC.1 u huv.1, hC.1 u' huv'.1])
  rw [h1, h2]

theorem ZE_card_le {M n : ℕ} {C : Finset (List Bool)} (hC : ZE M n C) : C.card ≤ 2 ^ n := by
  have := Finset.card_le_card_of_injOn (s := C) (t := (Finset.univ : Finset (Fin n → Bool)))
    (fun w => fun i : Fin n => w.getD i false) (by intro a _; simp) (by
      intro w hw w' hw' heq
      have hl := hC.1 w hw
      have hl' := hC.1 w' hw'
      apply List.ext_getElem (by rw [hl, hl'])
      intro i h1 h2
      have := congrFun heq ⟨i, by omega⟩
      simpa [h1, h2] using this)
  simpa [Finset.card_univ, Fintype.card_fun, Fintype.card_bool, Fintype.card_fin] using this

theorem ZE_singleton (M n : ℕ) : ZE M n {List.replicate n false} := by
  constructor
  · intro w hw; rw [Finset.mem_singleton] at hw; simp [hw]
  · intro w hw w' hw' hne
    rw [Finset.mem_singleton] at hw hw'
    exact absurd (hw.trans hw'.symm) hne

/-- alpha_n: the size of the largest all-start zero-error code of length n. -/
noncomputable def alpha (M n : ℕ) : ℕ := sSup {k | ∃ C : Finset (List Bool), ZE M n C ∧ C.card = k}

theorem alpha_bdd (M n : ℕ) : BddAbove {k | ∃ C : Finset (List Bool), ZE M n C ∧ C.card = k} :=
  ⟨2 ^ n, by rintro k ⟨C, hC, rfl⟩; exact ZE_card_le hC⟩

theorem le_alpha {M n : ℕ} {C : Finset (List Bool)} (hC : ZE M n C) : C.card ≤ alpha M n :=
  le_csSup (alpha_bdd M n) ⟨C, hC, rfl⟩

theorem alpha_spec (M n : ℕ) : ∃ C : Finset (List Bool), ZE M n C ∧ C.card = alpha M n :=
  Nat.sSup_mem (s := {k | ∃ C : Finset (List Bool), ZE M n C ∧ C.card = k})
    ⟨1, {List.replicate n false}, ZE_singleton M n, Finset.card_singleton _⟩ (alpha_bdd M n)

theorem alpha_pos (M n : ℕ) : 1 ≤ alpha M n := by
  have := le_alpha (ZE_singleton M n)
  simpa using this

theorem alpha_le (M n : ℕ) : alpha M n ≤ 2 ^ n := by
  obtain ⟨C, hC, hc⟩ := alpha_spec M n
  rw [← hc]; exact ZE_card_le hC

/-- Supermultiplicativity: alpha_{m+n} >= alpha_m alpha_n. -/
theorem alpha_supermul (M m n : ℕ) : alpha M m * alpha M n ≤ alpha M (m + n) := by
  obtain ⟨C, hC, hCc⟩ := alpha_spec M m
  obtain ⟨D, hD, hDc⟩ := alpha_spec M n
  rw [← hCc, ← hDc, ← card_prod hC hD]
  exact le_alpha (ZE_prod hC hD)

/-- Fekete: lim log2(alpha_n)/n exists and is >= log2(alpha_n)/n for every n >= 1. -/
theorem fekete_alpha (M : ℕ) : ∃ L : ℝ,
    Tendsto (fun n : ℕ => Real.logb 2 (alpha M n) / n) atTop (𝓝 L) ∧
    ∀ n : ℕ, n ≠ 0 → Real.logb 2 (alpha M n) / n ≤ L := by
  set u : ℕ → ℝ := fun n => -Real.logb 2 (alpha M n) with hu
  have hpos : ∀ n, (0:ℝ) < alpha M n := fun n => by
    have := alpha_pos M n
    exact_mod_cast (show 0 < alpha M n by omega)
  have hsub : Subadditive u := by
    intro m n
    simp only [hu]
    have h1 : ((alpha M m : ℝ) * alpha M n) ≤ alpha M (m + n) := by exact_mod_cast alpha_supermul M m n
    have h2 := Real.logb_le_logb_of_le (b := 2) (by norm_num) (mul_pos (hpos m) (hpos n)) h1
    rw [Real.logb_mul (hpos m).ne' (hpos n).ne'] at h2
    linarith
  have hbdd : BddBelow (Set.range fun n => u n / n) := by
    refine ⟨-1, ?_⟩
    rintro _ ⟨n, rfl⟩
    rcases Nat.eq_zero_or_pos n with rfl | hn
    · simp
    · have hn' : (0:ℝ) < n := by exact_mod_cast hn
      have h1 : (alpha M n : ℝ) ≤ 2 ^ n := by exact_mod_cast alpha_le M n
      have h2 := Real.logb_le_logb_of_le (b := 2) (by norm_num) (hpos n) h1
      rw [Real.logb_pow, Real.logb_self_eq_one (by norm_num), mul_one] at h2
      simp only [hu]
      rw [le_div_iff₀ hn']
      linarith
  refine ⟨-hsub.lim, ?_, ?_⟩
  · have := (hsub.tendsto_lim hbdd).neg
    refine this.congr (fun n => ?_)
    simp only [hu, neg_div, neg_neg]
  · intro n hn
    have := hsub.lim_le_div hbdd hn
    simp only [hu, neg_div] at this
    linarith

/-! ## The 16-word length-11 code (zeroerror/lead_ak/lead_check.py) -/

def code : List (List Bool) := [
  [false, false, false, false, false, false, false, false, false, false, false],
  [false, false, false, false, false, false, false, true, true, true, true],
  [false, false, false, false, false, true, true, false, true, false, false],
  [false, false, false, false, true, true, true, true, true, false, true],
  [false, false, false, true, true, false, false, false, false, true, false],
  [false, false, true, true, false, false, true, true, false, true, true],
  [false, false, true, true, true, true, false, false, true, false, false],
  [false, false, true, true, true, true, true, true, true, true, false],
  [true, true, false, false, false, false, false, false, false, false, true],
  [true, true, false, false, false, true, false, false, true, true, true],
  [true, true, false, false, false, true, true, true, false, false, false],
  [true, true, true, false, false, true, true, true, true, false, true],
  [true, true, true, true, false, false, false, false, false, true, false],
  [true, true, true, true, true, false, false, true, false, true, true],
  [true, true, true, true, true, true, true, false, false, false, false],
  [true, true, true, true, true, true, true, true, true, true, true]]

/-- Pair-state successor: both words step with the same output y. -/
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

/-- Kernel check: for every pair of distinct codewords, no common output string from any start pair. -/
theorem code_check : ∀ w ∈ code, ∀ w' ∈ code, w ≠ w' → reach 1 starts w w' = [] := by decide +kernel

theorem code_len : ∀ w ∈ code, w.length = 11 := by decide

theorem code_nodup : code.Nodup := by decide

theorem code_ZE : ZE 1 11 code.toFinset := by
  constructor
  · intro w hw; exact code_len w (List.mem_toFinset.mp hw)
  · intro w hw w' hw' hne s s' hs hs' ys hboth
    obtain ⟨h1, h2⟩ := hboth
    rw [List.mem_toFinset] at hw hw'
    obtain ⟨a, ha⟩ := Option.isSome_iff_exists.mp h1
    obtain ⟨b, hb⟩ := Option.isSome_iff_exists.mp h2
    have hmem : (s, s') ∈ starts := by
      rcases (show s = 0 ∨ s = 1 by omega) with rfl | rfl <;>
      rcases (show s' = 0 ∨ s' = 1 by omega) with rfl | rfl <;> decide
    have := mem_reach 1 w w' ys starts (s, s') a b hmem ha hb
    rw [code_check w hw w' hw' hne] at this
    simp at this

theorem code_card : code.toFinset.card = 16 := by
  rw [List.toFinset_card_of_nodup code_nodup]; rfl

theorem alpha_11_ge_16 : 16 ≤ alpha 1 11 := by
  rw [← code_card]; exact le_alpha code_ZE

/-- "log2(16)/11 = 4/11". -/
theorem log2_16_div_11 : Real.logb 2 16 / 11 = (4:ℝ) / 11 := by
  rw [show (16:ℝ) = 2 ^ (4:ℕ) by norm_num, Real.logb_pow, Real.logb_self_eq_one (by norm_num)]
  norm_num

/-- AK 1987 guessed C_J(2,1) = 1/3; 4/11 > 1/3. -/
theorem four_elevenths_gt_third : (1:ℝ) / 3 < 4 / 11 := by norm_num

/-- Anti-vacuity (STATEMENT-MATCH fix): `ZE` rejects the confusable code {00, 11} at M = 1. From start 1, input 00
and from start 0, input 11 can both give output 10 (lead_check.py:27 positive control). -/
theorem not_ZE_00_11 : ¬ ZE 1 2 {[false, false], [true, true]} := by
  intro h
  exact h.2 [false, false] (by simp) [true, true] (by simp) (by decide) 1 0 (by norm_num) (by norm_num)
    [true, false] ⟨by decide, by decide⟩

/-- C_J(2,1) >= 4/11: lim log2(alpha_n)/n exists (all lengths) and is >= 4/11, alpha_n being the largest
all-start zero-error code of the M = 1, K = 2 permuting jammer (trapdoor channel). -/
theorem CJ21_ge_4_11 : ∃ L : ℝ,
    Tendsto (fun n : ℕ => Real.logb 2 (alpha 1 n) / n) atTop (𝓝 L) ∧ (4:ℝ) / 11 ≤ L := by
  obtain ⟨L, hL, hle⟩ := fekete_alpha 1
  refine ⟨L, hL, ?_⟩
  have h16 : (16:ℝ) ≤ alpha 1 11 := by exact_mod_cast alpha_11_ge_16
  have h1 := Real.logb_le_logb_of_le (b := 2) (by norm_num) (by norm_num) h16
  have h4 : Real.logb 2 (16:ℝ) = 4 := by
    rw [show (16:ℝ) = 2 ^ (4:ℕ) by norm_num, Real.logb_pow, Real.logb_self_eq_one (by norm_num)]
    norm_num
  rw [h4] at h1
  have h11 := hle 11 (by norm_num)
  push_cast at h11
  rw [div_le_iff₀ (by norm_num)] at h11
  rw [div_le_iff₀ (by norm_num)]
  linarith

end ZeroError
