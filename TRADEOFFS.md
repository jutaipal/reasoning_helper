# Trade-offs, dimensionality, and optimality

> **Rule of thumb (F07):** *Never accept a trade-off as a law of nature until you have tested a move that improves both.*
> **Formal statement:** For differentiable objectives $F : \mathbb{R}^n \to \mathbb{R}^k$ at $x$, a strict common first-order improvement direction $v$ exists if and only if $0 \notin \operatorname{conv}\{\nabla f_i(x)\}$, equivalently $\gamma(x) = \min_{p \in \Delta_k} \|\sum_i p_i \nabla f_i(x)\| > 0$. Read this together with the explicit boundaries in *What is NOT established* below.

## Verified analytic first-order theorem

Let F: R^n → R^k be differentiable at x, all objectives maximised, and J = DF(x). If J has full row rank k (necessarily k ≤ n), choose v = Jᵀ(JJᵀ)⁻¹ 1. Then Jv = 1; hence F_i(x+tv) > F_i(x) for every i and all sufficiently small positive t. Therefore a local Pareto optimum cannot have full-row-rank J. This is a **necessary** condition, not a characterisation of all non-Pareto points.

More generally, a common strict first-order improvement direction exists if and only if 0 is not in the convex hull of the objective gradients. This is an application of separation / Gordan's theorem of alternatives. Full row rank is sufficient but not necessary for common improvement. Rank deficiency does not imply a trade-off: identical nonzero gradients are rank deficient yet all improve together.

## Quantitative common improvement margin

For gradients g_i, define γ = max_{||v|| ≤ 1} min_i g_i·v. Minimax duality yields γ = min_{p∈Δ_k} ||Σ_i p_i g_i|| ≥ 0. γ > 0 precisely when a strict common first-order improvement direction exists. γ = 0 expresses first-order Pareto stationarity, which need not imply local or global Pareto optimality. If J has full row rank, γ ≥ σ_min(J)/√k, where σ_min is the smallest nonzero singular value (for k≤n).

## Quadratic example

Let f_i(x) = −1/2 ||x−a_i||². Then γ(x) = dist(x, conv{a_i}), since g_i=a_i−x, and weighted gradient sums equal a_p−x. Thus γ=0 exactly on the convex hull of optima. The Pareto-efficient set is exactly conv{a_i}: outside it, the projection direction strictly improves every squared distance; inside it, no point can dominate a convex combination of the optima. If a_i are in affine general position, the hull's affine dimension is min(k−1,n). With a shared SPD curvature H, the result holds after a change of coordinates z=H^(1/2)x, with Euclidean distances measured in that transformed metric.

## Random-gradient dimensionality (assumptions essential)

For independent centrally symmetric gradients in general position, Wendel's theorem gives P(common strict improvement) = 2^(1−k) Σ_{j=0}^{n−1} C(k−1,j). It equals one whenever k ≤ n. There is an asymptotic transition around k≈2n in this *random-orientation model*, not a universal transition for optimisation trajectories.

Let D contain rows (g_2−g_1)ᵀ,...,(g_k−g_1)ᵀ and let P project onto ker D. Then dim ker D ≥ n−k+1. With v=Pg_1, every objective has derivative g_i·v=||v||². For iid isotropic Gaussian gradients and k≤n, the mean gradient is independent of D; the expected fraction ||P ḡ||² / ||ḡ||² equals (n−k+1)/n. This fraction concerns *equal-rate gradient improvement*, NOT the probability or proportion of genuine objective trade-offs.

## What is NOT established

- A universal law saying trade-offs increase monotonically through optimisation.
- That any empirical trade-off signals proximity to a global optimum.
- That dimension counting alone guarantees improvement in constrained or dependent systems.
- That all empirical objectives are independent, isotropic, or have shared curvature.
- That the codimension of singular Jacobians transfers automatically to arbitrary nonlinear maps without suitable genericity/transversality assumptions.

Counterexamples: F=(x,−x) conflicts everywhere; F=(x,x) never conflicts; boundary constraints can block jointly improving directions even at full-row-rank J; nonconvex functions may be first-order stationary at dominated points.

## Testable hypothesis

During optimisation from generic initial conditions, the local common-improvement margin γ may often decrease while gradients become increasingly dependent. Test this empirically rather than asserting it universally. Measure γ and objective gains across iterations, control k/n, gradient correlations, rank, constraints, random seeds and strongly nonlinear counterexamples. Report both successful and failed predictions.

## Formalisation status

The following preliminary Lean-style formulation captures the elementary surjectivity implication but has **not been compiler-verified**. It deliberately does not claim to prove genericity, probability or time-dependent optimisation dynamics.

```lean
import Mathlib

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
```
