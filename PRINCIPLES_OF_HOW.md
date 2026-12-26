# Theoretically Sound Principles of "How" (and What Must Remain in the Fog)

Command by intent (*Auftragstaktik*) withholds specific methods so a stronger future executor can use better tools and local information. That does **not** mean nothing can be said about *how*. It means only **mathematical, information-theoretic, and statistical invariants** belong in instructions—and everything else must stay in the fog.

This document separates:
1. **Invariants of "how"** that follow from information theory, convex/concave geometry, and statistical identifiability (valid across architectures and instruments, subject to their stated assumptions).
2. **Design choices that sit in the fog** and are explicitly released to future executors.

See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) for the Lean 4–verified proofs (`OptimalActiveLearning.lean`) and [FAILURE_MODES.md](FAILURE_MODES.md) for the corresponding failure modes.

---

## Part 1: Theoretically sound invariants of "how"

| # | Principle | Mathematical / epistemic basis | Status & boundary where it stops |
|---|---|---|---|
| **H1** | **Preserve information before compressing** | Data Processing Inequality: $I(f(X); Y) \le I(X; Y)$. Lossy compression into human verbal concepts ($C < S$) irreversibly destroys predictive distinctions (`concept_compression_loses_distinctions`, `no_exact_predictor_from_lossy_concepts`). | *Proven.* Compression is still needed for sample efficiency and generalisation, but must be learned *for prediction* rather than imposed up front as a low-bit concept bottleneck. |
| **H2** | **Allocate budget to orthogonal / residual directions** | Under any strictly concave information gain $I(w)$, equal/balanced allocation strictly dominates unequal "wedges" across both cycles and orthogonal features (`wedge_never_optimal_any_concave_I`). Over-verifying one already-known direction loses to measuring an orthogonal residual. | *Proven under strict concavity.* Fails if information gain is sharply convex / thresholded (phase transition), in which case budget must concentrate above the threshold rather than into narrow wedges. |
| **H3** | **Use simultaneous randomised excitation when $k < X$** | One-factor-at-a-time (OFAT) probes around a baseline are blind to interactions (`ofat_blind_to_interaction`) and cannot rule out unprobed coordinates in fewer than $X$ probes (`ofat_coordinate_scan_fails_below_X`), whereas randomised simultaneous perturbations expose active subspaces and interactions in parallel. | *Proven for sparse/compressible $k < X$.* Offers no savings when $k = X$ (`incompressible_boundary`) or in an unstructured needle-in-a-haystack with zero Stage-1 signal. |
| **H4** | **Integrate priors softly; never hard-lock an overrideable hypothesis** | Conditioning on true prior information cannot increase conditional entropy: $H(Y \mid X, \text{Prior}) \le H(Y \mid X)$. Damage comes from *rigid* injection that excludes the true mechanism from the hypothesis class or prevents data from overriding a misspecified prior. | *Proven (Shannon entropy).* Hard constraints are justified only for genuine physical/ethical invariants (conservation laws, biosafety, human-subjects governance), never for provisional biological heuristics. |
| **H5** | **Gate structural edits on independent evidence and keep them reversible** | In non-convex or multi-scale landscapes, local updates can get trapped in strict local minima while strong features mask weak ones (reachability traps). Separating *evidence gathering* from *allowing a feature to alter predictions*, evaluating edits on independent data, and using reversible or anchor-preserving expansion avoids both premature lock-in and catastrophic forgetting. | *Demonstrated on formal traps and empirical pilots; general optimal rewrite policy remains open.* |
| **H6** | **Treat strategy as regime-conditional on cost and capability ratios** | Under discrete cycles of cost $\alpha$ and parallel unit cost $\beta$, optimal width solves $(w^*+1)\ln(w^*+1)-w^*=\alpha/\beta$. The "wide batch" form is a *consequence of $\alpha/\beta \gg 1$*, not a permanent dogma. | *Derived under discrete synchronous batching.* **Capability-shift trigger:** if future tools make $\alpha \to 0$ (continuous closed-loop labs) or allow compute/simulation to substitute for wet-lab cycles, re-solve the budget law rather than obeying an obsolete batch width. |
| **H7** | **Enforce anti-leakage, matched nulls, utility floors, and pre-commitment** | Adaptive selection on the same data manufactures signal (F16, F35); dependent splits inflate generalisation (F08, F17, F25); a noisy assay ceiling makes "as good as experiment" trivially easy without a decision-utility floor (F42). | *Established statistical invariants.* Independent of model class or instrument; binding on every executor regardless of capability. |

---

## Part 2: What must remain in the fog (released degrees of freedom)

Attempting to prescribe any of the items below substitutes a weaker current model for a stronger future executor and discards local execution-time information. **Leave these in the fog:**

- **Model family and architecture:** CNNs, transformers, state-space models, graph networks, Hasse lattices, wake–sleep schemes, symbolic/hybrid learners, or future paradigms not yet invented.
- **Optimisation and search mechanics:** Loss functions, learning-rate schedules, discrete graph-rewrite heuristics, ranking heuristics (beyond their proved information bounds), and regularisation details.
- **Assay physics and laboratory instantiation:** Specific instruments, chemistries, sequencing modalities, library sizes, and cohort sizes (all belong in replaceable *Low what* sections).
- **Fixed problem decompositions / ontologies:** Specific layer cuts (such as biological ladders `L1`–`L7`) or state-variable vocabularies when a future executor demonstrates a superior decomposition prospectively on provenance-clean held-out splits (F43).

---

## Part 3: Capability-shift rule for future executors

When a future tool encounters a strategy or directive written under older assumptions:
1. **Check the assumption, not just the instruction.** Identify which cost ratio ($\alpha/\beta$), measurement limit (e.g., destructive readout), or identifiability constraint motivated the current rule.
2. **If a new capability collapses that constraint**, do not execute obsolete scaffolding out of compliance—re-derive a better task from the inherited *Why* and verify it against the same **H7** invariants (provenance-clean splits, matched null, pre-commitment, reproducibility ceiling + utility floor, and coverage reporting).
3. **Record the override** alongside the original expectation so the campaign preserves calibration over time.
