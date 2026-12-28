/-!
# Compiler-Verified Lean 4 Proofs — Category A: Discovery Failure Modes

Pure Lean 4 (Lean 4.37.1), zero external dependencies, zero `sorry`, standard axioms only.
Covers all 11 Category A failure modes in `FAILURE_MODES.md`:
  F06, F07, F09, F12, F21, F23, F24, F30, F32, F33, F34.

These theorems verify the exact mathematical core (finite probability, algebra,
logic, and countermodels) behind each formal check. Empirical, assay-specific,
and cognitive assumptions remain documented in `proofs/MATH_REFERENCE.md`.
-/

namespace FailureModesA

/-! ## Helper: Pigeonhole / Unhit Element on `Fin` (self-contained) -/

private theorem fin_le_of_injective : ∀ {m n : Nat} (f : Fin m → Fin n),
    Function.Injective f → m ≤ n
  | 0, _, _, _ => Nat.zero_le _
  | _ + 1, 0, f, _ => Fin.elim0 (f ⟨0, Nat.zero_lt_succ _⟩)
  | m + 1, n + 1, f, hInj => by
    let last : Fin (m + 1) := ⟨m, Nat.lt_succ_self m⟩
    let y : Fin (n + 1) := f last
    let g : Fin m → Fin n := fun i =>
      let fi := f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩
      if h : fi.val < y.val then
        ⟨fi.val, Nat.lt_of_lt_of_le h (Nat.le_of_lt_succ y.isLt)⟩
      else
        ⟨fi.val - 1, by
          have hne : fi ≠ y := fun heq => by
            have := congrArg Fin.val (hInj heq)
            dsimp [last] at this
            omega
          have hval_ne : fi.val ≠ y.val := fun heq => hne (Fin.ext heq)
          have hlt : fi.val < n + 1 := fi.isLt
          omega⟩
    have hgInj : Function.Injective g := by
      intro i j hij
      have hne_i : (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val ≠ y.val := fun heq => by
        have := congrArg Fin.val (hInj (Fin.ext heq))
        dsimp [last] at this
        omega
      have hne_j : (f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩).val ≠ y.val := fun heq => by
        have := congrArg Fin.val (hInj (Fin.ext heq))
        dsimp [last] at this
        omega
      have hv : (g i).val = (g j).val := congrArg Fin.val hij
      have hval_eq : (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val =
                     (f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩).val := by
        dsimp [g] at hv
        split at hv <;> split at hv <;> dsimp at hv <;> omega
      have hf_eq : f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩ =
                   f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩ := Fin.ext hval_eq
      have := congrArg Fin.val (hInj hf_eq)
      dsimp at this
      exact Fin.ext this
    exact Nat.succ_le_succ (fin_le_of_injective g hgInj)

theorem exists_unhit_of_lt {m n : Nat} (h : m < n) (f : Fin m → Fin n) :
    ∃ c : Fin n, ∀ i : Fin m, f i ≠ c := by
  exact Classical.byContradiction fun hAll => by
    have hSurj : ∀ c : Fin n, ∃ i : Fin m, f i = c := fun c =>
      Classical.byContradiction fun hnc => hAll ⟨c, fun i hi => hnc ⟨i, hi⟩⟩
    let inv : Fin n → Fin m := fun c => Classical.choose (hSurj c)
    have hinv : ∀ c : Fin n, f (inv c) = c := fun c => Classical.choose_spec (hSurj c)
    have hInj : Function.Injective inv := fun c₁ c₂ heq => by
      have h1 := hinv c₁
      have h2 := hinv c₂
      rw [heq] at h1
      exact h1.symm.trans h2
    have := fin_le_of_injective inv hInj
    omega

/-! ## F06: Incomplete mental models / failure to iterate -/

/-- **F06:** If a mental model enumerates only `m < n` states out of an `n`-state
    possibility space, there exists a valid unrepresented world `w` and a satisfiable
    mechanism `P` that evaluates to `false` on every enumerated state yet is `true` at `w`. -/
theorem f06_incomplete_model_misses_valid_world
    {m n : Nat} (hInc : m < n) (enumerated : Fin m → Fin n) :
    ∃ (w : Fin n) (P : Fin n → Bool),
      (∀ i : Fin m, enumerated i ≠ w) ∧
      (∀ i : Fin m, P (enumerated i) = false) ∧
      P w = true := by
  obtain ⟨w, hw⟩ := exists_unhit_of_lt hInc enumerated
  refine ⟨w, fun x => decide (x = w), hw, ?_, by simp⟩
  intro i
  have hne : enumerated i ≠ w := hw i
  simp [hne]

/-! ## F07: Assumed optimality and premature trade-offs -/

/-- **F07 (2-objective full-row-rank improvement):**
    Given two linear objective gradients `g₁ = (a₁, b₁)` and `g₂ = (a₂, b₂)` in `ℤ²`
    with nonzero determinant `det = a₁ * b₂ - a₂ * b₁ ≠ 0`, there explicitly exists a
    direction `(vx, vy)` achieving strictly positive directional derivative on BOTH
    objectives simultaneously. -/
theorem f07_strict_common_improvement_2d
    (a₁ b₁ a₂ b₂ : Int) (hDet : a₁ * b₂ - a₂ * b₁ ≠ 0) :
    ∃ vx vy : Int, a₁ * vx + b₁ * vy > 0 ∧ a₂ * vx + b₂ * vy > 0 := by
  let d : Int := a₁ * b₂ - a₂ * b₁
  by_cases hpos : d > 0
  · refine ⟨b₂ - b₁, a₁ - a₂, ?_, ?_⟩
    · have h1 : a₁ * (b₂ - b₁) + b₁ * (a₁ - a₂) = d := by dsimp [d]; grind
      omega
    · have h2 : a₂ * (b₂ - b₁) + b₂ * (a₁ - a₂) = d := by dsimp [d]; grind
      omega
  · refine ⟨b₁ - b₂, a₂ - a₁, ?_, ?_⟩
    · have h1 : a₁ * (b₁ - b₂) + b₁ * (a₂ - a₁) = -d := by dsimp [d]; grind
      omega
    · have h2 : a₂ * (b₁ - b₂) + b₂ * (a₂ - a₁) = -d := by dsimp [d]; grind
      omega

private theorem int_sq_nonneg (x : Int) : 0 ≤ x * x := by
  rcases Int.lt_trichotomy x 0 with hlt | rfl | hgt
  · exact Int.le_of_lt (Int.mul_pos_of_neg_of_neg hlt hlt)
  · decide
  · exact Int.le_of_lt (Int.mul_pos hgt hgt)

/-- **F07 (Rank deficiency does not imply trade-off):**
    Two identical nonzero gradients `(a, b)` and `(a, b)` have zero determinant
    (`a * b - a * b = 0`) yet both strictly improve along `(a, b)`. -/
theorem f07_rank_deficiency_not_tradeoff (a b : Int) (hNZ : a ≠ 0 ∨ b ≠ 0) :
    (a * b - a * b = 0) ∧ (a * a + b * b > 0) := by
  constructor
  · omega
  · rcases hNZ with ha | hb
    · have h1 : a * a > 0 := by
        rcases Int.lt_trichotomy a 0 with hlt | heq | hgt
        · exact Int.mul_pos_of_neg_of_neg hlt hlt
        · exact absurd heq ha
        · exact Int.mul_pos hgt hgt
      have h2 : 0 ≤ b * b := int_sq_nonneg b
      omega
    · have h1 : b * b > 0 := by
        rcases Int.lt_trichotomy b 0 with hlt | heq | hgt
        · exact Int.mul_pos_of_neg_of_neg hlt hlt
        · exact absurd heq hb
        · exact Int.mul_pos hgt hgt
      have h2 : 0 ≤ a * a := int_sq_nonneg a
      omega

/-- **F07 (Finite guaranteed simultaneous gain under L-smoothness):**
    Cleared-denominator form of `TRADEOFFS.md` Theorem 3: for positive common margin
    `γ > 0`, smoothness constant `L > 0`, and step `t` with `L * t = γ`, the quadratic
    lower bound `2 * L * (t * γ) - L^2 * t^2 = γ^2 > 0`, proving a strictly positive
    finite simultaneous gain `γ² / (2L) > 0` for all objectives. -/
theorem f07_finite_smooth_simultaneous_gain
    (γ L t : Int) (hγ : γ > 0) (hStep : L * t = γ) :
    2 * L * (t * γ) - (L * t) * (L * t) = γ * γ ∧ γ * γ > 0 := by
  constructor
  · have h1 : 2 * L * (t * γ) = 2 * (L * t) * γ := by grind
    rw [h1, hStep]
    grind
  · exact Int.mul_pos hγ hγ

/-! ## F09: Non-significance as evidence of no effect -/

/-- **F09 (Underpowered non-significance):**
    For any nonzero true effect `δ > 0`, critical z-threshold `z > 0`, and noise scale
    `σ > 0`, whenever sample size `n` satisfies `n * δ^2 < z^2 * σ^2`, the test fails
    to reach significance despite `δ > 0`. Conversely, for any arbitrarily small `δ > 0`,
    there exists a sample size `n` that crosses any critical threshold `z`. -/
theorem f09_nonsignificance_compatible_with_nonzero_effect
    (δ σ z : Nat) (hδ : 0 < δ) (_hσ : 0 < σ) (_hz : 0 < z) :
    (∀ n : Nat, n * (δ * δ) < (z * z) * (σ * σ) → 0 < δ ∧ n * (δ * δ) < (z * z) * (σ * σ)) ∧
    (∃ n : Nat, (z * z) * (σ * σ) < n * (δ * δ)) := by
  constructor
  · intro n hlt
    exact ⟨hδ, hlt⟩
  · refine ⟨z * z * (σ * σ) + 1, ?_⟩
    have hdd : 1 ≤ δ * δ := Nat.mul_pos hδ hδ
    have hle : z * z * (σ * σ) + 1 ≤ (z * z * (σ * σ) + 1) * (δ * δ) :=
      Nat.le_mul_of_pos_right _ hdd
    omega

/-! ## F12: Survivorship and publication bias -/

/-- **F12 (Survivorship inflation):**
    If true successes `s > 0` and true failures `f > 0` are observed with missing
    failures (`f_obs < f`), the apparent success rate `s / (s + f_obs)` strictly
    exceeds the true success rate `s / (s + f)` (exact cross-multiplied form). -/
theorem f12_survivorship_inflates_apparent_rate
    (s f f_obs : Nat) (hs : 0 < s) (hDrop : f_obs < f) :
    s * (s + f_obs) < s * (s + f) := by
  have h1 : s + f_obs < s + f := by omega
  exact Nat.mul_lt_mul_of_pos_left h1 hs

/-! ## F21: Single-cause fixation / premature explanation -/

/-- **F21 (Non-uniqueness of fit without a discriminating test):**
    There exist two distinct causal mechanisms `H₁ ≠ H₂` that predict identical
    observations on all already-measured contexts `S = {0, 1}`, while differing
    on an unmeasured discriminating context `2`. -/
theorem f21_observed_fit_does_not_uniquely_identify_cause :
    ∃ (H₁ H₂ : Fin 3 → Bool),
      H₁ ≠ H₂ ∧
      (H₁ 0 = H₂ 0 ∧ H₁ 1 = H₂ 1) ∧
      (H₁ 2 ≠ H₂ 2) := by
  refine ⟨fun i => decide (i.val < 2), fun _ => true, ?_, ?_, ?_⟩
  · intro h
    have := congrFun h 2
    simp at this
  · decide
  · decide

/-! ## F23: Conflating absence of evidence and evidence of absence -/

/-- **F23 (Uninformative negative test when sensitivity equals false-alarm rate):**
    With prior odds `p / q` and detection probabilities `p₁ / D` under `H₁` and
    `p₀ / D` under `H₀`, if `p₁ = p₀ < D` (zero discrimination), then observing a
    negative test leaves posterior odds strictly equal to prior odds. -/
theorem f23_zero_discrimination_negative_result_uninformative
    (p q p₁ p₀ D : Nat) (hEq : p₁ = p₀) :
    (p * (D - p₁)) * q = p * (q * (D - p₀)) := by
  subst hEq
  grind

/-- **F23 (Bounded odds update under imperfect sensitivity):**
    Whenever `p₁ < D` and `p > 0`, a negative test result never reduces posterior
    support for `H₁` to zero (`p * (D - p₁) > 0`). -/
theorem f23_imperfect_sensitivity_leaves_nonzero_mass
    (p p₁ D : Nat) (hp : 0 < p) (hImp : p₁ < D) :
    0 < p * (D - p₁) := by
  exact Nat.mul_pos hp (by omega)

/-! ## F24: False dichotomies and omitted quadrants -/

/-- **F24 (Omitted quadrants hide interactions):**
    Restricting `Bool × Bool` to the exclusive dichotomy `{ (true, false), (false, true) }`
    omits both `(true, true)` and `(false, false)`, and fails to distinguish the `AND`
    interaction `a && b` from the constant-`false` null across the entire dichotomy. -/
theorem f24_dichotomy_omits_both_and_neither :
    let isDichotomy : Bool × Bool → Prop := fun p => p = (true, false) ∨ p = (false, true)
    let f_and : Bool × Bool → Bool := fun p => p.1 && p.2
    let f_null : Bool × Bool → Bool := fun _ => false
    (¬ isDichotomy (true, true)) ∧
    (¬ isDichotomy (false, false)) ∧
    (f_and ≠ f_null) ∧
    (∀ p, isDichotomy p → f_and p = f_null p) := by
  intro isDichotomy f_and f_null
  refine ⟨by simp [isDichotomy], by simp [isDichotomy], ?_, ?_⟩
  · intro h
    have := congrFun h (true, true)
    simp [f_and, f_null] at this
  · intro p hp
    rcases hp with rfl | rfl <;> rfl

/-! ## F30: Premature closure / belief bias -/

/-- **F30 (Semantic-invariance of formal validity):**
    Any bijection (semantic relabelling) `σ : α → β` with two-sided inverse `τ : β → α`
    preserves both existential and universal validity identically. Judging formally
    isomorphic problems differently based on surface familiarity is inconsistent. -/
theorem f30_semantic_relabeling_preserves_validity
    {α β : Type} (σ : α → β) (τ : β → α)
    (hLeft : ∀ a, τ (σ a) = a) (_hRight : ∀ b, σ (τ b) = b)
    (P : α → Prop) :
    ((∃ a, P a) ↔ (∃ b, P (τ b))) ∧
    ((∀ a, P a) ↔ (∀ b, P (τ b))) := by
  constructor
  · constructor
    · intro ⟨a, ha⟩
      exact ⟨σ a, by rw [hLeft]; exact ha⟩
    · intro ⟨b, hb⟩
      exact ⟨τ b, hb⟩
  · constructor
    · intro h b
      exact h (τ b)
    · intro h a
      have := h (σ a)
      rw [hLeft] at this
      exact this

/-! ## F32: Premature hypothesis rejection -/

/-- **F32 (Low-power screen preserves positive posterior probability):**
    If a candidate has prior mass `p > 0` and the screening pass rate under truth is
    `tpr < D`, failing the screen retains positive posterior numerator `p * (D - tpr) > 0`;
    even if `tpr < D / 2` (low power), more than half of true candidates fail the screen. -/
theorem f32_low_power_screen_retains_majority_of_true_candidates
    (p tpr D : Nat) (hp : 0 < p) (hLow : 2 * tpr < D) :
    0 < p * (D - tpr) ∧ p * tpr < p * (D - tpr) := by
  have hlt : tpr < D - tpr := by omega
  exact ⟨Nat.mul_pos hp (by omega), Nat.mul_lt_mul_of_pos_left hlt hp⟩

/-! ## F33: Ambient versus intrinsic dimensionality -/

/-- **F33 (Intrinsic `k`-dimensional space strictly smaller than ambient `X`-dimensional space):**
    For resolution `m ≥ 2` and intrinsic dimension `k < X`, `m ^ k < m ^ X` strictly
    (complementing `OptimalActiveLearning.two_cycle_beats_do_all_on_compressible_system`). -/
theorem f33_intrinsic_space_strictly_smaller_than_ambient
    {m k X : Nat} (hm : 2 ≤ m) (hk : k < X) :
    m ^ k < m ^ X := by
  have hpos : 0 < m ^ k := Nat.pow_pos (by omega)
  have h1 : m * m ^ k ≤ m ^ X := by
    calc m * m ^ k = m ^ (k + 1) := by rw [Nat.pow_succ, Nat.mul_comm]
      _ ≤ m ^ X := Nat.pow_le_pow_right (by omega) hk
  have h2 : m ^ k < m * m ^ k := by
    have : 2 * m ^ k ≤ m * m ^ k := Nat.mul_le_mul_right _ hm
    omega
  omega

/-! ## F34: One-factor-at-a-time dogma -/

/-- **F34 (Simultaneous perturbation immediately detects an interaction missed by all OFAT probes):**
    Complementing `OptimalActiveLearning.ofat_blind_to_interaction`, the single simultaneous
    perturbation `x = fun _ => true` immediately separates `x 0 && x 1` from `false`. -/
theorem f34_simultaneous_perturbation_detects_interaction
    {X : Nat} (hX : 2 ≤ X) :
    let f_int : (Fin X → Bool) → Bool := fun x => x ⟨0, by omega⟩ && x ⟨1, by omega⟩
    let f_null : (Fin X → Bool) → Bool := fun _ => false
    ∃ x : Fin X → Bool, f_int x ≠ f_null x := by
  intro f_int f_null
  refine ⟨fun _ => true, ?_⟩
  simp [f_int, f_null]

end FailureModesA
