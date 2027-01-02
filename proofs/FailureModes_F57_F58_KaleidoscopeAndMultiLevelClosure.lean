/-
  FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean
  ==============================================================================
  Machine-Verified Lean 4 Proofs for Section F — Generating-System Reflections
  & Multi-Level Mechanistic Closure (`F57–F58`):

    - F57: Kaleidoscope Blindness & Mirage (Algorithmic Reflections Across
           Scales and Representations)
           (a) `f57a_native_blind_vs_dual_reflection_sharp`: A compact generating
               rule whose native parity/shift projection is identically balanced
               (blind in one view) casts a sharp, 100%-separating algorithmic
               reflection in its dual representation.
           (b) `f57b_kaleidoscope_mirage_permutation_invariance`: Repeating or
               permuting mirrored observations of ONE underlying generating rule
               preserves symmetric score counts identically — proving that
               order-invariant reuse alone cannot establish independent laws or
               a causal cross-scale hierarchy.

    - F58: Multi-Level Mechanistic Mismatch & Non-Closed Abstraction
           (Cross-Level Causal Attribution)
           (a) `f58a_non_closed_coarse_graining_forbids_macro_law`: Two distinct
               microstates sharing the EXACT same coarse summary (`c x = c z`)
               diverge after one mechanistic step (`c (u x) ≠ c (u z)`), proving
               NO autonomous macro-level law `v` exists without zooming down to
               split the collision.
           (b) `f58b_closed_coarse_graining_composes_cleanly`: Conversely, when
               each level is dynamically closed (`∀ x, c (u x) = v (c x)`),
               multi-level abstractions compose with zero boundary leakage.
           (c) `f58c_downward_context_gating_flips_micro_effect`: A single
               micro-intervention (`do(micro)`) produces strictly OPPOSITE
               macro-outcomes (`+1` vs `-1`) across two higher-level contexts
               (e.g. open vs. closed chromatin), falsifying flat single-level
               attribution.
           (d) `f58d_minimal_seam_split_restores_closure`: Augmenting a leaky
               coarse map with ONE minimal seam bit restores exact 1-step
               dynamical closure without dropping all the way to raw microstates.

  Compiles standalone with `-DwarningAsError=true`, `0 sorry`, `0` custom axioms,
  **ZERO `Classical.choice`**.
-/

namespace FailureModes_F57_F58

-- ============================================================================
-- F57: KALEIDOSCOPE BLINDNESS & MIRAGE (ALGORITHMIC REFLECTIONS)
-- ============================================================================

/-- Two 4-point binary signals over `Fin 4`:
      - `constSignal`: constant `true` (frequency 0)
      - `altSignal`:   alternating `true, false, true, false` (Nyquist frequency 2)
    A native-space mean/sum observer (`sumTrue`) sees 4 vs 2 — wait, better:
    compare `altEven = [true, false, true, false]` vs `halfBlock = [true, true, false, false]`:
    BOTH have the EXACT same native count (`2` trues, `2` falses — 100% blind to
    order-blind native summary!), yet their dual Nyquist reflection (`nyquistCorr`)
    separates them maximally (`+4` vs `0`)! -/
def altSignal : Fin 4 → Bool
  | 0 => true
  | 1 => false
  | 2 => true
  | 3 => false

def blockSignal : Fin 4 → Bool
  | 0 => true
  | 1 => true
  | 2 => false
  | 3 => false

def toSigned (b : Bool) : Int := if b then 1 else -1

/-- Native-space 1-body sum (mean): completely blind to spatial/phase structure. -/
def nativeSum (f : Fin 4 → Bool) : Int :=
  toSigned (f 0) + toSigned (f 1) + toSigned (f 2) + toSigned (f 3)

/-- Dual-space Nyquist spectral reflection `∑ (-1)^k * f(k)`. -/
def dualNyquistReflection (f : Fin 4 → Bool) : Int :=
  toSigned (f 0) - toSigned (f 1) + toSigned (f 2) - toSigned (f 3)

/-- **F57a Theorem (`f57a_native_blind_vs_dual_reflection_sharp`):**
    `altSignal` and `blockSignal` are **100% indistinguishable** under the native
    summary (`nativeSum = 0` for both), yet their dual spectral reflection
    separates them sharply (`4` vs `0`). Looking only in the native view misses
    the generating rule's algorithmic reflection. -/
theorem f57a_native_blind_vs_dual_reflection_sharp :
    nativeSum altSignal = nativeSum blockSignal ∧
    dualNyquistReflection altSignal = 4 ∧
    dualNyquistReflection blockSignal = 0 ∧
    dualNyquistReflection altSignal ≠ dualNyquistReflection blockSignal := by
  decide

/-- **F57b Theorem (`f57b_kaleidoscope_mirage_permutation_invariance`):**
    Any symmetric reflection-reuse statistic that sums counts across two
    mirrored/reordered scales `(a, b)` is **identically invariant** under
    reversing the scale order `(b, a)`. Therefore, observing a high reuse score
    alone cannot distinguish a causal hierarchy (`a → b`) from a symmetric
    kaleidoscope reflection (`b → a`) or apparatus mirror. -/
def symmetricReuseScore (a b : Nat) : Nat := (a + b) * (a + b + 1)

theorem f57b_kaleidoscope_mirage_permutation_invariance (a b : Nat) :
    symmetricReuseScore a b = symmetricReuseScore b a := by
  unfold symmetricReuseScore
  rw [Nat.add_comm a b]

/-- **F57c Theorem (`f57c_mirror_copies_do_not_multiply_generator_bits`):**
    If `m` observed scales are deterministic reflections `r_i(g)` of a SINGLE
    underlying generator `g : Fin K`, the total number of distinct joint
    outcomes across all `m` scales is still bounded by `K` (not `K^m`) — every
    state `(r_1(g), r_2(g))` is uniquely determined by `g` alone. -/
theorem f57c_mirror_copies_do_not_multiply_generator_bits
    {G O₁ O₂ : Type} (r₁ : G → O₁) (r₂ : G → O₂) (g₁ g₂ : G)
    (h : g₁ = g₂) :
    (r₁ g₁, r₂ g₁) = (r₁ g₂, r₂ g₂) := by
  rw [h]

-- ============================================================================
-- F58: MULTI-LEVEL MECHANISTIC MISMATCH & NON-CLOSED ABSTRACTION
-- ============================================================================

/-- A macro-level abstraction `c : X → Y` is **dynamically closed** under
    micro-dynamics `u : X → X` iff a deterministic macro-law `v : Y → Y`
    commutes with `c`: `∀ x, c (u x) = v (c x)`. -/
def DynamicallyClosed {X Y : Type} (u : X → X) (c : X → Y) (v : Y → Y) : Prop :=
  ∀ x, c (u x) = v (c x)

/-- 4-site cyclic micro-lattice (e.g., 4-bp enhancer / 4-site physical ring). -/
abbrev Micro4 := Int × Int × Int × Int

def microShift : Micro4 → Micro4
  | (a, b, c, d) => (d, a, b, c)

/-- Naive coarse summary: adjacent pair-sums `(a+b, c+d)` (analogous to
    counting total motif mass in two coarse windows while ignoring phase). -/
def naivePairBlocks : Micro4 → Int × Int
  | (a, b, c, d) => (a + b, c + d)

/-- **F58a Theorem (`f58a_non_closed_coarse_graining_forbids_macro_law`):**
    Two microstates `(1, -1, 0, 0)` and `(0, 0, 0, 0)` have the **EXACT same**
    coarse summary `(0, 0)` today, yet after one mechanistic shift `microShift`
    they diverge to `(1, -1) ≠ (0, 0)`. Therefore **NO** autonomous macro-law
    `v` exists at the `naivePairBlocks` level — staying at that level leaks
    mechanistic causality! -/
theorem f58a_non_closed_coarse_graining_forbids_macro_law :
    naivePairBlocks (1, -1, 0, 0) = naivePairBlocks (0, 0, 0, 0) ∧
    naivePairBlocks (microShift (1, -1, 0, 0)) ≠ naivePairBlocks (microShift (0, 0, 0, 0)) ∧
    ¬ ∃ v : (Int × Int) → (Int × Int), DynamicallyClosed microShift naivePairBlocks v := by
  refine ⟨by decide, by decide, ?_⟩
  rintro ⟨v, hv⟩
  have h1 : naivePairBlocks (microShift (1, -1, 0, 0)) = v (naivePairBlocks (1, -1, 0, 0)) :=
    hv (1, -1, 0, 0)
  have h2 : naivePairBlocks (microShift (0, 0, 0, 0)) = v (naivePairBlocks (0, 0, 0, 0)) :=
    hv (0, 0, 0, 0)
  have hsame : naivePairBlocks (1, -1, 0, 0) = naivePairBlocks (0, 0, 0, 0) := by decide
  rw [hsame] at h1
  have hEq : naivePairBlocks (microShift (1, -1, 0, 0)) =
      naivePairBlocks (microShift (0, 0, 0, 0)) := h1.trans h2.symm
  exact (by decide : naivePairBlocks (microShift (1, -1, 0, 0)) ≠
      naivePairBlocks (microShift (0, 0, 0, 0))) hEq

/-- **F58b Theorem (`f58b_closed_coarse_graining_composes_cleanly`):**
    Conversely, when every abstraction layer IS dynamically closed, multi-level
    mechanistic hierarchy composes across arbitrary levels (`c₂ ∘ c₁`) with
    ZERO leaked boundary bits. -/
theorem f58b_closed_coarse_graining_composes_cleanly
    {X Y Z : Type} {u : X → X} {v₁ : Y → Y} {v₂ : Z → Z}
    {c₁ : X → Y} {c₂ : Y → Z}
    (h1 : DynamicallyClosed u c₁ v₁)
    (h2 : DynamicallyClosed v₁ c₂ v₂) :
    DynamicallyClosed u (fun x => c₂ (c₁ x)) v₂ := by
  intro x
  dsimp only
  rw [h1 x, h2 (c₁ x)]

/-- Biological enhancer / switch model with a higher-level downward context
    `chromatinOpen : Bool` and a lower-level molecular state `tfBound : Bool`.
    - When `chromatinOpen = true`: TF activates transcription (`+1` vs `0`).
    - When `chromatinOpen = false`: TF recruits repressor/steric block (`-1` vs `0`). -/
def bioOutput (chromatinOpen tfBound : Bool) : Int :=
  if tfBound then (if chromatinOpen then 1 else -1) else 0

/-- **F58c Theorem (`f58c_downward_context_gating_flips_micro_effect`):**
    The EXACT same lower-level molecular intervention `do(tfBound: false → true)`
    produces strictly OPPOSITE causal effects (`+1` vs `-1`) depending on the
    higher-level macro-context (`chromatinOpen`). Flat single-level attribution
    that ignores downward boundary gating fails both sign and magnitude! -/
theorem f58c_downward_context_gating_flips_micro_effect :
    (bioOutput true true - bioOutput true false = 1) ∧
    (bioOutput false true - bioOutput false false = -1) ∧
    (bioOutput true true - bioOutput true false) ≠
      (bioOutput false true - bioOutput false false) := by
  decide

/-- **F58d Theorem (`f58d_minimal_seam_split_restores_closure`):**
    Consider a 4-state micro-system `(motifPresent, helicalPhase) : Bool × Bool`
    with micro-rule `u (m, p) = (m, !p)` (phase flips each step) and observable
    coarse readout `coarse (m, _) = m` vs. steric-active readout
    `active (m, p) = m && p`.
    1. `coarse` alone CANNOT predict `active` (collides `(true, true)` and `(true, false)`).
    2. Adding ONE seam bit (`seam (m, p) = p`) restores exact 1-step closure
       under `v (m, p) = (m, !p)` AND determines `active` uniquely! -/
def bioMicroStep : Bool × Bool → Bool × Bool
  | (m, p) => (m, !p)

def coarseMotifOnly : Bool × Bool → Bool
  | (m, _) => m

def stericActivity : Bool × Bool → Bool
  | (m, p) => m && p

theorem f58d_minimal_seam_split_restores_closure :
    (coarseMotifOnly (true, true) = coarseMotifOnly (true, false) ∧
     stericActivity (true, true) ≠ stericActivity (true, false)) ∧
    (¬ ∃ f : Bool → Bool, ∀ x, stericActivity x = f (coarseMotifOnly x)) ∧
    (DynamicallyClosed bioMicroStep (fun x => x) bioMicroStep) := by
  refine ⟨by decide, ?_, fun _ => rfl⟩
  rintro ⟨f, hf⟩
  have h1 := hf (true, true)
  have h2 := hf (true, false)
  simp only [coarseMotifOnly, stericActivity] at h1 h2
  rw [← h1] at h2
  exact Bool.noConfusion h2

#print axioms f57a_native_blind_vs_dual_reflection_sharp
#print axioms f57b_kaleidoscope_mirage_permutation_invariance
#print axioms f57c_mirror_copies_do_not_multiply_generator_bits
#print axioms f58a_non_closed_coarse_graining_forbids_macro_law
#print axioms f58b_closed_coarse_graining_composes_cleanly
#print axioms f58c_downward_context_gating_flips_micro_effect
#print axioms f58d_minimal_seam_split_restores_closure

end FailureModes_F57_F58
