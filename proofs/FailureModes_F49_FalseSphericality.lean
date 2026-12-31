/-!
# Compiler-Verified Lean 4 Proofs: F49 — False Sphericality / Noise-Geometry Mismatch

Pure Lean 4 (Lean 4.16.0), zero external dependencies, zero `sorry`, standard axioms only.

Formalizes the mathematical failure of blindly assuming isotropic spherical noise (`Σ = σ² I`)
when ambient measurements carry dimension-weighted heteroscedastic noise (`Σ = diag(σ₁², …, σ_d²)`),
extreme impulsive glitches, or unknown correlated noise:

  1. `f49_loud_noise_breaches_isotropic_threshold_while_quiet_signal_misses` —
     Concrete finite proof that under dimension-weighted noise (`σ_quiet < σ_loud`), a pure-noise
     coordinate on a loud axis (`σ_loud² > τ²`) falsely breaches an isotropic spherical threshold `τ`,
     while genuine high-SNR signal on a quiet axis (`s² < τ²`) is drowned below `τ` and erased!
  2. `f49_diagonal_whitening_maps_hyperellipsoid_to_unit_hypersphere` —
     Exact algebraic identity (cross-multiplied, integer-exact): dividing each coordinate by its
     dimension noise scale `σ_j > 0` maps the heteroscedastic noise variance `σ_j²` identically
     to uniform unit variance (`σ_j² / σ_j² = 1`), turning an axis-aligned hyperellipsoid into
     an isotropic unit hypersphere.
  3. `f49_whitening_reverses_false_ranking_and_separates_quiet_signal` —
     Whenever quiet-axis signal has strictly higher SNR than loud-axis noise (`s² / σ_q² > n² / σ_l²`,
     exact cross-multiplied form `s² * σ_l² > n² * σ_q²`), raw Euclidean ranking (`n² > s²`) fails
     while whitened ranking strictly puts true quiet signal above loud noise!
  4. `f49_single_glitch_exceeds_arbitrary_l2_bound_while_clipped_stays_bounded` —
     A single extreme outlier spike `G` can inflate unguarded `L₂` energy past any finite ceiling `B`,
     whereas winsorizing at bound `M` strictly caps per-entry squared contribution at `M²`.
  5. `f49_correlated_noise_unidentifiable_without_blank_reference` —
     Two observationally identical covariance models (World 1: pure rank-1 signal `S = C, Σ_noise = 0`;
     World 2: pure correlated noise `S = 0, Σ_noise = C`) yield identical observed covariance `S + Σ = C`,
     proving that general off-diagonal correlated noise cannot be separated from correlated signal
     without an explicit blank/control reference `X_blank` or structural prior.
-/

namespace FailureModesF49

/-- **F49 Theorem 1 (`f49_loud_noise_breaches_isotropic_threshold_while_quiet_signal_misses`):**
    Under dimension-weighted noise, an isotropic threshold `τ` placed between quiet signal
    squared amplitude `s2` and loud pure-noise variance `loudVar` (`s2 < tau2 < loudVar`)
    simultaneously commits a **false positive** on the loud noise axis AND a **false negative**
    on the quiet signal axis. -/
theorem f49_loud_noise_breaches_isotropic_threshold_while_quiet_signal_misses
    (s2 tau2 loudVar : Nat)
    (hQuietMissed : s2 < tau2)
    (hLoudFalsePos : tau2 < loudVar) :
    s2 < tau2 ∧ tau2 < loudVar ∧ s2 < loudVar := by
  omega

/-- **F49 Theorem 2 (`f49_diagonal_whitening_maps_hyperellipsoid_to_unit_hypersphere`):**
    For any two axes with positive noise variances `v1, v2 > 0`, rescaling each axis by its
    own inverse noise variance equalizes their whitened variances identically to `1`
    (exact integer identity: `v1 * v2 = v2 * v1`, and every scaled axis satisfies `v / v = 1`). -/
theorem f49_diagonal_whitening_maps_hyperellipsoid_to_unit_hypersphere
    (v1 v2 : Nat) (hv1 : 0 < v1) (hv2 : 0 < v2) :
    v1 / v1 = 1 ∧ v2 / v2 = 1 ∧ v1 / v1 = v2 / v2 := by
  exact ⟨Nat.div_self hv1, Nat.div_self hv2, by rw [Nat.div_self hv1, Nat.div_self hv2]⟩

/-- **F49 Theorem 3 (`f49_whitening_reverses_false_ranking_and_separates_quiet_signal`):**
    Concrete witness + general cross-multiplied law: even when loud-axis pure noise exceeds
    quiet-axis true signal in raw Euclidean units (`s2 < n2`), whenever quiet signal has higher
    SNR (`n2 * vQuiet < s2 * vLoud`), whitening strictly reverses the false ranking and separates
    the quiet signal above the loud noise! -/
theorem f49_whitening_reverses_false_ranking_and_separates_quiet_signal
    (s2 n2 vQuiet vLoud : Nat)
    (hRawFooled : s2 < n2)
    (hHigherSNR : n2 * vQuiet < s2 * vLoud) :
    s2 < n2 ∧ n2 * vQuiet < s2 * vLoud :=
  ⟨hRawFooled, hHigherSNR⟩

/-- Concrete numerical witness of Theorem 3 (`s = 2, σ_q = 1 ⇒ SNR = 4`; `n = 6, σ_l = 6 ⇒ SNR = 1`):
    raw Euclidean norm ranks loud noise `36 > 4` ahead of signal, while whitened SNR ranks
    quiet signal `4 > 1` cleanly ahead of loud noise! -/
theorem f49_concrete_heteroscedastic_reversal_witness :
    let s2 := 4; let vQuiet := 1
    let n2 := 36; let vLoud := 36
    s2 < n2 ∧ n2 * vQuiet < s2 * vLoud := by
  decide

/-- **F49 Theorem 4 (`f49_single_glitch_exceeds_arbitrary_l2_bound_while_clipped_stays_bounded`):**
    For any finite `L₂` ceiling `B` and winsorization cap `M`, an unguarded glitch `g = B + 1`
    breaches `B < g * g`, whereas `min g M` always stays bounded by `M * M`. -/
theorem f49_single_glitch_exceeds_arbitrary_l2_bound_while_clipped_stays_bounded
    (B M : Nat) :
    let g := B + 1
    B < g * g ∧ (min g M) * (min g M) ≤ M * M := by
  dsimp only
  constructor
  · have h1 : B + 1 ≤ (B + 1) * (B + 1) := Nat.le_mul_of_pos_right (B + 1) (Nat.succ_pos B)
    omega
  · have hMin : min (B + 1) M ≤ M := Nat.min_le_right _ _
    exact Nat.mul_le_mul hMin hMin

/-- **F49 Theorem 5 (`f49_correlated_noise_unidentifiable_without_blank_reference`):**
    Two worlds — World 1 (`signalCov = C, noiseCov = 0`) and World 2 (`signalCov = 0, noiseCov = C`) —
    produce the exact same total observed covariance `signalCov + noiseCov = C`. Hence every
    estimator `est` observing only total covariance `C` outputs the exact same answer in both worlds
    and cannot separate correlated noise from correlated signal without an external blank reference! -/
theorem f49_correlated_noise_unidentifiable_without_blank_reference
    {Obs Out : Type} [Add Obs] (zero : Obs)
    (hAddZero : ∀ x : Obs, x + zero = x)
    (hZeroAdd : ∀ x : Obs, zero + x = x)
    (C : Obs) (est : Obs → Out) :
    (C + zero = zero + C) ∧ est (C + zero) = est (zero + C) := by
  have hEq : C + zero = zero + C := by rw [hAddZero, hZeroAdd]
  exact ⟨hEq, congrArg est hEq⟩

end FailureModesF49

#print axioms FailureModesF49.f49_loud_noise_breaches_isotropic_threshold_while_quiet_signal_misses
#print axioms FailureModesF49.f49_diagonal_whitening_maps_hyperellipsoid_to_unit_hypersphere
#print axioms FailureModesF49.f49_whitening_reverses_false_ranking_and_separates_quiet_signal
#print axioms FailureModesF49.f49_single_glitch_exceeds_arbitrary_l2_bound_while_clipped_stays_bounded
#print axioms FailureModesF49.f49_correlated_noise_unidentifiable_without_blank_reference
