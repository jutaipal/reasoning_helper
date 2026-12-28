/-!
# Compiler-Verified Lean 4 Proofs — F43: Capability-Horizon Misclassification

Pure Lean 4 (Lean 4.37.1), zero external dependencies, zero `sorry`, standard axioms only.

Formalizes both halves of **F43 (Capability-horizon misclassification / Temporal Bitter Lesson)**:
  1. `f43_information_wall_immune_to_infinite_capability`:
     No future model or solver — even an unbounded/arbitrary function over the observational
     data — can separate two observationally equivalent mechanisms without new interventional
     data. Waiting for stronger models on an *Information / Identifiability Wall* strictly fails.
  2. `f43_terrain_investment_strictly_dominates_brittle_crutch`:
     When a capability wall will be dissolved by a stronger future solver (`cFuture < cCrutch`),
     investing today's fixed budget `B` into model-invariant assets (interventional data, locked
     evaluators, clean splits) strictly dominates spending `B` on a temporary solver crutch
     whose value depreciates once the stronger model arrives.
-/

namespace FailureModesF43

/-- **F43a (Information Walls Cannot Be Broken by Stronger Future Models):**
    If two distinct mechanisms `h1 ≠ h2` produce identical outcomes on every observational
    input (`∀ x, isObs x → h1 x = h2 x`), then EVERY purely observational solver
    `futureSolver : (X → Bool) → Bool` (regardless of future compute, scale, or reasoning
    power) outputs the exact same answer on `h1` and `h2`. Only an interventional query `q`
    with `h1 q ≠ h2 q` can separate them. -/
theorem f43_information_wall_immune_to_infinite_capability
    {X : Type} (isObs : X → Prop) (h1 h2 : X → Bool) (q : X)
    (hObsEq : ∀ x, isObs x → h1 x = h2 x)
    (hIntvDiff : h1 q ≠ h2 q)
    (futureSolver : (X → Bool) → Bool)
    (hObsOnly : ∀ f g, (∀ x, isObs x → f x = g x) → futureSolver f = futureSolver g) :
    futureSolver h1 = futureSolver h2 ∧ ¬ isObs q := by
  refine ⟨hObsOnly h1 h2 hObsEq, ?_⟩
  intro hqObs
  exact hIntvDiff (hObsEq q hqObs)

/-- Two allocation strategies before a capability jump:
    - `postHorizonError_crutch`: today's effort went into a brittle temporary solver workaround
      (leaving the persistent data/evaluator gap `dataGap > 0` unresolved, while the stronger
      future solver still pays `cFuture` once it discards the crutch).
    - `postHorizonError_terrain`: today's effort went into model-invariant terrain (clean
      interventional data + locked evaluators, closing `dataGap` to `0`), and the stronger
      future solver achieves `cFuture` directly on that clean terrain. -/
def postHorizonError_crutch (cFuture dataGap : Nat) : Nat := cFuture + dataGap
def postHorizonError_terrain (cFuture : Nat) : Nat := cFuture

/-- **F43b (Preparing Model-Invariant Terrain Strictly Dominates Building Brittle Crutches):**
    Whenever an unresolved information/data/evaluator gap `dataGap > 0` exists alongside a
    temporary capability wall that stronger future models will cross (`cFuture < cCrutch`),
    allocating today's budget to model-invariant terrain strictly lowers post-horizon error
    (`postHorizonError_terrain < postHorizonError_crutch`) AND strictly beats keeping the
    brittle crutch (`cFuture < cCrutch + dataGap`). -/
theorem f43_terrain_investment_strictly_dominates_brittle_crutch
    (cFuture cCrutch dataGap : Nat)
    (hJump : cFuture < cCrutch)
    (hDataGap : 0 < dataGap) :
    postHorizonError_terrain cFuture < postHorizonError_crutch cFuture dataGap ∧
    postHorizonError_terrain cFuture < cCrutch + dataGap := by
  unfold postHorizonError_terrain postHorizonError_crutch
  constructor <;> omega

end FailureModesF43

#print axioms FailureModesF43.f43_information_wall_immune_to_infinite_capability
#print axioms FailureModesF43.f43_terrain_investment_strictly_dominates_brittle_crutch
