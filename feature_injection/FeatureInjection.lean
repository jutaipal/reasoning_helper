/-
  FeatureInjection.lean
  Information-Theoretic Laws of Feature-Injection Overhead (Pure Lean 4.37.1)

  Zero external dependencies, zero `sorry`, standard axioms only.
  Verifies the exact algebraic core of the three feature-injection regimes:
    Law 1: Blind modification of an unknown internal system (collateral-damage law,
           paralleling research/power-levers).
    Law 2: Hard-bottleneck replacement loss (Data-Processing Inequality / fibre collapse).
    Law 3: Bypassable side-channel wiring/calibration overhead (finite-sample MDL tax)
           and the constructive zero-collateral recipe.
-/

namespace FeatureInjection

private theorem int_mul_self_nonneg (x : Int) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have hneg : 0 ≤ -x := by omega
    have heq : x * x = (-x) * (-x) := by
      rw [Int.neg_mul_neg]
    rw [heq]
    exact Int.mul_nonneg hneg hneg

/-! ## Law 1: Blind modification of an unknown internal representation -/

/--
  Theorem 1 (Forced blind write strictly hurts below κ = 1/4).
  Let S > 0 be the true feature variance, and c = cos(theta) = c_num / D (D > 0)
  be the alignment between the injected direction and the true unknown internal direction
  (so κ = c^2). Forced full-amplitude injection gives target error
    E_forced = 2 * S * (1 - c)
  compared to do-nothing error S.
  In cleared denominators (multiplied by D > 0):
    2 * S * (D - c_num) > S * D  <=>  2 * c_num < D  (i.e. c < 1/2, κ < 1/4).
  Combined with Gaussian rate-distortion κ <= 1 - 2^(-2R/d), forced injection
  strictly increases error whenever R < (d/2) * log2(4/3) ≈ 0.2075 * d bits.
-/
theorem forced_blind_write_hurts_below_quarter
    (S D c_num : Int) (hS : 0 < S) (h_align : 2 * c_num < D) :
    S * D < 2 * S * (D - c_num) := by
  have h1 : D < 2 * (D - c_num) := by omega
  have h2 : S * D < S * (2 * (D - c_num)) := Int.mul_lt_mul_of_pos_left h1 hS
  have h3 : S * (2 * (D - c_num)) = 2 * S * (D - c_num) := by
    calc S * (2 * (D - c_num))
        = (S * 2) * (D - c_num) := (Int.mul_assoc S 2 (D - c_num)).symm
      _ = (2 * S) * (D - c_num) := by rw [Int.mul_comm S 2]
  rw [← h3]
  exact h2

/--
  Theorem 2 (Imperfect alignment always inflicts strictly positive collateral damage).
  For any nonzero write amplitude α (α^2 > 0), background weight λ > 0, and
  imperfect alignment κ = k_num / D < 1 (i.e. k_num < D), collateral damage
  λ * α^2 * (D - k_num) is strictly positive.
-/
theorem collateral_damage_strictly_positive
    (lam alpha_sq D k_num : Int)
    (hlam : 0 < lam) (ha : 0 < alpha_sq) (himp : k_num < D) :
    0 < lam * alpha_sq * (D - k_num) := by
  have h1 : 0 < D - k_num := Int.sub_pos.mpr himp
  exact Int.mul_pos (Int.mul_pos hlam ha) h1

/--
  Theorem 3 (Collateral-constrained forced write threshold with background weight λ = 1).
  With equal weight on preserving background knowledge (λ = 1), total loss of a forced
  full-amplitude write is S * (2*(1 - c) + (1 - c^2)) versus do-nothing loss S.
  In cleared denominators (D^2 > 0), forced injection strictly worsens total loss
  whenever c^2 + 2*c < 2 (i.e. c < √3 - 1, κ < 4 - 2√3 ≈ 0.536).
-/
theorem forced_write_hurts_with_background_eq_one
    (S D c_num : Int) (hS : 0 < S) (hcond : c_num * c_num + 2 * D * c_num < 2 * D * D) :
    S * (D * D) < S * (2 * D * (D - c_num) + (D * D - c_num * c_num)) := by
  have hmul : 2 * D * (D - c_num) = 2 * D * D - 2 * D * c_num := Int.mul_sub (2 * D) D c_num
  have h1 : D * D < 2 * D * (D - c_num) + (D * D - c_num * c_num) := by omega
  exact Int.mul_lt_mul_of_pos_left h1 hS

/--
  Theorem 4 (Optimal damped write strictly beats do-nothing whenever κ > 0).
  For alignment κ = k_num / D in (0, 1) and background weight λ > 0, minimising
    L(α) = (√S - α√κ)^2 + λ α^2 (1 - κ)
  gives L(α*) = S * λ(1 - κ) / (κ + λ(1 - κ)) < S.
-/
theorem damped_write_beats_do_nothing
    (S lam D k_num : Int) (hS : 0 < S) (hk_pos : 0 < k_num) :
    S * (lam * (D - k_num)) < S * (k_num + lam * (D - k_num)) := by
  have h1 : lam * (D - k_num) < k_num + lam * (D - k_num) := by omega
  exact Int.mul_lt_mul_of_pos_left h1 hS

/--
  Theorem 5 (Collateral-damage ceiling: higher background capability λ shrinks safe edits).
  Achieved feature fraction κ / (κ + λ(1 - κ)) strictly decreases as background weight
  increases from λ1 to λ2 (λ1 < λ2): the more capable the system being modified,
  the smaller the safe write fraction at fixed knowledge R.
-/
theorem achieved_fraction_decreases_with_background_weight
    (lam1 lam2 D k_num : Int)
    (hlam : lam1 < lam2) (hk_pos : 0 < k_num) (hk_lt : k_num < D) :
    k_num * (k_num + lam1 * (D - k_num)) < k_num * (k_num + lam2 * (D - k_num)) := by
  have hrem : 0 < D - k_num := Int.sub_pos.mpr hk_lt
  have hmul : lam1 * (D - k_num) < lam2 * (D - k_num) :=
    Int.mul_lt_mul_of_pos_right hlam hrem
  have hadd : k_num + lam1 * (D - k_num) < k_num + lam2 * (D - k_num) := by omega
  exact Int.mul_lt_mul_of_pos_left hadd hk_pos

/--
  Theorem 6 (Global optimality identity for damped internal write).
  For L(α) = (s - α c)^2 + λ α^2 (1 - c^2) (with c = c_num / D, r = D^2 - c^2,
  A = c^2 + λ r), clearing denominators gives the exact square completion:
    A * L_num - (s*D)^2 * λ * r = (A * α - s * D * c)^2 >= 0.
  Hence α* = s*D*c / A uniquely achieves the minimum loss L(α*) = S * λ(1 - κ) / (κ + λ(1 - κ)).
-/
theorem damped_write_global_optimality_identity
    (s alpha c D lam : Int) :
    let r := D * D - c * c
    let A := c * c + lam * r
    let L_num := (s * D - alpha * c) * (s * D - alpha * c) + lam * alpha * alpha * r
    A * L_num - (s * D) * (s * D) * lam * r = (A * alpha - s * D * c) * (A * alpha - s * D * c) := by
  dsimp only
  let u := s * D
  let w := lam * (D * D - c * c)
  change (c * c + w) * ((u - alpha * c) * (u - alpha * c) + lam * alpha * alpha * (D * D - c * c))
         - u * u * lam * (D * D - c * c)
         = ((c * c + w) * alpha - u * c) * ((c * c + w) * alpha - u * c)
  have h_u2w : u * u * lam * (D * D - c * c) = u * u * w :=
    Int.mul_assoc (u * u) lam (D * D - c * c)
  rw [h_u2w]
  have expand_sub : (u - alpha * c) * (u - alpha * c)
                    = u * u - 2 * u * (alpha * c) + (alpha * c) * (alpha * c) := by
    have e1 := Int.sub_mul u (alpha * c) (u - alpha * c)
    have e2 := Int.mul_sub u u (alpha * c)
    have e3 := Int.mul_sub (alpha * c) u (alpha * c)
    have ec : alpha * c * u = u * (alpha * c) := Int.mul_comm (alpha * c) u
    have e2a : 2 * u * (alpha * c) = 2 * (u * (alpha * c)) := Int.mul_assoc 2 u (alpha * c)
    omega
  have expand_ac : (alpha * c) * (alpha * c) = alpha * alpha * (c * c) := by
    calc (alpha * c) * (alpha * c)
        = alpha * (c * (alpha * c)) := Int.mul_assoc alpha c (alpha * c)
      _ = alpha * ((c * alpha) * c) := by rw [Int.mul_assoc c alpha c]
      _ = alpha * ((alpha * c) * c) := by rw [Int.mul_comm c alpha]
      _ = alpha * (alpha * (c * c)) := by rw [Int.mul_assoc alpha c c]
      _ = (alpha * alpha) * (c * c) := (Int.mul_assoc alpha alpha (c * c)).symm
  have expand_wa : lam * alpha * alpha * (D * D - c * c) = alpha * alpha * w := by
    calc lam * alpha * alpha * (D * D - c * c)
        = (lam * (alpha * alpha)) * (D * D - c * c) := by rw [Int.mul_assoc lam alpha alpha]
      _ = ((alpha * alpha) * lam) * (D * D - c * c) := by rw [Int.mul_comm lam (alpha * alpha)]
      _ = (alpha * alpha) * (lam * (D * D - c * c)) := Int.mul_assoc (alpha * alpha) lam (D * D - c * c)
  have inner_eq : (u - alpha * c) * (u - alpha * c) + lam * alpha * alpha * (D * D - c * c)
                  = u * u - 2 * u * (alpha * c) + alpha * alpha * (c * c + w) := by
    rw [expand_sub, expand_ac, expand_wa]
    have hd := Int.mul_add (alpha * alpha) (c * c) w
    omega
  rw [inner_eq]
  let A := c * c + w
  change A * (u * u - 2 * u * (alpha * c) + alpha * alpha * A) - u * u * w
         = (A * alpha - u * c) * (A * alpha - u * c)
  have lhs_expand : A * (u * u - 2 * u * (alpha * c) + alpha * alpha * A) - u * u * w
                    = (c * c) * (u * u) - 2 * A * alpha * (u * c) + (A * alpha) * (A * alpha) := by
    have d1 := Int.mul_add A (u * u - 2 * u * (alpha * c)) (alpha * alpha * A)
    have d2 := Int.mul_sub A (u * u) (2 * u * (alpha * c))
    have d3 : A * (u * u) = (c * c) * (u * u) + w * (u * u) := Int.add_mul (c * c) w (u * u)
    have d4 : w * (u * u) = u * u * w := Int.mul_comm w (u * u)
    have d5 : A * (2 * u * (alpha * c)) = 2 * A * alpha * (u * c) := by
      calc A * (2 * u * (alpha * c))
          = A * (2 * (u * (alpha * c))) := by rw [Int.mul_assoc 2 u (alpha * c)]
        _ = (A * 2) * (u * (alpha * c)) := (Int.mul_assoc A 2 _).symm
        _ = (2 * A) * (u * (alpha * c)) := by rw [Int.mul_comm A 2]
        _ = (2 * A) * ((u * alpha) * c) := by rw [Int.mul_assoc u alpha c]
        _ = (2 * A) * ((alpha * u) * c) := by rw [Int.mul_comm u alpha]
        _ = (2 * A) * (alpha * (u * c)) := by rw [Int.mul_assoc alpha u c]
        _ = ((2 * A) * alpha) * (u * c) := (Int.mul_assoc (2 * A) alpha (u * c)).symm
    have d6 : A * (alpha * alpha * A) = (A * alpha) * (A * alpha) := by
      calc A * (alpha * alpha * A)
          = A * (alpha * (alpha * A)) := by rw [Int.mul_assoc alpha alpha A]
        _ = A * (alpha * (A * alpha)) := by rw [Int.mul_comm alpha A]
        _ = (A * alpha) * (A * alpha) := (Int.mul_assoc A alpha (A * alpha)).symm
    omega
  have rhs_expand : (A * alpha - u * c) * (A * alpha - u * c)
                    = (A * alpha) * (A * alpha) - 2 * A * alpha * (u * c) + (c * c) * (u * u) := by
    have e1 := Int.sub_mul (A * alpha) (u * c) (A * alpha - u * c)
    have e2 := Int.mul_sub (A * alpha) (A * alpha) (u * c)
    have e3 := Int.mul_sub (u * c) (A * alpha) (u * c)
    have ec : (u * c) * (A * alpha) = (A * alpha) * (u * c) := Int.mul_comm (u * c) (A * alpha)
    have e2a : 2 * A * alpha * (u * c) = 2 * ((A * alpha) * (u * c)) := by
      calc 2 * A * alpha * (u * c)
          = (2 * (A * alpha)) * (u * c) := by rw [Int.mul_assoc 2 A alpha]
        _ = 2 * ((A * alpha) * (u * c)) := Int.mul_assoc 2 (A * alpha) (u * c)
    have euc : (u * c) * (u * c) = (c * c) * (u * u) := by
      calc (u * c) * (u * c)
          = (c * u) * (c * u) := by rw [Int.mul_comm u c]
        _ = c * (u * (c * u)) := Int.mul_assoc c u (c * u)
        _ = c * ((u * c) * u) := by rw [Int.mul_assoc u c u]
        _ = c * ((c * u) * u) := by rw [Int.mul_comm u c]
        _ = c * (c * (u * u)) := by rw [Int.mul_assoc c u u]
        _ = (c * c) * (u * u) := (Int.mul_assoc c c (u * u)).symm
    omega
  rw [lhs_expand, rhs_expand]
  omega

theorem damped_write_is_optimal_lower_bound
    (s alpha c D lam : Int) :
    let r := D * D - c * c
    let A := c * c + lam * r
    let L_num := (s * D - alpha * c) * (s * D - alpha * c) + lam * alpha * alpha * r
    (s * D) * (s * D) * lam * r ≤ A * L_num := by
  dsimp only
  have hid := damped_write_global_optimality_identity s alpha c D lam
  dsimp only at hid
  have hsq : 0 ≤ ((c * c + lam * (D * D - c * c)) * alpha - s * D * c) *
                 ((c * c + lam * (D * D - c * c)) * alpha - s * D * c) :=
    int_mul_self_nonneg _
  omega

/-! ## Law 2: Hard-bottleneck replacement loss (DPI / fibre collapse) -/

/--
  Theorem 7 (Hard-bottleneck loss even for a 100% true deterministic feature).
  If a true deterministic feature map φ : X → Z maps two admissible states x₁, x₂
  to the same abstraction φ(x₁) = φ(x₂), while the true target distinguishes them
  (y(x₁) ≠ y(x₂)), then NO predictor h : Z → Y routed solely through φ can be
  correct on both states.
-/
theorem hard_bottleneck_loses_true_distinctions
    {X Z Y : Type} (phi : X → Z) (y : X → Y)
    (x1 x2 : X) (h_merge : phi x1 = phi x2) (h_diff : y x1 ≠ y x2) :
    ¬ ∃ h : Z → Y, h (phi x1) = y x1 ∧ h (phi x2) = y x2 := by
  rintro ⟨h, h1, h2⟩
  apply h_diff
  rw [← h1, h_merge, h2]

/-! ## Law 3: Bypassable side-channel wiring overhead (finite-sample MDL tax) -/

/--
  Theorem 8 (Side-channel net-benefit threshold).
  Appending a bypassable side-channel feature φ with p adapter/calibration parameters
  at noise variance σ² and sample size N > 0 changes expected excess risk by
    ΔRisk = p * σ² / N - ΔB²
  where ΔB² is the non-redundant bias/error reduction supplied by φ beyond the base learner.
  In cleared denominators (multiplied by N > 0):
    (a) Even a 100%-true feature strictly HURTS whenever N * ΔB² < p * σ²
        (linguistics / low-bit redundant features with high adapter width p).
    (b) It strictly HELPS whenever N * ΔB² > p * σ²
        (Newton / calibrated high-information physical priors with tiny p).
-/
theorem side_channel_hurts_below_threshold
    (R_base deltaB2 p sigma2 N : Int)
    (h_low : N * deltaB2 < p * sigma2) :
    R_base * N < R_base * N + p * sigma2 - N * deltaB2 := by
  omega

theorem side_channel_helps_above_threshold
    (R_base deltaB2 p sigma2 N : Int)
    (h_high : p * sigma2 < N * deltaB2) :
    R_base * N + p * sigma2 - N * deltaB2 < R_base * N := by
  omega

/--
  Theorem 9 (Deterministic features add zero asymptotic Bayes-optimal capacity).
  If φ = g(X) is a deterministic function of X (no external dataset), then every
  predictor h(X, φ(X)) is already realised by a predictor f(X) = h(X, g(X)) on X alone.
  Hence any benefit of injecting deterministic φ(X) is strictly finite-sample /
  finite-compute inductive bias (saving discovery cost), never new asymptotic information.
-/
theorem deterministic_feature_adds_no_asymptotic_capacity
    {X Z Y : Type} (g : X → Z) (h : X → Z → Y) :
    ∃ f : X → Y, ∀ x : X, f x = h x (g x) := by
  exact ⟨fun x => h x (g x), fun _ => rfl⟩

/--
  Theorem 10 (Constructive crossover: zero-collateral calibrated side-channel beats
  even the Bayes-optimal damped blind internal write above a finite sample size N0).
  The optimal damped blind internal write has permanent irreducible loss floor
    L_blind = S * lam * (D - k) / (k + lam * (D - k)) > 0
  for any imperfect internal knowledge k < D and positive background weight lam > 0.
  A zero-collateral bypassable side-channel with p adapter parameters has excess risk
    L_side(N) = p * sigma2 / N.
  Clearing positive denominators N * M (where M = k + lam * (D - k) > 0), there exists
  a finite sample size N0 = p * sigma2 * M + 1 such that for all N >= N0,
    p * sigma2 * M < N * (S * lam * (D - k)),
  i.e., L_side(N) < L_blind.
-/
theorem bypassable_calibrated_beats_optimal_blind_write_above_N0
    (S lam D k p sigma2 : Int)
    (hS : 0 < S) (hlam : 0 < lam) (hk_pos : 0 ≤ k) (hk_lt : k < D)
    (hp : 0 ≤ p) (hsig : 0 ≤ sigma2) :
    ∃ N0 : Int, 0 < N0 ∧ ∀ N : Int, N0 ≤ N →
      p * sigma2 * (k + lam * (D - k)) < N * (S * lam * (D - k)) := by
  let M := k + lam * (D - k)
  let B := S * lam * (D - k)
  have hrem : 0 < D - k := Int.sub_pos.mpr hk_lt
  have hlamrem : 0 < lam * (D - k) := Int.mul_pos hlam hrem
  have hM : 0 < M := by omega
  have hB : 0 < B := Int.mul_pos (Int.mul_pos hS hlam) hrem
  have hps : 0 ≤ p * sigma2 := Int.mul_nonneg hp hsig
  have hpsM : 0 ≤ p * sigma2 * M := Int.mul_nonneg hps (Int.le_of_lt hM)
  refine ⟨p * sigma2 * M + 1, by omega, ?_⟩
  intro N hN
  change p * sigma2 * M < N * B
  have h1 : p * sigma2 * M < N := by omega
  have h2 : N * 1 ≤ N * B := Int.mul_le_mul_of_nonneg_left hB (by omega)
  have h3 : N * 1 = N := Int.mul_one N
  rw [h3] at h2
  exact Int.lt_of_lt_of_le h1 h2

end FeatureInjection
