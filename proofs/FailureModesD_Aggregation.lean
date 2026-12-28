/-!
# Compiler-Verified Lean 4 Proofs — Category D: Aggregation, Partitions & Complexity

Pure Lean 4 (Lean 4.37.1), zero external dependencies, zero `sorry`, standard axioms only.
Covers all 5 Category D failure modes in `FAILURE_MODES.md`:
  F37, F38, F39, F40, F41.
-/

namespace FailureModesD

/-! ## Helpers: Finite sum & Pigeonhole on `Fin` (self-contained) -/

def finSumInt : ∀ {n : Nat}, (Fin n → Int) → Int
  | 0, _ => 0
  | _ + 1, f => f 0 + finSumInt (fun i => f i.succ)

theorem finSumInt_mul_left : ∀ {n : Nat} (c : Int) (f : Fin n → Int),
    finSumInt (fun i => c * f i) = c * finSumInt f
  | 0, _, _ => by simp [finSumInt]
  | _ + 1, c, f => by
    dsimp [finSumInt]
    rw [finSumInt_mul_left c (fun i => f i.succ)]
    grind

theorem finSumInt_swap : ∀ {m n : Nat} (f : Fin m → Fin n → Int),
    finSumInt (fun i => finSumInt (fun j => f i j)) =
    finSumInt (fun j => finSumInt (fun i => f i j))
  | 0, n, _ => by
    dsimp [finSumInt]
    have hZ : ∀ k : Nat, finSumInt (fun _ : Fin k => (0 : Int)) = 0 := by
      intro k
      induction k with
      | zero => rfl
      | succ k' ih => dsimp [finSumInt]; rw [ih]; omega
    exact (hZ n).symm
  | m + 1, n, f => by
    dsimp [finSumInt]
    rw [finSumInt_swap (fun i j => f i.succ j)]
    have hAdd : ∀ {k : Nat} (g h : Fin k → Int),
        finSumInt (fun j => g j + h j) = finSumInt g + finSumInt h := by
      intro k
      induction k with
      | zero => intro _ _; rfl
      | succ k' ih =>
        intro g h
        dsimp [finSumInt]
        rw [ih (fun j => g j.succ) (fun j => h j.succ)]
        omega
    rw [← hAdd (fun j => f 0 j) (fun j => finSumInt (fun i => f i.succ j))]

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

private theorem exists_unhit_of_lt {m n : Nat} (h : m < n) (f : Fin m → Fin n) :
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

/-! ## F37: Individual reliability fallacy -/

/-- **F37 (Noisy individual observations still yield arbitrarily sharp aggregate means):**
    For any single-observation variance `V > 0` and any target precision bound `ε > 0`,
    there exists a sample size `n ≥ 1` such that independent-sample mean variance
    `V / n < ε` (cleared denominator: `V < n * ε`), regardless of how large `V` is. -/
theorem f37_aggregate_variance_beats_any_precision_bound
    (V ε : Nat) (hε : 0 < ε) :
    ∃ n : Nat, 0 < n ∧ V < n * ε := by
  refine ⟨V + 1, by omega, ?_⟩
  have h1 : V + 1 ≤ (V + 1) * ε := Nat.le_mul_of_pos_right _ hε
  omega

/-! ## F38: Assumed completeness requirement -/

/-- **F38 (Exact Horvitz–Thompson unbiasedness under incomplete random sampling):**
    Given a population `x : Fin N → Int` and `B` incomplete samples (indicator matrix
    `inc : Fin B → Fin N → Int` where every population unit `i` appears in exactly
    `k` of the `B` samples, `∑_b inc b i = k`, even when `k < B` so each sample is
    strictly incomplete), summing sample totals across all `B` designs yields exact
    scaled population total `k * ∑_i x_i`, proving `(B / k) * sample_total` is
    exactly unbiased without exhaustive coverage. -/
theorem f38_horvitz_thompson_unbiased_incomplete_sampling
    {B N : Nat} (x : Fin N → Int) (inc : Fin B → Fin N → Int) (k : Int)
    (hBalanced : ∀ i : Fin N, finSumInt (fun b => inc b i) = k) :
    finSumInt (fun b => finSumInt (fun i => inc b i * x i)) = k * finSumInt x := by
  rw [finSumInt_swap]
  have hFactor :
      (fun i : Fin N => finSumInt (fun b => inc b i * x i)) =
      (fun i : Fin N => k * x i) := by
    funext i
    have hComm : (fun b : Fin B => inc b i * x i) = (fun b : Fin B => x i * inc b i) := by
      funext b; grind
    rw [hComm, finSumInt_mul_left, hBalanced i]
    grind
  rw [hFactor, finSumInt_mul_left]

/-! ## F39: Failure to recognise informational partitions -/

/-- **F39 (Grouping labels reveal partition structure invisible to unlabelled totals):**
    Two distinct two-object multiplicity partitions `(2, 2)` and `(3, 1)` produce the
    exact same unlabelled total observation count `4` (`2 + 2 = 3 + 1`), yet have
    strictly different collision statistics (`2² + 2² = 8 ≠ 10 = 3² + 1²`), proving
    partition labels carry strictly non-zero structural information at fixed read count. -/
theorem f39_partition_labels_distinguish_profiles_with_identical_total :
    let p1 : Nat × Nat := (2, 2)
    let p2 : Nat × Nat := (3, 1)
    (p1.1 + p1.2 = p2.1 + p2.2) ∧
    (p1 ≠ p2) ∧
    (p1.1 * p1.1 + p1.2 * p1.2 ≠ p2.1 * p2.1 + p2.2 * p2.2) := by
  decide

/-! ## F40: Confusing random and systematic error -/

/-- **F40 (MSE decomposition into bias, shared variance, and independent variance):**
    Under `MSE(n) = b² + V_s + V_e / n` (cleared denominator `n * MSE = n*(b² + V_s) + V_e`):
    1. When systematic error vanishes (`b = 0, V_s = 0`), increasing `n` strictly shrinks MSE.
    2. When systematic error is nonzero (`b² + V_s > 0`), `MSE(n)` NEVER drops below
       `b² + V_s` for ANY sample size `n ≥ 1` (`n * (b² + V_s) ≤ n * (b² + V_s) + V_e`). -/
theorem f40_mse_systematic_floor_vs_random_averaging
    (b : Int) (V_s V_e n : Nat) (_hn : 0 < n) :
    let sys : Nat := b.natAbs * b.natAbs + V_s
    -- Systematic floor is never averaged away for any n ≥ 1:
    (n * sys ≤ n * sys + V_e) ∧
    -- Independent error V_e strictly shrinks from sample size 1 to any n ≥ 2 (when V_e > 0):
    (2 ≤ n → 0 < V_e → V_e < n * V_e) := by
  intro sys
  constructor
  · omega
  · intro hn2 hVe
    have : 1 * V_e < n * V_e := Nat.mul_lt_mul_of_pos_right (by omega) hVe
    omega

/-! ## F41: Confusing observed dimensionality with generative complexity -/

/-- **F41 (Deterministic generator output cannot exceed input-seed bit complexity):**
    Any deterministic map `G : Fin (2 ^ B) → Fin (2 ^ D)` from a `B`-bit generative
    description/seed space to a `D`-bit observed state space with `B < D` cannot cover
    the observed space: there exists an observable `D`-bit state `y` unreachable by `G`.
    (Observed ambient dimension `D` does not imply `D` independent encoded bits.) -/
theorem f41_generator_output_bounded_by_seed_bits
    {B D : Nat} (hLt : B < D) (G : Fin (2 ^ B) → Fin (2 ^ D)) :
    ∃ y : Fin (2 ^ D), ∀ s : Fin (2 ^ B), G s ≠ y := by
  have hPow : 2 ^ B < 2 ^ D := by
    have hpos : 0 < 2 ^ B := Nat.pow_pos (by omega)
    have h1 : 2 * 2 ^ B ≤ 2 ^ D := by
      calc 2 * 2 ^ B = 2 ^ (B + 1) := by rw [Nat.pow_succ, Nat.mul_comm]
        _ ≤ 2 ^ D := Nat.pow_le_pow_right (by omega) hLt
    omega
  exact exists_unhit_of_lt hPow G

end FailureModesD
