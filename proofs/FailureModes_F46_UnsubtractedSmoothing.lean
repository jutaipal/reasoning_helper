/-
  FailureModes_F46_UnsubtractedSmoothing.lean
  Pure Lean 4 (no external dependencies, zero `sorry`, standard axioms only).

  Machine-checked mathematical foundations for **F46**:
  Unsubtracted smoothing / background-hypersphere contamination.

  Proves four exact structural results:
    1. `f46_unsubtracted_smoothing_dilutes_signal_ratio`:
       Pooling / local smoothing that adds an unsubtracted background count `B > 0`
       to true signal counts `S1 > S2 > 0` strictly dilutes the relative contrast
       `(S1 + B) / (S2 + B) < S1 / S2`, and sufficiently large `B` collapses the
       ratio arbitrarily close to 1.
    2. `f46_mean_only_subtraction_leaks_noise_shell_eliminates_it`:
       On a pure-noise coordinate (`S = 0`) with observed count `B + eps` (`eps > 0`),
       subtracting only the expected background mean `B` still leaks strictly positive
       phantom feature weight `eps > 0`, whereas subtracting the calibrated background
       hypersphere + upper noise shell `B + tau` (`eps ≤ tau`) zeros the noise exactly.
    3. `f46_post_transform_soft_shrinkage_adds_systematic_bias`:
       Soft-thresholding (`x ↦ max(x - tau, 0)`) after feature construction zeros
       in-shell noise (`n ≤ tau`), but imposes a strict systematic downward bias `tau > 0`
       on every strong signal (`s > tau`); support-gated / debiased hypersphere
       subtraction (`x ↦ if x ≤ tau then 0 else x`) zeros the exact same noise shell
       while preserving strong signal `s` with zero systematic bias.
    4. `f46_background_subtraction_does_not_commute_with_nonlinear_transform`:
       Because background contamination is additive in raw count/measurement space,
       subtracting it *after* a nonlinear transform (`f(S + B) - f(B)`) leaves a
       strict systematic cross-term (`2 * S * B > 0` for `f(x) = x^2`), whereas
       subtracting `B` in count space *before* transforming recovers `f(S)` identically.
-/

namespace FailureModesF46

/-- Truncated L1 soft-thresholding on `Nat`: `max(x - tau, 0)`. -/
def softThresh (x tau : Nat) : Nat := x - tau

/-- Support-gated (debiased) hypersphere push-out: zeros coordinates inside the
    noise shell `x ≤ tau` and preserves strong coordinates `x > tau` unbiased. -/
def supportGate (x tau : Nat) : Nat := if x ≤ tau then 0 else x

/-- Exact quadratic nonlinear feature transform witness `x ↦ x^2`. -/
def sq (x : Nat) : Nat := x * x

/--
  **F46 Theorem 1 (Unsubtracted smoothing dilutes signal contrast):**
  Adding an unsubtracted positive background count `B > 0` to true signal counts
  `S1 > S2 > 0` strictly compresses the ratio `(S1 + B) / (S2 + B) < S1 / S2`
  (exact cross-multiplied inequality `(S1 + B) * S2 < S1 * (S2 + B)`), and for any
  precision denominator `D > 0`, a background floor `B ≥ D * (S1 - S2)` compresses
  the ratio below `(D + 1) / D`.
-/
theorem f46_unsubtracted_smoothing_dilutes_signal_ratio
    (S1 S2 B D : Nat) (hS2 : 0 < S2) (hGt : S2 < S1) (hB : 0 < B) (hD : 0 < D) :
    (S1 + B) * S2 < S1 * (S2 + B) ∧
    (D * (S1 - S2) ≤ B → (S1 + B) * D ≤ (S2 + B) * (D + 1)) := by
  constructor
  · have hMul : B * S2 < B * S1 := Nat.mul_lt_mul_of_pos_left hGt hB
    have h1 : (S1 + B) * S2 = S1 * S2 + B * S2 := Nat.add_mul S1 B S2
    have h2 : S1 * (S2 + B) = S1 * S2 + S1 * B := Nat.mul_add S1 S2 B
    rw [h1, h2, Nat.mul_comm S1 B]
    exact Nat.add_lt_add_left hMul (S1 * S2)
  · intro hBig
    have hL : (S1 + B) * D = (S2 + B) * D + (S1 - S2) * D := by
      have hSum : S1 + B = (S2 + B) + (S1 - S2) := by omega
      rw [hSum, Nat.add_mul]
    have hR : (S2 + B) * (D + 1) = (S2 + B) * D + (S2 + B) := by
      rw [Nat.mul_add, Nat.mul_one]
    rw [hL, hR]
    have hStep : (S1 - S2) * D ≤ S2 + B := by
      rw [Nat.mul_comm]
      exact Nat.le_trans hBig (Nat.le_add_left B S2)
    have _ := hS2
    have _ := hD
    exact Nat.add_le_add_left hStep ((S2 + B) * D)

/--
  **F46 Theorem 2 (Mean-only subtraction leaks fluctuation noise; noise-shell subtraction zeros it):**
  On a pure-noise coordinate with observed smoothed count `O = B + eps` (`eps > 0`):
  - Rectified mean-only subtraction `softThresh (B + eps) B` equals `eps > 0`
    (strictly positive phantom weight leaks into downstream features).
  - Subtracting the expected background plus a calibrated upper noise shell `B + tau`
    with `eps ≤ tau` yields exact zero: `softThresh (B + eps) (B + tau) = 0`.
-/
theorem f46_mean_only_subtraction_leaks_noise_shell_eliminates_it
    (B eps tau : Nat) (hEps : 0 < eps) (hShell : eps ≤ tau) :
    softThresh (B + eps) B = eps ∧
    0 < softThresh (B + eps) B ∧
    softThresh (B + eps) (B + tau) = 0 := by
  refine ⟨?_, ?_, ?_⟩
  · unfold softThresh
    omega
  · unfold softThresh
    omega
  · unfold softThresh
    omega

/--
  **F46 Theorem 3 (Post-transform soft-thresholding imposes systematic bias on strong signal):**
  For any positive noise-shell threshold `tau > 0`, any in-shell noise `n ≤ tau`, and
  any strong signal `s > tau`:
  1. Both `softThresh` and `supportGate` map in-shell noise `n` to exact `0`.
  2. `softThresh s tau` strictly underestimates `s` by systematic bias `tau > 0`.
  3. `supportGate s tau` preserves the exact unbiased value `s` (zero systematic bias).
-/
theorem f46_post_transform_soft_shrinkage_adds_systematic_bias
    (tau n s : Nat) (hTau : 0 < tau) (hNoise : n ≤ tau) (hSig : tau < s) :
    softThresh n tau = 0 ∧
    supportGate n tau = 0 ∧
    softThresh s tau < s ∧
    s - softThresh s tau = tau ∧
    supportGate s tau = s := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · unfold softThresh; omega
  · unfold supportGate; simp [hNoise]
  · unfold softThresh; omega
  · unfold softThresh; omega
  · unfold supportGate
    have hNotLe : ¬ (s ≤ tau) := Nat.not_le.mpr hSig
    simp [hNotLe]

/--
  **F46 Theorem 4 (Subtracting background after a nonlinear transform fails to remove bias):**
  For any true signal `S > 0` and additive background `B > 0`, subtracting `B` in
  additive count space *before* applying the nonlinear feature map `sq(x) = x^2`
  recovers `sq S` exactly, whereas subtracting `sq B` *after* transforming retains
  a strictly positive systematic cross-term `2 * S * B > 0`.
-/
theorem f46_background_subtraction_does_not_commute_with_nonlinear_transform
    (S B : Nat) (hS : 0 < S) (hB : 0 < B) :
    sq ((S + B) - B) = sq S ∧
    sq (S + B) - sq B = sq S + 2 * S * B ∧
    sq S < sq (S + B) - sq B := by
  have hSub : (S + B) - B = S := Nat.add_sub_cancel S B
  have hExpand : sq (S + B) = sq S + 2 * S * B + sq B := by
    unfold sq
    have h1 : (S + B) * (S + B) = S * S + S * B + (B * S + B * B) := by
      rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]
    have h2 : S * B + B * S = 2 * S * B := by
      rw [Nat.mul_comm B S, Nat.two_mul, Nat.add_mul]
    omega
  have hAfter : sq (S + B) - sq B = sq S + 2 * S * B := by
    rw [hExpand, Nat.add_sub_cancel]
  have hCrossPos : 0 < 2 * S * B := by
    have hSB : 0 < S * B := Nat.mul_pos hS hB
    rw [Nat.mul_assoc]
    exact Nat.mul_pos (by decide) hSB
  refine ⟨?_, hAfter, ?_⟩
  · rw [hSub]
  · rw [hAfter]
    exact Nat.lt_add_of_pos_right hCrossPos

end FailureModesF46

#print axioms FailureModesF46.f46_unsubtracted_smoothing_dilutes_signal_ratio
#print axioms FailureModesF46.f46_mean_only_subtraction_leaks_noise_shell_eliminates_it
#print axioms FailureModesF46.f46_post_transform_soft_shrinkage_adds_systematic_bias
#print axioms FailureModesF46.f46_background_subtraction_does_not_commute_with_nonlinear_transform
