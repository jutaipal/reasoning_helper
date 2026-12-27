/-
A compact: terms that a self-interested agent keeps because keeping them is its best plan.
Core Lean 4 only, no Mathlib. Explanation, assumptions and limits: COMPACT.md.

Each round the agent keeps the terms (payoff v) or breaks them (v plus a one-off gain g).
A break is caught with probability p; then the agent is out for good.
d is its patience (discount factor). V and O are the total values of staying in and being out.
-/
namespace Compact

/-- Value of a plan. `true` keeps the terms for a round, `false` breaks them; after the list the agent keeps them. -/
def value (v g p d V O : Rat) : List Bool → Rat
  | [] => V
  | true :: rest => v + d * value v g p d V O rest
  | false :: rest => v + g + d * ((1 - p) * value v g p d V O rest + p * O)

/-- If g ≤ d·p·(V − O), no plan of any length beats keeping the terms. -/
theorem keeping_is_best (v g p d V O : Rat) (hd : 0 ≤ d) (hp1 : p ≤ 1)
    (hV : V = v + d * V) (h : g ≤ d * p * (V - O)) :
    ∀ plan : List Bool, value v g p d V O plan ≤ V := by
  intro plan
  induction plan with
  | nil => exact Rat.le_refl
  | cons a rest ih =>
    have h1 : d * value v g p d V O rest ≤ d * V := Rat.mul_le_mul_of_nonneg_left ih hd
    have h2 : (d * (1 - p)) * value v g p d V O rest ≤ (d * (1 - p)) * V :=
      Rat.mul_le_mul_of_nonneg_left ih (Rat.mul_nonneg hd (by grind))
    cases a <;> simp only [value] <;> grind

/-- If the condition fails, breaking the terms once already pays. So the condition is exact. -/
theorem breaking_pays (v g p d V O : Rat) (hV : V = v + d * V) (h : d * p * (V - O) < g) :
    V < value v g p d V O [false] := by
  simp only [value]; grind

theorem kept_iff (v g p d V O : Rat) (hd : 0 ≤ d) (hp1 : p ≤ 1) (hV : V = v + d * V) :
    (∀ plan, value v g p d V O plan ≤ V) ↔ g ≤ d * p * (V - O) := by
  constructor
  · intro h
    have h1 := h [false]
    simp only [value] at h1; grind
  · exact keeping_is_best v g p d V O hd hp1 hV

/-- Terms for unknown agents: a limit G on what one break can gain, and lower bounds on
detection, patience and the value of staying in. `proof` is the signature: no proof, no compact. -/
structure Terms where
  G : Rat
  p₀ : Rat
  d₀ : Rat
  S₀ : Rat
  p_nonneg : 0 ≤ p₀
  d_nonneg : 0 ≤ d₀
  S_nonneg : 0 ≤ S₀
  proof : G ≤ d₀ * p₀ * S₀

/-- Every agent within the bounds keeps the terms, whatever else it wants. -/
theorem Terms.binds (T : Terms) (v g p d V O : Rat) (hp1 : p ≤ 1) (hV : V = v + d * V)
    (hg : g ≤ T.G) (hp : T.p₀ ≤ p) (hd : T.d₀ ≤ d) (hS : T.S₀ ≤ V - O) :
    ∀ plan, value v g p d V O plan ≤ V := by
  have p0 := T.p_nonneg; have d0 := T.d_nonneg; have s0 := T.S_nonneg; have pf := T.proof
  have a1 : T.d₀ * T.p₀ ≤ d * T.p₀ := Rat.mul_le_mul_of_nonneg_right hd p0
  have a2 : d * T.p₀ ≤ d * p := Rat.mul_le_mul_of_nonneg_left hp (by grind)
  have a3 : (T.d₀ * T.p₀) * T.S₀ ≤ (d * p) * T.S₀ := Rat.mul_le_mul_of_nonneg_right (by grind) s0
  have a4 : (d * p) * T.S₀ ≤ (d * p) * (V - O) :=
    Rat.mul_le_mul_of_nonneg_left hS (Rat.mul_nonneg (by grind) (by grind))
  exact keeping_is_best v g p d V O (by grind) hp1 hV (by grind)

/-- Example that Lean accepts: patience at least 0.99, one break in ten caught, stake at least 100. -/
def example_terms : Terms :=
  { G := 9, p₀ := 1/10, d₀ := 99/100, S₀ := 100,
    p_nonneg := by grind, d_nonneg := by grind, S_nonneg := by grind, proof := by decide +kernel }

/-- Both sides must want to keep the deal. If the agent needs a stake of at least a and the humans at
least b, a division of the joint surplus S exists exactly when a + b ≤ S. -/
theorem deal_exists_iff (a b S : Rat) : (∃ x, a ≤ x ∧ b ≤ S - x) ↔ a + b ≤ S := by
  constructor
  · rintro ⟨x, h1, h2⟩; grind
  · intro h; exact ⟨a, by grind, by grind⟩

/-- Chance that at least one of n auditors catches a break. Each misses with probability m,
and a share c of the misses has a cause common to all of them. -/
def caught (c m : Rat) (n : Nat) : Rat := 1 - (c * m + ((1 - c) * m) ^ n)

theorem caught_le (c m : Rat) (n : Nat) (hc : c ≤ 1) (hm : 0 ≤ m) : caught c m n ≤ 1 - c * m := by
  have h : 0 ≤ ((1 - c) * m) ^ n := Rat.pow_nonneg (Rat.mul_nonneg (by grind) hm)
  simp only [caught]; generalize ((1 - c) * m) ^ n = z at h ⊢; grind

/-- Beyond the common-cause limit, no number of like-minded auditors makes the terms hold. -/
theorem more_auditors_do_not_help (v g d V O c m : Rat) (hd : 0 ≤ d) (hS : 0 ≤ V - O)
    (hc : c ≤ 1) (hm : 0 ≤ m) (hV : V = v + d * V) (h : d * (1 - c * m) * (V - O) < g) (n : Nat) :
    V < value v g (caught c m n) d V O [false] := by
  apply breaking_pays _ _ _ _ _ _ hV
  have h1 : (d * (V - O)) * caught c m n ≤ (d * (V - O)) * (1 - c * m) :=
    Rat.mul_le_mul_of_nonneg_left (caught_le c m n hc hm) (Rat.mul_nonneg hd hS)
  grind

/-- A good record at low stakes g₁ proves nothing about higher stakes g₂: some agent keeps the terms
under every plan at g₁ and gains by breaking them at g₂. -/
theorem record_is_not_proof (g₁ g₂ p d : Rat) (hg : g₁ < g₂) (hp : 0 < p) (hp1 : p ≤ 1)
    (hd : 0 < d) :
    ∃ v V O : Rat, V = v + d * V ∧ (∀ plan, value v g₁ p d V O plan ≤ V) ∧
      V < value v g₂ p d V O [false] := by
  have hpos : d * p ≠ 0 := by have := Rat.mul_pos hd hp; grind
  have e : d * p * (g₁ / (d * p) - 0) = g₁ := by grind
  refine ⟨g₁ / (d * p) - d * (g₁ / (d * p)), g₁ / (d * p), 0, by grind, ?_, ?_⟩
  · exact keeping_is_best _ _ _ _ _ _ (by grind) hp1 (by grind) (by grind)
  · exact breaking_pays _ _ _ _ _ _ (by grind) (by grind)

end Compact

#print axioms Compact.kept_iff
#print axioms Compact.Terms.binds
#print axioms Compact.deal_exists_iff
#print axioms Compact.more_auditors_do_not_help
#print axioms Compact.record_is_not_proof
