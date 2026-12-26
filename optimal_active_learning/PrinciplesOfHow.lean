/-!
# Compiler-Verified Proofs for Principles of "How" (H2-VoI, H6, H7, H9)

Pure Lean 4, zero external dependencies, zero `sorry`, standard axioms only.
Complements `OptimalActiveLearning.lean` (which verifies H1 pigeonhole, H2 strict
concavity, and H3 OFAT/compressibility/cycle bounds).

Formalises:
1. H2-VoI: Non-uniform decision utility (Value of Information) breaks equal allocation.
2. H6a: Residual blind-spot enrichment (Bayes' theorem on what remains) + empty-prior boundary.
3. H6b: Non-stationary depletion over scope (higher-scope mechanisms deplete strictly faster).
4. H7b: Sign epistasis / parity hides even a maximal-scope concept from marginal covariance.
5. H7c: A single-question (g = 1) factor is unidentifiable from cross-sectional covariance.
6. H9: Shared systematic offset cancels identically in contrasts; unified high-throughput
   repeatability beats uncalibrated multi-lab variance; object-dependent bias does not cancel.
-/

namespace PrinciplesOfHow

/-! ## 1. H2-VoI: Value of Information breaks equal allocation -/

/-- Under non-uniform decision utilities `U1, U2` on two orthogonal questions,
    when utility asymmetry outweighs diminishing marginal returns, shifting 1 unit
    from the lower-utility question to the higher-utility question strictly
    improves utility-weighted information gain over equal allocation `(w, w)`. -/
theorem value_of_information_breaks_equal_allocation
    (I : Nat → Int) (U1 U2 : Int) (w : Nat)
    (h_asym : U1 * (I (w + 1) - I w) > U2 * (I w - I (w - 1))) :
    U1 * I (w + 1) + U2 * I (w - 1) > U1 * I w + U2 * I w := by
  have h1 : U1 * I (w + 1) - U1 * I w = U1 * (I (w + 1) - I w) := by
    rw [Int.mul_sub]
  have h2 : U2 * I w - U2 * I (w - 1) = U2 * (I w - I (w - 1)) := by
    rw [Int.mul_sub]
  omega

/-! ## 2. H6a: Residual blind-spot enrichment (Bayes' theorem on what remains) -/

/-- Exact cross-multiplied form of Bayes' theorem on the undiscovered residual `U`:
    if prior masses `pS, pV > 0` and survival probabilities `sS > sV > 0`
    (where `s = 1 - d`, scaled to positive integers), then posterior probability
    `pS * sS / (pS * sS + pV * sV)` strictly exceeds prior `pS / (pS + pV)`. -/
theorem blind_spot_enrichment
    (pS pV sS sV : Nat)
    (hpS : 0 < pS) (hpV : 0 < pV) (hs : sV < sS) :
    pS * (pS * sS + pV * sV) < (pS * sS) * (pS + pV) := by
  have hdiff : pS * (pV * sV) < pS * (pV * sS) := by
    have h1 : pV * sV < pV * sS := Nat.mul_lt_mul_of_pos_left hs hpV
    exact Nat.mul_lt_mul_of_pos_left h1 hpS
  have hL : pS * (pS * sS + pV * sV) = pS * (pS * sS) + pS * (pV * sV) := by
    rw [Nat.mul_add]
  have hR : (pS * sS) * (pS + pV) = pS * (pS * sS) + pS * (pV * sS) := by
    rw [Nat.mul_add]
    have ha : (pS * sS) * pS = pS * (pS * sS) := by
      rw [Nat.mul_comm]
    have hb : (pS * sS) * pV = pS * (pV * sS) := by
      rw [Nat.mul_assoc, Nat.mul_comm sS pV]
    rw [ha, hb]
  rw [hL, hR]
  exact Nat.add_lt_add_left hdiff _

/-- Boundary condition for H6: if a blind-spot class contains zero true
    mechanisms (`pS = 0`), survival enrichment leaves posterior mass at zero. -/
theorem empty_blind_spot_stays_empty (sS : Nat) : 0 * sS = 0 := by
  simp

/-! ## 3. H6b: Non-stationary depletion over scope -/

/-- Helper: for `a > 0`, `a^n > 0` for all `n`. -/
theorem pos_pow {a : Nat} (ha : 0 < a) : ∀ n : Nat, 0 < a ^ n
  | 0 => Nat.zero_lt_one
  | n + 1 => Nat.mul_pos (pos_pow ha n) ha

/-- Helper: for `0 < q < D` and `m > 0`, `q^m < D^m`. -/
theorem pow_lt_pow_of_lt {q D : Nat} (hq : 0 < q) (h : q < D) :
    ∀ {m : Nat}, 0 < m → q ^ m < D ^ m
  | 0, hm => False.elim (Nat.lt_irrefl 0 hm)
  | 1, _ => by simpa using h
  | m + 2, _ => by
    have ih : q ^ (m + 1) < D ^ (m + 1) := pow_lt_pow_of_lt hq h (Nat.succ_pos m)
    have hDpos : 0 < D := Nat.lt_trans hq h
    have hDpow : 0 < D ^ (m + 1) := pos_pow hDpos (m + 1)
    have h1 : q ^ (m + 1) * q < D ^ (m + 1) * q := Nat.mul_lt_mul_of_pos_right ih hq
    have h2 : D ^ (m + 1) * q < D ^ (m + 1) * D := Nat.mul_lt_mul_of_pos_left h hDpow
    simpa [Nat.pow_succ] using Nat.lt_trans h1 h2

/-- Cross-multiplied survival inequality: for per-query survival `q / D` with
    `0 < q < D`, time `t > 0`, and scopes `g2 < g1`, the higher-scope mechanism
    has strictly smaller remaining survival `(q/D)^(t*g1) < (q/D)^(t*g2)`. -/
theorem scope_depletion_monotone
    (q D t g1 g2 : Nat)
    (hq : 0 < q) (hlt : q < D) (ht : 0 < t) (hg : g2 < g1) :
    q ^ (t * g1) * D ^ (t * g2) < q ^ (t * g2) * D ^ (t * g1) := by
  have htg : t * g2 < t * g1 := Nat.mul_lt_mul_of_pos_left hg ht
  let d := t * g1 - t * g2
  have hd_pos : 0 < d := Nat.sub_pos_of_lt htg
  have hsplit : t * g1 = t * g2 + d := (Nat.add_sub_of_le (Nat.le_of_lt htg)).symm
  rw [hsplit, Nat.pow_add, Nat.pow_add]
  have hpow : q ^ d < D ^ d := pow_lt_pow_of_lt hq hlt hd_pos
  have hDpos : 0 < D := Nat.lt_trans hq hlt
  have hbase_pos : 0 < q ^ (t * g2) * D ^ (t * g2) :=
    Nat.mul_pos (pos_pow hq _) (pos_pow hDpos _)
  have hmul : (q ^ (t * g2) * D ^ (t * g2)) * q ^ d <
              (q ^ (t * g2) * D ^ (t * g2)) * D ^ d :=
    Nat.mul_lt_mul_of_pos_left hpow hbase_pos
  have hL : (q ^ (t * g2) * q ^ d) * D ^ (t * g2) =
            (q ^ (t * g2) * D ^ (t * g2)) * q ^ d := by
    rw [Nat.mul_assoc, Nat.mul_comm (q ^ d) (D ^ (t * g2)), ← Nat.mul_assoc]
  have hR : q ^ (t * g2) * (D ^ (t * g2) * D ^ d) =
            (q ^ (t * g2) * D ^ (t * g2)) * D ^ d := by
    rw [← Nat.mul_assoc]
  rw [hL, hR]
  exact hmul

/-! ## 4. H7b: Sign epistasis / parity hides even a maximal-scope concept -/

def sgn (b : Bool) : Int := if b then 1 else -1

def parityOutcome (z1 z2 : Bool) : Int := sgn z1 * sgn z2

/-- `parityOutcome` depends strictly on `z1` for every value of `z2`. -/
theorem parity_depends_on_z1_everywhere (z2 : Bool) :
    parityOutcome true z2 ≠ parityOutcome false z2 := by
  cases z2 <;> decide

/-- Yet the marginal covariance of `z1` with `parityOutcome z1 z2` across all
    balanced states is identically zero. -/
theorem sign_epistasis_zero_marginal_covariance :
    sgn true * parityOutcome true true +
    sgn true * parityOutcome true false +
    sgn false * parityOutcome false true +
    sgn false * parityOutcome false false = 0 := by
  decide

/-! ## 5. H7c: Single-question (g = 1) factor unidentifiable from covariance -/

/-- Covariance entry `(r, c)` of a system with shared covariance `S r c`,
    a single-question factor of variance `vA` loading only on coordinate `i`,
    and coordinate-wise unique noise variance `vEps`. -/
def covEntry (S : Nat → Nat → Int) (i : Nat) (vA : Int) (vEps : Nat → Int)
    (r c : Nat) : Int :=
  S r c + (if r = i ∧ c = i then vA else 0) + (if r = c then vEps r else 0)

/-- Shifting any `delta` from a `g = 1` factor variance `vA` into the unique noise
    variance `vEps i` leaves every entry `(r, c)` of the covariance matrix
    identically unchanged. -/
theorem single_question_factor_unidentifiable_from_covariance
    (S : Nat → Nat → Int) (i : Nat) (vA delta : Int) (vEps : Nat → Int)
    (r c : Nat) :
    covEntry S i (vA - delta) (fun k => if k = i then vEps k + delta else vEps k) r c =
    covEntry S i vA vEps r c := by
  unfold covEntry
  by_cases hri : r = i
  · subst hri
    by_cases hci : c = r
    · subst hci; simp; omega
    · have hrc : r ≠ c := fun h => hci h.symm
      simp [hci, hrc]
  · by_cases hrc : r = c
    · subst hrc; simp [hri]
    · simp [hri, hrc]

/-! ## 6. H9: Contrast cancellation & calibration economy of unified assays -/

/-- Any systematic offset `b0` shared across measurements cancels identically
    in every pairwise contrast `Y_i - Y_j`. -/
theorem contrast_cancels_shared_offset (theta_i theta_j b0 eps_i eps_j : Int) :
    (theta_i + b0 + eps_i) - (theta_j + b0 + eps_j) =
    (theta_i - theta_j) + (eps_i - eps_j) := by
  omega

/-- Whenever within-assay variance `varHT` is strictly below combined multi-lab
    variance `varLabBias + varLabNoise`, the unified assay has strictly lower
    pairwise contrast MSE regardless of any shared systematic offset `b0`. -/
theorem unified_assay_beats_uncalibrated_labs
    (varHT varLabBias varLabNoise : Nat)
    (h : varHT < varLabBias + varLabNoise) :
    2 * varHT < 2 * varLabBias + 2 * varLabNoise := by
  omega

/-- Boundary counterexample for H9: if systematic bias depends on the object
    being measured (`b_i ≠ b_j`), it does NOT cancel in the contrast even with
    zero measurement noise. -/
theorem object_dependent_bias_does_not_cancel
    (theta_i theta_j b_i b_j : Int) (hne : b_i ≠ b_j) :
    ((theta_i + b_i) - (theta_j + b_j)) - (theta_i - theta_j) ≠ 0 := by
  omega

/-- Exact Cauchy–Schwarz identity for optimal calibration-anchor allocation:
    for a batch measuring `w = s^2` targets with `r` replicates each and `a`
    shared calibration anchors (total budget `W = s^2 * r + a`), the product of
    budget `W` and cross-batch contrast variance factor `(1/r + 1/a) = (a + r)/(r*a)`
    satisfies `W * (a + r) - (s + 1)^2 * r * a = (a - s * r)^2 ≥ 0`,
    attaining its unique minimum when `a = s * r = √w * r`. -/
theorem cauchy_schwarz_anchor_identity (s r a : Int) :
    (s * s * r + a) * (a + r) - (s + 1) * (s + 1) * r * a =
    (a - s * r) * (a - s * r) := by
  have h1 : (s * s * r + a) * (a + r) =
      s * s * r * a + s * s * r * r + a * a + a * r := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add]
    omega
  have h2 : (s + 1) * (s + 1) * r * a =
      s * s * r * a + 2 * (s * r * a) + a * r := by
    have hs : (s + 1) * (s + 1) = s * s + 2 * s + 1 := by
      rw [Int.add_mul, Int.mul_add, Int.mul_add]
      omega
    rw [hs, Int.add_mul, Int.add_mul, Int.add_mul, Int.add_mul]
    have hm1 : 2 * s * r * a = 2 * (s * r * a) := by
      rw [Int.mul_assoc, Int.mul_assoc, ← Int.mul_assoc s r a]
    have hm2 : 1 * r * a = a * r := by
      rw [Int.one_mul, Int.mul_comm]
    rw [hm1, hm2]
  have h3 : (a - s * r) * (a - s * r) =
      a * a - 2 * (s * r * a) + s * s * r * r := by
    rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
    have ha1 : a * (s * r) = s * r * a := by rw [Int.mul_comm]
    have ha2 : s * r * (s * r) = s * s * r * r := by
      rw [Int.mul_assoc, ← Int.mul_assoc r s r, Int.mul_comm r s,
          Int.mul_assoc, ← Int.mul_assoc, ← Int.mul_assoc]
    rw [ha1, ha2]
    omega
  rw [h1, h2, h3]
  omega

/-- Consequence: `(s^2 * r + a) * (a + r) ≥ (s + 1)^2 * r * a` for all `s, r, a`. -/
theorem cauchy_schwarz_anchor_bound (s r a : Int) :
    (s + 1) * (s + 1) * r * a ≤ (s * s * r + a) * (a + r) := by
  have hid := cauchy_schwarz_anchor_identity s r a
  have hsq : 0 ≤ (a - s * r) * (a - s * r) := by
    by_cases h : 0 ≤ a - s * r
    · exact Int.mul_nonneg h h
    · have hneg : 0 ≤ -(a - s * r) := by omega
      have hmul := Int.mul_nonneg hneg hneg
      simpa [Int.neg_mul_neg] using hmul
  omega

/-- At `w = 1` (`s = 1`, one target per batch), the budget-variance product is
    at least `4 * r * a` (achieving equality at `a = r`, i.e., 50% of the entire
    budget spent on calibration anchors). -/
theorem one_at_a_time_anchor_penalty (r a : Int) :
    4 * r * a ≤ (r + a) * (a + r) := by
  have h := cauchy_schwarz_anchor_bound 1 r a
  simpa using h

/-- Coupled calibration–cycle–budget law: adding `a > 0` bridging anchors per
    cycle at marginal cost `beta > 0` strictly raises effective fixed cycle cost
    `alpha_eff = alpha + beta * a > alpha`, and remains strictly positive even
    when wall-clock cycle cost `alpha = 0`. -/
theorem calibration_raises_effective_cycle_cost
    (alpha beta a : Nat) (hbeta : 0 < beta) (ha : 0 < a) :
    alpha < alpha + beta * a ∧ 0 < 0 + beta * a := by
  have hpos : 0 < beta * a := Nat.mul_pos hbeta ha
  exact ⟨Nat.lt_add_of_pos_right hpos, by simpa using hpos⟩

/-!
## 5. H2c: Model-Bias RCT Regime (Targeted Randomised Intervention)

When a model carries unquantified systematic bias `bias_sq` on a high-stakes
contrast, a model-free randomised intervention (RCT) with zero systematic bias
and sampling variance `var_rct` strictly beats the model whenever
`var_rct < bias_sq + var_model` — even when `var_rct > var_model` (i.e., even
when the RCT is less sample-efficient per unit than the model).
-/

/-- H2c (model-bias RCT regime):
    A high-stakes contrast has model MSE = `mse_model_hi` (which includes
    unquantified systematic bias) and unbiased RCT MSE = `mse_rct_hi < mse_model_hi`,
    while redirecting effort raises low-stakes MSE from `mse_base_lo` to `mse_rct_lo`.
    When `u_hi * (mse_model_hi - mse_rct_hi) > u_lo * (mse_rct_lo - mse_base_lo)`,
    the targeted RCT strictly reduces total weighted decision loss even when
    it is globally inefficient (`mse_rct_lo > mse_base_lo`). -/
theorem rct_reduces_weighted_decision_loss
    (u_hi u_lo mse_model_hi mse_rct_hi mse_base_lo mse_rct_lo : Nat)
    (h_hi_better : mse_rct_hi < mse_model_hi)
    (h_lo_worse : mse_base_lo ≤ mse_rct_lo)
    (h_stakes : u_lo * (mse_rct_lo - mse_base_lo) < u_hi * (mse_model_hi - mse_rct_hi)) :
    u_hi * mse_rct_hi + u_lo * mse_rct_lo < u_hi * mse_model_hi + u_lo * mse_base_lo := by
  have h1 : u_hi * (mse_model_hi - mse_rct_hi) + u_hi * mse_rct_hi = u_hi * mse_model_hi := by
    rw [← Nat.mul_add, Nat.sub_add_cancel (Nat.le_of_lt h_hi_better)]
  have h2 : u_lo * (mse_rct_lo - mse_base_lo) + u_lo * mse_base_lo = u_lo * mse_rct_lo := by
    rw [← Nat.mul_add, Nat.sub_add_cancel h_lo_worse]
  omega

/-!
## 6. H4c: Approximation-Theory Support Exclusion (Irreducible Error Floor)

If a hypothesis class `H` excludes the true generating function `f_star` on
at least one positively weighted point, then every hypothesis `h ∈ H` incurs
strictly positive weighted squared loss, whereas `f_star` has zero loss.
-/

def weightedSqLoss : List (Nat × Int × Int) → Nat
  | [] => 0
  | (w, y, yhat) :: rest => w * (y - yhat).natAbs * (y - yhat).natAbs + weightedSqLoss rest

theorem weightedSqLoss_zero_for_truth (xs : List (Nat × Int)) :
    weightedSqLoss (xs.map fun (w, y) => (w, y, y)) = 0 := by
  induction xs with
  | nil => rfl
  | cons p rest ih =>
    rcases p with ⟨w, y⟩
    simp [weightedSqLoss, ih]

theorem weightedSqLoss_pos_of_mem_mismatch
    (rows : List (Nat × Int × Int))
    (w : Nat) (y yhat : Int)
    (hmem : (w, y, yhat) ∈ rows)
    (hw : 0 < w) (hne : y ≠ yhat) :
    0 < weightedSqLoss rows := by
  induction rows with
  | nil => cases hmem
  | cons r rest ih =>
    rcases r with ⟨wr, yr, yhr⟩
    simp only [weightedSqLoss]
    rcases List.mem_cons.mp hmem with heq | hrest
    · cases heq
      have hdiff : 0 < (y - yhat).natAbs := by
        have hsub : y - yhat ≠ 0 := by omega
        exact Int.natAbs_pos.mpr hsub
      have hterm : 0 < w * (y - yhat).natAbs * (y - yhat).natAbs :=
        Nat.mul_pos (Nat.mul_pos hw hdiff) hdiff
      omega
    · have hrest_pos := ih hrest
      omega

theorem support_exclusion_irreducible_floor
    (xs : List (Nat × Int))
    (H : (Nat → Int) → Prop)
    (f_star : Nat → Int)
    (h_excluded : ∀ h, H h → ∃ p ∈ xs, 0 < p.1 ∧ f_star p.1 ≠ h p.1) :
    ∀ h, H h →
      0 < weightedSqLoss (xs.map fun (w, _) => (w, f_star w, h w)) := by
  intro h hh
  rcases h_excluded h hh with ⟨⟨w, y⟩, hmem, hw, hne⟩
  apply weightedSqLoss_pos_of_mem_mismatch _ w (f_star w) (h w) _ hw hne
  exact List.mem_map.mpr ⟨(w, y), hmem, rfl⟩

/-!
## 7. H7a & H7b: Answer-Question Imbalance and Scope Signal Energy

(a) In a compressed system with `k < n` latent binary answers, the latent
    state space has strictly smaller cardinality (`2^k < 2^n`) than the space
    of `n` independent binary questions (`n - k > 0` questions are redundant).
(b) At matched per-question signal variance `v > 0` without cancellation,
    aggregate signal energy `g * v` is strictly increasing in scope `g`.
-/

theorem two_pow_lt_two_pow {k n : Nat} (h : k < n) : 2 ^ k < 2 ^ n := by
  induction h with
  | refl =>
    have hpos : 0 < 2 ^ k := pos_pow (by decide) k
    have : 2 ^ (k + 1) = 2 ^ k * 2 := Nat.pow_succ 2 k
    omega
  | @step m _ ih =>
    have hpos : 0 < 2 ^ m := pos_pow (by decide) m
    have hsucc : 2 ^ (m + 1) = 2 ^ m * 2 := Nat.pow_succ 2 m
    omega

/-- H7a (cardinality / answer-question imbalance):
    When `k < n`, `2^k < 2^n`, so `k` binary answers cannot surjectively
    span `n` independent binary questions. -/
theorem compressed_answers_cannot_span_n_questions
    (k n : Nat) (h : k < n) :
    2 ^ k < 2 ^ n ∧ 0 < n - k := by
  exact ⟨two_pow_lt_two_pow h, Nat.sub_pos_of_lt h⟩

/-- H7b (positive scope visibility ceteris paribus):
    At matched per-question signal variance `v > 0` without cancellation,
    higher scope `g1 > g2` strictly increases aggregate signal energy. -/
theorem higher_scope_higher_signal_energy
    (g1 g2 v : Nat) (hg : g2 < g1) (hv : 0 < v) :
    g2 * v < g1 * v :=
  Nat.mul_lt_mul_of_pos_right hg hv

/-!
## 8. H8: Epistasis as Dimensionality

Specific higher-order epistatic interactions (`s > 0` independent terms)
strictly expand effective dimensionality from `k` to `k + s`, whereas a global
nonlinearity adding `c < s` parameters has strictly lower effective dimension.
-/

theorem epistasis_expands_effective_dimension
    (k s c : Nat) (hcs : c < s) :
    k < k + s ∧ k + c < k + s := by
  omega

end PrinciplesOfHow

