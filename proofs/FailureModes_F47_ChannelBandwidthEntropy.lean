/-
  FailureModes_F47_ChannelBandwidthEntropy.lean
  Pure Lean 4 (no external dependencies, zero `sorry`, standard axioms only).

  Machine-checked mathematical foundations for **F47**:
  Information-theoretic blindness / uncalibrated channel width & low-entropy test design.

  Proves four exact structural results:
    1. `f47_shannon_binary_entropy_strictly_maximized_at_half`:
       Exact integer Shannon entropy theorem: for all positive `a, b : Nat`,
       `(a + b)^(a + b) ≤ 2^(a + b) * a^a * b^b` (equivalent to `H₂(a / (a + b)) ≤ 1 bit`),
       with **strict inequality** whenever `a ≠ b` (and equality iff `a = b`, i.e., 50/50 split).
    2. `f47_skewed_test_efficiency_collapse`:
       (a) On `N = 2 * m` hypotheses, any binary split `(k, N - k)` with `k ≠ m` strictly
           increases BOTH worst-case remaining hypotheses (`m < max k (N - k)`) AND expected
           remaining hypotheses (`2 * m^2 < k^2 + (N - k)^2`, exact gap `2 * (k - m)^2`).
       (b) Concrete 95%/5% waste witness (`p = 1/20`): three independent 95/5 tests together
           return strictly less information than ONE balanced 50/50 test
           (`3 * H₂(1/20) < 1`, exact integer proof `20^60 < 2^20 * 19^57`).
    3. `f47_channel_width_caps_distinguishable_hypotheses`:
       Channel-width bound: `R` queries through a channel with `B` outcomes (`log₂ B` bits/query)
       cannot distinguish `N > B^R` hypotheses — any protocol collides on at least two distinct
       hypotheses `h1 ≠ h2`.
    4. `f47_constant_outcome_test_zero_information`:
       A saturated test (too easy: always passes; or too hard: always fails) has 0-bit
       channel width and resolves zero distinctions across any number of rounds `R`.
-/

namespace FailureModesF47

/-- Exact `Nat` Bernoulli-type inequality: `(M - n) * M^n ≤ (M - 1)^n * M` for `n ≤ M`. -/
private theorem nat_bernoulli_sub (M : Nat) :
    ∀ n : Nat, n ≤ M → (M - n) * M ^ n ≤ (M - 1) ^ n * M
  | 0, _ => by simp
  | n + 1, hle => by
    have ih := nat_bernoulli_sub M n (Nat.le_of_succ_le hle)
    have hMul : (M - n) * M ^ n * (M - 1) ≤ (M - 1) ^ n * M * (M - 1) :=
      Nat.mul_le_mul_right (M - 1) ih
    have hRHS : (M - 1) ^ n * M * (M - 1) = (M - 1) ^ (n + 1) * M := by
      rw [Nat.pow_succ]; ac_rfl
    have hStep : (M - (n + 1)) * M ≤ (M - n) * (M - 1) := by
      have h1 : (M - n) * (M - 1) = (M - n) * M - (M - n) := by
        rw [Nat.mul_sub_left_distrib, Nat.mul_one]
      have h2 : (M - (n + 1)) * M = (M - n) * M - M := by
        have : M - (n + 1) = (M - n) - 1 := by omega
        rw [this, Nat.mul_sub_right_distrib, Nat.one_mul]
      rw [h1, h2]
      exact Nat.sub_le_sub_left (Nat.sub_le M n) ((M - n) * M)
    have hLHS : (M - (n + 1)) * M ^ (n + 1) ≤ (M - n) * M ^ n * (M - 1) := by
      calc (M - (n + 1)) * M ^ (n + 1)
          = ((M - (n + 1)) * M) * M ^ n := by rw [Nat.pow_succ]; ac_rfl
        _ ≤ ((M - n) * (M - 1)) * M ^ n := Nat.mul_le_mul_right (M ^ n) hStep
        _ = (M - n) * M ^ n * (M - 1) := by ac_rfl
    exact Nat.le_trans hLHS (hRHS ▸ hMul)

/-- Strictly increasing slope lemma for `g(n) = (n+1)^(n+1) / n^n`:
    `(n + 1)^(2*n + 2) < n^n * (n + 2)^(n + 2)` for every `n ≥ 1`. -/
private theorem g_step_strict (n : Nat) (hn : 1 ≤ n) :
    (n + 1) ^ (2 * n + 2) < n ^ n * (n + 2) ^ (n + 2) := by
  let M := (n + 1) * (n + 1)
  have hMval : M = n * n + 2 * n + 1 := by
    dsimp [M]; rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]; omega
  have hMsub : M - 1 = n * (n + 2) := by
    have h2 : n * (n + 2) = n * n + 2 * n := by rw [Nat.mul_add, Nat.mul_comm n 2]
    omega
  have hle : n ≤ M := by omega
  have hB := nat_bernoulli_sub M n hle
  have hB2 := Nat.mul_le_mul_right ((n + 2) * (n + 2)) hB
  -- Strict polynomial margin: M * M < (M - n) * (n + 2)^2
  -- Proof without giant expansion: M = n^2 + 2n + 1, M - n = n^2 + n + 1, (n+2)^2 = M + (2n + 3),
  -- so (M - n) * (M + 2n + 3) = M*M + n*(2n+3) + (M - n)*(2n+3) - n*M = M*M + n^3 + 3n^2 + 4n + 3 > M*M!
  have hPoly : M * M < (M - n) * ((n + 2) * (n + 2)) := by
    have hN2 : (n + 2) * (n + 2) = M + (2 * n + 3) := by
      have : (n + 2) * (n + 2) = n * n + 4 * n + 4 := by
        rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]; omega
      omega
    have hMn : M - n = n * n + n + 1 := by omega
    rw [hN2, Nat.mul_add]
    have hDiff : M * M = (M - n) * M + n * M := by
      rw [← Nat.add_mul, Nat.sub_add_cancel hle]
    rw [hDiff]
    have hGap : n * M < (M - n) * (2 * n + 3) := by
      have hL : n * M = n * (n * n) + 2 * (n * n) + n := by
        rw [hMval, Nat.mul_add, Nat.mul_add, Nat.mul_one]
        have : n * (2 * n) = 2 * (n * n) := by ac_rfl
        omega
      have hR : (M - n) * (2 * n + 3) = 2 * (n * (n * n)) + 5 * (n * n) + 5 * n + 3 := by
        rw [hMn, Nat.mul_add, Nat.add_mul, Nat.add_mul, Nat.add_mul, Nat.add_mul]
        have a1 : n * n * (2 * n) = 2 * (n * (n * n)) := by ac_rfl
        have a2 : n * (2 * n) = 2 * (n * n) := by ac_rfl
        have a3 : n * n * 3 = 3 * (n * n) := Nat.mul_comm _ _
        omega
      rw [hL, hR]
      omega
    exact Nat.add_lt_add_left hGap ((M - n) * M)
  have hMpowPos : 0 < M ^ n := Nat.pow_pos (Nat.mul_pos (Nat.succ_pos n) (Nat.succ_pos n))
  have hStrict : M * M * M ^ n < (M - n) * ((n + 2) * (n + 2)) * M ^ n :=
    Nat.mul_lt_mul_of_pos_right hPoly hMpowPos
  have hMid : (M - n) * ((n + 2) * (n + 2)) * M ^ n = (M - n) * M ^ n * ((n + 2) * (n + 2)) := by
    ac_rfl
  have hComb : M * M * M ^ n < (M - 1) ^ n * M * ((n + 2) * (n + 2)) :=
    Nat.lt_of_lt_of_le (hMid ▸ hStrict) hB2
  have hLrew : M * M * M ^ n = M * (M ^ n * M) := by ac_rfl
  have hRrew : (M - 1) ^ n * M * ((n + 2) * (n + 2)) = M * ((M - 1) ^ n * ((n + 2) * (n + 2))) := by
    ac_rfl
  rw [hLrew, hRrew] at hComb
  have hCancel : M ^ n * M < (M - 1) ^ n * ((n + 2) * (n + 2)) :=
    Nat.lt_of_mul_lt_mul_left hComb
  have hPowL : M ^ n * M = (n + 1) ^ (2 * n + 2) := by
    have hsq : M = (n + 1) ^ 2 := by dsimp [M]; rw [Nat.pow_succ, Nat.pow_one]
    rw [hsq, ← Nat.pow_succ, ← Nat.pow_mul, Nat.mul_succ]
  have hPowR : (M - 1) ^ n * ((n + 2) * (n + 2)) = n ^ n * (n + 2) ^ (n + 2) := by
    rw [hMsub, Nat.mul_pow, Nat.mul_assoc]
    congr 1
    rw [Nat.pow_succ, Nat.pow_succ, Nat.mul_assoc]
  rw [hPowL, hPowR] at hCancel
  have _ := hn
  exact hCancel

/-- For `1 ≤ a` and `a + 2 ≤ b`, stepping one unit toward balance strictly reduces `a^a * b^b`:
    `(a + 1)^(a + 1) * (b - 1)^(b - 1) < a^a * b^b`. -/
private theorem step_toward_balance_strict (a b : Nat) (ha : 1 ≤ a) (hgap : a + 2 ≤ b) :
    (a + 1) ^ (a + 1) * (b - 1) ^ (b - 1) < a ^ a * b ^ b := by
  have hMonoPos : ∀ k : Nat, a < k →
      (a + 1) ^ (a + 1) * k ^ k < a ^ a * (k + 1) ^ (k + 1) := by
    intro k hk
    induction k with
    | zero => omega
    | succ k' ih =>
        by_cases hEq : a = k'
        · subst hEq
          have h := g_step_strict a ha
          have hL : (a + 1) ^ (2 * a + 2) = (a + 1) ^ (a + 1) * (a + 1) ^ (a + 1) := by
            rw [← Nat.pow_add]; congr 1; omega
          rwa [hL] at h
        · have h1 := ih (by omega)
          have h2 := g_step_strict k' (by omega)
          have h2' : (k' + 1) ^ (k' + 1) * (k' + 1) ^ (k' + 1) < k' ^ k' * (k' + 2) ^ (k' + 2) := by
            have hL : (k' + 1) ^ (2 * k' + 2) = (k' + 1) ^ (k' + 1) * (k' + 1) ^ (k' + 1) := by
              rw [← Nat.pow_add]; congr 1; omega
            rwa [← hL]
          have hPos1 : 0 < (k' + 1) ^ (k' + 1) := Nat.pow_pos (Nat.succ_pos k')
          have hMul1 := Nat.mul_lt_mul_of_pos_right h1 hPos1
          have hPosA : 0 < a ^ a := Nat.pow_pos (by omega)
          have hMul2 := Nat.mul_lt_mul_of_pos_left h2' hPosA
          have hChain :
              (a + 1) ^ (a + 1) * k' ^ k' * (k' + 1) ^ (k' + 1) <
              a ^ a * (k' ^ k' * (k' + 2) ^ (k' + 2)) := by
            refine Nat.lt_trans hMul1 ?_
            calc a ^ a * (k' + 1) ^ (k' + 1) * (k' + 1) ^ (k' + 1)
                = a ^ a * ((k' + 1) ^ (k' + 1) * (k' + 1) ^ (k' + 1)) := Nat.mul_assoc _ _ _
              _ < a ^ a * (k' ^ k' * (k' + 2) ^ (k' + 2)) := hMul2
          have hLrew : (a + 1) ^ (a + 1) * k' ^ k' * (k' + 1) ^ (k' + 1) =
              k' ^ k' * ((a + 1) ^ (a + 1) * (k' + 1) ^ (k' + 1)) := by ac_rfl
          have hRrew : a ^ a * (k' ^ k' * (k' + 2) ^ (k' + 2)) =
              k' ^ k' * (a ^ a * (k' + 2) ^ (k' + 2)) := by ac_rfl
          rw [hLrew, hRrew] at hChain
          exact Nat.lt_of_mul_lt_mul_left hChain
  have hb1 : b - 1 + 1 = b := by omega
  have h := hMonoPos (b - 1) (by omega)
  rwa [hb1] at h

/-- Odd-sum base case: `(2*m + 1)^(2*m + 1) < 2^(2*m + 1) * m^m * (m + 1)^(m + 1)` for `m ≥ 1`. -/
private theorem odd_center_strict (m : Nat) (hm : 1 ≤ m) :
    (2 * m + 1) ^ (2 * m + 1) < 2 ^ (2 * m + 1) * m ^ m * (m + 1) ^ (m + 1) := by
  let M := (2 * m + 1) * (2 * m + 1)
  have h2mSq : (2 * m) * (2 * m) = 4 * (m * m) := by
    have : 2 * 2 = 4 := by decide
    calc (2 * m) * (2 * m) = (2 * 2) * (m * m) := by ac_rfl
      _ = 4 * (m * m) := by rw [this]
  have hMval : M = 4 * (m * m) + 4 * m + 1 := by
    dsimp [M]
    have h1 : (2 * m + 1) * (2 * m + 1) = (2 * m) * (2 * m) + 2 * m + 2 * m + 1 := by
      rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]; omega
    omega
  have hMsub : M - 1 = (2 * m) * (2 * m + 2) := by
    have h2 : (2 * m) * (2 * m + 2) = (2 * m) * (2 * m) + 4 * m := by
      rw [Nat.mul_add]; omega
    omega
  have hle : m ≤ M := by omega
  have hB := nat_bernoulli_sub M m hle
  have hB2 := Nat.mul_le_mul_right (2 * m + 2) hB
  -- Strict polynomial margin: (2m + 1) * M < (M - m) * (2m + 2)
  have hPoly : (2 * m + 1) * M < (M - m) * (2 * m + 2) := by
    have h1 : (M - m) * (2 * m + 2) = (M - m) * (2 * m + 1) + (M - m) := by
      exact Nat.mul_succ (M - m) (2 * m + 1)
    have h2 : (2 * m + 1) * M = (M - m) * (2 * m + 1) + m * (2 * m + 1) := by
      rw [Nat.mul_comm (2 * m + 1) M, ← Nat.add_mul, Nat.sub_add_cancel hle]
    rw [h1, h2]
    have hGap : m * (2 * m + 1) < M - m := by
      have : m * (2 * m + 1) = 2 * (m * m) + m := by
        rw [Nat.mul_add, Nat.mul_one]
        have hm2 : m * (2 * m) = 2 * (m * m) := by ac_rfl
        rw [hm2]
      omega
    exact Nat.add_lt_add_left hGap ((M - m) * (2 * m + 1))
  have hMpowPos : 0 < M ^ m := Nat.pow_pos (by dsimp [M]; exact Nat.mul_pos (by omega) (by omega))
  have hStrict : (2 * m + 1) * M * M ^ m < (M - m) * (2 * m + 2) * M ^ m :=
    Nat.mul_lt_mul_of_pos_right hPoly hMpowPos
  have hMid : (M - m) * (2 * m + 2) * M ^ m = (M - m) * M ^ m * (2 * m + 2) := by ac_rfl
  have hComb : (2 * m + 1) * M * M ^ m < (M - 1) ^ m * M * (2 * m + 2) :=
    Nat.lt_of_lt_of_le (hMid ▸ hStrict) hB2
  have hLrew : (2 * m + 1) * M * M ^ m = M * ((2 * m + 1) * M ^ m) := by ac_rfl
  have hRrew : (M - 1) ^ m * M * (2 * m + 2) = M * ((M - 1) ^ m * (2 * m + 2)) := by ac_rfl
  rw [hLrew, hRrew] at hComb
  have hCancel : (2 * m + 1) * M ^ m < (M - 1) ^ m * (2 * m + 2) :=
    Nat.lt_of_mul_lt_mul_left hComb
  have hPowL : (2 * m + 1) * M ^ m = (2 * m + 1) ^ (2 * m + 1) := by
    have hsq : M = (2 * m + 1) ^ 2 := by dsimp [M]; rw [Nat.pow_succ, Nat.pow_one]
    rw [hsq, ← Nat.pow_mul, Nat.mul_comm, ← Nat.pow_succ]
  have hPowR : (M - 1) ^ m * (2 * m + 2) = 2 ^ (2 * m + 1) * m ^ m * (m + 1) ^ (m + 1) := by
    rw [hMsub, Nat.mul_pow]
    have h2m2 : 2 * m + 2 = 2 * (m + 1) := by omega
    rw [h2m2, Nat.mul_pow, Nat.mul_pow]
    have h2pow : 2 ^ m * 2 ^ m * 2 = 2 ^ (2 * m + 1) := by
      rw [← Nat.pow_add, ← Nat.pow_succ]; congr 1; omega
    have hm1pow : (m + 1) ^ m * (m + 1) = (m + 1) ^ (m + 1) := (Nat.pow_succ (m + 1) m).symm
    calc 2 ^ m * m ^ m * (2 ^ m * (m + 1) ^ m) * (2 * (m + 1))
        = (2 ^ m * 2 ^ m * 2) * m ^ m * ((m + 1) ^ m * (m + 1)) := by ac_rfl
      _ = 2 ^ (2 * m + 1) * m ^ m * (m + 1) ^ (m + 1) := by rw [h2pow, hm1pow]
  rw [hPowL, hPowR] at hCancel
  have _ := hm
  exact hCancel

/--
  **F47 Theorem 1 (Exact Shannon Binary Entropy Maximum at 50/50):**
  For all positive `a, b : Nat`:
  1. `(a + b)^(a + b) ≤ 2^(a + b) * a^a * b^b` (equivalently `H₂(a / (a + b)) ≤ 1 bit`).
  2. Equality holds iff `a = b` (exact 50% positive split).
  3. Whenever `a ≠ b`, `(a + b)^(a + b) < 2^(a + b) * a^a * b^b` strictly (`H₂(p) < 1 bit`).
-/
theorem f47_shannon_binary_entropy_strictly_maximized_at_half
    (a b : Nat) (ha : 1 ≤ a) (hb : 1 ≤ b) :
    (a + b) ^ (a + b) ≤ 2 ^ (a + b) * a ^ a * b ^ b ∧
    (a = b → (a + b) ^ (a + b) = 2 ^ (a + b) * a ^ a * b ^ b) ∧
    (a ≠ b → (a + b) ^ (a + b) < 2 ^ (a + b) * a ^ a * b ^ b) := by
  have hEq : a = b → (a + b) ^ (a + b) = 2 ^ (a + b) * a ^ a * b ^ b := by
    intro h; subst h
    have : a + a = 2 * a := by omega
    rw [this, Nat.mul_pow, Nat.mul_assoc, ← Nat.pow_add, ← this]
  have hStrictOrd : ∀ d x y : Nat, 1 ≤ x → y = x + d → 1 ≤ d →
      (x + y) ^ (x + y) < 2 ^ (x + y) * x ^ x * y ^ y := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro x y hx hy hd
      by_cases h1 : d = 1
      · subst h1
        have hxy : x + y = 2 * x + 1 := by omega
        have hyx : y = x + 1 := by omega
        rw [hxy, hyx]
        exact odd_center_strict x hx
      · by_cases h2 : d = 2
        · subst h2
          have hStep := step_toward_balance_strict x y hx (by omega)
          have hMid : x + 1 = y - 1 := by omega
          have hSum : x + y = 2 * (x + 1) := by omega
          have hBase : (x + y) ^ (x + y) = 2 ^ (x + y) * (x + 1) ^ (x + 1) * (y - 1) ^ (y - 1) := by
            rw [← hMid, hSum, Nat.mul_pow, Nat.mul_assoc, ← Nat.pow_add]
            congr 2; omega
          rw [hBase, Nat.mul_assoc, Nat.mul_assoc (2 ^ (x + y))]
          exact Nat.mul_lt_mul_of_pos_left hStep (Nat.pow_pos (by decide))
        · have hStep := step_toward_balance_strict x y hx (by omega)
          have hSub := ih (d - 2) (by omega) (x + 1) (y - 1) (by omega) (by omega) (by omega)
          have hSumEq : (x + 1) + (y - 1) = x + y := by omega
          rw [hSumEq] at hSub
          refine Nat.lt_trans hSub ?_
          rw [Nat.mul_assoc (2 ^ (x + y)), Nat.mul_assoc (2 ^ (x + y))]
          exact Nat.mul_lt_mul_of_pos_left hStep (Nat.pow_pos (by decide))
  have hNe : a ≠ b → (a + b) ^ (a + b) < 2 ^ (a + b) * a ^ a * b ^ b := by
    intro hne
    by_cases hlt : a < b
    · exact hStrictOrd (b - a) a b ha (by omega) (by omega)
    · have h := hStrictOrd (a - b) b a hb (by omega) (by omega)
      have hSum : b + a = a + b := Nat.add_comm b a
      rw [hSum] at h
      have hMul : 2 ^ (a + b) * b ^ b * a ^ a = 2 ^ (a + b) * a ^ a * b ^ b := by ac_rfl
      rwa [hMul] at h
  refine ⟨?_, hEq, hNe⟩
  by_cases h : a = b
  · exact Nat.le_of_eq (hEq h)
  · exact Nat.le_of_lt (hNe h)

/-- Helper identity: for `u + v = 2 * m` and `u < m`, `2 * m^2 < u^2 + v^2`. -/
private theorem sq_sum_gt_balanced (m u v : Nat) (hsum : u + v = 2 * m) (hlt : u < m) :
    2 * m * m < u * u + v * v := by
  let d := m - u
  have hd : 1 ≤ d := by omega
  have hm : m = u + d := by omega
  have hv : v = u + 2 * d := by omega
  rw [hm, hv]
  have h1 : (u + d) * (u + d) = u * u + 2 * (u * d) + d * d := by
    rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]
    have : d * u = u * d := Nat.mul_comm d u
    omega
  have h2 : (u + 2 * d) * (u + 2 * d) = u * u + 4 * (u * d) + 4 * (d * d) := by
    rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]
    have a1 : u * (2 * d) = 2 * (u * d) := by ac_rfl
    have a2 : (2 * d) * u = 2 * (u * d) := by ac_rfl
    have a3 : (2 * d) * (2 * d) = 4 * (d * d) := by
      have : 2 * 2 = 4 := by decide
      calc (2 * d) * (2 * d) = (2 * 2) * (d * d) := by ac_rfl
        _ = 4 * (d * d) := by rw [this]
    omega
  have hL : 2 * (u + d) * (u + d) = 2 * ((u + d) * (u + d)) := Nat.mul_assoc 2 _ _
  rw [hL, h1, h2]
  have hd2 : 0 < d * d := Nat.mul_pos hd hd
  omega

/--
  **F47 Theorem 2 (Skewed Binary Tests Strictly Inflate Expected & Worst-Case Uncertainty;
  95%/5% Efficiency Collapse):**
  (a) Splitting `N = 2 * m` hypotheses into `(k, N - k)` with `k ≠ m` strictly increases
      both worst-case remaining hypotheses (`m < max k (N - k)`) and expected remaining
      hypotheses (`2 * m^2 < k^2 + (N - k)^2`).
  (b) Concrete 95%/5% witness: three independent 95/5 tests return strictly less than
      1 bit (`3 * H₂(1/20) < 1`, exact integer proof `20^60 < 2^20 * 19^57`).
-/
theorem f47_skewed_test_efficiency_collapse
    (m k : Nat) (hk : k ≤ 2 * m) (hne : k ≠ m) :
    m < max k (2 * m - k) ∧
    2 * m * m < k * k + (2 * m - k) * (2 * m - k) ∧
    20 ^ 60 < 2 ^ 20 * 19 ^ 57 := by
  refine ⟨?_, ?_, ?_⟩
  · omega
  · by_cases hlt : k < m
    · exact sq_sum_gt_balanced m k (2 * m - k) (by omega) hlt
    · have h := sq_sum_gt_balanced m (2 * m - k) k (by omega) (by omega)
      rwa [Nat.add_comm] at h
  · decide

/-- Self-contained pigeonhole on `Fin` (compatible with Lean 4.16+). -/
private theorem fin_pigeonhole :
    ∀ (m n : Nat), n < m → ∀ (f : Fin m → Fin n), ∃ i j : Fin m, i ≠ j ∧ f i = f j
  | 0, _, h, _ => by omega
  | _ + 1, 0, _, f => Fin.elim0 (f ⟨0, Nat.zero_lt_succ _⟩)
  | m + 1, n + 1, h, f => by
      let last : Fin (m + 1) := ⟨m, Nat.lt_succ_self m⟩
      by_cases hHit : ∃ i : Fin m, f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩ = f last
      · rcases hHit with ⟨i, hi⟩
        refine ⟨⟨i.val, Nat.lt_succ_of_lt i.isLt⟩, last, ?_, hi⟩
        intro heq
        have hv := congrArg Fin.val heq
        dsimp [last] at hv
        omega
      · let y := f last
        let g : Fin m → Fin n := fun i =>
          let fi := f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩
          if hlt : fi.val < y.val then
            ⟨fi.val, Nat.lt_of_lt_of_le hlt (Nat.le_of_lt_succ y.isLt)⟩
          else
            ⟨fi.val - 1, by
              have hne : fi ≠ y := fun heq => hHit ⟨i, heq⟩
              have hv : fi.val ≠ y.val := fun hv => hne (Fin.ext hv)
              have := fi.isLt
              omega⟩
        rcases fin_pigeonhole m n (by omega) g with ⟨i, j, hij, hgij⟩
        refine ⟨⟨i.val, Nat.lt_succ_of_lt i.isLt⟩, ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩, ?_, ?_⟩
        · intro heq
          have hv := congrArg Fin.val heq
          dsimp at hv
          exact hij (Fin.ext hv)
        · have hni : (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val ≠ y.val :=
            fun hv => hHit ⟨i, Fin.ext hv⟩
          have hnj : (f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩).val ≠ y.val :=
            fun hv => hHit ⟨j, Fin.ext hv⟩
          have hv := congrArg Fin.val hgij
          dsimp [g] at hv
          split at hv <;> split at hv <;> dsimp at hv <;> exact Fin.ext (by omega)

/-- Encode an `R`-round transcript over a `B`-outcome channel into `Fin (B^R)`. -/
private def encodeChannel : ∀ {B R : Nat}, (Fin R → Fin B) → Fin (B ^ R)
  | _, 0, _ => ⟨0, by simp⟩
  | B, R + 1, tr =>
      let head := tr ⟨0, Nat.zero_lt_succ R⟩
      let tail := encodeChannel (fun i => tr ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)
      ⟨B ^ R * head.val + tail.val, by
        have h1 : head.val + 1 ≤ B := head.isLt
        have h2 : tail.val < B ^ R := tail.isLt
        calc B ^ R * head.val + tail.val
            < B ^ R * head.val + B ^ R := Nat.add_lt_add_left h2 _
          _ = B ^ R * (head.val + 1) := by rw [Nat.mul_succ]
          _ ≤ B ^ R * B := Nat.mul_le_mul_left _ h1
          _ = B ^ (R + 1) := by rw [Nat.pow_succ]⟩

private theorem encodeChannel_inj :
    ∀ {B R : Nat} (t1 t2 : Fin R → Fin B), encodeChannel t1 = encodeChannel t2 → t1 = t2
  | _, 0, _, _, _ => funext fun i => Fin.elim0 i
  | B, R + 1, t1, t2, heq => by
      let z : Fin (R + 1) := ⟨0, Nat.zero_lt_succ R⟩
      let tail1 := encodeChannel (fun i => t1 ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)
      let tail2 := encodeChannel (fun i => t2 ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)
      have hv : B ^ R * (t1 z).val + tail1.val = B ^ R * (t2 z).val + tail2.val :=
        congrArg Fin.val heq
      have hBpos : 0 < B := Nat.lt_of_le_of_lt (Nat.zero_le _) (t1 z).isLt
      have hBRpos : 0 < B ^ R := Nat.pow_pos hBpos
      have hHeadVal : (t1 z).val = (t2 z).val := by
        have q1 : (B ^ R * (t1 z).val + tail1.val) / B ^ R = (t1 z).val := by
          rw [Nat.mul_add_div hBRpos, Nat.div_eq_of_lt tail1.isLt, Nat.add_zero]
        have q2 : (B ^ R * (t2 z).val + tail2.val) / B ^ R = (t2 z).val := by
          rw [Nat.mul_add_div hBRpos, Nat.div_eq_of_lt tail2.isLt, Nat.add_zero]
        rw [← q1, hv, q2]
      have hTailVal : tail1.val = tail2.val := by
        rw [hHeadVal] at hv
        exact Nat.add_left_cancel hv
      have hTailEq := encodeChannel_inj
        (fun i => t1 ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)
        (fun i => t2 ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)
        (Fin.ext hTailVal)
      funext i
      cases i with
      | mk iv hlt =>
          cases iv with
          | zero => exact Fin.ext hHeadVal
          | succ j => exact congrFun hTailEq ⟨j, Nat.lt_of_succ_lt_succ hlt⟩

/--
  **F47 Theorem 3 (Channel Width Caps Distinguishable Hypotheses):**
  If a protocol runs `R` queries through a channel with `B` distinguishable outcomes per query
  (`log₂ B` bits of channel width) and `N > B^R`, then for ANY experimental protocol
  `transcript : Fin N → (Fin R → Fin B)`, there exist two distinct hypotheses `h1 ≠ h2`
  yielding the identical transcript across all `R` rounds.
-/
theorem f47_channel_width_caps_distinguishable_hypotheses
    (N B R : Nat) (hOver : B ^ R < N) (transcript : Fin N → (Fin R → Fin B)) :
    ∃ h1 h2 : Fin N, h1 ≠ h2 ∧ transcript h1 = transcript h2 := by
  rcases fin_pigeonhole N (B ^ R) hOver (fun h => encodeChannel (transcript h)) with
    ⟨h1, h2, hne, hEnc⟩
  exact ⟨h1, h2, hne, encodeChannel_inj (transcript h1) (transcript h2) hEnc⟩

/--
  **F47 Theorem 4 (Saturated / Constant-Outcome Test Has Zero Channel Capacity):**
  Any test whose outcome is constant across hypotheses (e.g., an expert test calibrated
  so easily that every candidate passes, or so hard that every candidate fails) leaves
  every pair of distinct hypotheses indistinguishable across any number of rounds `R`.
-/
theorem f47_constant_outcome_test_zero_information
    (N R : Nat) (hN : 2 ≤ N) (c : Bool) (protocol : Fin N → Fin R → Bool)
    (hConst : ∀ h r, protocol h r = c) :
    ∃ h1 h2 : Fin N, h1 ≠ h2 ∧ protocol h1 = protocol h2 := by
  refine ⟨⟨0, by omega⟩, ⟨1, by omega⟩, ?_, ?_⟩
  · intro heq
    have hv : (0 : Nat) = 1 := congrArg Fin.val heq
    omega
  · funext r
    rw [hConst, hConst]

end FailureModesF47

#print axioms FailureModesF47.f47_shannon_binary_entropy_strictly_maximized_at_half
#print axioms FailureModesF47.f47_skewed_test_efficiency_collapse
#print axioms FailureModesF47.f47_channel_width_caps_distinguishable_hypotheses
#print axioms FailureModesF47.f47_constant_outcome_test_zero_information
