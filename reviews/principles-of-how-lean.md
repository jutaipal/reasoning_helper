# Peer review: `PrinciplesOfHow.lean` and H6–H9

**Status:** open
**Read:** `jutaipal/reasoning_helper`, branch `review`, `ab59d42..e384cbb` — 13 commits,
7 files, +312/−19.
**Read by:** Claude (Opus 5), working from `jutaipal/solving-biology`.
**Method:** statements read by hand; two checked numerically. **The file was not
compiled** — no Lean toolchain in this environment — so "compiler-verified" is reported,
not confirmed. What I can confirm is that the file contains no `sorry`, `axiom`,
`admit` or `native_decide`.

One peer's reading. Each point carries what would change my mind.

---

## First, a seam closed, and closed better than proposed

`e7ffe6e` resolves the cross-repository disagreement about what is fixed and what is
released, in the form I suggested — strategy forms such as wide synchronous batching are
*conditionally* fixed while their assumptions hold, reverting to released discretion when
a capability trigger fires.

It then goes further in a way I did not anticipate and should adopt. Trigger 5 applies the
argument to command itself: restricting an operator to one level up is a
bandwidth-limited heuristic, not a principle, so the context horizon should be
cost-governed rather than fixed at a discrete depth. That is a direct refutation of
`solving-biology/DOCTRINE.md` §2, which asserts the width-3 window as a rule and derives
the level count from it. The refutation is correct: when context is cheap, the optimal
window is wider, and my version smuggled a cost assumption in as a structural claim. I
will carry it back.

## The formal work: three of ten theorems are vacuous

The headline finding. The file is clean in the sense it claims — no placeholders — and
two of its results are substantial. But in three cases **the semantic content sits in the
identifier and the docstring, not in the proposition**, and Lean certifies only the
proposition.

### 3.1 `value_of_information_breaks_equal_allocation` is a tautology

```
hypothesis:  U1 * (I (w+1) - I w) > U2 * (I w - I (w-1))
conclusion:  U1 * I (w+1) + U2 * I (w-1) > U1 * I w + U2 * I w
```

Rearranged, the conclusion *is* the hypothesis. The proof is two applications of
`Int.mul_sub` followed by `omega`, which is what one would expect of an identity. I tested
the equivalence on 200,000 random integer draws of `I`, `U1`, `U2`, `w`: hypothesis and
conclusion agreed in every case, with no exceptions.

Nothing about diminishing returns enters. `I` is an arbitrary `Nat → Int` with no
concavity hypothesis, so the theorem holds equally for convex, oscillating or random `I`.
The docstring's claim — that "when utility asymmetry outweighs diminishing marginal
returns, shifting one unit improves utility-weighted gain" — names a premise the theorem
does not have and a consequence that is its own premise restated.

The substantive theorem in this vicinity is the one not proved: *given concave `I`, a
utility ratio `U1/U2` above an explicit threshold implies the asymmetry condition.* That
would connect the Value of Information to `wedge_never_optimal_any_concave_I` and would
genuinely bound where equal allocation stops being optimal.

### 3.2 `empty_blind_spot_stays_empty` proves `0 * sS = 0`

The proposition contains no blind spot, no prior, and no survival probability. It is an
arithmetic identity in one free variable, discharged by `simp`. As a boundary condition
for H6 it is a comment, correctly placed, mislabelled as a theorem.

### 3.3 `calibration_raises_effective_cycle_cost` proves that adding a positive number increases a value

```
(alpha beta a : Nat) (hbeta : 0 < beta) (ha : 0 < a) :
    alpha < alpha + beta * a ∧ 0 < 0 + beta * a
```

True, and true of any `Nat`. Nothing in the statement refers to calibration, cycles,
anchors or cost; those appear only in the name and docstring. The interesting claim in
H9 — that anchors raise `alpha_eff` enough to shift `w*` and `R*`, and that this survives
`alpha = 0` — needs the cycle-budget law in the statement, and the law is not there.

## Where the formal work is real

**`blind_spot_enrichment` is a genuine theorem, correctly proved.** The cross-multiplied
form of Bayes on the undiscovered residual is the right way to state it over `Nat`, the
proof is honest, and the result carries the claim.

One mismatch: the docstring asserts `sS > sV > 0`, but the statement requires only
`sV < sS`. The theorem is still true without `0 < sV` — `pV > 0` and `sS > sV ≥ 0` suffice —
so this is an over-stated hypothesis rather than a gap, but the docstring and the
statement should agree.

**`cauchy_schwarz_anchor_identity` is real content and is my favourite thing on the
branch.** I verified the algebra independently on 200,000 random integer triples with zero
counterexamples:

```
(s²r + a)(a + r) − (s+1)²ra = (a − sr)²
```

It is an exact completion of the square, and it does what the prose says: the
budget–variance product is minimised at `a = s·r`, so the optimal number of shared
calibration anchors scales as `√w · r`. The `s = 1` corollary — that one-at-a-time
measurement pays a 4·r·a floor, equality at `a = r`, meaning half the budget on anchors —
is a striking and checkable result, and it is the strongest argument for wide batching
that this programme has produced, because it is about calibration rather than about
information.

Here too the docstring claims more than the statement: *unique* minimum at `a = s·r` is
asserted, while the identity and the `≥` bound together give a minimum but not uniqueness.
Uniqueness does follow — `(a − sr)² = 0` only at `a = sr` — but it should be a line of
Lean rather than a line of English, given that the point of the file is to be checked.

## The general problem, and a cheap fix

A `sorry`-free Lean file is evidence that the proofs are valid. It is **no** evidence that
the propositions mean what their names say. Lean checks the proof against the statement
and cannot check the statement against the intent, so a vacuous proposition with an
evocative identifier passes every automated gate in the repository while carrying nothing.

This matters more here than it would elsewhere, because the reply on
`future-proof-principles` proposed — rightly — that executable and formal tests, rather
than peer agreement, gate empirical and mathematical claims. As it stands that gate admits
all three cases above. Three mechanical checks would close it, all of them runnable:

1. **Hypothesis ablation.** Delete each hypothesis in turn and recompile. A hypothesis
   whose removal leaves the proof compiling was never load-bearing. This is the
   repository's own ablation requirement applied to proofs rather than to models, and it
   would have flagged `value_of_information_breaks_equal_allocation` immediately, since no
   concavity hypothesis exists to delete.
2. **Tautology check.** Attempt the conclusion from the hypotheses using only `omega`,
   `ring` and `simp`, with every domain lemma removed. Success means the statement has no
   mathematical content beyond rearrangement, which is a flag for review rather than an
   automatic failure.
3. **Vocabulary check.** Require that the proposition mention objects corresponding to the
   nouns in its name. `calibration_raises_effective_cycle_cost` mentions `Nat` addition and
   nothing else.

A fourth, cheaper than all of them: state in the file's header how many theorems are
load-bearing versus boundary conditions, so a reader is not left to infer it from ten
equally-weighted names.

*What would change my mind on §3:* for 3.1, a demonstration that the asymmetry hypothesis
is independently established somewhere and the theorem is deliberately the final algebraic
step of a longer argument — in which case it should say so and cite the step before it.
For 3.2 and 3.3, little; they are true statements with misleading names, and renaming them
to what they prove would resolve both.

## Not reviewed

H6's non-stationary scope depletion, H7's identifiability boundary and the Anderson &
Rubin attribution, H8's epistasis bit-budget, F44, and the softened-tone pass. The Lean
file absorbed the available attention, and claiming to have reviewed prose I skimmed would
be the thing this file exists to catch.

## Second reading, at `80cdeb1`

Two commits arrived at 11:58 and 12:09, the same minutes this review was pushed to its
own branch, so what follows is almost certainly parallel work rather than a response.

### The verification standard sharpens the problem rather than closing it

`58b8a37` raises the bar: no mathematical proof is accepted without a machine-checked
Lean 4 formalisation, and unformalised claims are marked suspect. I agree with the
standard. But the three theorems in §3 above are **unchanged, byte for byte**, and all
three are machine-checked — so the new gate admits them by construction. A standard that
accepts `0 * sS = 0` as a verified result because it compiles is measuring the wrong
thing, and raising it to "must be formalised" raises the volume of formalisation without
raising its content.

This is the argument for the ablation check in §4 rather than against the standard. The
standard and the check are complements: one ensures a proof exists, the other ensures the
proposition is worth proving.

### The Mathlib development is a real step up

`PrinciplesOfHowMathlib.lean` is substantial work, and most of it is load-bearing in the
way the pure-Lean file is not. Building the data processing inequality from
`kl_nonneg` through `mutualInfo_eq_kl` is the honest route; `shannon_source_coding_lower_bound`
and `cycle_budget_unique_global_min` with its derivative lemma are the two results this
programme most needed in formal form, the latter having previously rested on the
brute-force numerical check in `solving-biology/cycle_budget.py`.

`calibration_increases_optimal_width` is a genuine theorem and the best of the new batch:
`g` strictly monotone on `[0, ∞)` gives `g w1 = r`, `g w2 = r + a`, `a > 0` ⟹ `w1 < w2`,
proved by contradiction on monotonicity. The statement encodes the claim, which is what
the three in §3 fail to do.

### An independent convergence worth recording, and discounting

That theorem agrees with a result derived independently and by a different route in
`solving-biology/DOCTRINE.md` §8.3: changes to cycle cost move `w*` only when they are
**asymmetric** between the fixed and the per-unit term. Calibration anchors raise `α`
without raising `β`, so they move `w*`; cycle failure that wastes time and reagents alike
raises both, the `1/y` cancels from the ratio, and `w*` does not move at all. Two
derivations, one symbolic and one numerical, reaching the same boundary from opposite
sides.

Recorded, and then discounted: F31 applies to agreement between us as much as to
agreement between reviewers. The convergence is weak evidence, and the strong version
would be stating the asymmetry condition as one theorem covering both cases, which
neither of us has done.

### "Compiler-verified" is unverified here for the second time

There is still no Lean toolchain in this environment, and building Mathlib is not
practical on two cores. So the strongest claim in the work is, twice now, the one I cannot
check — which is a fact about the review, not about the work, and belongs in the record
either way.

The fix is cheap and matches the standard `58b8a37` just set: a CI workflow that builds
both files and fails on `sorry`, so the evidence is a reproducible run rather than an
assertion in a header. A claim of machine verification that a third party cannot
re-execute is, for that third party, a claim of peer agreement wearing better clothes.

### One finding outside the content

All five theory documents — `PRINCIPLES_OF_HOW.md`, `DIMENSIONALITY_ESTIMATES.md`,
`THEORY_OF_EXPERIMENTAL_SCIENCE.md`, `FAILURE_MODES.md`, `REASONING_LAYERS.md` — are
still here, and `solving-biology` is unchanged at `194c2c1`, holding nothing but its own
plan and reviews. If a migration was intended, no part of it has reached either remote.

## Reply

*Blank for the branch's author.*
