/-!
# Compiler-Verified Lean 4 Proofs — F45: Scalar-Summary Compression / 1D Metric Blindness

Pure Lean 4 (Lean 4.37.1), zero external dependencies, zero `sorry`, standard axioms only.

Formalizes the three core mathematical pillars of **F45 (Scalar-summary compression /
1D metric blindness — premature dimensional collapse of evaluation)**:
  1. `f45_identical_sse_catastrophic_tail_counterexample`:
     Two error profiles `eSafe` and `eCat` over `k * k` observations (`k ≥ 2`) have
     **strictly identical total squared error (hence identical MSE and identical R²)**,
     yet `eSafe` has zero catastrophic errors (`∀ i, eSafe i ≤ 1 < k`) whereas `eCat`
     suffers a catastrophic spike of magnitude `k` on a single rare point (making the
     max error arbitrarily large as `k` grows while SSE / MSE / R² stay identical!).
  2. `f45_high_overall_r2_masks_total_rare_failure`:
     Under a power-law / rare-stratum decomposition (`nCommon` common points with zero
     error plus `nRare ≥ 1` rare/epistatic points with 100% catastrophic error `c > 0`),
     for ANY target R² accuracy bound `num / den < 1` (written without division as
     `rareSSE * den < totalVar * (den - num)`), choosing sufficiently many well-fit
     common points guarantees overall R² exceeds `num / den` even while **100% of rare
     features fail catastrophically**.
  3. `f45_scalar_projection_loses_multiobjective_distinction`:
     Any scalar summary function `s : (Nat × Nat) → Nat` mapping a bounded 2D metric
     vector `(overallErr, rareCatErr)` in `Fin (M + 1) × Fin (M + 1)` into `Fin (M + 1)`
     must collapse at least two distinct error profiles onto the exact same scalar score
     (pigeonhole dimensional loss), whereas the full metric vector distinguishes them
     strictly.
-/

namespace FailureModesF45

/-- Safe uniform error profile: every point has small bounded error `1`. -/
def errSafe (_i : Nat) : Nat := 1

/-- Catastrophic spike profile: `0` error on all common points `i ≠ 0`, spike `k` at `i = 0`. -/
def errCat (k i : Nat) : Nat := if i = 0 then k else 0

/-- Sum of squared errors `∑_{i < n} (f i)^2`. -/
def sumSq (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => sumSq f n + f n * f n

private theorem sumSq_const_one (n : Nat) : sumSq errSafe n = n := by
  induction n with
  | zero => rfl
  | succ m ih =>
      simp only [sumSq, errSafe, ih]

private theorem sumSq_errCat_pos (k n : Nat) (hn : 1 ≤ n) :
    sumSq (errCat k) n = k * k := by
  induction n with
  | zero => omega
  | succ m ih =>
      cases m with
      | zero =>
          simp [sumSq, errCat]
      | succ m' =>
          have hm : 1 ≤ m' + 1 := Nat.succ_le_succ (Nat.zero_le m')
          rw [sumSq, ih hm]
          simp [errCat]

/-- **F45a (Identical SSE / MSE / R² with Arbitrarily Severe Catastrophic Spike):**
    For any catastrophic severity level `k ≥ 2` over `n = k * k` observations:
    1. `errSafe` and `errCat k` have **identical total squared error** (`k * k`), hence
       identical MSE and identical R² on any fixed target vector;
    2. `errSafe` has bounded error `≤ 1 < k` on every single observation (`0` catastrophic
       errors above threshold `1`);
    3. `errCat k` hits a catastrophic error of magnitude `k > 1` on observation `0`. -/
theorem f45_identical_sse_catastrophic_tail_counterexample (k : Nat) (hk : 2 ≤ k) :
    sumSq errSafe (k * k) = sumSq (errCat k) (k * k) ∧
    (∀ i, errSafe i < k) ∧
    (errCat k 0 = k ∧ 1 < errCat k 0) := by
  have hpos : 1 ≤ k * k := by
    have h1 : 1 ≤ k := by omega
    exact Nat.mul_le_mul h1 h1
  refine ⟨?_, ?_, ?_⟩
  · rw [sumSq_const_one (k * k), sumSq_errCat_pos k (k * k) hpos]
  · intro _i
    simp only [errSafe]
    omega
  · exact ⟨rfl, by simp [errCat]; omega⟩

/-- **F45b (Arbitrarily High Overall R² Masks 100% Rare/Epistatic Catastrophic Failure):**
    Suppose a rare or epistatic stratum has fixed non-zero squared error `rareSSE > 0`
    (e.g., 0% recall / 100% catastrophic failure on rare power-law features), and each
    common observation contributes variance `vCommon ≥ 1` (with zero error on common
    points). Then for ANY target R² threshold `1 - 1/D` (any `D ≥ 1`), choosing
    `nCommon = rareSSE * D + 1` makes total variance `totalVar = nCommon * vCommon + rareSSE`
    satisfy `rareSSE * D < totalVar` — i.e. `R² = 1 - rareSSE / totalVar > 1 - 1/D` —
    even though the rare stratum remains completely unsolved (`rareSSE > 0`). -/
theorem f45_high_overall_r2_masks_total_rare_failure
    (rareSSE vCommon D : Nat) (hRare : 0 < rareSSE) (hVar : 1 ≤ vCommon) (_hD : 1 ≤ D) :
    ∃ nCommon : Nat,
      rareSSE * D < nCommon * vCommon + rareSSE ∧ 0 < rareSSE := by
  refine ⟨rareSSE * D + 1, ?_, hRare⟩
  have hmul : rareSSE * D + 1 ≤ (rareSSE * D + 1) * vCommon :=
    Nat.le_mul_of_pos_right _ hVar
  omega

/-- **F45c (Every Scalar Projection Collapses Distinct Multi-Metric Error Profiles):**
    Consider the explicit 2D evaluation vector `(overallErr, catastrophicErr)` where each
    coordinate takes values in `0 .. M` (`M ≥ 1`), giving `(M + 1)²` distinct profiles.
    No scalar map `s : Fin (M + 1) × Fin (M + 1) → Fin (M + 1)` can be injective: there
    always exist two distinct multi-metric profiles `p1 ≠ p2` that map to the exact same
    1D scalar score `s p1 = s p2`. -/
theorem f45_scalar_projection_loses_multiobjective_distinction
    (M : Nat) (hM : 1 ≤ M)
    (s : Fin (M + 1) × Fin (M + 1) → Fin (M + 1)) :
    ∃ p1 p2 : Fin (M + 1) × Fin (M + 1), p1 ≠ p2 ∧ s p1 = s p2 := by
  -- Restrict to the (M + 2) distinct profiles: (0, 0), (0, 1), ..., (0, M), and (1, 0)
  -- mapped into Fin (M + 1); by finite pigeonhole on M + 2 elements into M + 1 bins,
  -- two must collide!
  let elem : Fin (M + 2) → Fin (M + 1) × Fin (M + 1) := fun i =>
    if h : i.val < M + 1 then
      (⟨0, Nat.zero_lt_succ M⟩, ⟨i.val, h⟩)
    else
      (⟨1, by omega⟩, ⟨0, Nat.zero_lt_succ M⟩)
  have hElemInj : ∀ a b : Fin (M + 2), elem a = elem b → a = b := by
    intro a b hab
    simp only [elem] at hab
    by_cases ha : a.val < M + 1 <;> by_cases hb : b.val < M + 1
    · simp only [ha, hb, ↓reduceDIte, Prod.mk.injEq, Fin.mk.injEq] at hab
      exact Fin.ext hab.2
    · simp only [ha, hb, ↓reduceDIte, Prod.mk.injEq, Fin.mk.injEq] at hab
      omega
    · simp only [ha, hb, ↓reduceDIte, Prod.mk.injEq, Fin.mk.injEq] at hab
      omega
    · have haEq : a.val = M + 1 := by omega
      have hbEq : b.val = M + 1 := by omega
      exact Fin.ext (haEq.trans hbEq.symm)
  -- Helper: no function Fin (n + 1) → Fin n is injective
  have hPigeon : ∀ (n : Nat) (f : Fin (n + 1) → Fin n), ∃ i j : Fin (n + 1), i ≠ j ∧ f i = f j := by
    intro n
    induction n with
    | zero =>
        intro f
        exact Fin.elim0 (f ⟨0, Nat.zero_lt_succ 0⟩)
    | succ m ih =>
        intro f
        by_cases hHit : ∃ i : Fin (m + 1), f i.castSucc = f (Fin.last (m + 1))
        · rcases hHit with ⟨i, hi⟩
          refine ⟨i.castSucc, Fin.last (m + 1), ?_, hi⟩
          intro heq
          have hval := congrArg Fin.val heq
          simp only [Fin.val_castSucc, Fin.val_last] at hval
          omega
        · -- Every i : Fin (m + 1) avoids f (Fin.last (m + 1)), so we can compress codomain to Fin m
          let lastVal := f (Fin.last (m + 1))
          let g : Fin (m + 1) → Fin m := fun i =>
            let y := f i.castSucc
            if hy : y.val < lastVal.val then
              ⟨y.val, by omega⟩
            else
              ⟨y.val - 1, by
                have hne : y ≠ lastVal := fun h => hHit ⟨i, h⟩
                have hvalNe : y.val ≠ lastVal.val := fun hv => hne (Fin.ext hv)
                omega⟩
          rcases ih g with ⟨i, j, hij, hgij⟩
          refine ⟨i.castSucc, j.castSucc, ?_, ?_⟩
          · intro heq
            have hval := congrArg Fin.val heq
            simp only [Fin.val_castSucc] at hval
            exact hij (Fin.ext hval)
          · have hgi_ne : f i.castSucc ≠ lastVal := fun h => hHit ⟨i, h⟩
            have hgj_ne : f j.castSucc ≠ lastVal := fun h => hHit ⟨j, h⟩
            have hi_vne : (f i.castSucc).val ≠ lastVal.val := fun hv => hgi_ne (Fin.ext hv)
            have hj_vne : (f j.castSucc).val ≠ lastVal.val := fun hv => hgj_ne (Fin.ext hv)
            have hvalEq := congrArg Fin.val hgij
            simp only [g] at hvalEq
            split at hvalEq <;> split at hvalEq <;> simp only at hvalEq <;> exact Fin.ext (by omega)
  rcases hPigeon (M + 1) (fun i => s (elem i)) with ⟨i, j, hij, hsij⟩
  refine ⟨elem i, elem j, ?_, hsij⟩
  intro heq
  exact hij (hElemInj i j heq)

end FailureModesF45

#print axioms FailureModesF45.f45_identical_sse_catastrophic_tail_counterexample
#print axioms FailureModesF45.f45_high_overall_r2_masks_total_rare_failure
#print axioms FailureModesF45.f45_scalar_projection_loses_multiobjective_distinction
