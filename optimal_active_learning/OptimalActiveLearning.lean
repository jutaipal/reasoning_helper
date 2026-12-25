/-!
# Full-Width Active Learning vs. Concept-Based / Narrow-Wedge Science

Compiler-verified Lean 4 proofs (pure Lean 4, zero external dependencies, zero `sorry`)
formalising:
1. Why low-information, overlapping "concepts" cannot reconstruct or predict a system.
2. Why narrow single-variable (OFAT) and single-hypothesis (Popperian) wedges fail
   on interactions and blow up cycle count.
3. Why cycle-optimal full-width active learning ("wide -> think -> wide") dominates
   both 1-cycle "do all" (budget) and narrow sequential wedges (cycles) when an
   X-dimensional system has a compressible k-dimensional solution (k < X).
4. Explicit boundary conditions showing where the dominance breaks down (k = X).
-/

namespace OptimalActiveLearning

/-! ## 1. Pigeonhole helper on `Fin` (self-contained, no Mathlib needed) -/

/-- If `f : Fin m → Fin n` is injective, then `m ≤ n`. -/
theorem fin_le_of_injective : ∀ {m n : Nat} (f : Fin m → Fin n),
    Function.Injective f → m ≤ n
  | 0, _, _, _ => Nat.zero_le _
  | _ + 1, 0, f, _ => Fin.elim0 (f ⟨0, Nat.zero_lt_succ _⟩)
  | m + 1, n + 1, f, hInj => by
    let last : Fin (m + 1) := ⟨m, Nat.lt_succ_self m⟩
    let y : Fin (n + 1) := f last
    -- Define `g : Fin m → Fin n` by removing `y` from the codomain.
    let g : Fin m → Fin n := fun i =>
      let fi := f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩
      if h : fi.val < y.val then
        ⟨fi.val, Nat.lt_of_lt_of_le h (Nat.le_of_lt_succ y.isLt)⟩
      else
        ⟨fi.val - 1, by
          have hne : fi ≠ y := fun heq => by
            have := congrArg Fin.val (hInj heq)
            dsimp [last] at this
            omega
          have hval_ne : fi.val ≠ y.val := fun heq => hne (Fin.ext heq)
          have hlt : fi.val < n + 1 := fi.isLt
          omega⟩
    have hgInj : Function.Injective g := by
      intro i j hij
      have hne_i : (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val ≠ y.val := fun heq => by
        have := congrArg Fin.val (hInj (Fin.ext heq))
        dsimp [last] at this
        omega
      have hne_j : (f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩).val ≠ y.val := fun heq => by
        have := congrArg Fin.val (hInj (Fin.ext heq))
        dsimp [last] at this
        omega
      have hv : (g i).val = (g j).val := congrArg Fin.val hij
      have hval_eq : (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val =
                     (f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩).val := by
        dsimp [g] at hv
        split at hv <;> split at hv <;> dsimp at hv <;> omega
      have hf_eq : f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩ =
                   f ⟨j.val, Nat.lt_succ_of_lt j.isLt⟩ := Fin.ext hval_eq
      have := congrArg Fin.val (hInj hf_eq)
      dsimp at this
      exact Fin.ext this
    exact Nat.succ_le_succ (fin_le_of_injective g hgInj)

/-- Pigeonhole principle: if `n < m`, no map `Fin m → Fin n` is injective. -/
theorem exists_collision_of_lt {m n : Nat} (h : n < m) (f : Fin m → Fin n) :
    ∃ x y : Fin m, x ≠ y ∧ f x = f y := by
  exact Classical.byContradiction fun hno => by
    have hInj : Function.Injective f := fun x y hxy =>
      Classical.byContradiction fun hne => hno ⟨x, y, hne, hxy⟩
    have := fin_le_of_injective f hInj
    omega

/-- Missing-element lemma: if `m < n`, any map `Fin m → Fin n` misses at least one element. -/
theorem exists_unhit_of_lt {m n : Nat} (h : m < n) (f : Fin m → Fin n) :
    ∃ c : Fin n, ∀ i : Fin m, f i ≠ c := by
  exact Classical.byContradiction fun hAll => by
    have hSurj : ∀ c : Fin n, ∃ i : Fin m, f i = c := fun c =>
      Classical.byContradiction fun hnc => hAll ⟨c, fun i hi => hnc ⟨i, hi⟩⟩
    let inv : Fin n → Fin m := fun c => Classical.choose (hSurj c)
    have hinv : ∀ c : Fin n, f (inv c) = c := fun c => Classical.choose_spec (hSurj c)
    have hInj : Function.Injective inv := fun c₁ c₂ heq => by
      have h1 := hinv c₁
      have h2 := hinv c₂
      rw [heq] at h1
      exact h1.symm.trans h2
    have := fin_le_of_injective inv hInj
    omega

/-! ## 2. Why Low-Information, Overlapping "Concepts" Fail as Predictive Models -/

/-- **Lossy concept compression cannot reconstruct the system.**
If a system has `S` distinct states and a concept vocabulary has only `C < S`
concept labels (e.g., subject-verb-object tags for sentences), then for ANY
concept mapping `φ`, two distinct states share the exact same concept label. -/
theorem concept_compression_loses_distinctions
    {S C : Nat} (hLossy : C < S) (φ : Fin S → Fin C) :
    ∃ s₁ s₂ : Fin S, s₁ ≠ s₂ ∧ φ s₁ = φ s₂ :=
  exists_collision_of_lt hLossy φ

/-- **No exact predictive model can be built solely from lossy concepts.**
If `C < S`, there is no predictor `P : Fin C → Fin S` that recovers every
system state from its concept description `φ`. -/
theorem no_exact_predictor_from_lossy_concepts
    {S C : Nat} (hLossy : C < S) (φ : Fin S → Fin C) :
    ¬ ∃ P : Fin C → Fin S, ∀ s : Fin S, P (φ s) = s := by
  intro ⟨P, hP⟩
  obtain ⟨s₁, s₂, hne, heq⟩ := concept_compression_loses_distinctions hLossy φ
  have h1 := hP s₁
  have h2 := hP s₂
  rw [heq] at h1
  exact hne (h1.symm.trans h2)

/-- **Separate 1-variable concept scores cannot combine additively to predict an interaction.**
Even in a 2-variable system, no additive combination `g₁ x + g₂ y` of separate
single-feature concepts equals the AND interaction `x && y`. -/
theorem additive_concepts_cannot_predict_interaction :
    ¬ ∃ (g₁ g₂ : Bool → Int),
      ∀ x y : Bool, g₁ x + g₂ y = (if x && y then 1 else 0) := by
  intro ⟨g₁, g₂, h⟩
  have hFF := h false false
  have hTF := h true false
  have hFT := h false true
  have hTT := h true true
  simp at hFF hTF hFT hTT
  omega

/-! ## 3. Why Narrow Wedges (OFAT and Single-Hypothesis Popperian Falsification) Fail -/

/-- A narrow one-factor-at-a-time (OFAT) perturbation around the all-`false` baseline
flips at most one coordinate `j` to `true`. -/
def isOFAT {X : Nat} (x : Fin X → Bool) : Prop :=
  ∃ j : Fin X, ∀ i : Fin X, i ≠ j → x i = false

/-- **OFAT interaction blindness (F34).**
In any system with `X ≥ 2` dimensions, the pairwise interaction `x 0 && x 1`
and the null mechanism `false` are completely indistinguishable by EVERY
one-factor-at-a-time perturbation around the baseline. -/
theorem ofat_blind_to_interaction {X : Nat} (hX : 2 ≤ X) :
    let f_int : (Fin X → Bool) → Bool := fun x =>
      x ⟨0, by omega⟩ && x ⟨1, by omega⟩
    let f_null : (Fin X → Bool) → Bool := fun _ => false
    (f_int ≠ f_null) ∧ (∀ x : Fin X → Bool, isOFAT x → f_int x = f_null x) := by
  intro f_int f_null
  constructor
  · intro heq
    let xAll : Fin X → Bool := fun _ => true
    have := congrFun heq xAll
    simp [f_int, f_null, xAll] at this
  · intro x ⟨j, hj⟩
    dsimp [f_int, f_null]
    by_cases h0 : (⟨0, by omega⟩ : Fin X) = j
    · have h1ne : (⟨1, by omega⟩ : Fin X) ≠ j := by
        intro h1
        have := congrArg Fin.val (h0.trans h1.symm)
        dsimp at this
        omega
      rw [hj ⟨1, by omega⟩ h1ne]
      simp
    · rw [hj ⟨0, by omega⟩ h0]
      simp

/-- **OFAT coordinate scan needs all `X` coordinates even for `k = 1` compressible systems.**
If you probe fewer than `X` coordinates individually (`m < X`), there exist two
distinct 1-sparse (maximally compressible) mechanisms that agree on every probe. -/
theorem ofat_coordinate_scan_fails_below_X
    {X m : Nat} (hm : m < X) (probes : Fin m → Fin X) :
    ∃ u v : Fin X → Bool,
      u ≠ v ∧
      (∀ i : Fin m, u (probes i) = v (probes i)) := by
  obtain ⟨c, hc⟩ := exists_unhit_of_lt hm probes
  refine ⟨fun x => decide (x = c), fun _ => false, ?_, ?_⟩
  · intro heq
    have := congrFun heq c
    simp at this
  · intro i
    have hne : probes i ≠ c := hc i
    simp [hne]

/-- **Single-hypothesis Popperian falsification requires at least `N - 1` cycles.**
If each cycle tests a single candidate hypothesis `q t : Fin N` (returning `true`
iff the true hypothesis equals `q t`), then after `R` cycles with `R + 1 < N`,
at least two distinct hypotheses remain indistinguishable. -/
theorem popper_single_hypothesis_needs_linear_cycles
    {N R : Nat} (hR : R + 1 < N) (q : Fin R → Fin N) :
    ∃ h₁ h₂ : Fin N, h₁ ≠ h₂ ∧
      ∀ t : Fin R, decide (h₁ = q t) = decide (h₂ = q t) := by
  obtain ⟨h₁, hh₁⟩ := exists_unhit_of_lt (by omega : R < N) q
  let q' : Fin (R + 1) → Fin N := fun t =>
    if h : t.val < R then q ⟨t.val, h⟩ else h₁
  obtain ⟨h₂, hh₂⟩ := exists_unhit_of_lt hR q'
  have hne : h₁ ≠ h₂ := by
    have := hh₂ ⟨R, Nat.lt_succ_self R⟩
    simp [q'] at this
    exact this
  refine ⟨h₁, h₂, hne, ?_⟩
  intro t
  have h1ne : h₁ ≠ q t := (hh₁ t).symm
  have h2ne : h₂ ≠ q t := by
    have := hh₂ ⟨t.val, Nat.lt_succ_of_lt t.isLt⟩
    simp [q', t.isLt] at this
    exact fun h => this h.symm
  simp [h1ne, h2ne]

/-! ## 4. Cycle-Optimal Full-Width Active Learning Under a Budget -/

/-- Encoding a transcript of `R` cycles, each returning one of `b` outcomes,
into `Fin (b ^ R)` injectively. -/
def encodeTranscript : ∀ {b R : Nat}, (Fin R → Fin b) → Fin (b ^ R)
  | _, 0, _ => ⟨0, by simp⟩
  | b, R + 1, tr =>
    let head : Fin b := tr 0
    let tail : Fin (b ^ R) := encodeTranscript (fun i => tr ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)
    ⟨b ^ R * head.val + tail.val, by
      have h1 : head.val + 1 ≤ b := head.isLt
      have h2 : tail.val < b ^ R := tail.isLt
      calc b ^ R * head.val + tail.val
          < b ^ R * head.val + b ^ R := Nat.add_lt_add_left h2 _
        _ = b ^ R * (head.val + 1) := by rw [Nat.mul_succ]
        _ ≤ b ^ R * b := Nat.mul_le_mul_left _ h1
        _ = b ^ (R + 1) := by rw [Nat.pow_succ]⟩

theorem encodeTranscript_injective :
    ∀ {b R : Nat}, Function.Injective (@encodeTranscript b R)
  | _, 0, tr₁, tr₂, _ => by
    funext i
    exact Fin.elim0 i
  | b, R + 1, tr₁, tr₂, heq => by
    have hval := congrArg Fin.val heq
    dsimp [encodeTranscript] at hval
    have hbR_pos : 0 < b ^ R := by
      have hb_pos : 0 < b := Nat.lt_of_le_of_lt (Nat.zero_le _) (tr₁ 0).isLt
      exact Nat.pow_pos hb_pos
    have htail1 := (encodeTranscript (fun i => tr₁ ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)).isLt
    have htail2 := (encodeTranscript (fun i => tr₂ ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)).isLt
    have hhead_val : (tr₁ 0).val = (tr₂ 0).val := by
      have hq1 : (b ^ R * (tr₁ 0).val +
        (encodeTranscript (fun i => tr₁ ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)).val) / b ^ R =
        (tr₁ 0).val := by
        rw [Nat.mul_add_div hbR_pos, Nat.div_eq_of_lt htail1, Nat.add_zero]
      have hq2 : (b ^ R * (tr₂ 0).val +
        (encodeTranscript (fun i => tr₂ ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)).val) / b ^ R =
        (tr₂ 0).val := by
        rw [Nat.mul_add_div hbR_pos, Nat.div_eq_of_lt htail2, Nat.add_zero]
      rw [← hq1, hval, hq2]
    have htail_val :
        (encodeTranscript (fun i => tr₁ ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)).val =
        (encodeTranscript (fun i => tr₂ ⟨i.val + 1, Nat.succ_lt_succ i.isLt⟩)).val := by
      rw [hhead_val] at hval
      exact Nat.add_left_cancel hval
    have htail_eq := encodeTranscript_injective (Fin.ext htail_val)
    funext i
    cases i with
    | mk val isLt =>
      cases val with
      | zero => exact Fin.ext hhead_val
      | succ k => exact congrFun htail_eq ⟨k, Nat.lt_of_succ_lt_succ isLt⟩

/-- **Cycle lower bound for any `R`-cycle adaptive protocol with `b` outcomes per cycle.**
If an adaptive protocol distinguishes all `N` hypotheses in `R` cycles, each
returning at most `b` distinct outcomes, then necessarily `N ≤ b ^ R`.
Consequence:
- A narrow 1-bit wedge (`b = 2`) requires `2 ^ R ≥ N` cycles.
- A full-width cycle (`b = 2 ^ W`) requires only `(2 ^ W) ^ R = 2 ^ (W * R) ≥ N`. -/
theorem adaptive_cycle_lower_bound
    {N b R : Nat} (transcript : Fin N → (Fin R → Fin b))
    (hIdentifies : Function.Injective transcript) :
    N ≤ b ^ R :=
  fin_le_of_injective (encodeTranscript ∘ transcript)
    (encodeTranscript_injective.comp hIdentifies)

/-- Algebraic identity in `Nat`: `(a + 1) * (a + 2*d + 1) + d * d = (a + d + 1) * (a + d + 1)`. -/
private theorem sq_diff_nat (a d : Nat) :
    (a + 1) * (a + 2 * d + 1) + d * d = (a + d + 1) * (a + d + 1) := by
  grind

/-- **Total-budget optimality of equal full-width cycles (2-cycle AM-GM).**
When a cycle of width `w` multiplies search resolution by `w + 1` (concave
within-cycle information gain `log(w + 1)`), splitting a total budget `2w`
equally as `(w, w)` strictly beats EVERY unequal "wedge" `(w₁, w₂)` with
`w₁ + w₂ = 2w` and `w₁ ≠ w₂`. -/
theorem equal_width_strictly_beats_unequal_wedge
    {w w₁ w₂ : Nat} (hBudget : w₁ + w₂ = 2 * w) (hUnequal : w₁ ≠ w₂) :
    (w₁ + 1) * (w₂ + 1) < (w + 1) * (w + 1) := by
  by_cases hlt : w₁ < w
  · let d := w - w₁
    have hd_pos : 0 < d := by omega
    have hw : w = w₁ + d := by omega
    have hw2 : w₂ = w₁ + 2 * d := by omega
    have hid := sq_diff_nat w₁ d
    have hdd : 0 < d * d := Nat.mul_pos hd_pos hd_pos
    rw [hw2, hw]
    omega
  · let d := w₁ - w
    have hd_pos : 0 < d := by omega
    have hw : w = w₂ + d := by omega
    have hw1 : w₁ = w₂ + 2 * d := by omega
    have hid := sq_diff_nat w₂ d
    have hdd : 0 < d * d := Nat.mul_pos hd_pos hd_pos
    rw [hw1, hw, Nat.mul_comm (w₂ + 2 * d + 1) (w₂ + 1)]
    omega

/-! ## 5. Compressible `X`-Dimensional Systems (`k < X`): Wide -> Think -> Wide -/

/-- Monotonicity of `m ^ n` when `m ≥ 2` and `k < X`: `m * m ^ k ≤ m ^ X`. -/
theorem pow_strict_gap {m k X : Nat} (hm : 2 ≤ m) (hk : k < X) :
    m * m ^ k ≤ m ^ X := by
  have h1 : k + 1 ≤ X := hk
  calc m * m ^ k = m ^ (k + 1) := by rw [Nat.pow_succ, Nat.mul_comm]
    _ ≤ m ^ X := Nat.pow_le_pow_right (by omega) h1

/-- **2-cycle "Wide -> Think -> Wide" strictly beats 1-cycle "Do All" in budget
whenever the system is compressible (`k < X`) and Stage 1 costs `< (m - 1) * m ^ k`.**
- 1-cycle "do all" budget: `m ^ X`
- 2-cycle budget: `B₁` (Cycle 1 full-width subspace discovery) + `m ^ k` (Cycle 2
  full-width mapping of the compressed `k`-dimensional space)
- Cycles: `2` (instead of `≥ B₁ + m ^ k` for sequential 1-at-a-time). -/
theorem two_cycle_beats_do_all_on_compressible_system
    {m k X B₁ : Nat} (hm : 2 ≤ m) (hk : k < X)
    (hStage1 : B₁ < (m - 1) * m ^ k) :
    B₁ + m ^ k < m ^ X := by
  have hgap : m * m ^ k ≤ m ^ X := pow_strict_gap hm hk
  have hsplit : (m - 1) * m ^ k + m ^ k = m * m ^ k := by
    have : m - 1 + 1 = m := by omega
    calc (m - 1) * m ^ k + m ^ k
        = (m - 1) * m ^ k + 1 * m ^ k := by rw [Nat.one_mul]
      _ = (m - 1 + 1) * m ^ k := by rw [Nat.add_mul]
      _ = m * m ^ k := by rw [this]
  omega

/-- **Boundary condition (incompressible system `k = X`).**
When the solution is NOT compressible (`k = X`) and Stage 1 uses any positive
budget (`B₁ > 0`), the 2-cycle protocol strictly exceeds the 1-cycle "do all"
budget `m ^ X`. Compressibility (`k < X`) is therefore essential. -/
theorem incompressible_boundary
    {m X B₁ : Nat} (hB1 : 0 < B₁) :
    m ^ X < B₁ + m ^ X := by
  omega

/-! ## 6. General `R`-Cycle Proof: Why a Wedge Is Never Optimal (for ANY `R = 2, 3, 4, ...`) -/

/-- Sum of widths across `R` cycles. -/
def finSum : ∀ {R : Nat}, (Fin R → Nat) → Nat
  | 0, _ => 0
  | _ + 1, w => w 0 + finSum (fun i => w i.succ)

/-- Product of per-cycle resolution factors across `R` cycles. -/
def finProd : ∀ {R : Nat}, (Fin R → Nat) → Nat
  | 0, _ => 1
  | _ + 1, w => w 0 * finProd (fun i => w i.succ)

/-- Pointwise update of a schedule at a single cycle `k`. -/
def update {R : Nat} (w : Fin R → Nat) (k : Fin R) (v : Nat) : Fin R → Nat :=
  fun t => if t = k then v else w t

theorem finProd_const {R c : Nat} : finProd (fun _ : Fin R => c) = c ^ R := by
  induction R with
  | zero => simp [finProd]
  | succ R ih =>
    simp [finProd, ih, Nat.pow_succ, Nat.mul_comm]

theorem finProd_pos : ∀ {R : Nat} (f : Fin R → Nat), (∀ t, 0 < f t) → 0 < finProd f
  | 0, _, _ => Nat.zero_lt_one
  | _ + 1, f, hpos =>
    Nat.mul_pos (hpos 0) (finProd_pos (fun i => f i.succ) (fun i => hpos i.succ))

theorem finProd_le_finProd : ∀ {R : Nat} {f g : Fin R → Nat},
    (∀ t, f t ≤ g t) → finProd f ≤ finProd g
  | 0, _, _, _ => Nat.le_refl 1
  | _ + 1, _, _, hle =>
    Nat.mul_le_mul (hle 0) (finProd_le_finProd (fun i => hle i.succ))

theorem finProd_lt_of_le_and_lt : ∀ {R : Nat} {f g : Fin R → Nat},
    (∀ t, f t ≤ g t) → (∀ t, 0 < g t) → (∃ t₀, f t₀ < g t₀) →
    finProd f < finProd g
  | 0, _, _, _, _, ⟨t₀, _⟩ => Fin.elim0 t₀
  | _ + 1, f, g, hle, hgpos, ⟨t₀, ht₀⟩ => by
    cases t₀ with
    | mk val isLt =>
      cases val with
      | zero =>
        have hlt0 : f 0 < g 0 := ht₀
        have hrest_le : finProd (fun i => f i.succ) ≤ finProd (fun i => g i.succ) :=
          finProd_le_finProd (fun i => hle i.succ)
        have hrest_pos : 0 < finProd (fun i => g i.succ) :=
          finProd_pos (fun i => g i.succ) (fun i => hgpos i.succ)
        dsimp [finProd]
        calc f 0 * finProd (fun i => f i.succ)
            ≤ f 0 * finProd (fun i => g i.succ) := Nat.mul_le_mul_left _ hrest_le
          _ < g 0 * finProd (fun i => g i.succ) := Nat.mul_lt_mul_of_pos_right hlt0 hrest_pos
      | succ k =>
        have hrest_lt : finProd (fun i => f i.succ) < finProd (fun i => g i.succ) :=
          finProd_lt_of_le_and_lt (fun i => hle i.succ) (fun i => hgpos i.succ)
            ⟨⟨k, Nat.lt_of_succ_lt_succ isLt⟩, ht₀⟩
        dsimp [finProd]
        calc f 0 * finProd (fun i => f i.succ)
            ≤ g 0 * finProd (fun i => f i.succ) := Nat.mul_le_mul_right _ (hle 0)
          _ < g 0 * finProd (fun i => g i.succ) := Nat.mul_lt_mul_of_pos_left hrest_lt (hgpos 0)

/-- **Per-cycle capacity cap (`w t ≤ W`): leaving width unused in ANY cycle is never optimal.**
For any number of cycles `R ≥ 1` and per-cycle capacity `W`, if a schedule uses
narrower width `w t₀ < W` in at least one cycle, its total resolution is strictly
less than full-width `(W + 1) ^ R`. -/
theorem narrow_wedge_never_optimal_under_cap
    {R W : Nat} (w : Fin R → Nat)
    (hCap : ∀ t, w t ≤ W) (hNarrow : ∃ t₀, w t₀ < W) :
    finProd (fun t => w t + 1) < (W + 1) ^ R := by
  rw [← finProd_const]
  obtain ⟨t₀, ht₀⟩ := hNarrow
  exact finProd_lt_of_le_and_lt
    (fun t => Nat.succ_le_succ (hCap t))
    (fun _ => Nat.succ_pos W)
    ⟨t₀, Nat.succ_lt_succ ht₀⟩

theorem finSum_update : ∀ {R : Nat} (w : Fin R → Nat) (k : Fin R) (v : Nat),
    finSum (update w k v) + w k = finSum w + v
  | 0, _, k, _ => Fin.elim0 k
  | R + 1, w, k, v => by
    refine Fin.cases ?_ ?_ k
    · have htail : (fun i : Fin R => update w 0 v i.succ) = (fun i : Fin R => w i.succ) := by
        funext i
        simp [update, Fin.succ_ne_zero]
      dsimp [finSum]
      rw [htail]
      simp [update]
      omega
    · intro k'
      have hhead : update w k'.succ v 0 = w 0 := by
        simp [update, (Fin.succ_ne_zero k').symm]
      have htail : (fun i : Fin R => update w k'.succ v i.succ) =
                   update (fun i : Fin R => w i.succ) k' v := by
        funext i
        by_cases hi : i = k'
        · subst hi; simp [update]
        · have hne : i.succ ≠ k'.succ := fun h => hi (Fin.succ_inj.mp h)
          simp [update, hi, hne]
      dsimp [finSum]
      rw [hhead, htail]
      have ih := finSum_update (fun i : Fin R => w i.succ) k' v
      omega

theorem finProd_update : ∀ {R : Nat} (f : Fin R → Nat) (k : Fin R) (v : Nat),
    finProd (update f k v) * f k = finProd f * v
  | 0, _, k, _ => Fin.elim0 k
  | R + 1, f, k, v => by
    refine Fin.cases ?_ ?_ k
    · have htail : (fun i : Fin R => update f 0 v i.succ) = (fun i : Fin R => f i.succ) := by
        funext i
        simp [update, Fin.succ_ne_zero]
      dsimp [finProd]
      rw [htail]
      simp [update]
      grind
    · intro k'
      have hhead : update f k'.succ v 0 = f 0 := by
        simp [update, (Fin.succ_ne_zero k').symm]
      have htail : (fun i : Fin R => update f k'.succ v i.succ) =
                   update (fun i : Fin R => f i.succ) k' v := by
        funext i
        by_cases hi : i = k'
        · subst hi; simp [update]
        · have hne : i.succ ≠ k'.succ := fun h => hi (Fin.succ_inj.mp h)
          simp [update, hi, hne]
      dsimp [finProd]
      rw [hhead, htail]
      have ih := finProd_update (fun i : Fin R => f i.succ) k' v
      calc f 0 * finProd (update (fun i : Fin R => f i.succ) k' v) * f k'.succ
          = f 0 * (finProd (update (fun i : Fin R => f i.succ) k' v) * f k'.succ) := by
            rw [Nat.mul_assoc]
        _ = f 0 * (finProd (fun i : Fin R => f i.succ) * v) := by rw [ih]
        _ = f 0 * finProd (fun i : Fin R => f i.succ) * v := by rw [Nat.mul_assoc]

/-- **General `R`-cycle theorem: an unbalanced wedge is NEVER optimal (for ANY `R = 2, 3, 4, ...`).**
Given ANY number of cycles `R` and ANY total budget `B = finSum w`, if a schedule
`w` is a wedge—meaning some cycle `i` is at least 2 units narrower than some cycle `j`
(`w i + 2 ≤ w j`)—then shifting 1 unit of budget from `j` to `i` keeps the exact
same total budget and exact same cycle count `R`, while STRICTLY increasing the
total resolution `finProd (fun t => w t + 1)`.
Therefore, only balanced full-width schedules (`|w i - w j| ≤ 1`) can be optimal. -/
theorem wedge_never_optimal_any_R
    {R : Nat} (w : Fin R → Nat) {i j : Fin R} (hWedge : w i + 2 ≤ w j) :
    ∃ w' : Fin R → Nat,
      finSum w' = finSum w ∧
      finProd (fun t => w t + 1) < finProd (fun t => w' t + 1) := by
  have hij : i ≠ j := by
    intro h; subst h; omega
  let w1 : Fin R → Nat := update w i (w i + 1)
  let w' : Fin R → Nat := update w1 j (w j - 1)
  refine ⟨w', ?_, ?_⟩
  · -- Same total budget: `finSum w' = finSum w`
    have h1 : finSum w1 + w i = finSum w + (w i + 1) := finSum_update w i (w i + 1)
    have h2 : finSum w' + w1 j = finSum w1 + (w j - 1) := finSum_update w1 j (w j - 1)
    have hw1j : w1 j = w j := by
      simp [w1, update, hij.symm]
    rw [hw1j] at h2
    have h1' : finSum w1 = finSum w + 1 := by omega
    omega
  · -- Strictly larger resolution product
    let f : Fin R → Nat := fun t => w t + 1
    let f1 : Fin R → Nat := update f i (w i + 2)
    let f' : Fin R → Nat := update f1 j (w j)
    have hf'_eq : (fun t => w' t + 1) = f' := by
      funext t
      by_cases htj : t = j
      · subst htj
        simp [w', f', update]
        omega
      · by_cases hti : t = i
        · subst hti
          simp [w', w1, f', f1, update, htj]
        · simp [w', w1, f', f1, f, update, htj, hti]
    rw [hf'_eq]
    have hp1 : finProd f1 * (w i + 1) = finProd f * (w i + 2) :=
      finProd_update f i (w i + 2)
    have hf1j : f1 j = w j + 1 := by
      simp [f1, f, update, hij.symm]
    have hp2 : finProd f' * (w j + 1) = finProd f1 * (w j) := by
      have h := finProd_update f1 j (w j)
      rw [hf1j] at h
      exact h
    have hprod_eq : finProd f' * ((w i + 1) * (w j + 1)) =
                    finProd f * ((w i + 2) * w j) := by
      calc finProd f' * ((w i + 1) * (w j + 1))
          = (finProd f' * (w j + 1)) * (w i + 1) := by grind
        _ = (finProd f1 * w j) * (w i + 1) := by rw [hp2]
        _ = (finProd f1 * (w i + 1)) * w j := by grind
        _ = (finProd f * (w i + 2)) * w j := by rw [hp1]
        _ = finProd f * ((w i + 2) * w j) := by rw [Nat.mul_assoc]
    have hfactor : (w i + 1) * (w j + 1) < (w i + 2) * w j := by
      -- Difference is `w j - w i - 1 ≥ 1`.
      have : (w i + 2) * w j = (w i + 1) * (w j + 1) + (w j - w i - 1) := by grind
      omega
    have hf_pos : 0 < finProd f := finProd_pos f (fun _ => Nat.succ_pos _)
    have hlt_mul : finProd f * ((w i + 1) * (w j + 1)) <
                   finProd f' * ((w i + 1) * (w j + 1)) := by
      rw [hprod_eq]
      exact Nat.mul_lt_mul_of_pos_left hfactor hf_pos
    exact Nat.lt_of_mul_lt_mul_right hlt_mul

/-! ## 7. General Concave Information Gain & Cycle–Budget Tradeoff -/

/-- A per-cycle information gain function `I : Nat → Nat` is strictly concave
(strictly diminishing returns to width within a cycle) if for every `a < b`,
adding 1 unit of width at `a` yields strictly more information than at `b`:
`I a + I (b + 1) < I (a + 1) + I b`. -/
def StrictlyConcaveGain (I : Nat → Nat) : Prop :=
  ∀ a b : Nat, a < b → I a + I (b + 1) < I (a + 1) + I b

/-- **General theorem: under ANY strictly concave per-cycle information function `I`,
a wedge is NEVER optimal (for ANY number of cycles `R` and ANY total budget `B`).**
Applies to parallel search (`log(w + 1)`), Gaussian experimental design
(`(1/2) log(1 + SNR * w)`), and any diminishing-returns assay. -/
theorem wedge_never_optimal_any_concave_I
    {R : Nat} (I : Nat → Nat) (hConc : StrictlyConcaveGain I)
    (w : Fin R → Nat) {i j : Fin R} (hWedge : w i + 2 ≤ w j) :
    ∃ w' : Fin R → Nat,
      finSum w' = finSum w ∧
      finSum (fun t => I (w t)) < finSum (fun t => I (w' t)) := by
  have hij : i ≠ j := by
    intro h; subst h; omega
  let w1 : Fin R → Nat := update w i (w i + 1)
  let w' : Fin R → Nat := update w1 j (w j - 1)
  refine ⟨w', ?_, ?_⟩
  · -- Same total budget
    have h1 : finSum w1 + w i = finSum w + (w i + 1) := finSum_update w i (w i + 1)
    have h2 : finSum w' + w1 j = finSum w1 + (w j - 1) := finSum_update w1 j (w j - 1)
    have hw1j : w1 j = w j := by simp [w1, update, hij.symm]
    rw [hw1j] at h2
    have h1' : finSum w1 = finSum w + 1 := by omega
    omega
  · -- Strictly larger total information
    let g : Fin R → Nat := fun t => I (w t)
    let g1 : Fin R → Nat := update g i (I (w i + 1))
    let g' : Fin R → Nat := update g1 j (I (w j - 1))
    have hg'_eq : (fun t => I (w' t)) = g' := by
      funext t
      by_cases htj : t = j
      · subst htj; simp [w', g', update]
      · by_cases hti : t = i
        · subst hti; simp [w', w1, g', g1, update, htj]
        · simp [w', w1, g', g1, g, update, htj, hti]
    rw [hg'_eq]
    have hs1 : finSum g1 + I (w i) = finSum g + I (w i + 1) :=
      finSum_update g i (I (w i + 1))
    have hg1j : g1 j = I (w j) := by simp [g1, g, update, hij.symm]
    have hs2 : finSum g' + I (w j) = finSum g1 + I (w j - 1) := by
      have h := finSum_update g1 j (I (w j - 1))
      rw [hg1j] at h
      exact h
    have hstep : I (w i) + I (w j) < I (w i + 1) + I (w j - 1) := by
      have hlt : w i < w j - 1 := by omega
      have h := hConc (w i) (w j - 1) hlt
      have hsucc : (w j - 1) + 1 = w j := by omega
      rw [hsucc] at h
      exact h
    change finSum g < finSum g'
    omega

/-- **Exact Cycle–Budget Tradeoff (splitting step):**
Splitting a single cycle of width `2 * w` (`w ≥ 1`) into 2 balanced cycles of
width `w` preserves total budget (`w + w = 2 * w`), adds 1 cycle of time, and
strictly increases solvable capacity from `2 * w + 1` to `(w + 1) ^ 2`
(a gain of `w ^ 2`). -/
theorem splitting_cycle_strictly_increases_capacity {w : Nat} (hw : 1 ≤ w) :
    2 * w + 1 < (w + 1) * (w + 1) := by
  have h1 : (w + 1) * (w + 1) = w * w + 2 * w + 1 := by grind
  have h2 : 0 < w * w := Nat.mul_pos (by omega) (by omega)
  omega

end OptimalActiveLearning
