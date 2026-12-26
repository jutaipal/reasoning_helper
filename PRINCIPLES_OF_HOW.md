# Theoretically Sound Principles of "How" (and Released Discretion)

Delegation by intent—formulated in operational strategy by Moltke (1871)—withholds method so a better-informed future executor can adapt to incomplete information about execution-time conditions and future tools (an analogue of what Clausewitz, 1832, called *fog*).[^moltke] Deliberately withholding method is **released discretion**, not incomplete information. Only **mathematical and information-theoretic theorems** belong in instructions about *how*; **all practical execution is released**.

This document separates:
1. **Theoretical invariants of "how"** — theorems from information theory, convex/concave geometry, approximation theory, probability, and experimental design, each stated with the exact assumptions under which it holds.
2. **Released discretion (practice)** — every algorithmic, architectural, training, and laboratory instantiation, explicitly delegated to future executors.
3. **Capability-shift triggers** — observable conditions under which a regime-dependent strategy lapses back to released discretion.
4. **Non-adaptive unknown vs. adaptive responder** — where the strategic analogy holds and where it diverges in science.

See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) for the Lean 4–verified proofs (`OptimalActiveLearning.lean`) and [FAILURE_MODES.md](FAILURE_MODES.md) for evaluation and inference failure modes.

---

## Part 1: Theoretical invariants of "how" (theory only)

| # | Theorem / invariant | Formal statement | Domain of validity (where it stops) |
|---|---|---|---|
| **H1** | **Sufficiency, Data Processing Inequality, and pigeonhole loss** | Two distinct results: (a) **Data Processing Inequality** — for any Markov chain $Y \to X \to f(X)$, $I(f(X); Y) \le I(X; Y)$, with equality if and only if $f(X)$ is a sufficient statistic for $Y$ (Shannon, 1948; Cover & Thomas, 2006); (b) **Pigeonhole cardinality** — any map $\phi : \text{Fin } S \to \text{Fin } C$ with $C < S$ merges distinct states (`concept_compression_loses_distinctions`, `no_exact_predictor_from_lossy_concepts`). | *Both proven, with different scopes.* Compression to $C < S$ does **not** by itself prevent predicting $Y$ (a sufficient statistic can have $C \ll S$). The objection to human verbal concepts is that they are selected for communicability rather than predictive sufficiency for $Y$, so $I(\phi(X); Y) \ll I(X; Y)$. |
| **H2** | **Strict concavity & orthogonal allocation** | For any strictly concave information gain $I(w)$, balanced allocation strictly dominates unequal "wedges" across both cycles and orthogonal features (Jensen, 1906; Lean 4: `wedge_never_optimal_any_concave_I`). | *Proven under strict concavity and uniform utility per bit.* Breaks in three regimes: (a) sharp convex / phase-transition thresholds where small $w$ yields zero gain; (b) **non-uniform decision utility** ($U_i \gg U_j$; Value of Information, Howard, 1966), where weighted objective $\sum_i U_i I_i(w_i)$ rationally concentrates effort on high-stakes questions; (c) **systematic model bias & imperfect prior integration**—when current models carry unquantified bias on a high-stakes contrast, a targeted, model-free randomised intervention (e.g., an RCT; Fisher, 1935; Rubin, 1974) can be decision-theoretically rational even when globally inefficient. |
| **H3** | **Interaction & compressibility identifiability ($k < X$)** | One-factor-at-a-time (OFAT) perturbations around a baseline cannot distinguish an interaction from zero (`ofat_blind_to_interaction`) and cannot rule out unprobed coordinates in fewer than $X$ probes (`ofat_coordinate_scan_fails_below_X`), whereas simultaneous factorial/randomised designs recover sparse structure and interactions (Fisher, 1935; Candès & Tao, 2006; Donoho, 2006). Any $R$-cycle protocol with $b$ outcomes/cycle distinguishes at most $b^R$ hypotheses (`adaptive_cycle_lower_bound`). | *Proven for compressible $k < X$.* Yields no compression savings when $k = X$ (`incompressible_boundary`) or when Stage-1 signal is absent. |
| **H4** | **Average conditioning gain vs. misspecification & support exclusion** | Three distinct results: (a) **Shannon conditioning (expected, not pointwise)** — under the true joint distribution $P(Y, X, Z)$, conditioning reduces entropy *on average*: $H(Y \mid X, Z) \le H(Y \mid X)$ (Shannon, 1948; Cover & Thomas, 2006), though for a specific realisation $Z = z$, $H(Y \mid X, Z = z)$ can exceed $H(Y \mid X)$; (b) **Prior misspecification** — scoring under a wrong distribution $Q \ne P$ adds excess expected cross-entropy $D_{\text{KL}}(P \| Q) \ge 0$; (c) **Approximation-theory support exclusion** — restricting the hypothesis class to exclude the true generating mechanism imposes an irreducible approximation floor (cf. Sutton, 2019). | *(a) and (b) proven (information theory); (c) proven (approximation theory).* Does not prescribe *how* to integrate priors—only that calibrated information helps on average while misspecified hard exclusions hurt. |
| **H5** | **Cycle–budget optimality law** | Under discrete cycles of cost $\alpha$, parallel units of uniform marginal cost $\beta$, and resolution $\prod(w_t+1) = N$, total cost $J(R) = \alpha R + \beta R(N^{1/R}-1)$ is minimised at $(w^*+1)\ln(w^*+1) - w^* = \alpha/\beta$ and $R^* = \ln N / \ln(w^*+1)$. | *Derived under discrete synchronous cycles and uniform $\beta$.* See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) §7 for exact boundaries and Part 3 below for observable capability-shift triggers. |
| **H6** | **Residual blind-spot enrichment & non-stationary depletion** | Let $\mathcal{T}$ be true mechanisms and $d_t(x) = P(\text{discovered by } M \text{ by time } t \mid x)$ their cumulative detection probability under historical methods $M$. Conditioning on the undiscovered residual $U_t = \mathcal{T} \setminus \text{Discovered}_t(M)$ shifts posterior odds by the survival ratio: $\frac{P(S \mid U_t)}{P(V \mid U_t)} = \frac{P(S)}{P(V)} \cdot \frac{1 - d_t(S)}{1 - d_t(V)}$ (Bayes, 1763; Wald, 1943 / Mangel & Samaniego, 1984; Kaplan, 1964). Two corollaries follow strictly: (a) **Blind-spot enrichment:** any class $S$ shielded by incomplete or defective methods ($d_t(S) < d_t(V)$) is strictly enriched in $U_t$, with $P(S \mid U_t) \to 1$ as $d_t(V) \to 1$; (b) **Non-stationary depletion over scope:** mechanisms with high scope $g(x)$ (shared across many questions—high-level concepts) have $d_t(x) = 1 - (1 - p(x))^{t \cdot g(x)}$ approaching $1$ fastest, so $U_t$ becomes monotonically enriched in lower-level particulars, context-specific mechanisms, and pure quantitative values. **Consequence:** a static method optimal on early high-scope discovery becomes strictly suboptimal on $U_t$; search must adapt over time to target lower-level, quantitative, and previously shielded regimes. | *Proven (Bayes' theorem & survival depletion).* Three strict boundaries: (a) requires non-zero prior mass $P(S) > 0$ (an empty blind spot stays empty); (b) requires non-trivial cumulative depletion ($d_t(V) > d_t(S)$); (c) conditions on *true* mechanisms $\mathcal{T}$—unsearched regions also accumulate untested nulls, so enrichment justifies shifting exploration (avoiding F44), never lowering verification standards. |
| **H7** | **Answer–question imbalance, scope visibility, and the $g = 1$ identifiability boundary** | Three linked results for $n$ questions $Y_1, \dots, Y_n$ generated by $k < n$ latent answers plus unique noise $\varepsilon_i$: (a) **Imbalance:** compressibility ($k < n$, or $H(Y_1,\dots,Y_n) < \sum_i H(Y_i)$) implies strictly fewer than $n$ independent answers improve the model; the remaining $n - k$ are redundant once the $k$-dimensional sufficient structure is known. (b) **Scope visibility:** if answer $a$ acts on $g_a$ questions with per-question signal variance $\sigma_a^2$ and non-zero detectability, its aggregate signal energy scales as $g_a \sigma_a^2$, so higher-scope answers are strictly more visible *at matched amplitude and without cancellation*. (c) **The $g = 1$ boundary:** a genuine mechanism answering only $g_a = 1$ question *can* exist inside a compressed ($k \ll n$) system—it is not necessarily noise—**but** from cross-sectional covariance across $n$ questions without replication, any $g_a = 1$ factor is mathematically unidentifiable from coordinate-wise measurement noise $\varepsilon_i$ (Anderson & Rubin, 1956). | *(a) and (c) proven (linear algebra / factor-analysis identifiability); (b) proven ceteris paribus.* **Counterexamples to (b):** a weak-amplitude global factor ($g_a \sigma_a^2$ small), or **sign epistasis / parity interactions** (e.g., $Y = z_1 z_2$ with balanced $z_1, z_2 \in \{-1, +1\}$, where $\text{Cov}(z_1, Y) = 0$ even at maximal scope $g_1 = n$), can hide even high-scope concepts from marginal or additive screens. **Consequence of (c):** genuine single-question particulars are structurally camouflaged as noise and can only be separated from $\varepsilon_i$ by replication above the noise floor or targeted intervention. |

---

## Part 2: Released discretion (practice)

Every practical execution choice is **explicitly released** so a stronger future executor is never constrained by today's implementation choices:

- **Model families and representations:** neural architectures (CNNs, transformers, state-space models, graph networks), Hasse lattices, wake–sleep schemes, symbolic/hybrid models, or paradigms not yet invented.
- **Training and search methods:** optimisers, loss schedules, regularisation, reversible graph edits, temporary expansion, evidence-vs-execution separation, and ranking heuristics.
- **Assay physics and laboratory protocols:** instruments, chemistries, sequencing modalities, library designs, and cohort sizes.
- **Problem decompositions and ontologies:** specific layer cuts or intermediate state vocabularies whenever a future executor proves a better decomposition prospectively on provenance-clean held-out splits (F43; cf. near-decomposability and timescale separation in Simon, 1962).
- **Downstream projects and implementations:** from a theory repository's perspective, concrete domain repositories and their prototypes are outside scope and remain decoupled.

---

## Part 3: Capability-shift rule (with observable recognition conditions)

Strategy forms derived from Part 1 (such as wide synchronous batching from H5) are **conditionally fixed** only while their assumptions hold, and automatically revert to released discretion when any of the following **observable triggers** fires:

1. **Cost-ratio shift ($\alpha/\beta$):** Measured turnaround cost per cycle divided by marginal cost per parallel unit changes by $\ge 1$ order of magnitude from the fitted cost table, or the implied optimal cycle count $R^* = \ln N / \ln(w^* + 1)$ crosses from the few-wide-cycles regime into multi-cycle streaming.
2. **Asynchronous / continuous readout:** Turnaround time overlaps with unit execution so decisions update continuously without waiting for a synchronous batch boundary (violating discrete-cycle $\alpha R$).
3. **Compute-for-assay substitution:** A computational or physical model prospectively shrinks the residual hypothesis space on provenance-clean held-out splits to $N_{\text{eff}} \ll N$, in which case the cycle–budget law must be re-solved on $N_{\text{eff}}$ rather than $N$.
4. **Non-destructive state readout:** Previously destructive state variables become measurable repeatedly on the same living unit, invalidating observability caps established under destructive assays.
5. **Context and reasoning cost collapse (recursive application to delegation itself):** Limiting a lower-level operator to "only one level up" is itself a bandwidth-limited heuristic (Moltke, 1871), not a permanent discrete rule. How much of the broader frame a practical operator should hold is a continuous tradeoff between **marginal context/reasoning cost** and **intent decay across delegation hops**. As intelligence and context costs fall, practical operators can and should hold the broader frame (up to top-level purpose) directly—compact briefings exist to *lower* the cost of loading that frame, not to restrict access to it.

Whenever a trigger fires, verify the replacement strategy against standard statistical validity (provenance-clean splits, matched nulls, utility floor + reproducibility ceiling, and coverage reporting; see [FAILURE_MODES.md](FAILURE_MODES.md), including F42; Goodhart, 1975; Strathern, 1997).

---

## Part 4: Three regimes of the unknown (nature, false knowledge, and adaptive responders)

Delegation by intent originates in military strategy (Moltke, 1871; Clausewitz, 1832), where an opponent actively counter-manoeuvres. In scientific inquiry, resistance to discovery arises from three distinct mechanisms that call for different theoretical responses:

| Regime | Formal model | Mechanism of resistance | Theoretical consequence | Examples |
|---|---|---|---|---|
| **Non-adaptive unknown** | Statistical decision problem / "game against Nature" (Wald, 1950) | Nature does not respond strategically; measurements accumulate monotonically, while our own search depletes high-scope truths first (**H6**). | Expected-value / Bayesian information gain is optimal; randomisation removes confounding (Fisher, 1935); search must adapt toward lower-level, quantitative, and shielded regimes as $U_t$ shifts. | Protein folding, TF–DNA biophysics, cis-regulatory biochemistry, static genomes. |
| **False-knowledge closure** | Self-imposed blind spot ($d_t(x) \to 0$ inside domains treated as settled; **H6**, F30) | Not a malignant adversary: assuming we already hold the ground stops inquiry there, shielding remaining truth inside accepted abstractions. | Requires Socratic questioning of assumed knowledge—auditing settled premises and testing whether a verbal account actually meets predictive criteria—to restore $d_t(x) > 0$. | "Understood" pathways or verbal concepts accepted without quantitative predictive tests. |
| **Adaptive responder** | Strategic game (von Neumann & Morgenstern, 1944; Lucas, 1976) | Deployment itself alters the target distribution: validated predictors or interventions lose validity *because* they were applied. | Minimax / worst-case robustness, multi-axis interventions, and ongoing re-estimation on the responder's adaptation timescale. | Evolving biology (antimicrobial resistance, tumour evolution, immune escape) and strong optimisers exploiting loopholes in a proxy metric (F20, F42). |

Separating these three prevents conflating non-malignant false knowledge with an active adversary, while keeping minimax defences where genuine adaptation occurs.

---

## References

- Anderson, T. W., & Rubin, H. (1956). Statistical inference in factor analysis. *Proceedings of the Third Berkeley Symposium on Mathematical Statistics and Probability*, Vol. 5, 111–150.
- Bayes, T. (1763). An essay towards solving a problem in the doctrine of chances. *Philosophical Transactions of the Royal Society of London*, 53, 370–418.
- Candès, E. J., & Tao, T. (2006). Near-optimal signal recovery from random projections: Universal encoding strategies? *IEEE Transactions on Information Theory*, 52(12), 5406–5425.
- Clausewitz, C. von (1832). *Vom Kriege* (*On War*). Edited and translated by M. Howard & P. Paret (1976), Princeton University Press.
- Cover, T. M., & Thomas, J. A. (2006). *Elements of Information Theory* (2nd ed.). Wiley-Interscience.
- Donoho, D. L. (2006). Compressed sensing. *IEEE Transactions on Information Theory*, 52(4), 1289–1306.
- Fisher, R. A. (1935). *The Design of Experiments*. Oliver and Boyd.
- Goodhart, C. A. E. (1975). Problems of monetary management: The U.K. experience. *Papers in Monetary Economics*, Reserve Bank of Australia, Vol. 1.
- Howard, R. A. (1966). Information value theory. *IEEE Transactions on Systems Science and Cybernetics*, 2(1), 22–26.
- Jensen, J. L. W. V. (1906). Sur les fonctions convexes et les inégalités entre les valeurs moyennes. *Acta Mathematica*, 30(1), 175–193.
- Kaplan, A. (1964). *The Conduct of Inquiry: Methodology for Behavioral Science*. Chandler Publishing.
- Lucas, R. E. (1976). Econometric policy evaluation: A critique. *Carnegie-Rochester Conference Series on Public Policy*, 1, 19–46.
- Mangel, M., & Samaniego, F. J. (1984). Abraham Wald's work on aircraft survivability. *Journal of the American Statistical Association*, 79(386), 259–263. (Reviewing Wald, A., 1943, Statistical Research Group, Columbia University.)
- Moltke, H. von (1871). *Über Strategie* (*On Strategy*), in *Militärische Werke*, Vol. II, Part 2, pp. 287–293. English translation in Hughes, D. J. (Ed.) (1993), *Moltke on the Art of War: Selected Writings*, Presidio Press.
- Rubin, D. B. (1974). Estimating causal effects of treatments in randomized and nonrandomized studies. *Journal of Educational Psychology*, 66(5), 688–701.
- Shannon, C. E. (1948). A mathematical theory of communication. *Bell System Technical Journal*, 27(3), 379–423; 27(4), 623–656.
- Simon, H. A. (1962). The architecture of complexity. *Proceedings of the American Philosophical Society*, 106(6), 467–482.
- Strathern, M. (1997). 'Improving ratings': Audit in the British University system. *European Review*, 5(3), 305–321.
- Sutton, R. S. (2019). *The Bitter Lesson*. http://www.incompleteideas.net/IncIdeas/BitterLesson.html
- von Neumann, J., & Morgenstern, O. (1944). *Theory of Games and Economic Behavior*. Princeton University Press.
- Wald, A. (1950). *Statistical Decision Functions*. Wiley.

[^moltke]: Moltke (1871) observed that detailed plans do not survive first contact with unexpected conditions (*"No plan of operations extends with any certainty beyond the first encounter with the enemy's main force"*; translation in Hughes, 1993).
