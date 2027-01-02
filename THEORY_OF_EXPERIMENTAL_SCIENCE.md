# Theory of Experimental Science: Optimal Active Learning vs. Concept-Based Science

> **Rule of thumb (F33, F34, F41):** *On a compressible system when time matters, run wide experiments and let a predictive model find the real structure — never crawl through narrow verbal-concept wedges.*
> **Formal thesis ([The Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) for experimental science):** Labelling sentences as *subject–verb–object* captures a vanishingly small fraction of the information in a language. AI solved language by abandoning hand-crafted verbal concepts in favour of **full-width, self-abstracting predictive modelling** (Sutton, 2019). Yet experimental science—and much of "AI for Bio" built to impress peers with familiar narratives rather than solve the prediction problem—still tries to understand $X$-dimensional systems by carving out low-information, overlapping verbal "concepts" one narrow experiment at a time, instead of running **wide experiments** to learn the system's true $k$-dimensional reality ($k < X$). Formally, under any strictly concave information gain $I(w)$ and finite budget $B$ over $R$ cycles, balanced full-width batches strictly dominate every unequal wedge (Lean 4: `wedge_never_optimal_any_concave_I`), subject to the explicit boundaries in Section 7 (compressibility $k < X$, Stage-1 identifiability, and positive cycle cost $\alpha > 0$).

---

## Why people miss this

Traditional scientific training bundles together two habits that quietly sabotage discovery:

1. **Mistaking "concepts" for predictive models.** A human-named concept (*subject, verb, object*; *activator*; *stress response*) feels like understanding because it is easy to talk about. In reality, it is an extreme, lossy compression. Concepts also **overlap** and sit at **different levels of abstraction**, so even after you collect many of them, you usually cannot combine them into a model that actually predicts the system.
2. **Confusing "fewest experiments" with "fastest discovery" (fewest cycles).**
   - If you only care about the **total number of experiments** (and time is free), doing **1 experiment $\to$ think $\to$ 1 experiment** is optimal.
   - If you only care about **time / cycles** (and budget is infinite), **doing every possible experiment in 1 cycle** wins trivially—but is exponentially impractical ($m^X$).
   - Real science has **both** a time clock (experimental **cycles**) and a finite **budget**. Under a budget, **wide experiment $\to$ think $\to$ wide experiment** is the strategy that beats both extremes.

---

## 1. Why "concepts" fail as predictive models

Suppose a real system has $S$ distinct states (e.g. valid sentences in a language, or regulatory states of a cell) and a concept vocabulary has only $C \ll S$ concept combinations (e.g. `SVO` tags).

- **Lossy compression cannot predict:** Any mapping from $S$ states to $C < S$ concept labels must collapse distinct states onto the same label. Therefore, **no predictive model built solely on those concepts can reconstruct or predict the system** (Lean 4: `concept_compression_loses_distinctions`, `no_exact_predictor_from_lossy_concepts`).
- **Overlapping, multi-level concepts do not compose:** Because human concepts are carved out at different scales and share underlying causes, adding their separate effects double-counts shared mechanisms and misses interactions. Even in a 2-variable system, **no sum of separate 1-variable concept scores $g_1(x) + g_2(y)$ can reproduce a simple `AND` interaction $x \land y$** (Lean 4: `additive_concepts_cannot_predict_interaction`).

### What Sutton's *Bitter Lesson* (2019) really means—and why prior knowledge is still hard
In [*The Bitter Lesson*](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) (2019), Rich Sutton observed that general methods leveraging computation and learning consistently beat hand-engineered human domain knowledge. Two distinct mechanisms explain why, and separating them matters:

1. **Verbal concepts carry almost no information:** *Subject*, *verb*, and *object* are immediately obvious from a few short paragraphs. Because they contain vanishingly few bits relative to the full language, a general self-abstracting learner discovers them effortlessly from data—hard-coding them adds almost nothing.
2. **Prior knowledge is difficult to inject—not useless in principle:** Information theory guarantees that genuine prior knowledge *must* help whenever an optimal way to integrate it is found (conditioning on true information cannot increase uncertainty: $H(Y \mid X, \text{Prior}) \le H(Y \mid X)$). Hand-crafted priors fail in practice when they are low-information *or* when injecting them into an architecture rigidly constrains the learner instead of informing it.

Human concepts are useful for *talking* about a system after you can predict it, or for suggesting perturbations to include in a wide experiment. They are the wrong target for the learning loop itself.

---

## 2. Why narrow Popperian wedges fail when cycles matter

Popper's picture of science—form one bold conjecture, design a narrow test to falsify it, repeat—acts as a **feature-extracting wedge**. When time (cycles) matters, narrow wedges fail in four separate ways:

1. **Linear cycle blowup:** Testing one specific hypothesis per cycle eliminates only one possibility when falsified. Across $N$ candidates, single-hypothesis falsification leaves at least two candidates indistinguishable for every $R < N - 1$ cycles (Lean 4: `popper_single_hypothesis_needs_linear_cycles`).
2. **Interaction blindness (F34):** Changing one factor at a time (OFAT) around a baseline gives identical (zero) responses for an interaction $x_0 \land x_1$ and for no effect at all (Lean 4: `ofat_blind_to_interaction`).
3. **Failure to exploit compressibility:** Even if only $k = 1$ variable out of $X$ matters, probing individual coordinates one by one cannot rule out unprobed variables with fewer than $X$ probes (Lean 4: `ofat_coordinate_scan_fails_below_X`).
4. **Wasted parallel bandwidth:** Any adaptive protocol returning at most $b$ outcomes per cycle distinguishes at most $b^R$ hypotheses in $R$ cycles ($N \le b^R$; Lean 4: `adaptive_cycle_lower_bound`). Restricting yourself to a narrow 1-bit wedge ($b = 2$) forces $\ge \log_2 N$ cycles even when your lab or compute can run wide experiments.

---

## 3. Why "Wide $\to$ Think $\to$ Wide" wins on compressible systems ($k < X$)

Complex natural systems have huge ambient dimension $X$, but the true predictive mechanism almost always lives in a **strictly lower-dimensional space $k < X$** (compressible; see F33 and F41 in [FAILURE_MODES.md](FAILURE_MODES.md)).

**Optimal active learning** exploits $k < X$ in **two cycles**:

1. **Cycle 1 — Full-width experiment across all $X$ dimensions:** Perturb and measure broadly across all $X$ dimensions in parallel. Do not pre-filter the experiment down to one verbal concept.
2. **Think — Compress $X \to k$ via predictive modelling:** Fit a predictive model to the rich Cycle-1 data to identify the $k$-dimensional active subspace—preserving predictive information rather than forcing it into lossy pre-existing labels.
3. **Cycle 2 — Full-width experiment on the compressed $k$-dimensional space:** Run a second large parallel batch focused on the discovered $k$-dimensional space (resolving its interactions and exceptions in full detail).

### The 3-way comparison (ambient dimension $X$, solution dimension $k < X$, resolution $m$)

| Strategy | Cycles (Time) | Budget (Experiments) | Result |
|---|---|---|---|
| **1-cycle "do all"** | $1$ | $m^X$ | Impractical budget (exponential in $X$) |
| **Narrow wedge (Popper / OFAT)** | $\Omega(X)$ to $\Omega(N)$ | Small per cycle | Too many cycles; OFAT misses interactions |
| **Optimal active learning (Wide $\to$ Think $\to$ Wide)** | **$2$** | **$B_1 + m^k \ll m^X$** | **Near-minimum cycles AND feasible budget** |

When a fixed total budget is split across cycles under diminishing within-cycle returns (e.g. parallel search where width $w$ multiplies resolution by $w + 1$), **equal full-width cycles strictly beat every unequal "wedge" split** (Lean 4: `equal_width_strictly_beats_unequal_wedge`).

---

## 4. Exact Cycle–Budget Tradeoff — and why a wedge is *never* (or almost never) optimal

Two cycles ("wide $\to$ think $\to$ wide") is optimal when your budget $B$ is large enough to resolve the problem in 2 wide steps. **Sometimes $R = 4$ (or another $R > 2$) is better.** Here is the exact derivation.

### A. The closed-form Cycle–Budget Pareto frontier
When each cycle of width $w$ multiplies your resolution by $w + 1$ (information gain $I(w) = \ln(w + 1)$), balanced full-width cycles ($w_t = B/R$) uniquely maximise capacity:
$$\left(\frac{B}{R} + 1\right)^R = N$$
Solving for the **minimum budget $B^*$ needed to solve complexity $N$ in $R$ cycles**:
$$B^*(R, N) = R \left(N^{1/R} - 1\right)$$

Look at how dramatically the budget collapses with just a few wide cycles (for $N = 10^6$):
- **$R = 1$ ("Do all"):** $B^* = N - 1 = 999{,}999$ (impractical).
- **$R = 2$ (Wide $\to$ Think $\to$ Wide):** $B^* = 2(\sqrt{N} - 1) = 1{,}998$ (square-root collapse).
- **$R = 4$:** $B^* = 4(N^{1/4} - 1) \approx 123$ (fourth-root collapse).
- **$R = \log_2 N \approx 20$ ($w = 1$ sequential):** $B^* = 20$ (minimum experiments, maximum cycles).

**Exact rule for choosing $R$:** Given a hard budget $B$ and target complexity $N$, the cycle-optimal $R^*(B, N)$ is the **smallest $R$ such that $R(N^{1/R} - 1) \le B$** (or in practice, when $k$ is unknown: run wide cycles, fit the predictive model, and stop when held-out predictive error reaches the noise floor).

### B. Optimal width $w^*$ when time costs $\alpha$ per cycle and assays cost $\beta$ per experiment
Minimising total cost $J(R) = \alpha R + \beta R (N^{1/R} - 1)$ with respect to $R$ (setting $u = \frac{\ln N}{R}$ and $w^* = e^u - 1$) yields an exact optimality law:
$$(w^* + 1)\ln(w^* + 1) - w^* = \frac{\alpha}{\beta}, \qquad R^* = \frac{\ln N}{\ln(w^* + 1)}$$

Notice two striking consequences:
1. **Optimal width $w^*$ depends ONLY on the ratio of cycle cost to assay cost ($\alpha / \beta$), not on $N$.** When cycles are slow/expensive and parallel assays are cheap ($\alpha / \beta \gg 1$, as in modern biology), $w^*$ is large (full width) and $R^*$ is small (e.g. $2$–$4$ cycles).
2. **Optimal width $w^*$ is constant across cycles—never a wedge.**

### C. Why a wedge is *never* (or almost never) optimal—for ANY $R$ and ANY concave gain
Whatever $R$ is needed ($R = 2, 4, 10, \dots$), **a wedge is provably strictly suboptimal** under both budget models:

1. **Per-cycle capacity cap ($w_t \le W$):** Leaving width unused in *any* cycle ($w_{t_0} < W$) strictly lowers resolution below $(W + 1)^R$ (Lean 4: `narrow_wedge_never_optimal_under_cap`).
2. **Total budget ($\sum_{t=1}^R w_t = B$) under ANY strictly concave information gain $I(w)$:** Whenever marginal information diminishes with width—including parallel search $\ln(w+1)$, Gaussian experimental design $\frac{1}{2}\ln(1 + \text{SNR}\cdot w)$, and submodular screens—**any wedge ($w_i + 2 \le w_j$) is strictly beaten** at the exact same $(R, B)$ by shifting 1 unit from $w_j$ to $w_i$ (Lean 4: `wedge_never_optimal_any_R`, `wedge_never_optimal_any_concave_I`).

For example, at $R = 4$ cycles and exact total budget $B = 20$:

| Schedule ($R = 4, B = 20$) | Widths per cycle | Solvable space $\prod (w_t + 1)$ |
|---|---|---|
| **Balanced full-width** | `[5, 5, 5, 5]` | **1,296** |
| Mild wedge | `[2, 4, 6, 8]` | 945 |
| Growing wedge | `[1, 3, 6, 10]` | 616 |
| Steep Popper wedge | `[1, 1, 2, 16]` | 204 ($> 6\times$ worse) |

### D. The same math applies *across features*: over-verifying one feature vs. orthogonalising via predictive modelling
The exact same strict-concavity theorem (`wedge_never_optimal_any_concave_I`) explains why **nailing down extreme certainty on one feature** loses to **measuring new orthogonal features**:

- **Diminishing returns on one feature:** Error on a single feature shrinks like $1/\sqrt{n}$ (information grows like $\frac{1}{2}\ln(1 + \text{SNR}\cdot n)$). Going from $n = 0 \to 1$ on an unmeasured orthogonal feature gives far more predictive information than going from $n = 50 \to 51$ on an already well-measured feature.
- **Why predictive modelling is essential to sort features into orthogonal ones:** Human-named concepts **overlap** (they are correlated). Measuring two overlapping concepts secretly pours extra budget into the *same* underlying direction—pushing you further out on the flat tail of diminishing returns. Fitting a **predictive model** on wide data decomposes the system into **orthogonal directions** (active subspace + unexplained residual), so the next wide experiment spends its budget on genuinely new orthogonal information rather than redundant re-verification of one concept.

### E. The narrow exceptions ("almost never")
A non-uniform schedule can beat equal full-width **only** when the assumptions of `wedge_never_optimal_any_concave_I` break:
1. **Asymmetric stages under a hard total budget $B$:** E.g., Stage 1 screens $X$ dimensions ($B_1$) and Stage 2 maps $m^k$ combinations on the compressed $k$-dim space ($B_1 \ne m^k$). Even here, Stage 1 is still a **full-width $X$-dimensional screen**, never a narrow 1-variable Popperian wedge.
2. **Convex / sharp-threshold gains:** If small widths yield literally zero recovery until a sharp phase-transition threshold is crossed, you must concentrate budget into *fewer, wider* batches above the threshold—which kills narrow wedges even harder.

---

## 5. Concrete toy demonstration (`pilot.py`)

Run `python3 optimal_active_learning/pilot.py` (pure Python standard library, 100 random seeds) on a compressible $X = 20$, $k = 3$ nonlinear interaction system $f(x) = x_2 x_7 + x_7 x_{15} + x_2 x_{15} - 2 x_2 x_7 x_{15}$:

| Strategy | Cycles | Total budget | Out-of-sample accuracy |
|---|---|---|---|
| **1-cycle "Do All"** | $1$ | $1{,}048{,}576$ | 100% (impractical budget) |
| **Narrow OFAT / concept wedge** | $21$ | $21$ | **0/21 nonzero responses (0% interaction recovery)** |
| **2-cycle Wide $\to$ Think $\to$ Wide** | **$2$** | **$136$** ($7{,}710\times$ cheaper) | **100.00% across 100/100 seeds** |

---

## 6. Why Popper is king—and why objecting to simultaneous random perturbation is irrational

If narrow wedges are mathematically suboptimal, why does scientific training still treat Popperian single-variable testing as the gold standard?

1. **1930s hardware, not timeless logic:** When Popper wrote *The Logic of Scientific Discovery* (1934), labs could only run a few manual experiments at a time, and human working memory (~4 variables) was the only modelling engine. A 20th-century hardware limit was mistaken for a universal law of discovery.
2. **Demarcation mistaken for search:** Popper's falsifiability is a valid **verification gate** (separating science from unfalsifiable claims; see [REASONING_LAYERS.md](REASONING_LAYERS.md)), **not** an optimal **discovery algorithm**.
3. **Storytelling vs. prediction:** Low-bandwidth verbal concepts fit grant aims and journal abstracts; high-information predictive models do not. Wide screens were dismissed as "fishing expeditions" even though, when cycles are slow and parallel assays are cheap ($\alpha / \beta \gg 1$), they dominate narrow wedges.

### The irrational objection to perturbing everything at once
A closely related reflex in scientific training is the objection to **randomised simultaneous perturbation** (perturbing all $X$ variables at once and observing which features are active): *"If you change everything at the same time, you won't know what caused what."*

That objection **implicitly assumes complete incompressibility ($k = X$)**—as if every variable and every higher-order interaction were densely active at once (see F33 and F34 in [FAILURE_MODES.md](FAILURE_MODES.md)).
- If the system truly were incompressible ($k = X$), **no** method—including one-factor-at-a-time—could solve it within a feasible budget anyway.
- Whenever the system **is** compressible ($k < X$), random simultaneous perturbations are *better*, not worse: the $X - k$ inactive variables contribute zero signal and are decorrelated by randomisation, while **interactions** that are completely invisible to one-variable-at-a-time perturbations light up immediately (as shown in `pilot.py`, where OFAT sees $0/21$ nonzero responses while 128 random simultaneous perturbations recover the exact active set in $100/100$ seeds).

### The measurement-side dual: why an experiment does not need to measure your target directly (F48)
The exact same "must isolate by eye" reflex recurs on the **readout / assay side**: *"I want pure in-vitro folding stability $x_1$, so a cheap cellular abundance or sensitized multi-mutant assay that mixes $x_1$ with nuisance $x_2$ is confounded and useless — I need an expensive exact assay that directly measures $x_1$ alone."*

That objection evaluates each experiment in isolation rather than inside the **joint posterior precision matrix** $\Lambda = \Lambda_0 + \sum_m n_m p_m v_m v_m^\top$ ($\Sigma = \Lambda^{-1}$):
- **Oblique identifiability:** Two mixed ("oblique") readouts $y_1 = a x_1 + b x_2$ and $y_2 = c x_1 + d x_2$ — *neither* of which isolates $x_1$ alone ($b \neq 0, d \neq 0$) — uniquely recover **both** $x_1$ and $x_2$ whenever $ad - bc \neq 0$ (`f48_oblique_pair_uniquely_identifies_target`).
- **Breaking collinearity beats repeating "exact" angles:** Conditioned on an existing confounded dataset along $v_1 = (1,1)$, a cheap complementary oblique readout along $v_2 = (1,-1)$ gives strictly larger precision-determinant gain than a pure direct readout along $e_1 = (1,0)$ at the same precision (`f48_oblique_orthogonal_breaks_confound_strictly_better_than_direct`), whereas repeating a collinear angle fails to separate $x_1$ from $x_2$ (`f48_collinear_repeat_fails_to_identify`).
- **Wave 0 (load free/public data first):** Existing public datasets sit in the exact same matrix $\Lambda$ as new wet-lab assays (`f48_wave0_existing_data_monotonically_reduces_uncertainty`). Always condition $\Sigma$ on all available public/oblique data before spending wet-lab budget — while verifying or cross-fitting mixing angles $v_m$ so misspecified angles do not bias inversion (`f48_misspecified_mixing_angle_biases_oblique_inversion`; see **F48** in [FAILURE_MODES.md](FAILURE_MODES.md)).

### Why biology is different: Linnaeus vs. physics-style over-abstraction
Biology is inherently **information-rich**—something obvious to naturalists and demonstrated systematically by Linnaeus (*Systema Naturae*, 1735) in cataloguing the vast, contingent diversity of living systems, and confirmed today by genomes containing millions of regulatory elements and context-specific interactions.

Early molecular biology—launched from physics-inspired work such as the "Three-Man Paper" (Timoféeff-Ressovsky, Zimmer & Delbrück, 1935), alongside foundational discoveries establishing DNA as the hereditary material (Avery, MacLeod & McCarty, 1944), DNA structure, the genetic code, the *lac* operon (Jacob & Monod, 1961), the demonstration that *the lac operator is DNA* (Gilbert & Müller-Hill, 1967), and direct sequence-specific binding of the phage $\lambda$ repressor to DNA (Ptashne, 1967)—imported physics' habit of aggressive low-dimensional abstraction. Those discoveries were permanent conceptual highlights precisely where clean, near-universal, low-dimensional mechanisms existed—and then that style of over-abstraction **stopped helping** once the field moved into genuinely high-information, combinatorial biology (such as eukaryotic gene regulation and tissue-specific cellular states). In those regimes, the system is still compressible ($k < X$), but the true predictive dimension $k$ is far too large and context-dependent to survive compression into a handful of verbal concepts.

### Science is hierarchical, not revolutionary
Once the top-level conceptual highlights of a field are established, science does not proceed by dramatic "paradigm reversals" that throw away earlier truth. It proceeds **hierarchically**—refining and extending predictive accuracy across the remaining variance. Newton explained almost everything; Einstein bent the curve at one extreme (relativistic speeds and strong gravity). Integrating over all real-world problems, Newton was ~99.9% right—Einstein did not reverse Newton, he added a higher-resolution layer on top of him. Likewise in biology: foundational discoveries like DNA as hereditary material and DNA-binding gene regulation are not going to be overturned, and expecting another handful of simple verbal concepts to explain the rest of the cell misunderstands where the remaining information lives. The remaining frontier is the vast, information-rich hierarchy of mechanisms below the top layer—which requires **wide experiments and predictive modelling**, not narrow wedges waiting for another conceptual revolution.

### Biology as a multi-level generating system: Kaleidoscope Reflections (`F57`) and Closure-Guided Zoom (`F58`)
Viewing biology through the lens of a **generating system** (physics + evolution generating nested, reusable molecular machinery) explains *both* why biological data are compressible ($k < X$) and why flat single-level models stall:
- **Algorithmic reflections vs. kaleidoscope mirages (`F57`):** A compact generating rule that looks noisy or tangled in one representation can cast a sharp algorithmic reflection into a dual basis or neighboring scale (e.g., 3D B-DNA helical periodicity reflecting inside 1D enhancer sequence spacing; physical stability reflecting inside evolutionary conservation). Always probe dual representations when native residuals stall — while running order-permutation and apparatus-peeling controls so mirrored echoes of a single symmetry are never double-counted as independent laws.
- **Closure-guided multi-level mechanistic zoom (`F58`):** Biological causes and consequences do not live on a single flat plane; they move vertically and horizontally across nucleotide, motif, 3D complex, chromatin, protein fold, pathway, cell state, and tissue. A coarse level $Y = c(X)$ is causally autonomous **if and only if** it is **dynamically closed** (`∀ x z, c(x) = c(z) → c(u(x)) = c(u(z))`). Most biological modules are *nearly* closed (allowing massive compression up to motifs, folds, and pathways), **except at functional leaky seams** (3D steric clashes, cooperative enhancers, folding epistasis, chromatin context gates) where evolution exploits non-closure so small molecular changes switch macro-cell fate. Whenever a macro-level model leaks colliding outcomes ($H(c(u(X))\mid c(X)) > 0$), descend **one minimal seam variable** to split the collision rather than abandoning abstraction; whenever micro-details commute identically, ascend and compress; and always test micro-interventions across macro-contexts to detect downward boundary gating. See **F57–F58** in [FAILURE_MODES.md](FAILURE_MODES.md) and [FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean](proofs/FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean).

### Falsification does not escape inductive logic
Popper's deeper motivation was to rescue science from Hume's problem of induction by replacing inductive confirmation with deductive falsification (*if $H \implies O$ and not-$O$, then not-$H$*). In real empirical science, that escape does not work:
- Every real observation is noisy and depends on auxiliary assumptions (assay sensitivity, background state, instrumentation). A negative result never deductively disproves $H$—it only shifts probabilities (see F09, F18, F23, and F32 in [FAILURE_MODES.md](FAILURE_MODES.md)).
- Predicting an unseen future observation from past surviving models still relies on inductive, probabilistic generalisation.

Empirical science is inherently probabilistic, and in deductive certainty it is strictly inferior to mathematics. Pretending otherwise—treating noisy experiments as binary deductive verdicts—causes premature rejection of real mechanisms and false confidence in surviving verbal concepts. Accepting that science is probabilistic points directly to the right goal: **maximise information gain and calibrated out-of-sample predictive accuracy per cycle**, reserving deductive proof (such as Lean 4) for the mathematical reasoning and experimental designs themselves.

*(Note on originality: the underlying mathematical components—factorial design, compressed sensing, and batched active learning—are established in separate technical fields, and the Duhem–Quine and Bayesian critiques of Popperian falsification are well known in philosophy of science. What remains widely overlooked in scientific practice is their unified implication: under modern high-throughput bandwidth and compressibility $k < X$, wide probabilistic predictive modelling strictly dominates narrow concept-extracting wedges.)*

---

## 7. Explicit boundaries (what is *not* claimed)

Following the verification discipline in [AGENTS.md](AGENTS.md) and [TRADEOFFS.md](TRADEOFFS.md):

- **Compressibility ($k < X$) is essential.** If the system is genuinely incompressible ($k = X$), 2-cycle compression saves nothing and adds Stage-1 overhead (Lean 4: `incompressible_boundary`).
- **Stage-1 identifiability is required.** Cycle 1 must be able to detect the $k$-dimensional active space within budget $B_1$ (e.g., via sparse signal, randomised simultaneous perturbations, or pooled screens). A completely unstructured needle-in-a-haystack with zero signal until one exact point out of $m^X$ is hit defeats *every* method.
- **Time (cycles) must matter.** If cycles had zero time/setup cost ($\alpha = 0$) and you only minimised total individual experiments, 1-at-a-time sequential active learning would weakly dominate batched learning.

---

## 8. Compiler-verified Lean 4 backend

All 14 formal claims above are implemented and **compiler-verified in Lean 4.37.1** (pure Lean 4, zero external dependencies, zero `sorry`, standard axioms only: `propext`, `Classical.choice`, `Quot.sound`) in [OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean). To re-verify locally:

```bash
lean optimal_active_learning/OptimalActiveLearning.lean
```

| Theorem | What it proves |
|---|---|
| `concept_compression_loses_distinctions` | Any concept map $\phi : \text{Fin } S \to \text{Fin } C$ with $C < S$ merges distinct system states |
| `no_exact_predictor_from_lossy_concepts` | No predictor can reconstruct the system from lossy concepts ($C < S$) alone |
| `additive_concepts_cannot_predict_interaction` | Separate 1-variable concept scores cannot additively reproduce an interaction (`x && y`) |
| `ofat_blind_to_interaction` | Every narrow OFAT perturbation around baseline fails to distinguish `x 0 && x 1` from `false` |
| `ofat_coordinate_scan_fails_below_X` | Probing $< X$ individual coordinates cannot identify even $1$-sparse ($k = 1$) mechanisms |
| `popper_single_hypothesis_needs_linear_cycles` | Single-hypothesis falsification leaves $\ge 2$ hypotheses indistinguishable for all $R < N - 1$ |
| `adaptive_cycle_lower_bound` | Any $R$-cycle protocol with $b$ outcomes/cycle distinguishes at most $b^R$ hypotheses ($N \le b^R$) |
| `equal_width_strictly_beats_unequal_wedge` | Under total budget $2w$ and resolution $w + 1$, equal full-width $(w, w)$ strictly beats any unequal split |
| `two_cycle_beats_do_all_on_compressible_system` | For $k < X$ and $B_1 < (m - 1) m^k$, 2-cycle wide $\to$ think $\to$ wide strictly beats 1-cycle $m^X$ |
| `incompressible_boundary` | When $k = X$, 2-cycle adds overhead with zero compression savings ($m^X < B_1 + m^X$) |
| `narrow_wedge_never_optimal_under_cap` | Under per-cycle cap $W$ and any $R \ge 1$, leaving width unused in any cycle is strictly suboptimal |
| `wedge_never_optimal_any_R` | For ANY $R$ and ANY total budget $B$, any wedge ($w_i + 2 \le w_j$) is strictly beaten at the same $(R, B)$ |
| `wedge_never_optimal_any_concave_I` | Under ANY strictly concave information gain $I(w)$, any wedge across cycles or orthogonal features is strictly suboptimal |
| `splitting_cycle_strictly_increases_capacity` | Splitting width $2w$ into 2 balanced cycles $(w, w)$ strictly increases capacity from $2w + 1$ to $(w + 1)^2$ |

---

## References

- Avery, O. T., MacLeod, C. M., & McCarty, M. (1944). Studies on the chemical nature of the substance inducing transformation of pneumococcal types. *Journal of Experimental Medicine*, 79(2), 137–158.
- Fisher, R. A. (1935). *The Design of Experiments*. Oliver and Boyd.
- Gilbert, W., & Müller-Hill, B. (1967). The *lac* operator is DNA. *PNAS*, 58(6), 2415–2421.
- Jacob, F., & Monod, J. (1961). Genetic regulatory mechanisms in the synthesis of proteins. *Journal of Molecular Biology*, 3(3), 318–356.
- Linnaeus, C. (1735). *Systema Naturae*.
- Popper, K. R. (1934 / 1959). *Logik der Forschung* (*The Logic of Scientific Discovery*).
- Ptashne, M. (1967). Isolation of the $\lambda$ phage repressor. *PNAS*, 57(2), 306–313; and Specific binding of the $\lambda$ phage repressor to $\lambda$ DNA. *Nature*, 214, 232–234.
- Sutton, R. S. (2019). [The Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html).
- Timoféeff-Ressovsky, N. W., Zimmer, K. G., & Delbrück, M. (1935). Über die Natur der Genmutation und der Genstruktur ("Three-Man Paper"). *Nachrichten von der Gesellschaft der Wissenschaften zu Göttingen*, 1(13), 189–245.
