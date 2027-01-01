/- F45d–j. Task sufficiency of a representation and of the decision made from it.
   Pure Lean 4. No distribution, independence, continuity or coordinate assumptions.
   The intervention family and the target distinctions are hypotheses. -/
namespace FailureModesF45

variable {X A B C Y : Type}

/-- The target is constant on each fibre of the observation map. -/
def Sufficient (t : X → Y) (obs : X → A) : Prop :=
  ∀ x y, obs x = obs y → t x = t y

/-- Exact task recovery from an arbitrary vector, graph or scalar. A default is
needed only for observations outside the range. -/
theorem f45_factor (t : X → Y) (obs : X → A) (fallback : Y) :
    Sufficient t obs ↔ ∃ decode : A → Y, ∀ x, decode (obs x) = t x := by
  classical
  constructor
  · intro h
    refine ⟨fun a => if p : ∃ x, obs x = a then t (Classical.choose p) else fallback, ?_⟩
    intro x
    have p : ∃ y, obs y = obs x := ⟨x, rfl⟩
    exact (dif_pos p).trans (h _ _ (Classical.choose_spec p))
  · rintro ⟨d, hd⟩ x y e
    exact (hd x).symm.trans ((congrArg d e).trans (hd y))

/-- A deterministic downstream transformation cannot split a collision. -/
theorem f45_no_recovery (obs : X → A) (f : A → B) (t : X → Y)
    {x y : X} (e : obs x = obs y) (h : t x ≠ t y) :
    ¬ Sufficient t (fun z => f (obs z)) := by
  intro s
  exact h (s x y (congrArg f e))

/-- Localise a missed target distinction to the earliest equality. All side
information available at each stage must be included in that stage's value. -/
theorem f45_first_loss (obs : X → A) (rep : A → B) (judge : B → C)
    (x y : X) (miss : judge (rep (obs x)) = judge (rep (obs y))) :
    obs x = obs y ∨
    (obs x ≠ obs y ∧ rep (obs x) = rep (obs y)) ∨
    (obs x ≠ obs y ∧ rep (obs x) ≠ rep (obs y) ∧
      judge (rep (obs x)) = judge (rep (obs y))) := by
  by_cases h : obs x = obs y
  · exact Or.inl h
  by_cases e : rep (obs x) = rep (obs y)
  · exact Or.inr (Or.inl ⟨h, e⟩)
  · exact Or.inr (Or.inr ⟨h, e, miss⟩)

/-- A lossless pair representation with equality of the whole count and
the multiset of parts, but opposite order. -/
theorem f45_order :
    let x := ((0, 1) : Nat × Nat)
    let y := ((1, 0) : Nat × Nat)
    let count := fun z : Nat × Nat => z.1 + z.2
    id x ≠ id y ∧ count (id x) = count (id y) ∧
      x.swap = y ∧ x.1 ≠ y.1 := by decide

/-- One changed coordinate has mean squared error 1/n. At tolerance 1/k
the global test accepts whenever k ≤ n (cross-multiplied), while the
unit local error is strictly too large. The full vector is available. -/
theorem f45_dilution (n k : Nat) (hk : 1 < k) (hn : k ≤ n) :
    1 * k ≤ 1 * n ∧ ¬ (1 * k ≤ 1 * 1) := by omega

/-- A veto for every covered contrast is sufficient only on the chosen
relation. Each test may see a different witness to the difference. -/
theorem f45_coverage {I : Type} (critical : X → X → Prop)
    (sees : I → X → X → Prop) (pass : X → X → Prop)
    (cover : ∀ x y, critical x y → ∃ i, sees i x y)
    (veto : ∀ i x y, sees i x y → ¬ pass x y) :
    ∀ x y, pass x y → ¬ critical x y := by
  intro x y ok bad
  obtain ⟨i, hi⟩ := cover x y bad
  exact veto i x y hi ok

/-- Checked single edits can miss a joint change. -/
theorem f45_singletons_incomplete :
    let f := fun x y : Bool => xor x y
    f false false ≠ f true false ∧ f false false ≠ f false true ∧
      f false false = f true true := by decide

end FailureModesF45

#print axioms FailureModesF45.f45_factor
#print axioms FailureModesF45.f45_no_recovery
#print axioms FailureModesF45.f45_first_loss
#print axioms FailureModesF45.f45_order
#print axioms FailureModesF45.f45_dilution
#print axioms FailureModesF45.f45_coverage
#print axioms FailureModesF45.f45_singletons_incomplete
