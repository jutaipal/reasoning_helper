# Information Theory First, Bayes/MDL Second, Constructive Guardrails, and Exploratory Freedom

**Date:** `2026-12-25`  
**Branch:** `info-theory-exploratory-guardrails`  
**Assistant:** Antigravity *(Model variant / reasoning level: Not reported to agent runtime)*  
**Status:** Operational reasoning patch; conceptual guidance from J. Taipale.

---

## Core Ordering for Scientific & ML Problem Solving

When evaluating or designing a learning, inference, or discovery method, apply the following four-step discipline:

### 1. Information Theory First (Conservation Law)
Before optimizing an algorithm or debating architectures, ask: **is the signal actually present in the observations?**
- By the Data Processing Inequality ($I(\theta; T(X)) \le I(\theta; X)$) and Fano / Le Cam / Cramér–Rao bounds, no representation, abstraction, or rewrite can create information absent from the statistical experiment.
- Always pair empirical benchmarks with a **known-mechanism / oracle ceiling** and a **matched null floor** on the exact same data draw. This separates *information failure* (no algorithm can solve it) from *search / reachability failure* (the information is present, but the current algorithm fails to extract it).

### 2. Bayes & MDL / Kolmogorov Second (Optimal Inference & Description Length)
Once the signal is confirmed to exist in the data:
- **Bayes' rule** is the optimal inference procedure *given a well-specified prior $P(h)$ and likelihood $P(D \mid h)$* (under infinite compute).
- **Minimum Description Length (MDL) / resource-bounded Kolmogorov complexity** connects priors to programs: $-\log_2 P(h) \approx \text{length}(h)$. Priors are not arbitrary magic; they are explicit bit-budgets over structured hypothesis families (e.g., physical geometry, sparsity, symmetry).
- Information theory asks *whether* the signal is in the data; Kolmogorov/MDL asks *what is the shortest executable description*; Bayes asks *how to weight competing descriptions*.

### 3. Constructive / "Anti-Banach–Tarski" Guardrails (Verification Discipline)
We do not need new foundations of mathematics to improve learning systems, **but** we do need operational guardrails against the statistical analogue of Banach–Tarski — where unrestricted, non-measurable, or unbounded-description-length operations slice pure noise into apparent signal:
- **Constructibility (witness requirement, in the spirit of Martin-Löf type theory):** Existence of a compact solution does not establish reachability; require an executable construction path.
- **Measurability / null-invariance:** Every metric and discovery statistic must be tested against dependence-preserving nulls (permuted labels, shuffled controls, shared-origin checks).
- **Stopping rule (algorithmic randomness):** Stop abstracting when no computable test or compressor beats the null on the residual; keep abstracting while structured residual signal remains.
- **Sample-reuse accounting:** Separate hypothesis generation from confirmation via independent splits or anytime-valid tests (e.g., e-values).

### 4. Exploratory Freedom: Take Nothing for Granted
The guardrails above govern **verification**, never **imagination**:
- During **exploration**, treat *every* assumption and axiom as provisional — including the optimizer (e.g., SGD), the data structure (e.g., continuous weights vs. discrete hypothesis libraries), and even apparent impossibility claims.
- Whenever an information-theoretic bound says a task is impossible, immediately ask: **impossible under *which* assumptions?** Often one of those assumptions (IID sampling, uniform prior, single-assay input, additive noise) is false in the real scientific problem, and changing the experiment or supplying physical side-information changes the bound.
- **Only verifiable results count.** Neither theoretical authority nor consensus among AI agents overrides a clean, reproducible empirical test against an oracle ceiling and a matched null.
