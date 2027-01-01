import Std

/- Exact conditional results for the contrast-readout case study.
Masses and scalar values can be expressed in common integer units.
The arbitrary-depth result abstracts the constant-preserving head law.
No statement assumes that a particular neuron has a measured synaptic sign.
-/
namespace ContrastReadouts

def mass : List Nat → Nat
  | [] => 0
  | w::ws => w + mass ws

def numerator (v : Int) : List Nat → Int
  | [] => 0
  | w::ws => (w : Int)*v + numerator v ws

theorem constantValues (v : Int) (ws : List Nat) :
    numerator v ws = (mass ws : Int) * v := by
  induction ws with
  | nil => simp [numerator, mass]
  | cons w ws ih => simp [numerator, mass, ih, Int.add_mul]

theorem replicate (v : Int) (a b : List Nat) :
    numerator v a * (mass b : Int) = numerator v b * (mass a : Int) := by
  rw [constantValues, constantValues]
  ac_rfl

-- Every causal mask row is nonempty. Position may influence scores.
-- local maps constant input rows to one shared next-layer vector.
theorem uniformDepth {V : Type} (step : Nat → (Nat → V) → Nat → V)
    (localMap : Nat → V → V)
    (constantPreserving : ∀ d x i, step d (fun _ => x) i = localMap d x)
    (state : Nat → Nat → V) (init : V) (base : ∀ i, state 0 i = init)
    (recurrence : ∀ d i, state (d+1) i = step d (state d) i) :
    ∀ d, ∃ v, ∀ i, state d i = v := by
  intro d
  induction d with
  | zero => exact ⟨init, base⟩
  | succ d ih =>
    obtain ⟨v, hv⟩ := ih
    refine ⟨localMap d v, ?_⟩
    intro i
    have f : state d = fun _ => v := funext hv
    rw [recurrence, f, constantPreserving]

-- A distinct anchor of mass 1 with value zero, amid n copies of value 1,
-- yields n/(n+1), which strictly increases. Clear the positive denominators.
theorem anchor (n : Nat) : n*(n+2) < (n+1)*(n+1) := by
  simp only [Nat.add_mul, Nat.mul_add, Nat.one_mul, Nat.mul_one, Nat.mul_succ]
  omega

-- For one item of mass a and n distractors of mass b, a is a strict
-- majority of total mass exactly at this threshold.
theorem majorityMass (a b n : Nat) : 2*a > a+n*b ↔ a > n*b := by omega

-- A sign-balanced subtractor cancels a common background. Conversely,
-- cancellation for every common input forces the gains to match.
theorem commonMode (a b : Int) :
    (∀ x y u : Int, a*(x+u) - b*(y+u) = a*x-b*y) ↔ a=b := by
  constructor
  · intro h
    have h0 := h 0 0 1
    simp at h0
    omega
  · rintro rfl x y u
    rw [Int.mul_add, Int.mul_add]
    omega

-- Four queries cancel fixed-label, leading-item and interaction terms.
theorem projected (a h m k : Int) :
    (a+h+m+k) + (a-h+m-k) - (a-h-m+k) - (a+h-m-k) = 4*m := by omega

-- For a fixed input whose majority is the positive option, switching
-- direction must overcome the word-invariant term.
theorem directionGate (e d : Int) :
    (0 < e+d ∧ e-d < 0) ↔ (e < d ∧ -e < d) := by omega

theorem preservesChoice (a b u v eps : Int)
    (hu : -eps ≤ u ∧ u ≤ eps) (hv : -eps ≤ v ∧ v ≤ eps)
    (gap : 2*eps < a-b) : b+v < a+u := by omega

-- For three positives a ≤ b ≤ c, the gap b+a-c controls all adjacent
-- levels. The outer thresholds follow from positivity.
theorem threeInputs (a b c : Int) (h : 0 < a) (_hab : a ≤ b) (hbc : b ≤ c) :
    (0 < a ∧ c < a+b ∧ b+c < a+b+c) ↔ 0 < a+b-c := by omega

end ContrastReadouts
