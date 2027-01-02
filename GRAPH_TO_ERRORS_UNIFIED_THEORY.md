# Unified Theory: From Discrete Graphs to Reasoning Errors (Johnson-Laird + `F01–F53`)

*1–2 January 2027 · Companion theoretical synthesis for `FAILURE_MODES.md` (`F01–F53`) and `REASONING_LAYERS.md`.*

## Core thesis

Philip Johnson-Laird's **Mental Models Theory** (1983, 2010) observed empirically that human reasoners build small, concrete, local models of what is true (*the Principle of Truth*) rather than running exhaustive formal logic — producing systematic fallacies whenever a problem demands multiple models, negations, or iterative counterexamples.

Viewing a biological brain (or any finite symbolic agent) as a **sparse, directed, resource-bounded local graph** derives those errors — and almost all of `F01–F53` — directly from **computational complexity on discrete graphs** combined with **evolutionary Type I / Type II survival asymmetry**.

---

## Three orthogonal axes of reasoning error

A single-axis explanation ("every error is graph complexity") would itself be an over-abstraction. Comparing all structurally expensive graph computations ($A$) against the empirical catalogue (`F01–F53`, $B$) reveals **three clean orthogonal axes**:

1. **Axis 1 — Graph Compute Bottlenecks ($A \cap B$, five fundamental classes):**
   Local forward activation along 1–2 existing edges is $O(1)$ on a discrete graph. The five operations below are globally or exponentially expensive on a finite local graph — so resource-bounded graphs substitute cheap $O(1)$ proxies, producing systematic fallacies:

   | Class | Graph-Expensive Operation | Cheap $O(1)$ Local Graph Proxy | Failure Modes Covered |
   |---|---|---|---|
   | **I. Global Search & Negative Space** | Enumerating unvisited/absent nodes ($O(b^D)$) | Inspect only activated present edges (*Principle of Truth*) | F06, F07, F09, F12, F21, F23, F24, F30, F32, F38, F43 |
   | **II. Directed Edge Reversal, Cycles & Path Order** | Inverting arrows ($P(H\mid E)$), tracing cycles/feedback lags, tracking non-commuting paths | Walk forward along one acyclic path | F15, F18, F26, F27, F28, F29, **F50**, **F53** |
   | **III. Non-Local Normalization & $K_{\text{eff}}$** | Global partition sums, subgroup/collider conditioning, multiplicity accounting, background-shell subtraction | Unnormalized local counts & survivor paths | F03, F04, F11, F13, F14, F16, F17, F19, F25, F31, F35, F39, F42, F46 |
   | **IV. Vector, Oblique & Global-Equilibrium Algebra** | Multi-knob perturbations, oblique precision inversion ($\Lambda^{-1}$), global constraint/Nash equilibria, isomorphism matching | Wiggle one node at a time (OFAT), assume independence & surface labels | F08, F33, F34, F37, F40, F41, F47, F48, F49, **F51**, **F52** |
   | **V. High-D Invariants & Phase Boundaries** | Preserving full error geometry across discrete cliffs | Collapse to a 1D scalar summary or continuum idealisation | F01, F02, F05, F10, F20, F22, F36, F44, F45 |

2. **Axis 2 — Map–Territory Grounding Errors ($\Phi$, in $B \setminus A$):**
   Even infinite compute fails when symbols are mapped onto the wrong physical referents (`F01`, `F02`, `F03`, `F35`, `F44`).

3. **Axis 3 — Objective / Survival Cost-Matrix Mismatch (in $B \setminus A$):**
   Biological agents minimise $\mathcal{L}_{\text{bio}} = p_{\text{FP}} C_{\text{FP}} + p_{\text{FN}} D_{\text{FN}} + \gamma \cdot \text{Time}$, where missing a threat ($D_{\text{FN}} \to \infty$) and slow latency ($\gamma$) are lethal. Local graph heuristics are **survival-optimal** in that regime (Gigerenzer ecological rationality) and only become "fallacies" when the cost matrix flips in modern high-dimensional science (where Type I false discoveries and structural blind spots become catastrophic), or under misaligned publication/proxy incentives (`F12`, `F16`, `F20`, `F31`, `F42`).

---

## Why `F50–F53` were predicted and added

Enumerating hard graph computations exposed four iterative/structural blind spots underrepresented in `F01–F49`:
- **F50** — Feedback loops, directed cycles, temporal lags, exponential compounding, and hysteresis.
- **F51** — Global constraint satisfaction and **Braess's Paradox** (locally adding a zero-cost edge/feature worsens the global equilibrium).
- **F52** — Structural isomorphism / **SC blindness** / functional fixedness (missing valid cross-domain Semantic Composer wormhole transfers because surface node labels differ).
- **F53** — Recursive / adversarial depth truncation and Winner's Curse across iterative rounds.

Formal machine-verified Lean 4 proofs live in [proofs/FailureModes_F50_F53_IterativeGraphErrors.lean](proofs/FailureModes_F50_F53_IterativeGraphErrors.lean), [proofs/FailureModes_F54_F56_HigherOrderGraphFrontier.lean](proofs/FailureModes_F54_F56_HigherOrderGraphFrontier.lean), and (in `self-abstracting-networks`) `GraphComplexityToReasoningErrorsTheory.lean`.

---

## Separate Tier — Section E: Beyond-2-Body & Higher-Complexity Frontier (`F54–F56`)

Kept intentionally as a separate higher-complexity set beyond everyday 2-body graph errors (`F01–F53`):
- **F54 (`#P` Degeneracy):** Single `NP` witness vs. `#P`-hard count $\Omega$ of distinct observationally equivalent explanations (Rashomon degeneracy).
- **F55 (`Min-Cut` Boundaries):** Global NP-hard system/module partitioning — naive surface cuts sever strong internal coupling cores (`21×` leakage in the Lean 4 witness).
- **F56 (Hypergraph / Sheaf Obstructions):** Locally consistent pairwise patches with no global solution (Condorcet majority cycles) and pure $k \ge 3$ hyperedges (3-way XOR) whose every pairwise marginal is identically `50/50` uniform.

---

## Separate Tier — Section F: Generating-System Reflections, Multi-Level Closure & Spandrel Frontier (`F57–F59`)

Extending graph-to-error theory from static single-level graphs to **nested generating systems** (physics and biology):
- **F57 (Kaleidoscope Blindness & Mirage):** A compact generating system casts sharp *algorithmic reflections* across incompatible representations and scales (which single-view search misses, FN), yet repeating or permuting mirrored reflections of one rule or apparatus symmetry produces *order-invariant kaleidoscope mirages* (which unguarded cross-scale counting mistakes for independent causal laws, FP).
- **F58 (Multi-Level Mechanistic Mismatch & Non-Closed Abstraction):** In multi-level systems (DNA $\to$ TF motif $\to$ 3D complex $\to$ chromatin $\to$ cell $\to$ tissue), a coarse abstraction $c(X)$ is causally autonomous **iff** it is dynamically closed (`∀ x z, c(x) = c(z) → c(u(x)) = c(u(z))`). Non-closed summaries leak boundary bits (`H(c(u(X)) | c(X)) > 0`), requiring a **minimal seam split** (zooming down one variable — e.g., 3D helical phase or folding $\Delta G_f$ — rather than dropping to raw micro-noise), while higher-level boundary contexts can flip the sign of lower-level interventions (`do(micro)`).
- **F59 (Phenotypic Independence / Molecular Spandrel Fallacy & Finite Quasi-Cycle Error):** Treating $M \gg G$ phenotypes emitted by a finite $G$-bit generator as uncorrelated, independently tuned traits ignores that $2^G < 2^M$ forces massive co-determination (molecular spandrels) — while guarding against the inverse overcorrection (correlated oblique phenotypes still invert the generator via `F48`) and distinguishing finite-energy covering-helix quasi-cycles from exact $S^1$ circles.

Machine-verified Lean 4 proofs live in [proofs/FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean](proofs/FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean) and [proofs/FailureModes_F59_SpandrelIndependenceAndQuasiCycles.lean](proofs/FailureModes_F59_SpandrelIndependenceAndQuasiCycles.lean).
