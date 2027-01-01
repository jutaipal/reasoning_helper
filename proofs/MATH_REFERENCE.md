# Mathematical Specifications and Compiler-Verified Lean 4 Proofs (F01–F47)

This document links every failure mode in [FAILURE_MODES.md](../FAILURE_MODES.md) (**F01–F47**) to its exact mathematical formulation and **compiler-verified Lean 4 proof** (pure Lean 4, zero external dependencies, zero `sorry`, standard axioms only).

## Re-verifying locally

```bash
lean proofs/FailureModesA_Discovery.lean
lean proofs/FailureModesB_Verification.lean
lean proofs/FailureModesC_Structure.lean
lean proofs/FailureModesD_Aggregation.lean
lean proofs/FailureModes_F43_CapabilityHorizon.lean
lean proofs/FailureModes_F44_Overabstraction.lean
lean proofs/FailureModes_F45_ScalarSummaryCompression.lean
lean proofs/FailureModes_F45_TaskSufficiency.lean
lean proofs/FailureModes_F46_UnsubtractedSmoothing.lean
lean proofs/FailureModes_F47_ChannelBandwidthEntropy.lean
lean optimal_active_learning/OptimalActiveLearning.lean
```

> **Scope discipline:** Each Lean 4 theorem machine-verifies the exact deductive mathematical core (finite probability, algebra, logic, or countermodel) explaining *why* the naive inference fails. Whether an empirical domain satisfies the assumptions of a given model (e.g., noise structure, causal DAG, or cost ratio) remains an empirical check outside the kernel.

---

## Category A — Discovery (Prevent False Negatives)

### F06
**Incomplete mental models / failure to iterate**
- **Mathematics:** Given a possibility space of size $n$ and an explicit enumeration of only $m < n$ states (`enum : Fin m → Fin n`), pigeonhole implies there exists an unrepresented state $w \notin \operatorname{im}(\text{enum})$ and a satisfiable mechanism $P(x) \equiv (x = w)$ that evaluates to `false` on every enumerated scenario while holding at $w$.
- **Lean 4 proof:** `FailureModesA.f06_incomplete_model_misses_valid_world` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Proves omission hides valid hypotheses; does not fix a psychological threshold for human working memory.

### F07
**Assumed optimality and premature trade-offs**
- **Mathematics:** For differentiable $F:\mathbb{R}^n\to\mathbb{R}^k$, a strict common improvement direction $v$ ($\nabla f_i(x)\cdot v > 0\;\forall i$) exists iff $0 \notin \operatorname{conv}\{\nabla f_i(x)\}$, equivalently $\gamma(x) = \min_{p\in\Delta_k}\|\sum_i p_i\nabla f_i(x)\| > 0$. In 2D, any full-row-rank Jacobian ($\det = a_1 b_2 - a_2 b_1 \neq 0$) admits an explicit joint-improvement direction; rank deficiency ($\det = 0$) does not imply conflict (identical gradients improve together); and under $L$-smoothness with step $t = \gamma/L$, every objective gains at least $t\gamma - Lt^2/2 = \gamma^2/(2L) > 0$. See also [TRADEOFFS.md](../TRADEOFFS.md) and [tradeoffs/STRONG_CONCAVITY.md](../tradeoffs/STRONG_CONCAVITY.md).
- **Lean 4 proof:** `FailureModesA.f07_strict_common_improvement_2d`, `FailureModesA.f07_rank_deficiency_not_tradeoff`, and `FailureModesA.f07_finite_smooth_simultaneous_gain` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean) (see also the Mathlib surjectivity sketch in [tradeoffs/Tradeoffs.lean](../tradeoffs/Tradeoffs.lean)).
- **Scope boundary:** Smooth unconstrained geometry; hard boundary constraints or nonconvexity can block feasible simultaneous steps.

### F09
**Non-significance as evidence of no effect**
- **Mathematics:** Under $z = \delta\sqrt{n}/\sigma$, any true nonzero effect $\delta > 0$ fails to cross critical threshold $z_{\text{crit}}$ whenever $n\delta^2 < z_{\text{crit}}^2\sigma^2$, while for any arbitrarily small $\delta > 0$ there exists a sample size $n$ that crosses any $z_{\text{crit}}$.
- **Lean 4 proof:** `FailureModesA.f09_nonsignificance_compatible_with_nonzero_effect` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Establishes logical non-equivalence of $p > \alpha$ and $\delta = 0$; equivalence testing requires an externally chosen $\Delta_{\min}$.

### F12
**Survivorship and publication bias**
- **Mathematics:** With $s > 0$ successes and $f > 0$ failures, observing only $f_{\text{obs}} < f$ failures strictly inflates the apparent success rate: $\frac{s}{s + f_{\text{obs}}} > \frac{s}{s + f}$ (exact cross-multiplied form $s(s + f_{\text{obs}}) < s(s + f)$).
- **Lean 4 proof:** `FailureModesA.f12_survivorship_inflates_apparent_rate` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Exact selection-bias direction when failures are selectively omitted; real selection processes can omit both successes and failures asymmetrically.

### F21
**Single-cause fixation / premature explanation**
- **Mathematics:** Two distinct mechanisms $H_1 \neq H_2$ can produce identical outputs on all observed contexts $S = \{0,1\}$ while making opposite predictions on an untested discriminating context $2$.
- **Lean 4 proof:** `FailureModesA.f21_observed_fit_does_not_uniquely_identify_cause` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Proves empirical underdetermination without a discriminating test; selecting which rivals are plausible requires domain knowledge.

### F23
**Conflating absence of evidence and evidence of absence**
- **Mathematics:** Under prior odds $p/q$ and detection probabilities $p_1/D$ ($H_1$) and $p_0/D$ ($H_0$), a negative result multiplies odds by $\frac{D - p_1}{D - p_0}$. When $p_1 = p_0$, posterior odds equal prior odds identically; whenever $p_1 < D$ and $p > 0$, positive posterior mass $p(D - p_1) > 0$ remains.
- **Lean 4 proof:** `FailureModesA.f23_zero_discrimination_negative_result_uninformative` and `FailureModesA.f23_imperfect_sensitivity_leaves_nonzero_mass` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Exact Bayes update; estimating actual assay sensitivity $p_1/D$ requires calibration experiments.

### F24
**False dichotomies and omitted quadrants**
- **Mathematics:** Restricting `Bool × Bool` to $\{(T,F), (F,T)\}$ omits both $(T,T)$ and $(F,F)$ and yields identical zero output for $a \land b$ and the constant `false` null across the entire dichotomy.
- **Lean 4 proof:** `FailureModesA.f24_dichotomy_omits_both_and_neither` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Proves structural blindness of exclusive dichotomies to conjunctions and null states.

### F30
**Premature closure / belief bias**
- **Mathematics:** Any bijection $\sigma : \alpha \to \beta$ (semantic relabelling) with inverse $\tau$ preserves both existential and universal truth identically: $(\exists a,\,P(a)) \leftrightarrow (\exists b,\,P(\tau b))$ and $(\forall a,\,P(a)) \leftrightarrow (\forall b,\,P(\tau b))$.
- **Lean 4 proof:** `FailureModesA.f30_semantic_relabeling_preserves_validity` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Proves formal invariance under relabelling; empirical prior plausibility can legitimately differ across domains once formally separated from deductive validity.

### F32
**Premature hypothesis rejection**
- **Mathematics:** If prior mass $p > 0$ and a low-power screen satisfies $2 \cdot \text{tpr} < D$ (power $< 50\%$), failing the screen retains positive posterior mass $p(D - \text{tpr}) > 0$ and discards strictly more true candidates than it passes ($p\cdot\text{tpr} < p(D - \text{tpr})$).
- **Lean 4 proof:** `FailureModesA.f32_low_power_screen_retains_majority_of_true_candidates` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean).
- **Scope boundary:** Exact accounting of screen misses; optimal deferral thresholds depend on downstream verification cost.

### F33
**Ambient versus intrinsic dimensionality**
- **Mathematics:** For resolution $m \ge 2$ and intrinsic dimension $k < X$, $m^k < m^X$, and 2-cycle active learning ($B_1 + m^k$) strictly beats 1-cycle exhaustive testing ($m^X$) whenever $B_1 < (m-1)m^k$, while failing when incompressible ($k = X$). See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](../THEORY_OF_EXPERIMENTAL_SCIENCE.md).
- **Lean 4 proof:** `FailureModesA.f33_intrinsic_space_strictly_smaller_than_ambient` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean); `OptimalActiveLearning.two_cycle_beats_do_all_on_compressible_system` and `OptimalActiveLearning.incompressible_boundary` in [OptimalActiveLearning.lean](../optimal_active_learning/OptimalActiveLearning.lean).
- **Scope boundary:** Requires actual compressibility $k < X$ and Stage-1 identifiability.

### F34
**One-factor-at-a-time dogma**
- **Mathematics:** Every OFAT perturbation around baseline yields zero response for $x_0 \land x_1$ (indistinguishable from `false`), and probing $< X$ coordinates cannot identify even 1-sparse mechanisms; a single simultaneous perturbation immediately separates $x_0 \land x_1$ from `false`. See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](../THEORY_OF_EXPERIMENTAL_SCIENCE.md).
- **Lean 4 proof:** `FailureModesA.f34_simultaneous_perturbation_detects_interaction` in [FailureModesA_Discovery.lean](FailureModesA_Discovery.lean); `OptimalActiveLearning.ofat_blind_to_interaction`, `OptimalActiveLearning.ofat_coordinate_scan_fails_below_X`, and `OptimalActiveLearning.wedge_never_optimal_any_concave_I` in [OptimalActiveLearning.lean](../optimal_active_learning/OptimalActiveLearning.lean).
- **Scope boundary:** Simultaneous perturbations require sufficient identifiability and signal-to-noise; randomisation alone does not guarantee identification.

---

## Category B — Verification (Prevent False Positives)

### F02
**Statistics-to-biology leap**
- **Mathematics:** Two distinct generative models (a direct causal mechanism vs. a null mechanism with confounded background) can produce the exact same observed $2\times 2$ contingency table, proving statistical enrichment alone does not uniquely identify mechanism.
- **Lean 4 proof:** `FailureModesB.f02_identical_enrichment_two_distinct_mechanisms` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Demonstrates observational equivalence; distinguishing mechanisms requires intervention, matched controls, or causal assumptions.

### F04
**Ecological fallacy (and atomistic converse)**
- **Mathematics:** Explicit two-group population where group means are strictly positively ordered ($\bar x_1 = 2 < 8 = \bar x_2$ and $\bar y_1 = 8 < 18 = \bar y_2$), while inside every group individual $(x, y)$ values are strictly negatively ordered.
- **Lean 4 proof:** `FailureModesB.f04_ecological_reversal_counterexample` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact countermodel disproving automatic cross-level inference.

### F08
**Independence as an unjustified default**
- **Mathematics:** For $n \ge 2$ variables with variance $V \ge C$ and pairwise covariance $C > 0$, $\operatorname{Var}(\sum X_i) = nV + n(n-1)C > nV$ and $\operatorname{Var}(\bar X) = \frac{V-C}{n} + C \ge C > 0$ for all $n$. Moreover, uniform $X \in \{-1,0,1\}$ with $Y = X^2$ has $\operatorname{Cov}(X,Y) = 0$ yet $P(X=0, Y=1) = 0 \neq \frac{1}{3}\cdot\frac{2}{3}$, proving zero covariance does not imply independence.
- **Lean 4 proof:** `FailureModesB.f08_equicorrelated_variance_floor` and `FailureModesB.f08_zero_covariance_does_not_imply_independence` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Does not assert all real variables are dependent; proves independence must be justified rather than assumed.

### F11
**Selection / collider bias**
- **Mathematics:** Independent uniform binary causes $A, B$ satisfy $P(A=1, B=1) = \frac{1}{4} = \frac{1}{2}\cdot\frac{1}{2}$. Conditioning on collider $S = (A \lor B)$ yields $P(A=1, B=1 \mid S) = \frac{1}{3} < \frac{4}{9} = P(A=1 \mid S)P(B=1 \mid S)$, creating negative association out of independent causes.
- **Lean 4 proof:** `FailureModesB.f11_collider_conditioning_induces_dependence` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact discrete collider counterexample; real selection models require drawing the domain causal DAG.

### F13
**Pseudoreplication**
- **Mathematics:** With $B \ge 1$ biological units (variance $V_b > 0$) each measured $T \ge 2$ times (technical variance $V_t$), true grand-mean variance is $\frac{V_b}{B} + \frac{V_t}{BT}$, exceeding naive pseudoreplicated variance $\frac{V_b + V_t}{BT}$ by $\frac{(T-1)V_b}{BT} > 0$.
- **Lean 4 proof:** `FailureModesB.f13_pseudoreplication_underestimates_variance` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact nested-variance identity under additive biological and technical variance components.

### F14
**Regression to the mean**
- **Mathematics:** Under $X_1 = \theta + \varepsilon_1$, $X_2 = \theta + \varepsilon_2$ with zero intervention, $\theta \in \{0,2\}$, and symmetric $\varepsilon \in \{-1, +1\}$, conditioning on extreme $X_1 = 3$ forces $\theta = 2$, yielding $\mathbb{E}[X_2 \mid X_1 = 3] = 2 < 3$ ($\mathbb{E}[X_2 - X_1 \mid X_1 = 3] = -1$).
- **Lean 4 proof:** `FailureModesB.f14_regression_to_mean_without_intervention` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact finite-population witness showing reversion without intervention.

### F15
**Confounding and reverse causation**
- **Mathematics:** In the structural causal model $A := C$, $B := C$ (no causal arrow $A \to B$), observational agreement is $100\%$ ($A = B$ everywhere) while interventional effect $B(\operatorname{do}(A=T), C) - B(\operatorname{do}(A=F), C) = 0$ identically.
- **Lean 4 proof:** `FailureModesB.f15_confounder_induces_association_without_causal_effect` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Demonstrates non-identifiability of causation from association alone.

### F16
**Multiple testing / researcher degrees of freedom**
- **Mathematics:** Across $K \ge 2$ independent null tests each at level $\alpha = a/d$ ($0 < a < d$), $(d - a)^K < (d - a)d^{K-1}$, proving $\text{FWER} = 1 - (1 - \alpha)^K > \alpha$ strictly.
- **Lean 4 proof:** `FailureModesB.f16_fwer_strictly_exceeds_nominal_alpha` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact bound for independent tests; dependent or adaptive tests require accounting for correlation and effective multiplicity $K_{\text{eff}}$.

### F17
**Data leakage and correlated evaluation splits**
- **Mathematics:** For any ground truth $y$ and training-membership predicate `inTrain`, a pure lookup memoriser achieves $100\%$ accuracy on leaked points (`inTrain x = true`) and $0\%$ accuracy on clean disjoint points (`inTrain x = false`).
- **Lean 4 proof:** `FailureModesB.f17_memorizer_perfect_on_leaked_zero_on_clean` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Extreme leakage bound; partial homology or batch leakage creates intermediate inflation that must be audited by provenance-clean splits.

### F18
**Base-rate neglect**
- **Mathematics:** With prevalence $\pi = p/D$, sensitivity $t/D$, and false-positive rate $f/D$, whenever $pt < (D - p)f$, $\text{PPV} = \frac{pt}{pt + (D - p)f} < \frac{1}{2}$ (e.g. $\pi = 1\%$, $\text{TPR} = 99\%$, $\text{FPR} = 5\%$ gives $99$ true vs. $495$ false positives).
- **Lean 4 proof:** `FailureModesB.f18_low_prevalence_majority_false_positives` and `FailureModesB.f18_concrete_rare_disease_example` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact Bayes' theorem; requires realistic external prevalence bounds $\pi$.

### F20
**Metric substitution / Goodhart effects**
- **Mathematics:** Explicit system where proxy $P$ and target $U$ rise together on $\{0,1\}$, yet optimising $P$ to its global maximum at state $2$ collapses $U$ strictly below baseline.
- **Lean 4 proof:** `FailureModesB.f20_proxy_optimum_degrades_target` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Shows monotonic proxy–target agreement in one regime does not guarantee alignment at the proxy optimum.

### F22
**Overconfidence from model expressivity**
- **Mathematics:** Whenever at least one domain point $u$ lies outside the training set, two distinct mechanisms $f_1 \neq f_2$ both achieve exact zero error on the entire training set while making opposite predictions at $u$.
- **Lean 4 proof:** `FailureModesB.f22_distinct_mechanisms_exact_fit_same_data` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Pure identifiability theorem; regularisation or prior structure narrows the hypothesis class but does not replace interventional tests.

### F25
**Dependence-blind null / permutation tests**
- **Mathematics:** Under $G$ independent clusters of identical size $m \ge 2$ (cluster variance $V > 0$), true null mean variance is $V/G$, whereas breaking clusters via iid shuffling shrinks null variance to $V/(Gm)$ by factor $m$.
- **Lean 4 proof:** `FailureModesB.f25_iid_shuffle_underestimates_clustered_null_variance` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact variance collapse for perfectly correlated clusters; partial within-cluster correlation produces an intermediate inflation factor $1 + (m-1)\rho$.

### F27
**Conditional reversal and necessary versus sufficient conditions**
- **Mathematics:** $(A \to B)$ does not entail $(B \to A)$ (countermodel $A=\bot, B=\top$), and $P(B \mid A) = 1$ is compatible with $P(A \mid B) = 1/10$.
- **Lean 4 proof:** `FailureModesB.f27_converse_not_entailed` and `FailureModesB.f27_conditional_probability_asymmetry` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact logical and probabilistic asymmetry.

### F31
**Correlated reviewer errors**
- **Mathematics:** For $k \ge 2$ reviewers with identical error $E$ (variance $V > 0$), consensus variance remains $V$ rather than dropping to $V/k$ as for independent reviewers ($V < kV$).
- **Lean 4 proof:** `FailureModesB.f31_identical_reviewers_zero_variance_reduction` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact boundary case ($\rho = 1$); partial reviewer correlation follows the equicorrelated floor in **F08**.

### F35
**Rediscovery of analysis-imposed information**
- **Mathematics:** Selecting subset $S = \{x : x_{i_0} = \text{true}\}$ on pure symmetric noise forces frequency $1$ at $i_0$ within $S$ regardless of any true mechanism, while comparing against an identically selected matched null yields zero excess ($k - k = 0$).
- **Lean 4 proof:** `FailureModesB.f35_selection_manufactures_apparent_enrichment_in_null` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Generalises **F03**; real adaptive pipelines require re-running every selection, clustering, and tuning step on the matched null.

### F42
**Error overestimation, post-selection error search, and tampering**
- **Mathematics:**
  1. **Winner's Curse / Type M threshold inflation:** For any finite non-negative estimator distribution $v_1,\dots,v_n$ and threshold $c$ with nontrivial selection ($0 < k_{\text{hit}} < n$), the conditional mean among threshold-crossing estimates strictly exceeds the unconditional mean: $\frac{1}{k_{\text{hit}}}\sum_{v_i \ge c} v_i > \frac{1}{n}\sum_i v_i$ (exact cross-multiplied proof for all finite distributions).
  2. **Deming Funnel Experiment Rule 2 (tampering doubles variance):** For any finite zero-mean deviation distribution $e_1,\dots,e_n$ ($\sum_i e_i = 0$), adjusting to cancel the previous independent deviation yields $\sum_{i,j} (e_i - e_j)^2 = 2n \sum_i e_i^2$, i.e. $\operatorname{Var}(e_t - e_{t-1}) = 2\operatorname{Var}(e)$ identically.
  3. **Adaptive search PPV drop:** Inflating effective false-alarm rate from $\alpha_{\text{single}}$ to $\alpha_{\text{eff}} > \alpha_{\text{single}}$ via unknown multiplicity $K_{\text{eff}}$ strictly lowers posterior defect probability $\text{PPV}$.
- **Lean 4 proof:** `FailureModesB.f42_winners_curse_threshold_inflation`, `FailureModesB.f42_deming_funnel_rule2_doubles_variance`, and `FailureModesB.f42_adaptive_search_lowers_defect_ppv` in [FailureModesB_Verification.lean](FailureModesB_Verification.lean).
- **Scope boundary:** Exact finite-distribution proofs of threshold inflation, Rule-2 variance doubling, and PPV reduction; estimating real $K_{\text{eff}}$ and baseline defect prevalence $\pi$ requires auditing the diagnostic pipeline and replicating on locked independent tests.

---

## Category C — Both: Structural Representation Errors

### F01
**UMI / objects versus kinds (type–token confusion)**
- **Mathematics:** For any mapping `kindOf : Fin N → Fin K` with $K < N$, pigeonhole guarantees two distinct tokens $t_1 \neq t_2$ share the same kind, so token count $N$ does not equal type cardinality $K$.
- **Lean 4 proof:** `FailureModesC.f01_token_count_exceeds_type_cardinality` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Exact cardinality separation; UMI collision and PCR-error models are assay-specific.

### F03
**Conditional representation / imposed structure (Jolma et al., Cell 2013 Fig. 1B)**
- **Mathematics:** Over length-$L$ DNA strings (`Fin L → Fin 4`), filtering by seed match $s(p) = b$ fixes position $p$ to $100\%$ base $b$ even in a completely uniform library, while every unfixed position $q \neq p$ attains all 4 bases freely.
- **Lean 4 proof:** `FailureModesC.f03_seed_selection_fixes_seed_position_leaves_flanks_free` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Proves seed-fixed positions carry zero independent specificity information without a matched selected null.

### F05
**Type I / Type II confusion and pathway coverage**
- **Mathematics:** Explicit confusion-matrix witnesses showing (1) $\text{FP} = 0$ with $0\%$ recall ($\text{TP} = 0, \text{FN} = 10$), and (2) $100\%$ known-positive recall ($\text{FN} = 0$) with $10\%$ precision ($\text{TP} = 10, \text{FP} = 90$).
- **Lean 4 proof:** `FailureModesC.f05_error_rates_are_independent_axes` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Proves independence of Type I and Type II axes across unconstrained classifiers.

### F10
**Irrelevant-context heuristic transfer**
- **Mathematics:** In base 10, $8 + d/9 = 9 \iff 8\cdot 9 + d = 81 \iff d = 9$. Thus $8.999\dots = 9$ while $8.888\dots = 80/9 < 9$ ($80 < 81$).
- **Lean 4 proof:** `FailureModesC.f10_eight_repeating_not_nine` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Exact arithmetic illustration of why breaking a rule's formal premise invalidates heuristic transfer.

### F19
**Simpson's paradox**
- **Mathematics:** Exact Charig et al. (1986) counts: Treatment A beats B in Stratum 1 ($81/87 > 234/270$) AND in Stratum 2 ($192/263 > 55/80$), yet loses overall ($273/350 < 289/350$).
- **Lean 4 proof:** `FailureModesC.f19_simpsons_paradox_exact_witness` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Proves trend reversal under pooling; deciding whether stratified or pooled is causally valid requires a causal DAG (confounder vs. mediator).

### F26
**Quantifier reversal**
- **Mathematics:** On `Bool` with $P(x,y) \equiv (x = y)$, $\forall x\,\exists y\,P(x,y)$ holds while $\exists y\,\forall x\,P(x,y)$ is false.
- **Lean 4 proof:** `FailureModesC.f26_quantifier_reversal_invalid` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Exact logical countermodel.

### F28
**Noncommutativity**
- **Mathematics:** For any $a \neq b$, $2(a^2 + b^2) - (a + b)^2 = (a - b)^2 > 0$ (strict Jensen gap between average-of-squares and square-of-average), and explicit $2\times 2$ matrices satisfy $(AB)_{0,0} = 2 \neq 1 = (BA)_{0,0}$.
- **Lean 4 proof:** `FailureModesC.f28_averaging_and_squaring_do_not_commute` and `FailureModesC.f28_matrix_multiplication_noncommutative` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Exact algebraic counterexamples; specific linear/affine operations can commute when verified.

### F29
**Invalid composition**
- **Mathematics:** Constraints $C_1(x) \equiv (1 \le x)$ and $C_2(x) \equiv (x \le 0)$ are each individually satisfiable, yet $C_1(x) \land C_2(x)$ is unsatisfiable.
- **Lean 4 proof:** `FailureModesC.f29_locally_valid_components_can_fail_jointly` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Exact countermodel proving local validity does not imply joint feasibility.

**Unobserved relationships.** The binary sequences `0010` and `0100` agree in length, endpoints, symbol counts and every adjacent pair count. Only one contains `001`. An estimator given exactly those lower-order summaries must be wrong on at least one sequence for that target. An intact observation of a discriminating triple suffices for this pair. This counterexample gives no universal sufficient order. If the first stage always meets the next stage's input contract on allowed inputs and the next stage always meets the output specification there, their composition is valid.

[Executable check](check_f29.py) enumerates all sixteen length-four binary sequences. It also tests two switches whose separate uptime counts hide whether they were ever on together. The paired logs determine joint uptime. Pair with the [F45](#f45) observation and readout audit.

### F36
**Context-bound correction / failure of structural transfer**
- **Mathematics:** If validity is governed by an invariant `Inv`, any invariant-preserving isomorphism transports validity cleanly (`InvA a₀ → InvB (iso a₀)`), whereas a near-match violating `Inv` fails despite arbitrary surface similarity.
- **Lean 4 proof:** `FailureModesC.f36_invariant_transfers_across_isomorphism_not_surface_tag` in [FailureModesC_Structure.lean](FailureModesC_Structure.lean).
- **Scope boundary:** Formal transport of invariants; identifying the true domain invariant requires scientific/mathematical analysis.

---

## Category D — Statistical Aggregation, Partitions & Complexity

### F37
**Individual reliability fallacy**
- **Mathematics:** For any single-observation variance $V > 0$ and target precision $\varepsilon > 0$, choosing $n > V/\varepsilon$ yields independent-sample mean variance $V/n < \varepsilon$ ($V < n\varepsilon$).
- **Lean 4 proof:** `FailureModesD.f37_aggregate_variance_beats_any_precision_bound` in [FailureModesD_Aggregation.lean](FailureModesD_Aggregation.lean).
- **Scope boundary:** Assumes zero bias and independent errors; see **F08** and **F40** for covariance/bias floors.

### F38
**Assumed completeness requirement**
- **Mathematics:** Under any balanced incomplete sampling design of $B$ samples over $N$ population units where each unit $i$ appears in $k$ samples ($\sum_b \text{inc}_{b,i} = k$, even for $k \ll B$), $\sum_b \sum_i \text{inc}_{b,i} x_i = k \sum_i x_i$, proving Horvitz–Thompson scaling $(B/k)\sum_i \text{inc}_{b,i} x_i$ is exactly unbiased without exhaustive coverage.
- **Lean 4 proof:** `FailureModesD.f38_horvitz_thompson_unbiased_incomplete_sampling` in [FailureModesD_Aggregation.lean](FailureModesD_Aggregation.lean).
- **Scope boundary:** Exact unbiasedness under known balanced inclusion probabilities; variance depends on sample size and design.

### F39
**Failure to recognise informational partitions**
- **Mathematics:** Distinct latent-object count partitions $(2, 2)$ and $(3, 1)$ share identical unlabelled total $4$ yet have strictly different collision statistics ($2^2 + 2^2 = 8 \neq 10 = 3^2 + 1^2$), proving grouping labels carry strict structural information at fixed read count.
- **Lean 4 proof:** `FailureModesD.f39_partition_labels_distinguish_profiles_with_identical_total` in [FailureModesD_Aggregation.lean](FailureModesD_Aggregation.lean).
- **Scope boundary:** Net gain in real assays must also weigh label collision rates, label errors, and read-budget overhead.

### F40
**Confusing random and systematic error**
- **Mathematics:** Under $\operatorname{MSE}(n) = b^2 + V_s + V_e/n$, systematic error $b^2 + V_s$ is never reduced below $b^2 + V_s$ for any $n \ge 1$ ($n(b^2+V_s) \le n(b^2+V_s) + V_e$), while independent error $V_e/n$ strictly shrinks from $n = 1$ to any $n \ge 2$ whenever $V_e > 0$.
- **Lean 4 proof:** `FailureModesD.f40_mse_systematic_floor_vs_random_averaging` in [FailureModesD_Aggregation.lean](FailureModesD_Aggregation.lean).
- **Scope boundary:** Exact additive MSE decomposition; real estimators may also exhibit non-additive error propagation.

### F41
**Confusing observed dimensionality with generative complexity**
- **Mathematics:** Any deterministic generator $G : \operatorname{Fin}(2^B) \to \operatorname{Fin}(2^D)$ from a $B$-bit input/seed space into a $D$-bit observed space with $B < D$ leaves at least one observable state unreachable (since $2^B < 2^D$). See also `OptimalActiveLearning.concept_compression_loses_distinctions` and `OptimalActiveLearning.no_exact_predictor_from_lossy_concepts`.
- **Lean 4 proof:** `FailureModesD.f41_generator_output_bounded_by_seed_bits` in [FailureModesD_Aggregation.lean](FailureModesD_Aggregation.lean).
- **Scope boundary:** Deterministic finite-state bit-counting bound; real biological systems also incorporate environmental inputs and stochasticity, and inside finite physical regimes restricted finite-precision MDL replaces uncomputable Kolmogorov complexity (see **F44**).

### F43
**Capability-horizon misclassification / temporal Bitter Lesson error**
- **Mathematics:** (a) *Information wall invariance:* if two distinct mechanisms $h_1 \neq h_2$ agree on every observational input ($\forall x,\; \operatorname{isObs}(x) \implies h_1(x) = h_2(x)$) and differ only on an interventional query $q$ ($h_1(q) \neq h_2(q)$), then every purely observational solver `futureSolver` — regardless of unbounded future compute or reasoning capability — outputs the identical verdict `futureSolver h1 = futureSolver h2` and cannot access $q$. (b) *Terrain vs. crutch dominance:* if a stronger future solver reduces solver error from `cCrutch` to `cFuture < cCrutch` while an unresolved data/evaluator gap `dataGap > 0` persists, allocating today's fixed budget to closing `dataGap` yields post-horizon error `cFuture < cFuture + dataGap` and `cFuture < cCrutch + dataGap`.
- **Lean 4 proof:** `FailureModesF43.f43_information_wall_immune_to_infinite_capability` and `FailureModesF43.f43_terrain_investment_strictly_dominates_brittle_crutch` in [FailureModes_F43_CapabilityHorizon.lean](FailureModes_F43_CapabilityHorizon.lean).
- **Scope boundary:** Exact identifiability and resource-allocation bounds given a true capability jump (`cFuture < cCrutch`) and persistent `dataGap > 0`; predicting *when* a specific model capability will arrive remains an empirical horizon judgement.

### F44
**Over-abstraction to unphysical idealisations (infinite / unbounded / continuum fallacy)**
- **Mathematics:** (a) *Finite computability:* on any finite non-empty bounded hypothesis box $0,\dots,N$ (modelling bounded length, precision $\epsilon$, and runtime $t_{\max}$), a constructive finite argmin always yields an exact global minimizer $\text{cost}(\text{argmin}) \le \text{cost}(i)\;\forall i \le N$, showing infinite-tape/halting uncomputability cannot arise inside a bounded physical regime. (b) *Finite-regime reversal of asymptotics:* for `errAsymptotic(N0, n) = (N0 + 1) + n` and `errFiniteRegime(n) = 2n`, asymptotic dominance holds for all $n > N_0 + 1$ yet strictly reverses at every realistic finite sample size $n \le N_0$. (c) *Bounded approximation vs. unbounded impossibility:* unbounded impossibility ($\forall c\,\exists n,\,c \neq n$) is logically compatible with an arbitrarily accurate ($\le \epsilon$, even exact) finite approximation on every bounded domain $n \le B$.
- **Lean 4 proof:** `FailureModesF44.f44_finite_bounded_optimum_computable`, `FailureModesF44.f44_asymptotic_dominance_reverses_at_finite_n`, and `FailureModesF44.f44_idealised_impossibility_does_not_veto_finite_approximation` in [FailureModes_F44_Overabstraction.lean](FailureModes_F44_Overabstraction.lean).
- **Scope boundary:** Proves that idealised infinite/asymptotic premises must be audited against the actual finite regime; does not replace finite-compute search complexity or finite-sample statistical bounds (which remain genuinely hard inside finite boxes).


### F45
**Scalar-summary compression / 1D metric blindness**
- **Mathematics:** (a) *Identical SSE/MSE/$R^2$ with arbitrarily large catastrophic spike:* on $n = k^2$ observations ($k \ge 2$), the bounded error profile $e_{\text{safe}}(i) = 1$ and the spike profile $e_{\text{cat}}(0) = k,\; e_{\text{cat}}(i>0) = 0$ have identical total squared error $\sum_{i<k^2} e^2 = k^2$ (hence identical MSE and $R^2$), yet $e_{\text{safe}}$ has zero catastrophic errors ($< k$) while $e_{\text{cat}}$ suffers an arbitrarily large spike $k$. (b) *High overall $R^2$ masks 100% rare-stratum failure:* for any non-zero rare/epistatic error `rareSSE > 0` and any target $R^2$ threshold $1 - 1/D$, choosing $n_{\text{common}} = \text{rareSSE}\cdot D + 1$ common points with variance $v_{\text{common}} \ge 1$ yields $R^2 > 1 - 1/D$ even while 100% of rare features fail catastrophically. (c) *Dimensional collapse of any scalar projection:* no scalar map $s : \operatorname{Fin}(M+1)^2 \to \operatorname{Fin}(M+1)$ ($M \ge 1$) is injective, so every 1D summary collapses strictly distinct multi-metric profiles `(overallErr, catastrophicErr)` that a vector of orthogonal metrics distinguishes.
- **Lean 4 proof:** `FailureModesF45.f45_identical_sse_catastrophic_tail_counterexample`, `FailureModesF45.f45_high_overall_r2_masks_total_rare_failure`, and `FailureModesF45.f45_scalar_projection_loses_multiobjective_distinction` in [FailureModes_F45_ScalarSummaryCompression.lean](FailureModes_F45_ScalarSummaryCompression.lean).
- **Scope boundary:** Proves scalar compression necessarily loses multi-dimensional error distinctions; does not prescribe domain-specific thresholds $\tau_{\text{cat}}$, which must be pre-specified from downstream scientific or safety consequences.

#### Task sufficiency and sensitivity at every scale

Given true task $T$, input $o$, frame $r$ and decision $j$, consider each of $o$, $r ∘ o$ and $j ∘ r ∘ o$ as a map $f$. Include all side information visible to the evaluator. The exact condition for recovering the task from $f$ is

$f(x)=f(y) ⇒ T(x)=T(y).$

Given a default for observations outside the image, this is equivalent to $T=d ∘ f$ for some decoder $d$. Fibre equality propagates forward. If observations already agree across a required difference, ask for another observation. If only the frame agrees, retain detail or change the frame. If only the verdict agrees, change the readout or threshold. A bijective change of coordinates preserves information. Even an identity representation permits a judge that counts parts and loses order. A unit error in one of $n$ coordinates has mean square $1/n$, below or equal to tolerance $1/k$ when $1<k≤n$. This is sensitivity at a stated resolution, distinct from exact equality.

Test matched whole changes, local edits and permutations preserving constituent counts. Test nuisance invariances too. A family of vetoes is sufficient on the specified critical relation if each critical pair has a witness and each witness vetoes. XOR passes both single-bit sensitivity tests while missing a double flip. No finite probe suite certifies unseen distinctions without a coverage assumption. A label-free discrepancy can prompt an audit. Semantic importance requires independent evidence.

[Lean 4 source](FailureModes_F45_TaskSufficiency.lean) · `f45_factor`, `f45_no_recovery`, `f45_first_loss`, `f45_order`, `f45_dilution`, `f45_coverage`, `f45_singletons_incomplete`. Deterministic maps only. Existence of a decoder says nothing about its computational cost.

### F46
**Unsubtracted smoothing / background-hypersphere contamination**
- **Mathematics:** (a) *Ratio dilution from unsubtracted background:* adding an unsubtracted positive background count $B > 0$ to true signal counts $S_1 > S_2 > 0$ strictly compresses relative contrast: $\frac{S_1 + B}{S_2 + B} < \frac{S_1}{S_2}$ (exact cross-multiplied inequality $(S_1 + B)S_2 < S_1(S_2 + B)$), and for any $D > 0$, $B \ge D(S_1 - S_2)$ forces $\frac{S_1 + B}{S_2 + B} \le 1 + 1/D$. (b) *Mean-only subtraction leaks fluctuation noise:* on a pure-noise coordinate ($S = 0$) with upward fluctuation $\varepsilon > 0$ ($O = B + \varepsilon$), rectified mean subtraction $\max(O - B, 0) = \varepsilon > 0$ leaks phantom feature weight, whereas subtracting the background plus calibrated noise shell $B + \tau$ ($\varepsilon \le \tau$) maps noise to exact `0`. (c) *Post-transform soft-shrinkage bias vs. support-gated denoising:* on any in-shell noise $n \le \tau$, both `softThresh` and `supportGate` output `0`, but on any strong signal $s > \tau$ ($\tau > 0$), `softThresh s tau = s - tau < s` introduces systematic downward bias $\tau > 0$ whereas `supportGate s tau = s` retains the exact unbiased signal. (d) *Noncommutativity with nonlinear transforms:* subtracting additive background $B > 0$ before squaring recovers $S^2$ identically, whereas subtracting $B^2$ after squaring leaves a strictly positive systematic cross-term $(S + B)^2 - B^2 = S^2 + 2SB > S^2$.
- **Lean 4 proof:** `FailureModesF46.f46_unsubtracted_smoothing_dilutes_signal_ratio`, `FailureModesF46.f46_mean_only_subtraction_leaks_noise_shell_eliminates_it`, `FailureModesF46.f46_post_transform_soft_shrinkage_adds_systematic_bias`, and `FailureModesF46.f46_background_subtraction_does_not_commute_with_nonlinear_transform` in [FailureModes_F46_UnsubtractedSmoothing.lean](FailureModes_F46_UnsubtractedSmoothing.lean).
- **Scope boundary:** Establishes exact algebraic and order-of-operations invariants for additive background contamination; estimating the true background model $B$ and noise-shell radius $z$ remains a domain- and sample-calibrated statistical step.

### F47
**Information-theoretic blindness / uncalibrated channel width & low-entropy test design**
- **Mathematics:** (a) *Exact Shannon binary entropy maximum at 50/50:* for all positive $a, b \in \mathbb{N}$ ($p = a/(a+b)$), $H_2(p) \le 1 \iff (a+b)^{a+b} \le 2^{a+b} a^a b^b$, with equality iff $a = b$ ($p = 1/2$) and strict inequality $(a+b)^{a+b} < 2^{a+b} a^a b^b$ whenever $a \neq b$. (b) *Uncertainty & efficiency collapse of skewed tests:* partitioning $N = 2m$ hypotheses into $(k, N-k)$ with $k \neq m$ strictly increases both worst-case remaining count ($m < \max(k, N-k)$) and expected remaining count ($k^2 + (N-k)^2 = 2m^2 + 2(k-m)^2 > 2m^2$); concretely, at 95%/5% ($p = 1/20$), three independent tests together return strictly less than one 50/50 test ($3 H_2(1/20) < 1 \iff 20^{60} < 2^{20} \cdot 19^{57}$). (c) *Channel-width cap:* $R$ queries over a $B$-outcome channel ($\log_2 B$ bits/query) distinguish at most $B^R$ hypotheses ($B^R < N \implies \exists h_1 \neq h_2$ with identical transcript). (d) *Saturated zero-capacity tests:* any constant-outcome test ($p \in \{0, 1\}$) resolves zero distinctions across any $R$.
- **Lean 4 proof:** `FailureModesF47.f47_shannon_binary_entropy_strictly_maximized_at_half`, `FailureModesF47.f47_skewed_test_efficiency_collapse`, `FailureModesF47.f47_channel_width_caps_distinguishable_hypotheses`, and `FailureModesF47.f47_constant_outcome_test_zero_information` in [FailureModes_F47_ChannelBandwidthEntropy.lean](FailureModes_F47_ChannelBandwidthEntropy.lean).
- **Scope boundary:** Proves exact information-theoretic limits for symmetric uncertainty reduction; under strongly asymmetric error costs or noisy readouts, maximise expected mutual information $I(\Theta; Y)$ or value-of-information per unit cost rather than raw marginal entropy $H(Y)$ alone.
