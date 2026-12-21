import Mathlib

/- Preliminary algebraic core. Not compiler-verified in this environment. -/
theorem simultaneous_improvement
    {n k : ℕ}
    (J : (Fin n → ℝ) →ₗ[ℝ] (Fin k → ℝ))
    (hJ : Function.Surjective J) :
    ∃ v : Fin n → ℝ, ∀ i : Fin k, 0 < J v i := by
  obtain ⟨v, hv⟩ := hJ (fun _ => (1 : ℝ))
  refine ⟨v, ?_⟩
  intro i
  rw [hv]
  exact zero_lt_one

theorem necessary_tradeoff_implies_nonsurjective
    {n k : ℕ}
    (J : (Fin n → ℝ) →ₗ[ℝ] (Fin k → ℝ))
    (h : ¬ ∃ v : Fin n → ℝ, ∀ i : Fin k, 0 < J v i) :
    ¬ Function.Surjective J := by
  intro hJ
  exact h (simultaneous_improvement J hJ)
