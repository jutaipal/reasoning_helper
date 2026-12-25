# Optimal Active Learning: Wide Experiments and Predictive Models vs. Concept-Based Science

> **Core thesis:** Labelling sentences as *subject–verb–object* captures a vanishingly small fraction of the information in a language. Yet much of science still tries to understand $X$-dimensional systems by carving out low-information, overlapping verbal "concepts" one narrow experiment at a time—instead of running **wide experiments** to build a **predictive model** of the system's true $k$-dimensional reality ($k < X$).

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

## 4. How many cycles ($R = 2$ vs. $R = 4$) — and why a wedge is *never* optimal

Two cycles ("wide $\to$ think $\to$ wide") is optimal when your budget $B$ is large enough to resolve the problem in 2 wide steps. **Sometimes $R = 4$ (or another $R > 2$) is better.** How can you tell?

### The exact rule for choosing $R$
When each cycle of width $w$ multiplies your resolution by $g(w)$ (e.g. $g(w) = w + 1$), splitting a fixed total budget $B$ evenly across $R$ cycles gives total capacity $\approx (B/R + 1)^R$. Increasing $R$ trades **more cycles (time)** for **exponentially higher capacity** within the same total budget $B$.

For example, at fixed total budget $B = 20$:
- $R = 1$ cycle (`[20]`): max solvable space $N = 21$
- $R = 2$ cycles (`[10, 10]`): max solvable space $N = 121$
- $R = 3$ cycles (`[7, 7, 6]`): max solvable space $N = 448$
- $R = 4$ cycles (`[5, 5, 5, 5]`): max solvable space $N = 1{,}296$

**Rule:** The cycle-optimal number of cycles $R^*(B, N)$ is the **smallest $R$ whose balanced full-width capacity reaches your target complexity $N$** (or in practice, when $k$ is unknown: run wide cycles, fit the predictive model, and stop as soon as held-out predictive error reaches the noise floor).
- If $N = 100$ at $B = 20$, **$R = 2$** is optimal (4 cycles would waste 2 cycles of time).
- If $N = 1{,}000$ at $B = 20$, $R = 2$ cannot fit the problem—so **$R = 4$** is cycle-optimal.

### Why a wedge is *never* optimal (for ANY $R = 2, 3, 4, \dots$)
Whatever $R$ is needed—whether $R = 2$, $R = 4$, or $R = 10$—**a wedge is never optimal**:

1. **Under a per-cycle capacity cap ($w_t \le W$):** Leaving width unused in *any* cycle ($w_{t_0} < W$) strictly reduces total resolution below $(W + 1)^R$ (Lean 4: `narrow_wedge_never_optimal_under_cap`).
2. **Under a total budget ($\sum_{t=1}^R w_t = B$) with symmetric concave returns:** For *any* $R$ and *any* schedule where some cycle is at least 2 units narrower than another ($w_i + 2 \le w_j$ — any wedge!), shifting 1 unit from $w_j$ to $w_i$ keeps the exact same total budget $B$ and exact same cycle count $R$, while **strictly increasing** $\prod_{t=1}^R (w_t + 1)$ (Lean 4: `wedge_never_optimal_any_R`).

For example, at $R = 4$ cycles and exact total budget $B = 20$:

| Schedule ($R = 4, B = 20$) | Widths per cycle | Solvable space $\prod (w_t + 1)$ |
|---|---|---|
| **Balanced full-width** | `[5, 5, 5, 5]` | **1,296** |
| Mild wedge | `[2, 4, 6, 8]` | 945 |
| Growing wedge | `[1, 3, 6, 10]` | 616 |
| Steep Popper wedge | `[1, 1, 2, 16]` | 204 ($> 6\times$ worse) |

---

## 5. Concrete toy demonstration (`pilot.py`)

Run `python3 optimal_active_learning/pilot.py` (pure Python standard library, 100 random seeds) on a compressible $X = 20$, $k = 3$ nonlinear interaction system $f(x) = x_2 x_7 + x_7 x_{15} + x_2 x_{15} - 2 x_2 x_7 x_{15}$:

| Strategy | Cycles | Total budget | Out-of-sample accuracy |
|---|---|---|---|
| **1-cycle "Do All"** | $1$ | $1{,}048{,}576$ | 100% (impractical budget) |
| **Narrow OFAT / concept wedge** | $21$ | $21$ | **0/21 nonzero responses (0% interaction recovery)** |
| **2-cycle Wide $\to$ Think $\to$ Wide** | **$2$** | **$136$** ($7{,}710\times$ cheaper) | **100.00% across 100/100 seeds** |

---

## 6. Explicit boundaries (what is *not* claimed)

Following the verification discipline in [AGENTS.md](AGENTS.md) and [TRADEOFFS.md](TRADEOFFS.md):

- **Compressibility ($k < X$) is essential.** If the system is genuinely incompressible ($k = X$), 2-cycle compression saves nothing and adds Stage-1 overhead (Lean 4: `incompressible_boundary`).
- **Stage-1 identifiability is required.** Cycle 1 must be able to detect the $k$-dimensional active space within budget $B_1$ (e.g., via sparse signal, randomised simultaneous perturbations, or pooled screens). A completely unstructured needle-in-a-haystack with zero signal until one exact point out of $m^X$ is hit defeats *every* method.
- **Time (cycles) must matter.** If cycles had zero time/setup cost and you only minimised total individual experiments, 1-at-a-time sequential active learning would weakly dominate batched learning.
- **Asymmetric stages under total budget $B$:** `wedge_never_optimal_any_R` assumes identical concave per-cycle returns $g(w) = w + 1$. When stages have different geometries (e.g. Stage 1 screens $X$ dims with $B_1$ probes; Stage 2 maps $m^k$ states on the compressed $k$-dim subspace), the optimal split $(B_1, m^k)$ need not be $50/50$—but Stage 1 is still a **full-width $X$-dimensional screen**, not a narrow 1-variable OFAT/Popperian concept wedge.

---

## 7. Compiler-verified Lean 4 backend

All 12 formal claims above are implemented and **compiler-verified in Lean 4.37.1** (pure Lean 4, zero external dependencies, zero `sorry`, standard axioms only: `propext`, `Classical.choice`, `Quot.sound`) in [OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean). To re-verify locally:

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
