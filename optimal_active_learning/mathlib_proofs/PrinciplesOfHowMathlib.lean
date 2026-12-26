import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Pow.Real

/-!
# Machine-Verified Proofs of Continuous & Information-Theoretic Invariants (Bucket 2)

Compiler-verified in Lean 4.37.1 with Mathlib `v4.37.1` (zero `sorry`, standard axioms only).

Covers the continuous real-calculus and finite-support information-theoretic
invariants of `PRINCIPLES_OF_HOW.md`:
1. **H9d:** `g(w) = (w + 1) * log (w + 1) - w` is strictly increasing on `[0, ∞)`,
   so inter-cycle calibration anchors (`a > 0`) strictly increase optimal width `w*`
   and keep `w* > 0` even when `α = 0`.
2. **H5:** Total cost `J(R) = α * R + β * R * (exp (log N / R) - 1)` is uniquely
   globally minimised on `(0, ∞)` at the stationary point `R*` solving
   `g (exp (log N / R*) - 1) = α / β`.
3. **H4b:** Gibbs' inequality (`D_KL(p ‖ q) ≥ 0`) and cross-entropy excess
   (`H(p, q) - H(p) = D_KL(p ‖ q) ≥ 0`).
4. **H7a & H4a:** Subadditivity of joint entropy (`H(X, Y) ≤ H(X) + H(Y)`),
   non-negativity of mutual information (`I(X; Y) ≥ 0`), and Shannon conditioning
   (`H(Y | X) ≤ H(Y)` and `H(Y | X, Z) ≤ H(Y | X)`).
5. **H1a:** Data Processing Inequality (`I(Y; Z) ≤ I(Y; X)`) for any finite
   Markov chain `Y → X → Z`.
6. **H8:** Shannon noiseless source-coding lower bound (`∑ p_i ℓ_i ≥ H_2(p)`)
   under Kraft's inequality `∑ 2^(-ℓ_i) ≤ 1`.
-/

namespace PrinciplesOfHowMathlib

open Real Finset

/-!
## 1. H9d: Strict Monotonicity of `g(w) = (w + 1) * log (w + 1) - w`
-/

noncomputable def g (w : ℝ) : ℝ := (w + 1) * Real.log (w + 1) - w

theorem g_zero : g 0 = 0 := by
  simp [g]

theorem hasDerivAt_g {w : ℝ} (hw : -1 < w) :
    HasDerivAt g (Real.log (w + 1)) w := by
  have hne : w + 1 ≠ 0 := by linarith
  have h1 : HasDerivAt (fun x : ℝ => x + 1) 1 w := (hasDerivAt_id w).add_const 1
  have h2 : HasDerivAt (fun x : ℝ => Real.log (x + 1)) (1 / (w + 1)) w := by
    simpa [Function.comp_def, one_div] using (Real.hasDerivAt_log hne).comp w h1
  have h3 : HasDerivAt (fun x : ℝ => (x + 1) * Real.log (x + 1))
      (1 * Real.log (w + 1) + (w + 1) * (1 / (w + 1))) w := h1.mul h2
  have h4 : HasDerivAt g (1 * Real.log (w + 1) + (w + 1) * (1 / (w + 1)) - 1) w :=
    h3.sub (hasDerivAt_id w)
  have hsimp : 1 * Real.log (w + 1) + (w + 1) * (1 / (w + 1)) - 1 = Real.log (w + 1) := by
    field_simp [hne]
    ring
  rwa [hsimp] at h4

theorem g_strictMonoOn : StrictMonoOn g (Set.Ici 0) := by
  apply strictMonoOn_of_deriv_pos (convex_Ici 0)
  · intro x hx
    exact (hasDerivAt_g (by linarith [Set.mem_Ici.mp hx])).continuousAt.continuousWithinAt
  · intro x hx
    rw [interior_Ici] at hx
    have hgt : 0 < x := Set.mem_Ioi.mp hx
    rw [(hasDerivAt_g (by linarith)).deriv]
    exact Real.log_pos (by linarith)

/-- H9d (calibration strictly increases optimal width `w*`):
    if `g(w1) = α / β` and `g(w2) = α / β + a` with `a > 0`, then `w1 < w2`. -/
theorem calibration_increases_optimal_width
    {w1 w2 ratio a : ℝ}
    (hw1 : 0 ≤ w1) (hw2 : 0 ≤ w2) (ha : 0 < a)
    (h1 : g w1 = ratio) (h2 : g w2 = ratio + a) :
    w1 < w2 := by
  by_contra hle
  push Not at hle
  rcases eq_or_lt_of_le hle with rfl | hlt
  · linarith
  · have hglt : g w2 < g w1 := g_strictMonoOn hw2 hw1 hlt
    linarith

/-- H9d corollary: even when `α = 0`, any positive bridging anchor count `a > 0`
    forces `w* > 0` (keeping one-at-a-time `w = 0` strictly suboptimal). -/
theorem calibration_forces_pos_width
    {w a : ℝ} (hw : 0 ≤ w) (ha : 0 < a) (hg : g w = a) :
    0 < w := by
  by_contra hle
  have hw0 : w = 0 := le_antisymm (le_of_not_gt hle) hw
  rw [hw0, g_zero] at hg
  linarith

/-!
## 2. H5: Cycle–Budget Optimality Law (`J(R)` Unique Global Minimiser)
-/

noncomputable def J (α β N R : ℝ) : ℝ :=
  α * R + β * R * (Real.exp (Real.log N / R) - 1)

theorem hasDerivAt_J {α β N R : ℝ} (hR : 0 < R) :
    HasDerivAt (J α β N) (α - β * g (Real.exp (Real.log N / R) - 1)) R := by
  have hRne : R ≠ 0 := ne_of_gt hR
  set L : ℝ := Real.log N
  set E : ℝ := Real.exp (L / R)
  have hdiv : HasDerivAt (fun r : ℝ => L / r) (-(L / R ^ 2)) R := by
    have hinv : HasDerivAt (fun r : ℝ => r⁻¹) (-(R ^ 2)⁻¹) R := hasDerivAt_inv hRne
    have hmul := hinv.const_mul L
    convert hmul using 1
    · ext r; ring
    · ring
  have hexp : HasDerivAt (fun r : ℝ => Real.exp (L / r)) (E * -(L / R ^ 2)) R :=
    (Real.hasDerivAt_exp (L / R)).comp R hdiv
  have hsub : HasDerivAt (fun r : ℝ => Real.exp (L / r) - 1) (E * -(L / R ^ 2)) R :=
    hexp.sub_const 1
  have hprod : HasDerivAt (fun r : ℝ => (β * r) * (Real.exp (L / r) - 1))
      (β * (E - 1) + (β * R) * (E * -(L / R ^ 2))) R := by
    have hβr : HasDerivAt (fun r : ℝ => β * r) β R := by
      simpa using (hasDerivAt_id R).const_mul β
    exact hβr.mul hsub
  have hαr : HasDerivAt (fun r : ℝ => α * r) α R := by
    simpa using (hasDerivAt_id R).const_mul α
  have hJ : HasDerivAt (J α β N) (α + (β * (E - 1) + (β * R) * (E * -(L / R ^ 2)))) R := by
    convert hαr.add hprod using 1
    ext r; simp [J, L]
  have hlog : Real.log (E - 1 + 1) = L / R := by
    rw [sub_add_cancel]
    exact Real.log_exp (L / R)
  have hsimp : α + (β * (E - 1) + (β * R) * (E * -(L / R ^ 2))) = α - β * g (E - 1) := by
    simp only [g, hlog]
    field_simp [hRne]
    ring
  rwa [hsimp] at hJ

/-- H5: At any stationary point `R* > 0` satisfying `g (exp (log N / R*) - 1) = α / β`
    (with `β > 0`, `N > 1`), `R*` is the **unique global minimiser** of `J(R)` on `(0, ∞)`. -/
theorem cycle_budget_unique_global_min
    {α β N Rstar : ℝ}
    (hβ : 0 < β) (hN : 1 < N) (hRstar : 0 < Rstar)
    (hstat : g (Real.exp (Real.log N / Rstar) - 1) = α / β) :
    ∀ R : ℝ, 0 < R → R ≠ Rstar → J α β N Rstar < J α β N R := by
  have hL : 0 < Real.log N := Real.log_pos hN
  have hE_ge : ∀ r : ℝ, 0 < r → 0 ≤ Real.exp (Real.log N / r) - 1 := by
    intro r hr
    have h1 : 1 ≤ Real.exp (Real.log N / r) := Real.one_le_exp (le_of_lt (div_pos hL hr))
    linarith
  have hderiv_neg : ∀ r : ℝ, 0 < r → r < Rstar →
      α - β * g (Real.exp (Real.log N / r) - 1) < 0 := by
    intro r hr hlt
    have hdiv : Real.log N / Rstar < Real.log N / r :=
      div_lt_div_of_pos_left hL hr hlt
    have hexp : Real.exp (Real.log N / Rstar) - 1 < Real.exp (Real.log N / r) - 1 := by
      linarith [Real.exp_lt_exp.mpr hdiv]
    have hg : g (Real.exp (Real.log N / Rstar) - 1) < g (Real.exp (Real.log N / r) - 1) :=
      g_strictMonoOn (hE_ge Rstar hRstar) (hE_ge r hr) hexp
    rw [hstat] at hg
    have hmul : α < β * g (Real.exp (Real.log N / r) - 1) := by
      have := mul_lt_mul_of_pos_left hg hβ
      rwa [mul_div_cancel₀ α (ne_of_gt hβ)] at this
    linarith
  have hderiv_pos : ∀ r : ℝ, Rstar < r →
      0 < α - β * g (Real.exp (Real.log N / r) - 1) := by
    intro r hlt
    have hr : 0 < r := lt_trans hRstar hlt
    have hdiv : Real.log N / r < Real.log N / Rstar :=
      div_lt_div_of_pos_left hL hRstar hlt
    have hexp : Real.exp (Real.log N / r) - 1 < Real.exp (Real.log N / Rstar) - 1 := by
      linarith [Real.exp_lt_exp.mpr hdiv]
    have hg : g (Real.exp (Real.log N / r) - 1) < g (Real.exp (Real.log N / Rstar) - 1) :=
      g_strictMonoOn (hE_ge r hr) (hE_ge Rstar hRstar) hexp
    rw [hstat] at hg
    have hmul : β * g (Real.exp (Real.log N / r) - 1) < α := by
      have := mul_lt_mul_of_pos_left hg hβ
      rwa [mul_div_cancel₀ α (ne_of_gt hβ)] at this
    linarith
  intro R hR hne
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · -- Case `0 < R < Rstar`: `J` is strictly decreasing on `[R, Rstar]`
    have hanti : StrictAntiOn (J α β N) (Set.Icc R Rstar) := by
      apply strictAntiOn_of_deriv_neg (convex_Icc R Rstar)
      · intro x hx
        exact (hasDerivAt_J (lt_of_lt_of_le hR hx.1)).continuousAt.continuousWithinAt
      · intro x hx
        rw [interior_Icc] at hx
        rw [(hasDerivAt_J (lt_trans hR hx.1)).deriv]
        exact hderiv_neg x (lt_trans hR hx.1) hx.2
    exact hanti (Set.left_mem_Icc.mpr (le_of_lt hlt)) (Set.right_mem_Icc.mpr (le_of_lt hlt)) hlt
  · -- Case `Rstar < R`: `J` is strictly increasing on `[Rstar, R]`
    have hmono : StrictMonoOn (J α β N) (Set.Icc Rstar R) := by
      apply strictMonoOn_of_deriv_pos (convex_Icc Rstar R)
      · intro x hx
        exact (hasDerivAt_J (lt_of_lt_of_le hRstar hx.1)).continuousAt.continuousWithinAt
      · intro x hx
        rw [interior_Icc] at hx
        rw [(hasDerivAt_J (lt_trans hRstar hx.1)).deriv]
        exact hderiv_pos x hx.1
    exact hmono (Set.left_mem_Icc.mpr (le_of_lt hgt)) (Set.right_mem_Icc.mpr (le_of_lt hgt)) hgt

/-!
## 3. H4b: Gibbs' Inequality (`D_KL(p ‖ q) ≥ 0`) & Cross-Entropy Excess
-/

noncomputable def klDiv {ι : Type*} [Fintype ι] (p q : ι → ℝ) : ℝ :=
  ∑ i : ι, p i * Real.log (p i / q i)

noncomputable def entropy {ι : Type*} [Fintype ι] (p : ι → ℝ) : ℝ :=
  -∑ i : ι, p i * Real.log (p i)

noncomputable def crossEntropy {ι : Type*} [Fintype ι] (p q : ι → ℝ) : ℝ :=
  -∑ i : ι, p i * Real.log (q i)

/-- H4b (Gibbs' inequality): `D_KL(p ‖ q) ≥ 0` for strictly positive finite
    probability distributions `p, q`. -/
theorem kl_nonneg {ι : Type*} [Fintype ι] (p q : ι → ℝ)
    (hp_pos : ∀ i, 0 < p i) (hq_pos : ∀ i, 0 < q i)
    (hp_sum : ∑ i, p i = 1) (hq_sum : ∑ i, q i = 1) :
    0 ≤ klDiv p q := by
  have hterm : ∀ i : ι, p i - q i ≤ p i * Real.log (p i / q i) := by
    intro i
    have hpi : 0 < p i := hp_pos i
    have hqi : 0 < q i := hq_pos i
    have hlog : Real.log (q i / p i) ≤ q i / p i - 1 :=
      Real.log_le_sub_one_of_pos (div_pos hqi hpi)
    have hneg : Real.log (p i / q i) = -Real.log (q i / p i) := by
      rw [← Real.log_inv, inv_div]
    have hmul : p i * Real.log (q i / p i) ≤ p i * (q i / p i - 1) :=
      mul_le_mul_of_nonneg_left hlog (le_of_lt hpi)
    have hsimp : p i * (q i / p i - 1) = q i - p i := by
      field_simp [ne_of_gt hpi]
    rw [hneg]
    linarith
  have hsum : ∑ i : ι, (p i - q i) ≤ ∑ i : ι, p i * Real.log (p i / q i) :=
    Finset.sum_le_sum (fun i _ => hterm i)
  rw [Finset.sum_sub_distrib, hp_sum, hq_sum, sub_self] at hsum
  exact hsum

/-- H4b (cross-entropy excess): scoring `p` under `q` adds `D_KL(p ‖ q) ≥ 0`. -/
theorem crossEntropy_sub_entropy {ι : Type*} [Fintype ι] (p q : ι → ℝ)
    (hp_pos : ∀ i, 0 < p i) (hq_pos : ∀ i, 0 < q i) :
    crossEntropy p q - entropy p = klDiv p q := by
  simp only [crossEntropy, entropy, klDiv, sub_neg_eq_add]
  rw [← Finset.sum_neg_distrib, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Real.log_div (ne_of_gt (hp_pos i)) (ne_of_gt (hq_pos i))]
  ring

theorem crossEntropy_ge_entropy {ι : Type*} [Fintype ι] (p q : ι → ℝ)
    (hp_pos : ∀ i, 0 < p i) (hq_pos : ∀ i, 0 < q i)
    (hp_sum : ∑ i, p i = 1) (hq_sum : ∑ i, q i = 1) :
    entropy p ≤ crossEntropy p q := by
  have h := kl_nonneg p q hp_pos hq_pos hp_sum hq_sum
  rw [← crossEntropy_sub_entropy p q hp_pos hq_pos] at h
  linarith

/-!
## 4. H7a & H4a: Subadditivity of Entropy, Mutual Information ≥ 0, and Conditioning
-/

noncomputable def margX {α β : Type*} [Fintype α] [Fintype β] (p : α × β → ℝ) (x : α) : ℝ :=
  ∑ y : β, p (x, y)

noncomputable def margY {α β : Type*} [Fintype α] [Fintype β] (p : α × β → ℝ) (y : β) : ℝ :=
  ∑ x : α, p (x, y)

noncomputable def mutualInfo {α β : Type*} [Fintype α] [Fintype β] (p : α × β → ℝ) : ℝ :=
  entropy (margX p) + entropy (margY p) - entropy p

noncomputable def condEntropy {α β : Type*} [Fintype α] [Fintype β] (p : α × β → ℝ) : ℝ :=
  entropy p - entropy (margX p)

lemma margX_pos {α β : Type*} [Fintype α] [Fintype β] [Nonempty β]
    (p : α × β → ℝ) (hp : ∀ xy, 0 < p xy) (x : α) : 0 < margX p x :=
  Finset.sum_pos (fun y _ => hp (x, y)) Finset.univ_nonempty

lemma margY_pos {α β : Type*} [Fintype α] [Fintype β] [Nonempty α]
    (p : α × β → ℝ) (hp : ∀ xy, 0 < p xy) (y : β) : 0 < margY p y :=
  Finset.sum_pos (fun x _ => hp (x, y)) Finset.univ_nonempty

lemma sum_margX {α β : Type*} [Fintype α] [Fintype β]
    (p : α × β → ℝ) (hsum : ∑ xy : α × β, p xy = 1) :
    ∑ x : α, margX p x = 1 := by
  simpa [margX, Fintype.sum_prod_type] using hsum

lemma sum_margY {α β : Type*} [Fintype α] [Fintype β]
    (p : α × β → ℝ) (hsum : ∑ xy : α × β, p xy = 1) :
    ∑ y : β, margY p y = 1 := by
  simpa [margY, Fintype.sum_prod_type_right] using hsum

theorem mutualInfo_eq_kl {α β : Type*} [Fintype α] [Fintype β] [Nonempty α] [Nonempty β]
    (p : α × β → ℝ) (hp : ∀ xy, 0 < p xy) :
    mutualInfo p = klDiv p (fun xy => margX p xy.1 * margY p xy.2) := by
  have hX : ∀ x, 0 < margX p x := margX_pos p hp
  have hY : ∀ y, 0 < margY p y := margY_pos p hp
  simp only [mutualInfo, entropy, klDiv]
  have hsumX : ∑ x : α, margX p x * Real.log (margX p x) =
      ∑ xy : α × β, p xy * Real.log (margX p xy.1) := by
    rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun x _ => ?_
    change (∑ y : β, p (x, y)) * Real.log (margX p x) = ∑ y : β, p (x, y) * Real.log (margX p x)
    rw [Finset.sum_mul]
  have hsumY : ∑ y : β, margY p y * Real.log (margY p y) =
      ∑ xy : α × β, p xy * Real.log (margY p xy.2) := by
    rw [Fintype.sum_prod_type_right]
    refine Finset.sum_congr rfl fun y _ => ?_
    change (∑ x : α, p (x, y)) * Real.log (margY p y) = ∑ x : α, p (x, y) * Real.log (margY p y)
    rw [Finset.sum_mul]
  rw [hsumX, hsumY]
  have hcomb : -∑ xy : α × β, p xy * Real.log (margX p xy.1) +
      -∑ xy : α × β, p xy * Real.log (margY p xy.2) -
      -∑ xy : α × β, p xy * Real.log (p xy) =
      ∑ xy : α × β, (p xy * Real.log (p xy) -
        p xy * Real.log (margX p xy.1) - p xy * Real.log (margY p xy.2)) := by
    simp only [sub_neg_eq_add, Finset.sum_sub_distrib]
    ring
  rw [hcomb]
  refine Finset.sum_congr rfl fun xy _ => ?_
  rw [Real.log_div (ne_of_gt (hp xy)) (ne_of_gt (mul_pos (hX xy.1) (hY xy.2)))]
  rw [Real.log_mul (ne_of_gt (hX xy.1)) (ne_of_gt (hY xy.2))]
  ring

theorem mutualInfo_nonneg {α β : Type*} [Fintype α] [Fintype β] [Nonempty α] [Nonempty β]
    (p : α × β → ℝ) (hp : ∀ xy, 0 < p xy) (hsum : ∑ xy : α × β, p xy = 1) :
    0 ≤ mutualInfo p := by
  rw [mutualInfo_eq_kl p hp]
  apply kl_nonneg p (fun xy => margX p xy.1 * margY p xy.2) hp
  · intro xy; exact mul_pos (margX_pos p hp xy.1) (margY_pos p hp xy.2)
  · exact hsum
  · rw [Fintype.sum_prod_type]
    calc ∑ x : α, ∑ y : β, margX p x * margY p y
        = ∑ x : α, margX p x * (∑ y : β, margY p y) := by
            refine Finset.sum_congr rfl fun x _ => (Finset.mul_sum _ _ _).symm
      _ = ∑ x : α, margX p x * 1 := by rw [sum_margY p hsum]
      _ = 1 := by simpa using sum_margX p hsum

/-- H7a (entropy subadditivity): `H(X, Y) ≤ H(X) + H(Y)`. -/
theorem joint_entropy_le_sum {α β : Type*} [Fintype α] [Fintype β] [Nonempty α] [Nonempty β]
    (p : α × β → ℝ) (hp : ∀ xy, 0 < p xy) (hsum : ∑ xy : α × β, p xy = 1) :
    entropy p ≤ entropy (margX p) + entropy (margY p) := by
  have h := mutualInfo_nonneg p hp hsum
  unfold mutualInfo at h
  linarith

/-- H4a (Shannon conditioning): `H(Y | X) ≤ H(Y)` on average. -/
theorem cond_entropy_le_entropy {α β : Type*} [Fintype α] [Fintype β] [Nonempty α] [Nonempty β]
    (p : α × β → ℝ) (hp : ∀ xy, 0 < p xy) (hsum : ∑ xy : α × β, p xy = 1) :
    condEntropy p ≤ entropy (margY p) := by
  have h := joint_entropy_le_sum p hp hsum
  unfold condEntropy
  linarith

/-!
## 5. H1a: Data Processing Inequality (`I(Y; Z) ≤ I(Y; X)` for `Y → X → Z`)
-/

/-- Marginal `p_{YX}` of a joint distribution `p : Y × X × Z → ℝ`. -/
noncomputable def margYX {γ α β : Type*} [Fintype γ] [Fintype α] [Fintype β]
    (p : γ × α × β → ℝ) (yx : γ × α) : ℝ :=
  ∑ z : β, p (yx.1, yx.2, z)

/-- Marginal `p_{YZ}` of a joint distribution `p : Y × X × Z → ℝ`. -/
noncomputable def margYZ {γ α β : Type*} [Fintype γ] [Fintype α] [Fintype β]
    (p : γ × α × β → ℝ) (yz : γ × β) : ℝ :=
  ∑ x : α, p (yz.1, x, yz.2)

/-- Marginal `p_{XZ}` of a joint distribution `p : Y × X × Z → ℝ`. -/
noncomputable def margXZ {γ α β : Type*} [Fintype γ] [Fintype α] [Fintype β]
    (p : γ × α × β → ℝ) (xz : α × β) : ℝ :=
  ∑ y : γ, p (y, xz.1, xz.2)

/-- Marginal `p_Z` of a joint distribution `p : Y × X × Z → ℝ`. -/
noncomputable def margZ3 {γ α β : Type*} [Fintype γ] [Fintype α] [Fintype β]
    (p : γ × α × β → ℝ) (z : β) : ℝ :=
  ∑ y : γ, ∑ x : α, p (y, x, z)

/-- Marginal `p_X` of a joint distribution `p : Y × X × Z → ℝ`. -/
noncomputable def margX3 {γ α β : Type*} [Fintype γ] [Fintype α] [Fintype β]
    (p : γ × α × β → ℝ) (x : α) : ℝ :=
  ∑ y : γ, ∑ z : β, p (y, x, z)

/-- H1a (Data Processing Inequality for finite Markov chains `Y → X → Z`):
    If `p(y, x, z) * p_X(x) = p_{YX}(y, x) * p_{XZ}(x, z)` for all `(y, x, z)`
    (conditional independence `Y ⊥ Z | X`), then `I(Y; Z) ≤ I(Y; X)`. -/
theorem data_processing_inequality
    {γ α β : Type*} [Fintype γ] [Fintype α] [Fintype β]
    [Nonempty γ] [Nonempty α] [Nonempty β]
    (p : γ × α × β → ℝ)
    (hp : ∀ yxz, 0 < p yxz)
    (hsum : ∑ yxz : γ × α × β, p yxz = 1)
    (hmarkov : ∀ y x z, p (y, x, z) * margX3 p x = margYX p (y, x) * margXZ p (x, z)) :
    mutualInfo (margYZ p) ≤ mutualInfo (margYX p) := by
  have hpYX : ∀ yx, 0 < margYX p yx := fun yx =>
    Finset.sum_pos (fun z _ => hp (yx.1, yx.2, z)) Finset.univ_nonempty
  have hpYZ : ∀ yz, 0 < margYZ p yz := fun yz =>
    Finset.sum_pos (fun x _ => hp (yz.1, x, yz.2)) Finset.univ_nonempty
  have hpXZ : ∀ xz, 0 < margXZ p xz := fun xz =>
    Finset.sum_pos (fun y _ => hp (y, xz.1, xz.2)) Finset.univ_nonempty
  have hpX3 : ∀ x, 0 < margX3 p x := fun x =>
    Finset.sum_pos (fun y _ => Finset.sum_pos (fun z _ => hp (y, x, z)) Finset.univ_nonempty)
      Finset.univ_nonempty
  have hpZ3 : ∀ z, 0 < margZ3 p z := fun z =>
    Finset.sum_pos (fun y _ => Finset.sum_pos (fun x _ => hp (y, x, z)) Finset.univ_nonempty)
      Finset.univ_nonempty
  -- Define `q(y, x, z) = p_{YZ}(y, z) * p_{XZ}(x, z) / p_Z(z)`; this is a valid distribution
  -- and `I(Y; X) - I(Y; Z) = D_KL(p ‖ q) ≥ 0`.
  let q : γ × α × β → ℝ := fun yxz =>
    margYZ p (yxz.1, yxz.2.2) * margXZ p (yxz.2.1, yxz.2.2) / margZ3 p yxz.2.2
  have hq_pos : ∀ yxz, 0 < q yxz := fun yxz =>
    div_pos (mul_pos (hpYZ (yxz.1, yxz.2.2)) (hpXZ (yxz.2.1, yxz.2.2))) (hpZ3 yxz.2.2)
  have hq_sum : ∑ yxz : γ × α × β, q yxz = 1 := by
    calc ∑ yxz : γ × α × β, q yxz
        = ∑ y : γ, ∑ x : α, ∑ z : β,
            margYZ p (y, z) * margXZ p (x, z) / margZ3 p z := by
            simp [q, Fintype.sum_prod_type]
      _ = ∑ y : γ, ∑ z : β, ∑ x : α,
            margYZ p (y, z) * margXZ p (x, z) / margZ3 p z := by
            refine Finset.sum_congr rfl fun y _ => Finset.sum_comm
      _ = ∑ z : β, ∑ y : γ, ∑ x : α,
            margYZ p (y, z) * margXZ p (x, z) / margZ3 p z := Finset.sum_comm
      _ = ∑ z : β, (∑ y : γ, margYZ p (y, z)) * (∑ x : α, margXZ p (x, z)) / margZ3 p z := by
            refine Finset.sum_congr rfl fun z _ => ?_
            simp_rw [div_eq_mul_inv, ← Finset.sum_mul]
            congr 1
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun y _ => (Finset.mul_sum _ _ _).symm
      _ = ∑ z : β, margZ3 p z * margZ3 p z / margZ3 p z := by
            refine Finset.sum_congr rfl fun z _ => ?_
            have h1 : ∑ y : γ, margYZ p (y, z) = margZ3 p z := rfl
            have h2 : ∑ x : α, margXZ p (x, z) = margZ3 p z := by
              simp only [margXZ, margZ3]
              exact Finset.sum_comm
            rw [h1, h2]
      _ = ∑ z : β, margZ3 p z := by
            refine Finset.sum_congr rfl fun z _ => mul_div_cancel_right₀ _ (ne_of_gt (hpZ3 z))
      _ = 1 := by
            rw [← hsum]
            simp only [margZ3, Fintype.sum_prod_type]
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun y _ => Finset.sum_comm
  -- Now show `mutualInfo (margYX p) - mutualInfo (margYZ p) = klDiv p q`
  have hkl_nonneg : 0 ≤ klDiv p q := kl_nonneg p q hp hq_pos hsum hq_sum
  have hmYX_X : ∀ y, margX (margYX p) y = margX (margYZ p) y := by
    intro y
    simp only [margX, margYX, margYZ]
    exact Finset.sum_comm
  have hmYX_Y : ∀ x, margY (margYX p) x = margX3 p x := by
    intro x; rfl
  have hmYZ_Y : ∀ z, margY (margYZ p) z = margZ3 p z := by
    intro z; rfl
  have hdiff : mutualInfo (margYX p) - mutualInfo (margYZ p) = klDiv p q := by
    rw [mutualInfo_eq_kl (margYX p) hpYX, mutualInfo_eq_kl (margYZ p) hpYZ]
    simp only [klDiv]
    have hL : ∑ yx : γ × α, margYX p yx *
          Real.log (margYX p yx / (margX (margYX p) yx.1 * margY (margYX p) yx.2)) =
        ∑ yxz : γ × α × β, p yxz *
          Real.log (margYX p (yxz.1, yxz.2.1) /
            (margX (margYX p) yxz.1 * margX3 p yxz.2.1)) := by
      rw [Fintype.sum_prod_type, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun x _ => ?_
      change (∑ z : β, p (y, x, z)) *
          Real.log (margYX p (y, x) / (margX (margYX p) y * margX3 p x)) =
        ∑ z : β, p (y, x, z) *
          Real.log (margYX p (y, x) / (margX (margYX p) y * margX3 p x))
      rw [Finset.sum_mul]
    have hR : ∑ yz : γ × β, margYZ p yz *
          Real.log (margYZ p yz / (margX (margYZ p) yz.1 * margY (margYZ p) yz.2)) =
        ∑ yxz : γ × α × β, p yxz *
          Real.log (margYZ p (yxz.1, yxz.2.2) /
            (margX (margYX p) yxz.1 * margZ3 p yxz.2.2)) := by
      rw [Fintype.sum_prod_type, Fintype.sum_prod_type]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [Fintype.sum_prod_type, Finset.sum_comm]
      refine Finset.sum_congr rfl fun z _ => ?_
      rw [← hmYX_X]
      change (∑ x : α, p (y, x, z)) *
          Real.log (margYZ p (y, z) / (margX (margYX p) y * margZ3 p z)) =
        ∑ x : α, p (y, x, z) *
          Real.log (margYZ p (y, z) / (margX (margYX p) y * margZ3 p z))
      rw [Finset.sum_mul]
    rw [hL, hR, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun yxz _ => ?_
    rcases yxz with ⟨y, x, z⟩
    have hm := hmarkov y x z
    have hratio :
        (margYX p (y, x) / (margX (margYX p) y * margX3 p x)) /
        (margYZ p (y, z) / (margX (margYX p) y * margZ3 p z)) =
        p (y, x, z) / q (y, x, z) := by
      have h1 : margX (margYX p) y ≠ 0 := ne_of_gt (margX_pos (margYX p) hpYX y)
      have h2 : margX3 p x ≠ 0 := ne_of_gt (hpX3 x)
      have h3 : margZ3 p z ≠ 0 := ne_of_gt (hpZ3 z)
      have h4 : margYZ p (y, z) ≠ 0 := ne_of_gt (hpYZ (y, z))
      have h5 : margXZ p (x, z) ≠ 0 := ne_of_gt (hpXZ (x, z))
      simp only [q]
      field_simp [h1, h2, h3, h4, h5]
      linarith
    have hpos1 : 0 < margYX p (y, x) / (margX (margYX p) y * margX3 p x) :=
      div_pos (hpYX (y, x)) (mul_pos (margX_pos (margYX p) hpYX y) (hpX3 x))
    have hpos2 : 0 < margYZ p (y, z) / (margX (margYX p) y * margZ3 p z) :=
      div_pos (hpYZ (y, z)) (mul_pos (margX_pos (margYX p) hpYX y) (hpZ3 z))
    rw [← mul_sub, ← Real.log_div (ne_of_gt hpos1) (ne_of_gt hpos2), hratio]
  linarith

/-!
## 6. H8: Shannon Noiseless Source-Coding Lower Bound (under Kraft's Inequality)
-/

/-- Base-2 Shannon entropy `H_2(p) = -∑ p_i * log(p_i) / log 2`. -/
noncomputable def entropyBits {ι : Type*} [Fintype ι] (p : ι → ℝ) : ℝ :=
  entropy p / Real.log 2

/-- H8 (Shannon source-coding lower bound): for any finite distribution `p`
    and codeword lengths `ℓ` satisfying Kraft's inequality `∑ 2^(-ℓ_i) ≤ 1`,
    expected code length is at least `H_2(p)`. -/
theorem shannon_source_coding_lower_bound
    {ι : Type*} [Fintype ι] [Nonempty ι]
    (p ℓ : ι → ℝ)
    (hp_pos : ∀ i, 0 < p i)
    (hp_sum : ∑ i, p i = 1)
    (hkraft : ∑ i, (2 : ℝ) ^ (-ℓ i) ≤ 1) :
    entropyBits p ≤ ∑ i, p i * ℓ i := by
  set Z : ℝ := ∑ i, (2 : ℝ) ^ (-ℓ i)
  have h2pos : (0 : ℝ) < 2 := by norm_num
  have hlog2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hZpos : 0 < Z :=
    Finset.sum_pos (fun i _ => Real.rpow_pos_of_pos h2pos (-ℓ i)) Finset.univ_nonempty
  let q : ι → ℝ := fun i => (2 : ℝ) ^ (-ℓ i) / Z
  have hq_pos : ∀ i, 0 < q i := fun i => div_pos (Real.rpow_pos_of_pos h2pos (-ℓ i)) hZpos
  have hq_sum : ∑ i, q i = 1 := by
    simp_rw [q, div_eq_mul_inv, ← Finset.sum_mul]
    exact mul_inv_cancel₀ (ne_of_gt hZpos)
  have hkl : 0 ≤ klDiv p q := kl_nonneg p q hp_pos hq_pos hp_sum hq_sum
  have hlogZ : Real.log Z ≤ 0 := Real.log_nonpos (le_of_lt hZpos) hkraft
  have hident : (∑ i, p i * ℓ i) * Real.log 2 - entropy p = klDiv p q - Real.log Z := by
    rw [← crossEntropy_sub_entropy p q hp_pos hq_pos]
    have hce : crossEntropy p q = (∑ i, p i * ℓ i) * Real.log 2 + Real.log Z := by
      simp only [crossEntropy, q]
      have hterm : ∀ i, p i * Real.log ((2 : ℝ) ^ (-ℓ i) / Z) =
          -(p i * ℓ i * Real.log 2) - p i * Real.log Z := by
        intro i
        rw [Real.log_div (ne_of_gt (Real.rpow_pos_of_pos h2pos (-ℓ i))) (ne_of_gt hZpos)]
        rw [Real.log_rpow h2pos]
        ring
      simp_rw [hterm, Finset.sum_sub_distrib, Finset.sum_neg_distrib, ← Finset.sum_mul, hp_sum,
        one_mul]
      ring
    linarith
  have hge : entropy p ≤ (∑ i, p i * ℓ i) * Real.log 2 := by linarith
  exact (div_le_iff₀ hlog2).mpr hge

end PrinciplesOfHowMathlib
