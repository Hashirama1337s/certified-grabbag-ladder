import Mathlib

/-!
# TEETH control (MUST FAIL): copy of ClosedFormM4.lean plus one wrong-parity statement at the end

Source: proofs/CLOSED-FORMS.md, Sec. 3 (Theorem M4)
(refereed CORRECT: referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md).

Hand statement (proofs/CLOSED-FORMS.md, Sec. 3): "For every T >= 3, with k = floor(T/3):
    N(3k) = ceil(5 * 2^k / 12),   N(3k+1) = 2^(k-1),   N(3k+2) = ceil(2^(k+1) / 3)."

Recursion for M = 4 (S = 6; splits (1,5), (2,4), (3,3); (5,1), (4,2) repeat them):
    N(u) = 1 for u <= 4;  N(u) = min(N(u-1)+N(u-5), N(u-2)+N(u-4), 2 N(u-3)) for u >= 5.
  -> `IsM4 N` (this three-term form, for an arbitrary N : ℕ → ℕ).
  -> `nstar_isM4`: the general N* of NstarRecursion.lean (`Nstar 4`) satisfies `IsM4`.
     `IsNstar`, `Nstar`, `Nstar_isNstar` are COPIED VERBATIM from
     code/lean/NstarRecursion.lean (that file is not in a Lake package, so it cannot be
     imported); they are renamed into namespace `ClosedFormM4` only by the enclosing namespace.

Step 1 (ceilings removed, integer forms; parity of k written as k % 2):
    12 N(3k)   = 5 * 2^k + 4 + 4 (k % 2)      (k >= 2)   [k even: +4, k odd: +8]
     2 N(3k+1) = 2^k                          (k >= 1)
     3 N(3k+2) = 2^(k+1) + 1 + (k % 2)        (k >= 0)   [k even: +1, k odd: +2]
  and N(3) = 1 (A(1), the value that fits neither A-formula).
  -> `M4_integer` (any N with `IsM4 N`), `nstar_M4_integer` (N = Nstar 4).
Ceiling forms (tie-back): -> `M4_ceil`, `nstar_M4_ceil`.
-/

namespace ClosedFormM4

/-! ## Verbatim copy from NstarRecursion.lean -/

structure IsNstar (M : ℕ) (N : ℕ → ℕ) : Prop where
  base : ∀ u, u ≤ M → N u = 1
  le_split : ∀ u, M + 1 ≤ u → ∀ a, 1 ≤ a → a ≤ M + 1 → N u ≤ N (u - a) + N (u - (M + 2 - a))
  eq_split : ∀ u, M + 1 ≤ u → ∃ a, 1 ≤ a ∧ a ≤ M + 1 ∧ N u = N (u - a) + N (u - (M + 2 - a))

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

/-! ## The M = 4 recursion in the three-term form of the statement -/

/-- "N*(u) = 1 for u <= 4, and N*(u) = min(N*(u-1)+N*(u-5), N*(u-2)+N*(u-4), 2 N*(u-3)) for u >= 5." -/
def IsM4 (N : ℕ → ℕ) : Prop :=
  (∀ u, u ≤ 4 → N u = 1) ∧
  (∀ u, 5 ≤ u → N u = min (min (N (u - 1) + N (u - 5)) (N (u - 2) + N (u - 4))) (2 * N (u - 3)))

/-- The general N* recursion at M = 4 (min over the five splits a = 1..5) is the three-term form. -/
theorem nstar_isM4 : IsM4 (Nstar 4) := by
  have h := Nstar_isNstar 4
  refine ⟨h.base, fun u hu => ?_⟩
  have l1 := h.le_split u (by omega) 1 (by omega) (by omega)
  have l2 := h.le_split u (by omega) 2 (by omega) (by omega)
  have l3 := h.le_split u (by omega) 3 (by omega) (by omega)
  obtain ⟨a, ha1, ha2, he⟩ := h.eq_split u (by omega)
  norm_num at l1 l2 l3
  interval_cases a <;> norm_num at he <;> omega

/-- One recursion step with the arguments named (v_i + i = u), as linear facts:
N u is at most each of the three sums and equal to one of them. -/
lemma step {N : ℕ → ℕ} (h : IsM4 N) {u v1 v2 v3 v4 v5 : ℕ} (hu : 5 ≤ u) (h1 : v1 + 1 = u)
    (h2 : v2 + 2 = u) (h3 : v3 + 3 = u) (h4 : v4 + 4 = u) (h5 : v5 + 5 = u) :
    N u ≤ N v1 + N v5 ∧ N u ≤ N v2 + N v4 ∧ N u ≤ 2 * N v3 ∧
    (N u = N v1 + N v5 ∨ N u = N v2 + N v4 ∨ N u = 2 * N v3) := by
  have e := h.2 u hu
  rw [show u - 1 = v1 by omega, show u - 2 = v2 by omega, show u - 3 = v3 by omega,
    show u - 4 = v4 by omega, show u - 5 = v5 by omega] at e
  rw [e]
  refine ⟨le_trans (min_le_left _ _) (min_le_left _ _), le_trans (min_le_left _ _) (min_le_right _ _),
    min_le_right _ _, ?_⟩
  rcases min_choice (min (N v1 + N v5) (N v2 + N v4)) (2 * N v3) with hm | hm <;> rw [hm]
  · rcases min_choice (N v1 + N v5) (N v2 + N v4) with hm' | hm' <;> rw [hm'] <;> simp
  · simp

/-- Base values N(0..8) = 1, 1, 1, 1, 1, 2, 2, 2, 3. -/
lemma base_vals {N : ℕ → ℕ} (h : IsM4 N) :
    N 2 = 1 ∧ N 3 = 1 ∧ N 4 = 1 ∧ N 5 = 2 ∧ N 6 = 2 ∧ N 7 = 2 ∧ N 8 = 3 := by
  have b0 := h.1 0 (by omega)
  have b1 := h.1 1 (by omega)
  have b2 := h.1 2 (by omega)
  have b3 := h.1 3 (by omega)
  have b4 := h.1 4 (by omega)
  have s5 := h.2 5 (by omega)
  have s6 := h.2 6 (by omega)
  have s7 := h.2 7 (by omega)
  have s8 := h.2 8 (by omega)
  norm_num at s5 s6 s7 s8
  omega

/-- The inductive step (Step 3) at k = j + 3, with p = 2^(j+1) (so q = 2^k = 4p, and q >= 8 is p >= 2).
Hypotheses: the Step-1 forms at k-2 = j+1 and k-1 = j+2 that the hand proof uses. -/
lemma ind_step {N : ℕ → ℕ} (h : IsM4 N) (j p : ℕ) (hp : 2 ≤ p)
    (B1 : 2 * N (3 * (j + 1) + 1) = p)
    (C1 : 3 * N (3 * (j + 1) + 2) = 2 * p + 1 + (j + 1) % 2)
    (A2 : 12 * N (3 * (j + 2)) = 5 * (2 * p) + 4 + 4 * ((j + 2) % 2))
    (B2 : 2 * N (3 * (j + 2) + 1) = 2 * p)
    (C2 : 3 * N (3 * (j + 2) + 2) = 4 * p + 1 + (j + 2) % 2) :
    12 * N (3 * (j + 3)) = 5 * (4 * p) + 4 + 4 * ((j + 3) % 2) ∧
    2 * N (3 * (j + 3) + 1) = 4 * p ∧
    3 * N (3 * (j + 3) + 2) = 8 * p + 1 + (j + 3) % 2 := by
  -- T = 3k: s1 = C(k-1) + B(k-2), s2 = B(k-1) + C(k-2), s3 = 2 A(k-1)
  obtain ⟨a1, a2, a3, a4⟩ := step h (u := 3 * (j + 3)) (v1 := 3 * (j + 2) + 2) (v2 := 3 * (j + 2) + 1)
    (v3 := 3 * (j + 2)) (v4 := 3 * (j + 1) + 2) (v5 := 3 * (j + 1) + 1)
    (by omega) (by omega) (by omega) (by omega) (by omega) (by omega)
  have hA : 12 * N (3 * (j + 3)) = 5 * (4 * p) + 4 + 4 * ((j + 3) % 2) := by omega
  -- T = 3k+1: s1 = A(k) + C(k-2), s2 = C(k-1) + A(k-1), s3 = 2 B(k-1)
  obtain ⟨b1, b2, b3, b4⟩ := step h (u := 3 * (j + 3) + 1) (v1 := 3 * (j + 3)) (v2 := 3 * (j + 2) + 2)
    (v3 := 3 * (j + 2) + 1) (v4 := 3 * (j + 2)) (v5 := 3 * (j + 1) + 2)
    (by omega) (by omega) (by omega) (by omega) (by omega) (by omega)
  have hB : 2 * N (3 * (j + 3) + 1) = 4 * p := by omega
  -- T = 3k+2: s1 = B(k) + A(k-1), s2 = A(k) + B(k-1), s3 = 2 C(k-1)
  obtain ⟨c1, c2, c3, c4⟩ := step h (u := 3 * (j + 3) + 2) (v1 := 3 * (j + 3) + 1) (v2 := 3 * (j + 3))
    (v3 := 3 * (j + 2) + 2) (v4 := 3 * (j + 2) + 1) (v5 := 3 * (j + 2))
    (by omega) (by omega) (by omega) (by omega) (by omega) (by omega)
  have hC : 3 * N (3 * (j + 3) + 2) = 8 * p + 1 + (j + 3) % 2 := by omega
  exact ⟨hA, hB, hC⟩

/-- Step 1 integer forms, proved for every k by induction (the period-6 induction of Step 3). -/
theorem M4_integer {N : ℕ → ℕ} (h : IsM4 N) : ∀ k : ℕ,
    (2 ≤ k → 12 * N (3 * k) = 5 * 2 ^ k + 4 + 4 * (k % 2)) ∧
    (1 ≤ k → 2 * N (3 * k + 1) = 2 ^ k) ∧
    3 * N (3 * k + 2) = 2 ^ (k + 1) + 1 + k % 2 := by
  intro k
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    by_cases hk : k ≤ 2
    · clear ih
      obtain ⟨b2, b3, b4, b5, b6, b7, b8⟩ := base_vals h
      interval_cases k
      · exact ⟨fun hh => absurd hh (by norm_num), fun hh => absurd hh (by norm_num), by rw [b2]; norm_num⟩
      · exact ⟨fun hh => absurd hh (by norm_num), fun _ => by rw [b4]; norm_num, by rw [b5]; norm_num⟩
      · exact ⟨fun _ => by rw [b6]; norm_num, fun _ => by rw [b7]; norm_num, by rw [b8]; norm_num⟩
    · obtain ⟨j, rfl⟩ : ∃ j, k = j + 3 := ⟨k - 3, by omega⟩
      obtain ⟨-, B1, C1⟩ := ih (j + 1) (by omega)
      obtain ⟨A2, B2, C2⟩ := ih (j + 2) (by omega)
      have B1' := B1 (by omega)
      have A2' := A2 (by omega)
      have B2' := B2 (by omega)
      clear ih B1 A2 B2
      have e1 : (2:ℕ) ^ (j + 1 + 1) = 2 * 2 ^ (j + 1) := by ring
      have e2 : (2:ℕ) ^ (j + 2) = 2 * 2 ^ (j + 1) := by ring
      have e3 : (2:ℕ) ^ (j + 2 + 1) = 4 * 2 ^ (j + 1) := by ring
      have e4 : (2:ℕ) ^ (j + 3) = 4 * 2 ^ (j + 1) := by ring
      have e5 : (2:ℕ) ^ (j + 3 + 1) = 8 * 2 ^ (j + 1) := by ring
      have hp : 2 ≤ 2 ^ (j + 1) := by
        calc 2 = 2 ^ 1 := by norm_num
          _ ≤ 2 ^ (j + 1) := Nat.pow_le_pow_right (by norm_num) (by omega)
      rw [e1] at C1
      rw [e2] at A2' B2'
      rw [e3] at C2
      obtain ⟨hA, hB, hC⟩ := ind_step h j (2 ^ (j + 1)) hp B1' C1 A2' B2' C2
      rw [e4, e5]
      exact ⟨fun _ => hA, fun _ => hB, hC⟩

/-- N(3) = 1 (the T = 3 case, A(1), outside the A-formula's range k >= 2). -/
theorem M4_three {N : ℕ → ℕ} (h : IsM4 N) : N 3 = 1 := h.1 3 (by omega)

/-- Ceiling helper: if a + r = d * n with r < d, then ceil(a/d) = n. -/
lemma ceil_eq_of {a d n r : ℕ} (hd : 0 < d) (h : a + r = d * n) (hr : r < d) :
    ⌈(a : ℚ) / d⌉₊ = n := by
  have hd' : (0:ℚ) < d := by exact_mod_cast hd
  have hq : (a:ℚ) + r = d * n := by exact_mod_cast h
  have hrq : (r:ℚ) + 1 ≤ d := by exact_mod_cast hr
  have hr0 : (0:ℚ) ≤ r := by positivity
  apply le_antisymm
  · rw [Nat.ceil_le, div_le_iff₀ hd']
    linarith
  · by_contra hc
    push Not at hc
    have h1 := Nat.le_ceil ((a:ℚ) / d)
    have h2 : ((⌈(a : ℚ) / d⌉₊ + 1 : ℕ) : ℚ) ≤ n := by exact_mod_cast hc
    push_cast at h2
    have h3 : (a:ℚ) / d ≤ n - 1 := by linarith
    rw [div_le_iff₀ hd'] at h3
    nlinarith

/-- Theorem M4, ceiling form, for every T >= 3 written as T = 3k, 3k+1, 3k+2:
N(3k) = ceil(5*2^k/12) (k >= 1), N(3k+1) = 2^(k-1) (k >= 1), N(3k+2) = ceil(2^(k+1)/3) (k >= 1). -/
theorem M4_ceil {N : ℕ → ℕ} (h : IsM4 N) (k : ℕ) (hk : 1 ≤ k) :
    N (3 * k) = ⌈((5 * 2 ^ k : ℕ) : ℚ) / ((12 : ℕ) : ℚ)⌉₊ ∧
    N (3 * k + 1) = 2 ^ (k - 1) ∧
    N (3 * k + 2) = ⌈((2 ^ (k + 1) : ℕ) : ℚ) / ((3 : ℕ) : ℚ)⌉₊ := by
  obtain ⟨A, B, C⟩ := M4_integer h k
  refine ⟨?_, ?_, ?_⟩
  · by_cases hk2 : 2 ≤ k
    · have hA := A hk2
      have hm : k % 2 < 2 := Nat.mod_lt _ (by norm_num)
      have key : 5 * 2 ^ k + (4 + 4 * (k % 2)) = 12 * N (3 * k) := by
        clear A B C
        generalize 2 ^ k = q at hA ⊢
        omega
      exact (ceil_eq_of (a := 5 * 2 ^ k) (d := 12) (n := N (3 * k)) (r := 4 + 4 * (k % 2))
        (by norm_num) key (by omega)).symm
    · have : k = 1 := by omega
      subst this
      rw [M4_three h]
      exact (ceil_eq_of (a := 5 * 2 ^ 1) (d := 12) (n := 1) (r := 2) (by norm_num) (by norm_num)
        (by norm_num)).symm
  · have hB := B hk
    obtain ⟨j, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
    rw [pow_succ] at hB
    simp only [Nat.add_sub_cancel]
    omega
  · have hm : k % 2 < 2 := Nat.mod_lt _ (by norm_num)
    have key : 2 ^ (k + 1) + (1 + k % 2) = 3 * N (3 * k + 2) := by
      clear A B
      generalize 2 ^ (k + 1) = q at C ⊢
      omega
    exact (ceil_eq_of (a := 2 ^ (k + 1)) (d := 3) (n := N (3 * k + 2)) (r := 1 + k % 2)
      (by norm_num) key (by omega)).symm

/-- The same for N* itself (`Nstar 4` from NstarRecursion.lean): integer forms. -/
theorem nstar_M4_integer (k : ℕ) :
    (2 ≤ k → 12 * Nstar 4 (3 * k) = 5 * 2 ^ k + 4 + 4 * (k % 2)) ∧
    (1 ≤ k → 2 * Nstar 4 (3 * k + 1) = 2 ^ k) ∧
    3 * Nstar 4 (3 * k + 2) = 2 ^ (k + 1) + 1 + k % 2 :=
  M4_integer nstar_isM4 k

/-- The same for N* itself: ceiling forms (Theorem M4 as stated). -/
theorem nstar_M4_ceil (k : ℕ) (hk : 1 ≤ k) :
    Nstar 4 (3 * k) = ⌈((5 * 2 ^ k : ℕ) : ℚ) / ((12 : ℕ) : ℚ)⌉₊ ∧
    Nstar 4 (3 * k + 1) = 2 ^ (k - 1) ∧
    Nstar 4 (3 * k + 2) = ⌈((2 ^ (k + 1) : ℕ) : ℚ) / ((3 : ℕ) : ℚ)⌉₊ :=
  M4_ceil nstar_isM4 k hk

/-- Six residue classes mod 6 (T = 6m + r), integer forms, as corollaries:
12 N(6m) = 5*4^m + 4 (m >= 1); 12 N(6m+3) = 10*4^m + 8 (m >= 1); 2 N(6m+1) = 4^m (m >= 1);
2 N(6m+4) = 2*4^m (m >= 0); 3 N(6m+2) = 2*4^m + 1 (m >= 0); 3 N(6m+5) = 4*4^m + 2 (m >= 0). -/
theorem nstar_M4_mod6 (m : ℕ) :
    (1 ≤ m → 12 * Nstar 4 (6 * m) = 5 * 4 ^ m + 4) ∧
    (1 ≤ m → 12 * Nstar 4 (6 * m + 3) = 10 * 4 ^ m + 8) ∧
    (1 ≤ m → 2 * Nstar 4 (6 * m + 1) = 4 ^ m) ∧
    2 * Nstar 4 (6 * m + 4) = 2 * 4 ^ m ∧
    3 * Nstar 4 (6 * m + 2) = 2 * 4 ^ m + 1 ∧
    3 * Nstar 4 (6 * m + 5) = 4 * 4 ^ m + 2 := by
  have p0 : (2:ℕ) ^ (2 * m) = 4 ^ m := by rw [pow_mul]; norm_num
  have p1 : (2:ℕ) ^ (2 * m + 1) = 2 * 4 ^ m := by rw [pow_succ, p0]; ring
  have p2 : (2:ℕ) ^ (2 * m + 1 + 1) = 4 * 4 ^ m := by rw [pow_succ, p1]; ring
  have p3 : (2:ℕ) ^ (2 * m + 1) = 2 * 4 ^ m := p1
  obtain ⟨A0, B0, C0⟩ := nstar_M4_integer (2 * m)
  obtain ⟨A1, B1, C1⟩ := nstar_M4_integer (2 * m + 1)
  have q0 : (2 * m) % 2 = 0 := by omega
  have q1 : (2 * m + 1) % 2 = 1 := by omega
  rw [show 3 * (2 * m) = 6 * m by ring] at A0 B0 C0
  rw [show 3 * (2 * m + 1) = 6 * m + 3 by ring] at A1
  rw [show 3 * (2 * m + 1) + 1 = 6 * m + 4 by ring] at B1
  rw [show 3 * (2 * m + 1) + 2 = 6 * m + 5 by ring] at C1
  rw [show 6 * m + 1 = 6 * m + 1 from rfl] at B0
  rw [q0, p0, p1] at *
  rw [q1, p2] at *
  refine ⟨fun hm => ?_, fun hm => ?_, fun hm => ?_, ?_, ?_, ?_⟩
  · have := A0 (by omega); omega
  · have := A1 (by omega); omega
  · exact B0 (by omega)
  · have := B1 (by omega); omega
  · omega
  · omega

/-- Deliberately wrong (parity of the remainder swapped): must NOT check. -/
theorem teeth_wrong_parity (k : ℕ) (hk : 2 ≤ k) :
    12 * Nstar 4 (3 * k) = 5 * 2 ^ k + 8 - 4 * (k % 2) := by
  have := (nstar_M4_integer k).1 hk
  omega

end ClosedFormM4
