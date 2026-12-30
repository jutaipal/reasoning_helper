/-!
# Compiler-Verified Lean 4 Proofs — F48: Direct-Measurement Fixation / Oblique Identifiability Blindness

Pure Lean 4 (zero external dependencies, zero `sorry`, standard axioms only).

Formalizes the measurement-side dual of **F34 (One-factor-at-a-time dogma)** and multivariate
generalisation of **F47 (Information-theoretic channel width)**:

  1. `f48_oblique_pair_uniquely_identifies_target`:
     Two confounded ("oblique") linear readouts `y1 = a*x1 + b*x2` and `y2 = c*x1 + d*x2` —
     NEITHER of which isolates `x1` directly (`b ≠ 0`, `d ≠ 0`) — uniquely identify BOTH
     the target `x1` and nuisance `x2` whenever the angle determinant `a*d - b*c ≠ 0`.
  2. `f48_collinear_repeat_fails_to_identify`:
     Conversely, repeating a collinear readout (`a*d - b*c = 0`) — even one with high standalone
     loading `a ≠ 0` on the target `x1` — fails to identify `x1`: strictly distinct targets
     `x1 ≠ x1'` produce identical pairs `(y1, y2)`.
  3. `f48_oblique_orthogonal_breaks_confound_strictly_better_than_direct`:
     Conditioned on an existing oblique dataset `v1 = (1, 1)` at precision `p1 > 0`
     (`Λ0 = [[1 + p1, p1], [p1, 1 + p1]]`), adding a complementary oblique readout
     `v2 = (1, -1)` yields strictly larger exact 2×2 precision determinant gain
     (equivalently, strictly larger D-optimal EIG) than adding a pure direct readout
     `e1 = (1, 0)` at the same unit precision `p2 > 0` — and therefore strictly dominates
     per dollar whenever `cost_oblique ≤ cost_direct`.
  4. `f48_wave0_existing_data_monotonically_reduces_uncertainty`:
     Conditioning any positive-definite 2×2 precision matrix `Λ` on zero-cost existing public
     data (`Λ' = Λ + p0 * v0 v0^T`, `p0 > 0`, `v0 ≠ 0`) strictly increases `det(Λ)` (strictly
     shrinks posterior covariance volume) before spending a single wet-lab dollar.
  5. `f48_misspecified_mixing_angle_biases_oblique_inversion`:
     Honest scope boundary: if the assumed mixing coefficient `bHat` differs from the true
     nuisance loading `b` (`bHat ≠ b`) while `x2 ≠ 0`, inverting the oblique system yields a
     strictly biased estimate of `x1` (`(b - bHat) * x2 ≠ 0`), proving why oblique proxies
     must carry explicit provenance (`assumed` vs. `estimated_cross_fitted` vs. calibrated).
-/

namespace FailureModesF48

/-- Exact linear readout along loading vector `(a, b)` on latent state `(x1, x2)`. -/
def readout (a b x1 x2 : Int) : Int := a * x1 + b * x2

/-- Exact 2×2 determinant of a symmetric matrix `[[m11, m12], [m12, m22]]`. -/
def det2 (m11 m12 m22 : Int) : Int := m11 * m22 - m12 * m12

/-- **F48a (Oblique Pair Uniquely Identifies Target Without Direct Measurement):**
    Suppose neither readout isolates `x1` alone (`b ≠ 0` and `d ≠ 0`), yet their mixing
    vectors are linearly independent (`a * d - b * c ≠ 0`). Then:
      1. `d * y1 - b * y2 = (a * d - b * c) * x1` (exact algebraic inversion for `x1`), and
      2. Any two latent states `(x1, x2)` and `(x1', x2')` agreeing on both oblique readouts
         must have identical target `x1 = x1'` and identical nuisance `x2 = x2'`. -/
theorem f48_oblique_pair_uniquely_identifies_target
    (a b c d x1 x2 x1' x2' : Int)
    (hDet : a * d - b * c ≠ 0)
    (hY1 : readout a b x1 x2 = readout a b x1' x2')
    (hY2 : readout c d x1 x2 = readout c d x1' x2') :
    x1 = x1' ∧ x2 = x2' := by
  unfold readout at hY1 hY2
  have hx1_mul : (a * d - b * c) * (x1 - x1') = 0 := by
    have h1 : d * (a * x1 + b * x2) - b * (c * x1 + d * x2) =
              d * (a * x1' + b * x2') - b * (c * x1' + d * x2') := by
      rw [hY1, hY2]
    have hL : d * (a * x1 + b * x2) - b * (c * x1 + d * x2) = (a * d - b * c) * x1 := by
      simp [Int.mul_add, Int.add_mul, Int.sub_mul, Int.mul_sub, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
      omega
    have hR : d * (a * x1' + b * x2') - b * (c * x1' + d * x2') = (a * d - b * c) * x1' := by
      simp [Int.mul_add, Int.add_mul, Int.sub_mul, Int.mul_sub, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
      omega
    rw [hL, hR] at h1
    have hsub : (a * d - b * c) * x1 - (a * d - b * c) * x1' = 0 := by omega
    rw [← Int.mul_sub] at hsub
    exact hsub
  have hx2_mul : (a * d - b * c) * (x2 - x2') = 0 := by
    have h2 : a * (c * x1 + d * x2) - c * (a * x1 + b * x2) =
              a * (c * x1' + d * x2') - c * (a * x1' + b * x2') := by
      rw [hY1, hY2]
    have hL : a * (c * x1 + d * x2) - c * (a * x1 + b * x2) = (a * d - b * c) * x2 := by
      simp [Int.mul_add, Int.add_mul, Int.sub_mul, Int.mul_sub, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
      omega
    have hR : a * (c * x1' + d * x2') - c * (a * x1' + b * x2') = (a * d - b * c) * x2' := by
      simp [Int.mul_add, Int.add_mul, Int.sub_mul, Int.mul_sub, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
      omega
    rw [hL, hR] at h2
    have hsub : (a * d - b * c) * x2 - (a * d - b * c) * x2' = 0 := by omega
    rw [← Int.mul_sub] at hsub
    exact hsub
  have hx1_eq : x1 - x1' = 0 := (Int.mul_eq_zero.mp hx1_mul).resolve_left hDet
  have hx2_eq : x2 - x2' = 0 := (Int.mul_eq_zero.mp hx2_mul).resolve_left hDet
  constructor <;> omega

/-- **F48b (Collinear Repeat Fails to Identify Target Even With High Target Loading):**
    If a second assay repeats the same mixing angle `(c, d) = (k*a, k*b)` with nonzero
    nuisance loading `b ≠ 0`, then two strictly distinct target values `x1 ≠ x1 + b` produce
    identical outcomes on BOTH assays `(y1, y2)` — proving collinear repetition cannot
    resolve the confound. -/
theorem f48_collinear_repeat_fails_to_identify
    (a b k x1 x2 : Int)
    (hb : b ≠ 0) :
    let x1' := x1 + b
    let x2' := x2 - a
    x1 ≠ x1' ∧
    readout a b x1 x2 = readout a b x1' x2' ∧
    readout (k * a) (k * b) x1 x2 = readout (k * a) (k * b) x1' x2' := by
  intro x1' x2'
  refine ⟨?_, ?_, ?_⟩
  · intro h
    have : b = 0 := by omega
    exact hb this
  · unfold readout
    change a * x1 + b * x2 = a * (x1 + b) + b * (x2 - a)
    simp [Int.mul_add, Int.mul_sub, Int.mul_comm]
    omega
  · unfold readout
    change (k * a) * x1 + (k * b) * x2 = (k * a) * (x1 + b) + (k * b) * (x2 - a)
    have h1 : (k * a) * (x1 + b) + (k * b) * (x2 - a) =
              k * (a * (x1 + b) + b * (x2 - a)) := by
      simp [Int.mul_add, Int.mul_assoc]
    have h2 : (k * a) * x1 + (k * b) * x2 = k * (a * x1 + b * x2) := by
      simp [Int.mul_add, Int.mul_assoc]
    rw [h1, h2]
    congr 1
    simp [Int.mul_add, Int.mul_sub, Int.mul_comm]
    omega

private theorem int_sq_nonneg (x : Int) : 0 ≤ x * x := by
  rcases Int.lt_trichotomy x 0 with hlt | rfl | hgt
  · exact Int.le_of_lt (Int.mul_pos_of_neg_of_neg hlt hlt)
  · simp
  · exact Int.le_of_lt (Int.mul_pos hgt hgt)

private theorem int_sq_pos (x : Int) (hx : x ≠ 0) : 0 < x * x := by
  rcases Int.lt_trichotomy x 0 with hlt | heq | hgt
  · exact Int.mul_pos_of_neg_of_neg hlt hlt
  · exact absurd heq hx
  · exact Int.mul_pos hgt hgt

/-- **F48c (Oblique Angle-Breaking Strictly Beats Direct Measurement Under Existing Confound):**
    Start from prior precision `I_2` plus an existing confounded dataset along `v1 = (1, 1)`
    with precision `p1 > 0`, giving precision matrix:
      `Λ0 = [[1 + p1, p1], [p1, 1 + p1]]`.
    Compare adding unit precision `p2 > 0` via:
      - a pure direct assay `e1 = (1, 0)`: `Λ_direct  = [[1 + p1 + p2, p1], [p1, 1 + p1]]`,
      - an oblique contrast `v2 = (1, -1)`: `Λ_oblique = [[1 + p1 + p2, p1 - p2], [p1 - p2, 1 + p1 + p2]]`.
    Then `det(Λ_oblique) > det(Λ_direct)` strictly — and if `c_obl ≤ c_dir`, the oblique assay
    delivers strictly higher information gain per dollar! -/
theorem f48_oblique_orthogonal_breaks_confound_strictly_better_than_direct
    (p1 p2 : Int)
    (hp1 : 0 < p1)
    (hp2 : 0 < p2) :
    det2 (1 + p1 + p2) p1 (1 + p1) < det2 (1 + p1 + p2) (p1 - p2) (1 + p1 + p2) := by
  unfold det2
  have h1 : (1 + p1 + p2) * (1 + p1 + p2) - (p1 - p2) * (p1 - p2) =
            1 + 2 * p1 + 2 * p2 + 4 * (p1 * p2) := by
    have ha : (1 + p1 + p2) * (1 + p1 + p2) =
              1 + p1 + p2 + p1 + p1 * p1 + p1 * p2 + p2 + p2 * p1 + p2 * p2 := by
      simp [Int.add_mul, Int.mul_add]; omega
    have hb : (p1 - p2) * (p1 - p2) = p1 * p1 - p1 * p2 - p2 * p1 + p2 * p2 := by
      simp [Int.sub_mul, Int.mul_sub]; omega
    have hcomm : p2 * p1 = p1 * p2 := Int.mul_comm p2 p1
    omega
  have h2 : (1 + p1 + p2) * (1 + p1) - p1 * p1 = 1 + 2 * p1 + p2 + p1 * p2 := by
    have ha : (1 + p1 + p2) * (1 + p1) = 1 + p1 + p1 + p1 * p1 + p2 + p2 * p1 := by
      simp [Int.add_mul, Int.mul_add]; omega
    have hcomm : p2 * p1 = p1 * p2 := Int.mul_comm p2 p1
    omega
  have hmul : 0 < p1 * p2 := Int.mul_pos hp1 hp2
  omega

/-- **F48d (Wave-0 Conditioning on Free Existing Data Strictly Shrinks Uncertainty):**
    For any symmetric positive-definite 2×2 precision matrix `Λ = [[a, b], [b, c]]`
    (`a > 0`, `det(Λ) = a*c - b^2 > 0`) and any nonzero existing public dataset loading
    `(v1, v2) ≠ (0, 0)` with precision `p0 > 0`, updating `Λ' = Λ + p0 * v v^T` strictly
    increases `det(Λ') > det(Λ)` (strictly positive EIG before spending any wet-lab budget). -/
theorem f48_wave0_existing_data_monotonically_reduces_uncertainty
    (a b c p0 v1 v2 : Int)
    (ha : 0 < a)
    (hdet : 0 < det2 a b c)
    (hp0 : 0 < p0)
    (hv : v1 ≠ 0 ∨ v2 ≠ 0) :
    det2 a b c < det2 (a + p0 * v1 * v1) (b + p0 * v1 * v2) (c + p0 * v2 * v2) := by
  unfold det2 at hdet ⊢
  let Q : Int := c * (v1 * v1) - (b * (v1 * v2) + b * (v1 * v2)) + a * (v2 * v2)
  have hmdl :
      ((a + p0 * v1 * v1) * (c + p0 * v2 * v2) - (b + p0 * v1 * v2) * (b + p0 * v1 * v2)) -
      (a * c - b * b) = p0 * Q := by
    dsimp only [Q]
    have e1 : (a + p0 * v1 * v1) * (c + p0 * v2 * v2) =
              a * c + a * (p0 * v2 * v2) + (p0 * v1 * v1) * c + (p0 * v1 * v1) * (p0 * v2 * v2) := by
      simp [Int.add_mul, Int.mul_add]; omega
    have e2 : (b + p0 * v1 * v2) * (b + p0 * v1 * v2) =
              b * b + b * (p0 * v1 * v2) + (p0 * v1 * v2) * b + (p0 * v1 * v2) * (p0 * v1 * v2) := by
      simp [Int.add_mul, Int.mul_add]; omega
    have e3 : (p0 * v1 * v1) * (p0 * v2 * v2) = (p0 * v1 * v2) * (p0 * v1 * v2) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e4 : a * (p0 * v2 * v2) = p0 * (a * (v2 * v2)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e5 : (p0 * v1 * v1) * c = p0 * (c * (v1 * v1)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e6 : b * (p0 * v1 * v2) = p0 * (b * (v1 * v2)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e7 : (p0 * v1 * v2) * b = p0 * (b * (v1 * v2)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e8 : p0 * (c * (v1 * v1) - (b * (v1 * v2) + b * (v1 * v2)) + a * (v2 * v2)) =
              p0 * (c * (v1 * v1)) - (p0 * (b * (v1 * v2)) + p0 * (b * (v1 * v2))) + p0 * (a * (v2 * v2)) := by
      simp [Int.mul_add, Int.mul_sub]
    omega
  have haQ : a * Q = (a * v2 - b * v1) * (a * v2 - b * v1) + (a * c - b * b) * (v1 * v1) := by
    dsimp only [Q]
    have e1 : (a * v2 - b * v1) * (a * v2 - b * v1) =
              (a * v2) * (a * v2) - (a * v2) * (b * v1) - (b * v1) * (a * v2) + (b * v1) * (b * v1) := by
      simp [Int.sub_mul, Int.mul_sub]; omega
    have e2 : (a * c - b * b) * (v1 * v1) = (a * c) * (v1 * v1) - (b * b) * (v1 * v1) := by
      simp [Int.sub_mul]
    have e3 : (a * v2) * (a * v2) = a * (a * (v2 * v2)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e4 : (a * v2) * (b * v1) = a * (b * (v1 * v2)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e5 : (b * v1) * (a * v2) = a * (b * (v1 * v2)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e6 : (b * v1) * (b * v1) = (b * b) * (v1 * v1) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e7 : (a * c) * (v1 * v1) = a * (c * (v1 * v1)) := by
      simp [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    have e8 : a * (c * (v1 * v1) - (b * (v1 * v2) + b * (v1 * v2)) + a * (v2 * v2)) =
              a * (c * (v1 * v1)) - (a * (b * (v1 * v2)) + a * (b * (v1 * v2))) + a * (a * (v2 * v2)) := by
      simp [Int.mul_add, Int.mul_sub]
    omega
  have hsq1 : 0 ≤ (a * v2 - b * v1) * (a * v2 - b * v1) := int_sq_nonneg _
  have haQ_pos : 0 < a * Q := by
    rw [haQ]
    rcases hv with hv1 | hv2
    · have hterm2 : 0 < (a * c - b * b) * (v1 * v1) := Int.mul_pos hdet (int_sq_pos v1 hv1)
      omega
    · by_cases hv1 : v1 = 0
      · subst hv1
        have hpos : 0 < (a * v2) * (a * v2) := int_sq_pos (a * v2) (Int.mul_ne_zero (by omega) hv2)
        simpa using hpos
      · have hterm2 : 0 < (a * c - b * b) * (v1 * v1) := Int.mul_pos hdet (int_sq_pos v1 hv1)
        omega
  have hQ_pos : 0 < Q := by
    rcases Int.lt_trichotomy 0 Q with hpos | heq | hneg
    · exact hpos
    · rw [← heq] at haQ_pos; simp at haQ_pos
    · have hle : a * Q ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt ha) (Int.le_of_lt hneg)
      omega
  have hgain_pos : 0 < p0 * Q := Int.mul_pos hp0 hQ_pos
  omega

/-- **F48e (Scope Boundary — Misspecified Mixing Angle Biases Oblique Inversion):**
    When the true readout is `y = x1 + b * x2` and an analyst subtracts `bHat * x2` using a
    misspecified mixing angle `bHat ≠ b` on a state with nonzero nuisance `x2 ≠ 0`, the
    recovered target `x1_hat = y - bHat * x2` carries exact nonzero bias `(b - bHat) * x2 ≠ 0`.
    Oblique inversion therefore requires verified or cross-fitted mixing provenance. -/
theorem f48_misspecified_mixing_angle_biases_oblique_inversion
    (x1 x2 b bHat : Int)
    (hMisspec : bHat ≠ b)
    (hx2 : x2 ≠ 0) :
    let y := readout 1 b x1 x2
    let x1_hat := y - bHat * x2
    x1_hat - x1 = (b - bHat) * x2 ∧ x1_hat ≠ x1 := by
  intro y x1_hat
  have hbias : x1_hat - x1 = (b - bHat) * x2 := by
    change (1 * x1 + b * x2 - bHat * x2) - x1 = (b - bHat) * x2
    simp [Int.sub_mul]
    omega
  refine ⟨hbias, ?_⟩
  intro heq
  have h0 : (b - bHat) * x2 = 0 := by omega
  have hbb : b - bHat = 0 := (Int.mul_eq_zero.mp h0).resolve_right hx2
  exact hMisspec (by omega)

end FailureModesF48

#print axioms FailureModesF48.f48_oblique_pair_uniquely_identifies_target
#print axioms FailureModesF48.f48_collinear_repeat_fails_to_identify
#print axioms FailureModesF48.f48_oblique_orthogonal_breaks_confound_strictly_better_than_direct
#print axioms FailureModesF48.f48_wave0_existing_data_monotonically_reduces_uncertainty
#print axioms FailureModesF48.f48_misspecified_mixing_angle_biases_oblique_inversion
