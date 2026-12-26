# Theoretically Sound Principles of "How" (Practice Stays in the Fog)

Command by intent (*Auftragstaktik*; Moltke, 1871) withholds method so a stronger future executor can use better tools and local information under the "fog of war" (Clausewitz, 1832).[^moltke] Only **mathematical and information-theoretic theorems** belong in instructions about *how*; **all practice stays in the fog**.

This document separates:
1. **Theoretical invariants of "how"** — theorems from information theory, convex/concave geometry, and experimental design, each stated with the exact assumptions under which it holds.
2. **Practice (left in the fog)** — every algorithmic, architectural, training, and laboratory instantiation, explicitly released to future executors.

See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) for the Lean 4–verified proofs (`OptimalActiveLearning.lean`) and [FAILURE_MODES.md](FAILURE_MODES.md) for evaluation and inference failure modes.

---

## Part 1: Theoretical invariants of "how" (theory only)

| # | Theorem / invariant | Formal statement | Domain of validity (where it stops) |
|---|---|---|---|
| **H1** | **Data Processing Inequality & lossy compression** | $I(f(X); Y) \le I(X; Y)$ (Shannon, 1948; Cover & Thomas, 2006). Any map $\phi : \text{Fin } S \to \text{Fin } C$ with $C < S$ merges distinct states (`concept_compression_loses_distinctions`, `no_exact_predictor_from_lossy_concepts`), so no predictor on lossy concepts alone can reconstruct the system. | *Proven.* Does not forbid compression; it proves that compression cannot add information and must preserve sufficiency for $Y$. |
| **H2** | **Strict concavity & orthogonal allocation** | For any strictly concave information gain $I(w)$, balanced allocation strictly dominates unequal "wedges" across both cycles and orthogonal features (Jensen, 1906; Lean 4: `wedge_never_optimal_any_concave_I`). | *Proven under strict concavity.* Does not apply under sharp convex / phase-transition thresholds where small $w$ yields zero gain. |
| **H3** | **Interaction & compressibility identifiability ($k < X$)** | One-factor-at-a-time (OFAT) perturbations around a baseline cannot distinguish an interaction from zero (`ofat_blind_to_interaction`) and cannot rule out unprobed coordinates in fewer than $X$ probes (`ofat_coordinate_scan_fails_below_X`), whereas simultaneous factorial/randomised designs recover sparse structure and interactions (Fisher, 1935; Candès & Tao, 2006; Donoho, 2006). Any $R$-cycle protocol with $b$ outcomes/cycle distinguishes at most $b^R$ hypotheses (`adaptive_cycle_lower_bound`). | *Proven for compressible $k < X$.* Yields no compression savings when $k = X$ (`incompressible_boundary`) or when Stage-1 signal is absent. |
| **H4** | **Shannon conditioning vs. support restriction** | Conditioning on true prior information cannot increase conditional entropy: $H(Y \mid X, \text{Prior}) \le H(Y \mid X)$ (Shannon, 1948; Cover & Thomas, 2006). Conversely, restricting the hypothesis support to exclude the true generating mechanism imposes an irreducible approximation floor (cf. Sutton, 2019). | *Proven (Shannon entropy).* Says nothing about *how* a model should integrate priors—only that information helps while misspecified hard exclusions hurt. |
| **H5** | **Cycle–budget optimality law** | Under discrete cycles of cost $\alpha$, parallel units of uniform marginal cost $\beta$, and resolution $\prod(w_t+1) = N$, total cost $J(R) = \alpha R + \beta R(N^{1/R}-1)$ is minimised at $(w^*+1)\ln(w^*+1) - w^* = \alpha/\beta$ and $R^* = \ln N / \ln(w^*+1)$. | *Derived under discrete synchronous cycles and uniform $\beta$.* **Capability-shift boundary:** if $\alpha \to 0$ (continuous closed-loop labs) or computation shrinks effective $N$ before experimentation, the law must be re-solved for the new cost geometry. |

---

## Part 2: Practice stays in the fog (released degrees of freedom)

Everything about **practical execution** is left in the fog so a stronger future executor is never constrained by today's tactics:

- **Model families and representations:** neural architectures (CNNs, transformers, state-space models, graph networks), Hasse lattices, wake–sleep schemes, symbolic/hybrid models, or paradigms not yet invented.
- **Training and search tactics:** optimisers, loss schedules, regularisation, reversible graph edits, temporary expansion, evidence-vs-execution separation, and ranking heuristics.
- **Assay physics and laboratory protocols:** instruments, chemistries, sequencing modalities, library designs, and cohort sizes.
- **Problem decompositions and ontologies:** specific layer cuts or intermediate state vocabularies whenever a future executor proves a better decomposition prospectively on provenance-clean held-out splits (F43; cf. near-decomposability and timescale separation in Simon, 1962).
- **Downstream campaigns and implementations:** from a theory repository's perspective, concrete domain repositories and their prototypes lie in the fog and remain decoupled.

---

## Part 3: Capability-shift rule

When a future tool collapses a cost or measurement assumption behind a theoretical regime (such as $\alpha/\beta$, discrete batching, or destructive readout), re-derive the task from the inherited *Why* rather than executing obsolete scaffolding, and verify the result against standard statistical validity (provenance-clean splits, matched nulls, utility floor + reproducibility ceiling, and coverage reporting; see [FAILURE_MODES.md](FAILURE_MODES.md), including F42 on Goodhart/ceiling gaming; Goodhart, 1975; Strathern, 1997).

---

## References

- Candès, E. J., & Tao, T. (2006). Near-optimal signal recovery from random projections: Universal encoding strategies? *IEEE Transactions on Information Theory*, 52(12), 5406–5425.
- Clausewitz, C. von (1832). *Vom Kriege* (*On War*). Edited and translated by M. Howard & P. Paret (1976), Princeton University Press.
- Cover, T. M., & Thomas, J. A. (2006). *Elements of Information Theory* (2nd ed.). Wiley-Interscience.
- Donoho, D. L. (2006). Compressed sensing. *IEEE Transactions on Information Theory*, 52(4), 1289–1306.
- Fisher, R. A. (1935). *The Design of Experiments*. Oliver and Boyd.
- Goodhart, C. A. E. (1975). Problems of monetary management: The U.K. experience. *Papers in Monetary Economics*, Reserve Bank of Australia, Vol. 1.
- Jensen, J. L. W. V. (1906). Sur les fonctions convexes et les inégalités entre les valeurs moyennes. *Acta Mathematica*, 30(1), 175–193.
- Moltke, H. von (1871). *Über Strategie* (*On Strategy*), in *Militärische Werke*, Vol. II, Part 2, pp. 287–293. English translation in Hughes, D. J. (Ed.) (1993), *Moltke on the Art of War: Selected Writings*, Presidio Press.
- Shannon, C. E. (1948). A mathematical theory of communication. *Bell System Technical Journal*, 27(3), 379–423; 27(4), 623–656.
- Simon, H. A. (1962). The architecture of complexity. *Proceedings of the American Philosophical Society*, 106(6), 467–482.
- Strathern, M. (1997). 'Improving ratings': Audit in the British University system. *European Review*, 5(3), 305–321.
- Sutton, R. S. (2019). *The Bitter Lesson*. http://www.incompleteideas.net/IncIdeas/BitterLesson.html

[^moltke]: Moltke (1871): *"Kein Operationsplan reicht mit einiger Sicherheit über das erste Zusammentreffen mit der feindlichen Hauptmacht hinaus"* ("No plan of operations extends with any certainty beyond the first encounter with the enemy's main force"; Hughes, 1993).
