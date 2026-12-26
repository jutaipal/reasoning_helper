# Theoretically Sound Principles of "How" (Practice Stays in the Fog)

Command by intent (*Auftragstaktik*) withholds method so a stronger future executor can use better tools and local information. Only **mathematical and information-theoretic theorems** belong in instructions about *how*; **all practice stays in the fog**.

This document separates:
1. **Theoretical invariants of "how"** — theorems from information theory, convex/concave geometry, and experimental design, each stated with the exact assumptions under which it holds.
2. **Practice (left in the fog)** — every algorithmic, architectural, training, and laboratory instantiation, explicitly released to future executors.

See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) for the Lean 4–verified proofs (`OptimalActiveLearning.lean`) and [FAILURE_MODES.md](FAILURE_MODES.md) for evaluation and inference failure modes.

---

## Part 1: Theoretical invariants of "how" (theory only)

| # | Theorem / invariant | Formal statement | Domain of validity (where it stops) |
|---|---|---|---|
| **H1** | **Data Processing Inequality & lossy compression** | $I(f(X); Y) \le I(X; Y)$. Any map $\phi : \text{Fin } S \to \text{Fin } C$ with $C < S$ merges distinct states (`concept_compression_loses_distinctions`, `no_exact_predictor_from_lossy_concepts`), so no predictor on lossy concepts alone can reconstruct the system. | *Proven.* Does not forbid compression; it proves that compression cannot add information and must preserve sufficiency for $Y$. |
| **H2** | **Strict concavity & orthogonal allocation** | For any strictly concave information gain $I(w)$, balanced allocation strictly dominates unequal "wedges" across both cycles and orthogonal features (`wedge_never_optimal_any_concave_I`). | *Proven under strict concavity.* Does not apply under sharp convex / phase-transition thresholds where small $w$ yields zero gain. |
| **H3** | **Interaction & compressibility identifiability ($k < X$)** | One-factor-at-a-time (OFAT) perturbations around a baseline cannot distinguish an interaction from zero (`ofat_blind_to_interaction`) and cannot rule out unprobed coordinates in fewer than $X$ probes (`ofat_coordinate_scan_fails_below_X`). Any $R$-cycle protocol with $b$ outcomes/cycle distinguishes at most $b^R$ hypotheses (`adaptive_cycle_lower_bound`). | *Proven for compressible $k < X$.* Yields no compression savings when $k = X$ (`incompressible_boundary`) or when Stage-1 signal is absent. |
| **H4** | **Shannon conditioning vs. support restriction** | Conditioning on true prior information cannot increase conditional entropy: $H(Y \mid X, \text{Prior}) \le H(Y \mid X)$. Conversely, restricting the hypothesis support to exclude the true generating mechanism imposes an irreducible approximation floor. | *Proven (Shannon entropy).* Says nothing about *how* a model should integrate priors—only that information helps while misspecified hard exclusions hurt. |
| **H5** | **Cycle–budget optimality law** | Under discrete cycles of cost $\alpha$, parallel units of uniform marginal cost $\beta$, and resolution $\prod(w_t+1) = N$, total cost $J(R) = \alpha R + \beta R(N^{1/R}-1)$ is minimised at $(w^*+1)\ln(w^*+1) - w^* = \alpha/\beta$ and $R^* = \ln N / \ln(w^*+1)$. | *Derived under discrete synchronous cycles and uniform $\beta$.* **Capability-shift boundary:** if $\alpha \to 0$ (continuous closed-loop labs) or computation shrinks effective $N$ before experimentation, the law must be re-solved for the new cost geometry. |

---

## Part 2: Practice stays in the fog (released degrees of freedom)

Everything about **practical execution** is left in the fog so a stronger future executor is never constrained by today's tactics:

- **Model families and representations:** neural architectures (CNNs, transformers, state-space models, graph networks), Hasse lattices, wake–sleep schemes, symbolic/hybrid models, or paradigms not yet invented.
- **Training and search tactics:** optimisers, loss schedules, regularisation, reversible graph edits, temporary expansion, evidence-vs-execution separation, and ranking heuristics.
- **Assay physics and laboratory protocols:** instruments, chemistries, sequencing modalities, library designs, and cohort sizes.
- **Problem decompositions and ontologies:** specific layer cuts or intermediate state vocabularies whenever a future executor proves a better decomposition prospectively on provenance-clean held-out splits (F43).
- **Downstream campaigns and implementations:** from a theory repository's perspective, concrete domain repositories and their prototypes lie in the fog and remain decoupled.

---

## Part 3: Capability-shift rule

When a future tool collapses a cost or measurement assumption behind a theoretical regime (such as $\alpha/\beta$, discrete batching, or destructive readout), re-derive the task from the inherited *Why* rather than executing obsolete scaffolding, and verify the result against standard statistical validity (provenance-clean splits, matched nulls, utility floor + reproducibility ceiling, and coverage reporting; see [FAILURE_MODES.md](FAILURE_MODES.md)).
