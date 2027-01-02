# Reasoning failure modes

Categorised by where the principal downstream harm occurs: missed discoveries (false negatives), unsupported accepted claims (false positives), or both. Stable IDs F01–F32 retain the previous catalogue numbering; F33–F53 add dimensionality, perturbation design, oblique identifiability / direct-measurement fixation, imposed-information concerns, transfer, informative partitions, generative complexity, error overestimation / tampering, capability-horizon triage, over-abstraction to unphysical idealisations, scalar-summary compression, unsubtracted smoothing / background-hypersphere contamination, information-theoretic channel-width & maximum-entropy test design, false sphericality, and the four iterative/structural graph-complexity blind spots (**F50–F53**); **Section E (`F54–F56`)** separates the higher-complexity **Beyond-2-Body Graph Frontier** (`#P` degeneracy counting, NP-hard `Min-Cut` system boundaries, and hypergraph/sheaf obstructions; see [GRAPH_TO_ERRORS_UNIFIED_THEORY.md](GRAPH_TO_ERRORS_UNIFIED_THEORY.md)). These are operational priorities, not mutually exclusive psychological categories or measured rates. All layers should know the rules relevant to their task; do not require exhaustive expensive verification before a candidate can be proposed.

## Paired format: Rule of thumb + Formal check + Lean 4 proof

Every entry below pairs three elements **strictly inline**:

- **Rule of thumb:** a short, memorable trigger (cognitive forcing cue; Croskerry, 2003; Gigerenzer & Gaissmaier, 2011) designed for fast recall during live work. It is deliberately compact and **imperfect on its own**.
- **Formal check:** the exact logical, statistical, or experimental condition that resolves the trigger so that reading both leaves no ambiguity.
- **Math & Lean 4 proof:** direct link to the exact equations in [proofs/MATH_REFERENCE.md](proofs/MATH_REFERENCE.md) and the **compiler-verified Lean 4.37.1 theorem(s)** in `proofs/` (pure Lean 4, zero external dependencies, zero `sorry`, standard axioms only).

**Why they are never split into separate files:** detaching memorable heuristics from their formal validity conditions invites heuristic over-generalisation (**F10**), context-bound misfires (**F36**), and premature rejection (**F32**). Always use the rule of thumb to pause, the formal check to decide, and the math/Lean 4 proof to inspect exact premises and boundaries.

---

## A. Discovery: prevent false negatives (highest priority for lower-level agents)

These errors can prevent true hypotheses from ever reaching review. The agent should systematically broaden the candidate set, retain unusual possibilities and distinguish failure to detect from evidence against. A candidate remains provisional.

- **F06. Incomplete mental models / failure to iterate.** Considering only explicit scenarios rather than systematically enumerating alternatives and revising the model. *Established broad phenomenon; specific explanation (e.g. a precise second-order-logic threshold in natural language) remains speculative (Johnson-Laird, 2010).*
  - **Rule of thumb:** *What you didn't write down can still be true — draw the full possibility table before reasoning.*
  - **Formal check:** Construct a complete outcome matrix, explicit countermodels, quantified propositions, and counterfactuals; iterate the representation whenever boundary cases appear.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f06](proofs/MATH_REFERENCE.md#f06) · `f06_incomplete_model_misses_valid_world` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Omitted possible worlds hide valid candidates.

- **F24. False dichotomies and omitted quadrants.** Considering A or B while ignoring both, neither, interactions, or latent third factors.
  - **Rule of thumb:** *Whenever a problem sounds like "A or B," immediately ask about "both," "neither," and a hidden C.*
  - **Formal check:** Enumerate the full truth table — $\{A \land \neg B,\; \neg A \land B,\; A \land B,\; \neg A \land \neg B\}$ plus interaction terms and latent confounders — and identify which cells lack discriminating experiments.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f24](proofs/MATH_REFERENCE.md#f24) · `f24_dichotomy_omits_both_and_neither` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Missing cases never enter the search.

- **F21. Single-cause fixation / premature explanation.** Treating a plausible explanation as uniquely supported without contrasting alternatives.
  - **Rule of thumb:** *Never stop at the first story that fits the data — fitting a fact is cheap, ruling out rivals is what counts.*
  - **Formal check:** Formulate at least two mechanistically distinct hypotheses $H_1, H_2$ compatible with current data, derive an observable $O$ with $P(O \mid H_1) \neq P(O \mid H_2)$, and run that discriminating measurement.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f21](proofs/MATH_REFERENCE.md#f21) · `f21_observed_fit_does_not_uniquely_identify_cause` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** A plausible explanation crowds out alternatives.

- **F30. Premature closure / belief bias.** A convincing explanation or familiar conclusion halts search before unfamiliar valid alternatives are represented.
  - **Rule of thumb:** *The more familiar a conclusion feels, the harder you should try to state it in unfamiliar symbols.*
  - **Formal check:** Strip domain labels and test a formally equivalent problem with neutral or unfamiliar semantic content; keep search open until competing models are evaluated under identical formal criteria.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f30](proofs/MATH_REFERENCE.md#f30) · `f30_semantic_relabeling_preserves_validity` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Familiarity prevents exploration of less familiar valid explanations.

- **F32. Premature hypothesis rejection.** Treating a candidate that fails a low-power or heuristic screen as disproven.
  - **Rule of thumb:** *Failing a cheap filter is a "not yet," never a disproof.*
  - **Formal check:** Separate *contradicted on adequate evidence* from *unresolved* or *deferred* due to low power, assay limits, or compute/budget caps; measure discovery recall separately from final precision and preserve deferred candidates with explicit reactivation conditions.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f32](proofs/MATH_REFERENCE.md#f32) · `f32_low_power_screen_retains_majority_of_true_candidates` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Weak evidence is mistaken for disproof.

- **F09. Non-significance as evidence of no effect.** Treating failure to reject a null hypothesis as proof that the null is true. *Established.*
  - **Rule of thumb:** *Never read $p > 0.05$ as "zero effect" — ask how large an effect could still hide inside the noise.*
  - **Formal check:** Report point estimates and confidence/credible intervals in meaningful units, statistical power (or minimal detectable effect at $1 - \beta$), equivalence bounds (e.g. TOST against the smallest scientifically relevant effect $\Delta_{\min}$), and estimator precision.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f09](proofs/MATH_REFERENCE.md#f09) · `f09_nonsignificance_compatible_with_nonzero_effect` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Low statistical power excludes real effects.

- **F23. Conflating absence of evidence and evidence of absence.** Treating non-detection as negative evidence when the observation was unlikely even under the hypothesised effect.
  - **Rule of thumb:** *Not seeing something only rules it out if you would almost surely have seen it were it there.*
  - **Formal check:** Calculate detection probability $P(\text{detect} \mid H_1)$ under the alternative; a negative outcome shifts odds by the likelihood ratio $\frac{1 - P(\text{detect} \mid H_1)}{1 - P(\text{detect} \mid H_0)}$, which is near $1$ (uninformative) whenever sensitivity is low.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f23](proofs/MATH_REFERENCE.md#f23) · `f23_zero_discrimination_negative_result_uninformative`, `f23_imperfect_sensitivity_leaves_nonzero_mass` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Non-detection is used as an unjustified veto.

- **F07. Assumed optimality and premature trade-offs.** Treating observed conflicting objectives as a fundamental frontier without testing whether common improvement directions remain. *See [TRADEOFFS.md](TRADEOFFS.md); broad dynamic principle remains a hypothesis.*
  - **Rule of thumb:** *Never accept a trade-off as a law of nature until you have tested a move that improves both.*
  - **Formal check:** Test for a strict common improvement direction $v$ with $\nabla f_i(x)\cdot v > 0\;\forall i$, quantify the common-improvement margin $\gamma(x) = \min_{p \in \Delta_k} \|\sum_i p_i \nabla f_i(x)\|$, and separate true hard constraints from distance to local Pareto stationarity.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f07](proofs/MATH_REFERENCE.md#f07) · `f07_strict_common_improvement_2d`, `f07_rank_deficiency_not_tradeoff`, `f07_finite_smooth_simultaneous_gain` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean); see also [TRADEOFFS.md](TRADEOFFS.md).
  - **Priority rationale:** Potential joint improvements are never attempted.

- **F12. Survivorship and publication bias.** Inferring mechanism or success rates from visible successes while missing failed trials, unpublished negatives, or discarded model runs.
  - **Rule of thumb:** *Never judge a method by its survivors alone — count the graveyard too.*
  - **Formal check:** Reconstruct the full selection process and denominator (all attempted trials, discarded runs, and unpublished negatives), and model $P(\text{observed} \mid \text{outcome})$ before estimating rates or mechanisms.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f12](proofs/MATH_REFERENCE.md#f12) · `f12_survivorship_inflates_apparent_rate` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean).
  - **Priority rationale:** Unseen failures or mechanisms disappear from the evidence base.

- **F33. Ambient versus intrinsic dimensionality.** Assuming every input variable or possible interaction requires separate inference merely because the ambient problem is high-dimensional. *See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md).*
  - **Rule of thumb:** *A million knobs do not mean a million independent rules — check for a low-dimensional mechanism before surrendering to combinatorial scale.*
  - **Formal check:** Distinguish ambient dimension $X$ from intrinsic predictive dimension $k \ll X$; compare sparse, low-order, modular, or latent models against dense/unstructured baselines under matched sampling budgets, while preserving supported rare residual mechanisms.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f33](proofs/MATH_REFERENCE.md#f33) · `f33_intrinsic_space_strictly_smaller_than_ambient` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean); see also `two_cycle_beats_do_all_on_compressible_system` in [OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean).
  - **Priority rationale:** Treating all ambient dimensions as essential causes premature rejection of promising search strategies.

- **F34. One-factor-at-a-time dogma.** Rejecting simultaneous randomised or factorial perturbations as inherently unable to identify mechanisms.
  - **Rule of thumb:** *Never reject moving many knobs at once just because they vary together — moving one knob at a time is blind to interactions.*
  - **Formal check:** Compare randomised simultaneous, factorial, and multi-context designs against one-factor-at-a-time (OFAT) on identifiability, interaction sensitivity (e.g. $x_0 \land x_1$ yields zero OFAT signal around baseline), and budget-matched information gain; follow wide discovery with targeted confirmation without mistaking randomisation for guaranteed identification.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f34](proofs/MATH_REFERENCE.md#f34) · `f34_simultaneous_perturbation_detects_interaction` in [FailureModesA_Discovery.lean](proofs/FailureModesA_Discovery.lean); see also `ofat_blind_to_interaction`, `wedge_never_optimal_any_concave_I` in [OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean).
  - **Priority rationale:** Real interactions and reusable general rules may never be tested.

- **F48. Direct-measurement fixation / oblique identifiability blindness.** Requiring every experiment to directly isolate the exact target variable or answer the exact question in isolation — discarding cheap, mixed ("oblique") proxies or public datasets as "confounded" while repeating expensive "directly on-topic" assays along angles already spanned by existing data. *Measurement-side dual of **F34** (simultaneous perturbation) and multivariate generalisation of **F47** (Shannon channel width); see [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md).*
  - **Rule of thumb:** *An experiment doesn't have to directly measure the exact variable you care about — any cheap mixed ("oblique") readout at a new angle from what you already know solves for the target jointly; always load free/existing data into your covariance first.*
  - **Formal check:** Condition posterior precision $\Lambda = \Lambda_0 + \sum_j n_j p_j v_j v_j^\top$ ($\Sigma = \Lambda^{-1}$) on all existing and zero-cost/public datasets first (Wave 0); rank candidate measurements by goal-oriented marginal EIG or target-variance drop per unit cost ($\Delta I_m / c_m$ via $v_m^\top \Sigma v_m$ or $\Delta\operatorname{tr}(T\Sigma T^\top)/c_m$), not standalone alignment $|v_m^\top u|$ with target $u$; flag collinear repeats with low angle-break efficiency $\sin^2(\psi - \phi)$. **Scope boundary:** oblique inversion fails if the mixing angle $v_m$ has unmodelled bias (**F20**), so track explicit provenance (`assumed` vs. `estimated_cross_fitted` vs. `experimentally_demonstrated`) and anchor uncertain mixing angles with a calibration check.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f48](proofs/MATH_REFERENCE.md#f48) · `f48_oblique_pair_uniquely_identifies_target`, `f48_collinear_repeat_fails_to_identify`, `f48_oblique_orthogonal_breaks_confound_strictly_better_than_direct`, `f48_wave0_existing_data_monotonically_reduces_uncertainty`, and `f48_misspecified_mixing_angle_biases_oblique_inversion` in [FailureModes_F48_ObliqueIdentifiability.lean](proofs/FailureModes_F48_ObliqueIdentifiability.lean).
  - **Priority rationale:** Demanding isolated "exact" measurements rejects 10–100× cheaper oblique proxies and public datasets (FN) while wasting experimental budget on collinear repeats.

---

## B. Verification: prevent false positives (highest priority for higher-level agents)

These errors can turn attractive but invalid ideas into accepted conclusions. Review demands formally valid inference and evidence appropriate to the claim; agreement or plausibility alone is insufficient. Retain unresolved candidates rather than rejecting them on missing evidence.

- **F02. Statistics-to-biology leap.** Treating statistical enrichment, or lack thereof, as direct evidence of biological mechanism or its absence. *Established inference concern.*
  - **Rule of thumb:** *A significant number is a measurement fact, not a mechanism.*
  - **Formal check:** Write separate statements for (1) raw measurement, (2) statistical test and null model, (3) power and effect size, (4) causal inference, and (5) biological interpretation; explicitly check assay sensitivity and background confounding at each step.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f02](proofs/MATH_REFERENCE.md#f02) · `f02_identical_enrichment_two_distinct_mechanisms` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Association is promoted to mechanism.

- **F04. Ecological fallacy (and atomistic converse).** Inferring individual-level associations from group-level summaries, or conversely projecting individual relationships onto aggregates. *Established.*
  - **Rule of thumb:** *What holds for group averages need not hold for any individual in the group (and vice versa).*
  - **Formal check:** Specify the exact aggregation level of both observations and claims; test individual-level conclusions on appropriately matched individual data (or specify an explicit cross-level aggregation model).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f04](proofs/MATH_REFERENCE.md#f04) · `f04_ecological_reversal_counterexample` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Group-level observations become unsupported individual claims.

- **F08. Independence as an unjustified default.** Treating independence as a methodological convention rather than a mathematical hypothesis; real variables, samples, and model errors frequently share origins or constraints, and tiny positive covariance can destroy nominal precision at large $n$. *Established statistical concern; universality of dependence is not assumed.*
  - **Rule of thumb:** *Never assume observations are independent just because nothing looks correlated — ask what origin or constraint they share.*
  - **Formal check:** State the asserted factorisation $P(X_1,\dots,X_n)=\prod_i P(X_i)$ and its justification for the actual variables, errors, or experimental units; bound cumulative covariance ($\operatorname{Var}(\bar X)=\frac{\sigma^2}{n}[1+(n-1)\bar\rho]$ does not vanish as $n\to\infty$ when $\bar\rho>0$), use dependence-aware or blocked/clustered inference and sensitivity analysis, and never equate zero linear correlation with independence.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f08](proofs/MATH_REFERENCE.md#f08) · `f08_equicorrelated_variance_floor`, `f08_zero_covariance_does_not_imply_independence` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Multiple dependent observations are mistakenly treated as independent evidence.

- **F11. Selection / collider bias.** Conditioning on inclusion in a dataset or on a common effect induces an association absent in the population.
  - **Rule of thumb:** *Filtering on a shared consequence can manufacture a correlation out of thin air.*
  - **Formal check:** Draw the causal DAG including the selection/inclusion node $S$; verify whether conditioning on $S$ (or any descendant of a collider $A \to S \leftarrow B$) opens a spurious path, and model or adjust for selection probabilities explicitly.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f11](proofs/MATH_REFERENCE.md#f11) · `f11_collider_conditioning_induces_dependence` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Selection-induced association is accepted as real.

- **F13. Pseudoreplication.** Treating technical replicates or nested subsamples as independent biological replicates.
  - **Rule of thumb:** *Measuring the same sample ten times does not give you ten independent samples.*
  - **Formal check:** Specify the true independent experimental unit at which treatment or sampling occurred; aggregate nested measurements or apply hierarchical/cluster-aware inference with effective degrees of freedom matched to biological units.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f13](proofs/MATH_REFERENCE.md#f13) · `f13_pseudoreplication_underestimates_variance` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Inflated replicate counts exaggerate certainty.

- **F14. Regression to the mean.** Misattributing natural reversion following extreme observations to an intervention.
  - **Rule of thumb:** *After an extreme reading, the next reading drifts back toward average even if you do nothing.*
  - **Formal check:** Compare post-selection shifts against an untreated control selected by the identical extreme threshold (or model measurement-error attenuation $\mathbb{E}[X_2 - X_1 \mid X_1] = -(1-\rho)(X_1-\mu)$) before crediting an intervention.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f14](proofs/MATH_REFERENCE.md#f14) · `f14_regression_to_mean_without_intervention` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Natural reversion is misattributed to intervention.

- **F15. Confounding and reverse causation.** Interpreting an observed association as a causal effect without separating common causes and directionality.
  - **Rule of thumb:** *Seeing A move with B never tells you whether A drives B, B drives A, or C drives both.*
  - **Formal check:** Specify an explicit causal estimand (e.g. $\mathbb{E}[Y \mid \operatorname{do}(A=a)]$), identification design (randomisation, intervention, instrumental variable, or valid adjustment set), temporal directionality, and negative controls.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f15](proofs/MATH_REFERENCE.md#f15) · `f15_confounder_induces_association_without_causal_effect` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Association is accepted as causal.

- **F16. Multiple testing / researcher degrees of freedom.** Selecting hypotheses, features, or thresholds after observing the same data and reporting unadjusted significance.
  - **Rule of thumb:** *Count every path you looked down, not just the one you kept.*
  - **Formal check:** Predefine primary contrasts, log all data-dependent selection and tuning steps ($K_{\text{eff}}$), control family-wise error rate (FWER) or false discovery rate (FDR), or confirm on an untouched independent split.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f16](proofs/MATH_REFERENCE.md#f16) · `f16_fwer_strictly_exceeds_nominal_alpha` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Selected noise is declared signal.

- **F17. Data leakage and correlated evaluation splits.** Apparent out-of-sample performance caused by train/test overlap, correlated samples, shared origin, sequence similarity, or preprocessing/selection using the test set.
  - **Rule of thumb:** *If the test set shares genes, donors, sequences, or preprocessing with training, your benchmark is grading its own memory.*
  - **Formal check:** Split strictly by biological independence, homology/similarity cluster, and experimental provenance; fit every scaler, selector, and hyperparameter strictly inside training folds and benchmark against leakage-resistant baselines.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f17](proofs/MATH_REFERENCE.md#f17) · `f17_memorizer_perfect_on_leaked_zero_on_clean` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Contamination inflates apparent generalisation.

- **F18. Base-rate neglect.** Ignoring prevalence when translating sensitivity and specificity into the probability that a positive prediction is true.
  - **Rule of thumb:** *A sharp test on a rare target still produces mostly false alarms.*
  - **Formal check:** Compute posterior predictive value explicitly with prior prevalence $\pi$: $\text{PPV} = \frac{\pi \cdot \text{TPR}}{\pi \cdot \text{TPR} + (1 - \pi)\cdot \text{FPR}}$, and report sensitivity across plausible bounds on $\pi$.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f18](proofs/MATH_REFERENCE.md#f18) · `f18_low_prevalence_majority_false_positives`, `f18_concrete_rare_disease_example` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Posterior confidence is overstated.

- **F20. Metric substitution / Goodhart effects.** Optimising an easy proxy while silently losing the property of interest.
  - **Rule of thumb:** *The moment you optimise a convenient proxy, assume it is silently drifting away from what you actually care about.*
  - **Formal check:** Pair every proxy metric with independent audits of the true target outcome, tail/rare failure modes, and out-of-distribution stress tests.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f20](proofs/MATH_REFERENCE.md#f20) · `f20_proxy_optimum_degrades_target` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Proxy performance is mistaken for target success.

- **F22. Overconfidence from model expressivity.** Treating a flexible model's predictive fit as proof that its internal features correspond to genuine mechanisms.
  - **Rule of thumb:** *A flexible model fitting the curve proves it can mimic the data, not that its parts are real mechanisms.*
  - **Formal check:** Test claimed internal mechanisms with targeted interventions, ablations, null-feature rejection, replication on independent datasets, and comparison against simpler parameterisations.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f22](proofs/MATH_REFERENCE.md#f22) · `f22_distinct_mechanisms_exact_fit_same_data` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Predictive fit is mistaken for mechanistic truth.

- **F25. Dependence-blind null / permutation tests.** Permuting labels or inputs in ways that destroy valid nuisance dependencies and manufacture invalid p-values.
  - **Rule of thumb:** *If your shuffle breaks the real structure of the data, your null will make almost anything look significant.*
  - **Formal check:** Verify exchangeability under $H_0$; preserve all nuisance dependencies (blocks, clusters, temporal/spatial autocorrelation, sequence dinucleotide/repeat composition, and batch provenance) in every permutation or simulated null.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f25](proofs/MATH_REFERENCE.md#f25) · `f25_iid_shuffle_underestimates_clustered_null_variance` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Invalid null distributions create misleading evidence.

- **F27. Conditional reversal and necessary versus sufficient conditions.** Confusing $P(A \mid B)$ with $P(B \mid A)$ or treating $A \Rightarrow B$ as entailing $B \Rightarrow A$.
  - **Rule of thumb:** *Never read "if A then B" backwards — most wet streets are from rain, but not every cloudy day rains.*
  - **Formal check:** Evaluate both directions separately: relate $P(A \mid B)$ and $P(B \mid A)$ via base rates ($P(A \mid B)=P(B \mid A)P(A)/P(B)$), and test necessity ($B \Rightarrow A$) independently from sufficiency ($A \Rightarrow B$).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f27](proofs/MATH_REFERENCE.md#f27) · `f27_converse_not_entailed`, `f27_conditional_probability_asymmetry` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** An invalid converse is accepted.

- **F31. Correlated reviewer errors.** Treating agreement between agents with shared priors, training data, or heuristics as independent verification.
  - **Rule of thumb:** *Two agents trained on the same priors agreeing with each other is an echo, not independent proof.*
  - **Formal check:** Treat correlated reviewer agreement as non-independent; require external evidence, executable tests, independent data, or machine-checked formal verification.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f31](proofs/MATH_REFERENCE.md#f31) · `f31_identical_reviewers_zero_variance_reduction` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** Correlated judgement is treated as independent corroboration.

- **F35. Rediscovery of analysis-imposed information.** Generalising F03 beyond sequence analysis: features used to select, cluster, label, align, or constrain objects reappear in the output without supplying new evidence about the world. Conditioning-induced patterns can be real properties of the selected subset without demonstrating the proposed mechanism.
  - **Rule of thumb:** *Never trust a pattern until you run the exact same pipeline on matched noise and watch it disappear.*
  - **Formal check:** Track the provenance of each claimed feature; construct a mechanism-free generative null, run the *entire* adaptive analysis (including selection, tuning, and labelling) on that null, and compare independently measured consequences.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f35](proofs/MATH_REFERENCE.md#f35) · `f35_selection_manufactures_apparent_enrichment_in_null` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** A representation's built-in assumptions are reported as empirical discoveries.

- **F42. Error overestimation, post-selection error search, and tampering.** Attributing a flagged anomaly or false positive directly to a defect in the method when the alarm arose from a mismatched null/background, faulty diagnostic, common-cause noise, or adaptive error search — and then patching what is not wrong. *Established statistical and process-control foundations (Shewhart, 1931; Deming, 1986; Ioannidis, 2008; Gelman & Carlin, 2014; Berk et al., 2013; Zöllner & Pritchard, 2007); operational rule of thumb is a project heuristic.*
  - **Rule of thumb:** *If you think you spotted an error, you have — either a real error in the outcome, or the error of mistakenly thinking there is one. Never blame or patch the method from a flagged outcome alone; audit the whole process (outcome, diagnostic, null, and search).*
  - **Formal check:** Treat every alarm as a joint output of *(system, data, null/background, evaluator, adaptive search path)*. Account for unknown effective multiplicity $K_{\text{eff}}$ from adaptive search (garden of forking paths; Gelman & Loken, 2013/2014), low baseline defect prevalence $\pi$ keeping $\text{PPV} = \frac{\pi(1-\beta)}{\pi(1-\beta)+(1-\pi)\alpha_{\text{eff}}}$ small, Winner's Curse / Type M exaggeration conditional on crossing an attention or significance threshold ($\mathbb{E}[|\hat{\delta}| \mid |\hat{\delta}| > c] > |\delta|$), and tampering variance inflation when adjusting a stable process to common-cause noise (cancelling the last independent deviation doubles variance: $\operatorname{Var}(e_t - e_{t-1}) = 2\sigma^2$). Separate error discovery from confirmation by replicating on a locked, independent, or pre-specified test and a matched null. Require a **higher evidentiary bar to modify a validated system** than to flag a suspect: verify net improvement on both the flagged case and out-of-sample/null regression controls before patching.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f42](proofs/MATH_REFERENCE.md#f42) · `f42_winners_curse_threshold_inflation`, `f42_deming_funnel_rule2_doubles_variance`, `f42_adaptive_search_lowers_defect_ppv` in [FailureModesB_Verification.lean](proofs/FailureModesB_Verification.lean).
  - **Priority rationale:** False-positive error attribution triggers over-correction (tampering) that degrades working parts of a system.

---

## C. Both: structural representation errors (check early, audit formally at review)

These failures can either omit a true possibility or manufacture a false one. Discovery should use quick explicit representations without over-filtering; verification should check the representation itself and its implications.

- **F01. UMI / objects versus kinds (type–token confusion).** Confusing the number of observed objects, molecules, or reads with the number of distinct types or mechanisms. Unique molecular identifiers estimate distinct original molecules under specific experimental assumptions; they do not directly count distinct sequence classes or biological mechanisms. *Illustrative domain-specific observation.*
  - **Rule of thumb:** *Never confuse how many copies you counted with how many distinct kinds exist.*
  - **Formal check:** Explicitly define the identity/equivalence relation and denominator for each count; separate token multiplicity (reads or UMI-estimated molecules) from type cardinality (distinct classes or mechanisms).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f01](proofs/MATH_REFERENCE.md#f01) · `f01_token_count_exceeds_type_cardinality` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Wrong counting units can omit genuine types or inflate their support.

- **F03. Conditional representation / imposed structure (Jolma et al., Cell 2013 Fig. 1B).** In a seed-matched set, counting bases fixed by the matching procedure as independent evidence for specificity is circular: the BARHL2 seed `TAATTG` alignment looks specific even in the cycle-0 input library, whereas multinomial variable-position counts remove that imposed structure. An alignment can still be appropriate if evaluated against an identically selected matched null. *Figure supplied by project author.*
  - **Rule of thumb:** *Never count the filter you used to pick the data as evidence that the data matched your filter.*
  - **Formal check:** Reconstruct how each observation entered the representation; use conditional variable-position counts or a matched null that repeats the exact selection and preprocessing steps.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f03](proofs/MATH_REFERENCE.md#f03) · `f03_seed_selection_fixes_seed_position_leaves_flanks_free` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** An imposed pattern can become a false discovery or mask real conditional variation.

- **F05. Type I / Type II confusion and pathway coverage.** Treating high precision or recovery of known positives as implying high recall of unknown positives, or treating recovery of known pathway components as validating every additional candidate from the same assay. *Established.*
  - **Rule of thumb:** *Zero false alarms says nothing about what you missed, and finding every known component does not validate every new hit.*
  - **Formal check:** Distinguish sensitivity (recall), specificity, positive predictive value, false discovery rate, and sampling bias; calibrate on independently adjudicated positive and negative sets. (Not identical to base-rate neglect F18, though base-rate neglect compounds it.)
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f05](proofs/MATH_REFERENCE.md#f05) · `f05_error_rates_are_independent_axes` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Confusing error rates can suppress discoveries or validate false positives.

- **F10. Irrelevant-context heuristic transfer.** Extending an approximation or shortcut beyond the conditions that make it valid; for instance, $8.888\dots \neq 9$, despite superficial similarity to the mathematically exact identity $8.999\dots = 9$. *Project illustration.*
  - **Rule of thumb:** *Never carry a shortcut into a new problem just because it looks familiar — check that the exact condition making it work still holds.*
  - **Formal check:** State the exact transformation, boundary condition, limiting argument, or invariant needed to generalise, and verify each premise in the target context.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f10](proofs/MATH_REFERENCE.md#f10) · `f10_eight_repeating_not_nine` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** An invalid analogy can both rule out a genuine exception and accept a wrong claim.

- **F19. Simpson's paradox.** Aggregate trends reverse or change after stratifying by relevant groups.
  - **Rule of thumb:** *Always check the subgroups — pooling can flip the sign of a real trend.*
  - **Formal check:** Compare stratified and pooled estimates explicitly, and use a causal account of confounding vs. mediation to determine which level answers the target estimand.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f19](proofs/MATH_REFERENCE.md#f19) · `f19_simpsons_paradox_exact_witness` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Aggregation can hide an effect or manufacture a marginal trend.

- **F26. Quantifier reversal.** Treating $\forall x\,\exists y\,P(x,y)$ as entailing $\exists y\,\forall x\,P(x,y)$.
  - **Rule of thumb:** *"Everyone has someone" does not mean "one person fits everyone" — check the order of "for all" and "there exists."*
  - **Formal check:** Write quantifier scope explicitly and test the swapped statement on a minimal countermodel (e.g. a two-element universe with $P(x,y) \equiv (x = y)$).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f26](proofs/MATH_REFERENCE.md#f26) · `f26_quantifier_reversal_invalid` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Reversed quantifiers omit possible solutions or assert nonexistent ones.

- **F28. Noncommutativity.** Assuming operations such as selection and aggregation, averaging and nonlinear transformations, or matrix multiplication can be reordered without changing the result.
  - **Rule of thumb:** *Changing the order of two operations can change the answer — never swap filtering, averaging, or nonlinear transforms without checking.*
  - **Formal check:** Verify whether $f(\mathbb{E}[X]) = \mathbb{E}[f(X)]$ or $A(B(x)) = B(A(x))$ holds (e.g. Jensen's inequality, pre- vs. post-selection aggregation) on a small exact example.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f28](proofs/MATH_REFERENCE.md#f28) · `f28_averaging_and_squaring_do_not_commute`, `f28_matrix_multiplication_noncommutative` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Changing operation order can erase signal or manufacture artifacts.

- **F29. Invalid composition.** Assuming individually valid statements or locally optimal actions compose into a jointly valid or globally optimal system.
  - **Rule of thumb:** *Parts that each work on their own can still break when you wire them together.*
  - **Formal check:** Test joint constraints, interface assumptions, and interaction terms explicitly rather than inferring global validity from component-wise checks.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f29](proofs/MATH_REFERENCE.md#f29) · `f29_locally_valid_components_can_fail_jointly` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Ignored interactions can conceal real mechanisms or validate broken combinations.

- **F36. Context-bound correction / failure of structural transfer.** Accepting a corrected rule in one example while reverting to the original erroneous heuristic in another formally equivalent setting. *Project observation; related to established transfer and analogy research.*
  - **Rule of thumb:** *You haven't really learned a fix until you spot the same bug wearing different clothes.*
  - **Formal check:** Extract the abstract invariant, map entities and assumptions explicitly, and test both a novel isomorphic case (same structure, new vocabulary) and a misleading near-match (similar surface, broken assumption).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f36](proofs/MATH_REFERENCE.md#f36) · `f36_invariant_transfers_across_isomorphism_not_surface_tag` in [FailureModesC_Structure.lean](proofs/FailureModesC_Structure.lean).
  - **Priority rationale:** Both discovery false negatives and verification false positives recur whenever corrections stay tied to surface topics.

---

## D. Statistical aggregation and informative partitions

- **F37. Individual reliability fallacy (lower).** Rejecting a population estimator merely because individual observations are noisy.
  - **Rule of thumb:** *Noisy single measurements can still make a razor-sharp average — judge the estimator, not one raw point.*
  - **Formal check:** Derive estimator uncertainty separately from single-observation variance ($\operatorname{Var}(\bar X) = \frac{\sigma^2}{n} + \frac{n-1}{n}\overline{\operatorname{Cov}}$); assess bias and covariance explicitly before discarding an aggregate estimator.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f37](proofs/MATH_REFERENCE.md#f37) · `f37_aggregate_variance_beats_any_precision_bound` in [FailureModesD_Aggregation.lean](proofs/FailureModesD_Aggregation.lean).
  - **Priority rationale:** Demanding low per-observation noise discards informative aggregate signals.

- **F38. Assumed completeness requirement (lower).** Assuming each group or molecule must be exhaustively observed before aggregate inference is useful.
  - **Rule of thumb:** *You don't need to count every member of every group to estimate the population accurately.*
  - **Formal check:** Derive sampling probabilities, inclusion weights, and uncertainty for the target estimand; compare incomplete random sampling against exhaustive coverage at matched cost.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f38](proofs/MATH_REFERENCE.md#f38) · `f38_horvitz_thompson_unbiased_incomplete_sampling` in [FailureModesD_Aggregation.lean](proofs/FailureModesD_Aggregation.lean).
  - **Priority rationale:** Unnecessary completeness requirements block tractable discovery designs.

- **F39. Failure to recognise informational partitions (both).** Treating labels identifying shared latent objects as useless overhead, without evaluating the partition structure they reveal.
  - **Rule of thumb:** *Labels that tell you which measurements came from the same object are signal, not overhead.*
  - **Formal check:** Compare labelled (partition-aware) and unlabelled observation models at fixed total cost and at reduced sampling depth; explicitly account for collisions, label errors, and read-budget costs.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f39](proofs/MATH_REFERENCE.md#f39) · `f39_partition_labels_distinguish_profiles_with_identical_total` in [FailureModesD_Aggregation.lean](proofs/FailureModesD_Aggregation.lean).
  - **Priority rationale:** Ignoring informative partitions forfeits statistical power (FN) or mis-specifies the estimator (FP).

- **F40. Confusing random and systematic error (higher).** Assuming errors necessarily compound, or conversely that all errors average away with larger $n$.
  - **Rule of thumb:** *Random noise averages down, shared bias never does — never assume errors either all cancel or all compound.*
  - **Formal check:** Decompose estimator error into bias, shared/correlated covariance, and independent variance ($\operatorname{MSE} = \text{Bias}^2 + \operatorname{Var}_{\text{shared}} + \operatorname{Var}_{\text{indep}}/n$); test explicitly for systematic bias and cross-sample correlation.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f40](proofs/MATH_REFERENCE.md#f40) · `f40_mse_systematic_floor_vs_random_averaging` in [FailureModesD_Aggregation.lean](proofs/FailureModesD_Aggregation.lean).
  - **Priority rationale:** Mistaking systematic bias for averaging noise produces high-confidence false positives, while mistaking random noise for compounding bias suppresses real aggregates.

- **F41. Confusing observed dimensionality with generative complexity (both).** Equating many measured dimensions or possible interactions with many independently encoded mechanisms. *Kolmogorov complexity and minimum description length motivate this check; exact Kolmogorov complexity is uncomputable. Whether AI is less susceptible than humans is untested.*
  - **Rule of thumb:** *Count the bits of the generator, not the size of the printout.*
  - **Formal check:** Distinguish ambient dimension from intrinsic dimension and independent information sources (e.g. a DNA sequence of length $L$ holds at most $2L$ bits in nucleotide identity; a computable deterministic generator cannot exceed input plus program length up to a constant); test simpler generative explanations while accounting for environmental inputs, randomness, and cellular machinery.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f41](proofs/MATH_REFERENCE.md#f41) · `f41_generator_output_bounded_by_seed_bits` in [FailureModesD_Aggregation.lean](proofs/FailureModesD_Aggregation.lean); see also `concept_compression_loses_distinctions` in [OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean).
  - **Priority rationale:** Confusing measured dimension with encoded complexity blocks low-dimensional discovery (FN) and encourages over-parameterised stories (FP).

- **F43. Capability-horizon misclassification / temporal Bitter Lesson error (both).** Confusing a temporary *capability/search wall* (which stronger future models or compute will break) with an *information/identifiability wall* (which no future model can break without new data) — either (a) discarding a sound hypothesis as *contradicted* or spending months building brittle solver crutches around a temporary model limit, or (b) waiting passively for stronger models when the actual blocker is missing interventional data or an unverified easy bug. *Connects Sutton's Bitter Lesson (2019) across model generations to observational-equivalence identifiability (Pearl, 2009); operational triage is a project heuristic.*
  - **Rule of thumb:** *Don't build fragile crutches for reasoning walls stronger models will soon smash — and never wait on future models for missing data no model can invent.*
  - **Formal check:** Classify every blocker explicitly into one of three disjoint buckets: (i) **Information / identifiability wall** (solve now via wide interventional data — stronger future models cannot separate observationally identical mechanisms); (ii) **Easy structural / verification wall** (solve and machine-check now); or (iii) **Capability / search wall** (tag `Deferred` with locked benchmark, clues, smallest discriminating experiment, and unlock trigger; invest today's effort in model-invariant assets — clean splits, matched nulls, interventional datasets, and unambiguous scoreboards — rather than brittle temporary crutches).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f43](proofs/MATH_REFERENCE.md#f43) · `f43_information_wall_immune_to_infinite_capability`, `f43_terrain_investment_strictly_dominates_brittle_crutch` in [FailureModes_F43_CapabilityHorizon.lean](proofs/FailureModes_F43_CapabilityHorizon.lean).
  - **Priority rationale:** Misclassifying capability walls as impossibilities kills valid ideas (FN) or wastes effort on depreciating crutches, while misclassifying information walls as capability walls stalls real data collection.

- **F44. Over-abstraction to unphysical idealisations / infinite-or-continuum fallacy (both).** Importing asymptotic ($n \to \infty$), unbounded-runtime/infinite-tape (e.g., Kolmogorov/halting uncomputability), or exact-continuum theorems into a finite, discrete, bounded physical or empirical problem — either (a) invoking an idealised impossibility theorem to abandon tractable finite-precision approximations that can be made arbitrarily accurate in practice, or (b) trusting an asymptotic or regular-continuum formula (such as crude BIC on singular models or $n \to \infty$ consistency) when a finite-regime, bounded-compute, or domain-matched theory fits the actual model strictly better. *Grounded in Rissanen's restricted MDL (1978, 1996), Watanabe's finite-sample singular learning theory (2009), and finite-sample concentration.*
  - **Rule of thumb:** *Check whether the infinity or continuum lives in nature or only in the theorem — use the theory that fits the actual finite regime.*
  - **Formal check:** Before applying any theoretical bound, asymptotic law, or impossibility result to a practical system, audit **regime match**: (1) list every idealisation in the theorem's premises (unbounded runtime/tape, $n \to \infty$, zero discretisation $\epsilon = 0$, non-singular Fisher matrix, worst-case adversary); (2) check whether the real object lives inside a finite bounded box `(domain ≤ D, runtime ≤ T, precision ≥ ε, sample size = n)` where the idealisation does not hold; and (3) replace mismatched infinite/continuum abstractions with the tightest finite-regime, bounded-approximation, or structurally matched theory (e.g. time-bounded/restricted MDL & prequential NLL instead of uncomputable $K(x)$; finite-$n$ bounds and singular RLCT instead of regular $n \to \infty$ asymptotics).
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f44](proofs/MATH_REFERENCE.md#f44) · `f44_finite_bounded_optimum_computable`, `f44_asymptotic_dominance_reverses_at_finite_n`, `f44_idealised_impossibility_does_not_veto_finite_approximation` in [FailureModes_F44_Overabstraction.lean](proofs/FailureModes_F44_Overabstraction.lean).
  - **Priority rationale:** Unphysical impossibility barriers suppress tractable finite approximations (FN), while mismatched asymptotic/continuum approximations select the wrong model at real finite $n$ (FP).

- **F45. Scalar-summary compression / 1D metric blindness (both).** Judging, comparing, or declaring a model or experiment "solved" using a single scalar summary statistic ($R^2$, Pearson $r$, MSE, accuracy, or AUROC). Every scalar summary is a many-to-one projection ($\mathbb{R}^N \to \mathbb{R}$) that destroys error geometry: two models with identical $R^2$ can have `0%` versus severe catastrophic tail errors, and high overall $R^2$ on additive-dominated or power-law datasets routinely masks total failure on weak/rare features, epistatic interactions, calibration, or feature retention. *Distinct from F20 (optimising a drifting proxy) and F04/F19 (subgroup trend reversals): F45 concerns dimensional collapse in evaluation itself.*
  - **Rule of thumb:** *Every summary statistic crushes high-dimensional reality into 1 dimension — never judge, compare, or stop on $R^2$ (or any single number) alone.*
  - **Formal check:** Replace single-scalar evaluation with a **multi-dimensional metric vector** spanning orthogonal failure axes: (1) overall fit **and** strictly proper probabilistic calibration (NLL, interval coverage, PIT); (2) **rare, weak, and non-additive/epistatic stratum performance** (especially under power-law feature frequencies, reported beside an explicit additive-baseline ceiling); (3) **catastrophic error rate and tail severity** ($\Pr(|e| > \tau_{\text{cat}})$ and $q_{99}(|e|)$); (4) **signed sensitivity, specificity against decoys, and feature acquisition/retention** tracked across learning; and (5) interventional/OOD robustness. Never treat high overall $R^2$ as evidence that rare mechanisms or catastrophic failures have been resolved.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f45](proofs/MATH_REFERENCE.md#f45) · `f45_identical_sse_catastrophic_tail_counterexample`, `f45_high_overall_r2_masks_total_rare_failure`, `f45_scalar_projection_loses_multiobjective_distinction` in [FailureModes_F45_ScalarSummaryCompression.lean](proofs/FailureModes_F45_ScalarSummaryCompression.lean).
  - **Priority rationale:** Single-scalar stopping silently misses weak/rare and epistatic mechanisms (FN) while certifying models that suffer severe catastrophic errors on minority regimes (FP).

- **F46. Unsubtracted smoothing / background-hypersphere contamination (both).** Smoothing, pooling, or aggregating local observations (1-edit k-mer neighborhoods, PWM flanks, sliding windows, k-NN/graph smoothing, or uncalibrated pseudocounts) to reduce finite-sample variance **without subtracting the additive background hypersphere and its calibrated fluctuation shell in the raw count/measurement space before nonlinear transforms** — or conversely, applying post-transform soft-thresholding (`l1_soft`) after a nonlinear map (`log`, ratio, power), which adds a systematic downward bias to strong true features while trying to clean up unsubtracted noise. *Very common error across bioinformatics (unsubtracted PWM / k-mer smoothing), genomics (single-cell / spatial k-NN imputation), signal processing, and representation learning; distinct from F03 (selection-induced artifact) and F40 (generic bias/variance confusion).*
  - **Rule of thumb:** *Subtract the background hypersphere (plus its noise shell) in count space before transforming — smoothing to cut sampling error contaminates features if you leave the noise sphere inside, and shrinking after a nonlinear transform biases the real signal.*
  - **Formal check:** Whenever smoothing, local pooling, or shrinkage is applied to reduce sampling variance: (1) write the additive background/null distribution $B$ in raw count or measurement space and its exact finite-sample standard error $\sigma_B$; (2) subtract $B$ **plus** a calibrated noise-shell threshold $\tau = z \sigma_B$ **before** any nonlinear transform (`log`, normalisation, ratio, or exponentiation), because background subtraction and nonlinear transforms do not commute (see **F28**); (3) verify that pure-noise coordinates inside the shell map to exact zero (`0` log-odds / `0` weight) while strong out-of-shell coordinates keep their unbiased signal (support-gated / debiased refit rather than double-shrinking with post-transform soft-thresholding); and (4) confirm on a matched null that smoothed noise produces zero spurious features.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f46](proofs/MATH_REFERENCE.md#f46) · `f46_unsubtracted_smoothing_dilutes_signal_ratio`, `f46_mean_only_subtraction_leaks_noise_shell_eliminates_it`, `f46_post_transform_soft_shrinkage_adds_systematic_bias`, `f46_background_subtraction_does_not_commute_with_nonlinear_transform` in [FailureModes_F46_UnsubtractedSmoothing.lean](proofs/FailureModes_F46_UnsubtractedSmoothing.lean).
  - **Priority rationale:** Leaving unsubtracted background mass inside smoothed neighborhoods dilutes weak-feature specificity and injects phantom weights (FP + FN), while applying post-transform soft-shrinkage to compensate systematically distorts strong true features (FP/calibration bias).

- **F47. Information-theoretic blindness / uncalibrated channel width & low-entropy test design (both).** Designing experiments, diagnostic assays, or human-expert evaluations without quantifying the feedback channel's bit-width or calibrating test difficulty/split probability to maximize information return — especially spending a narrow, expensive channel (a human expert, wet-lab round, or slow oracle) on saturated or heavily skewed tests ($p \approx 0.95\text{–}0.99$ easy passes or $p \approx 0.01\text{–}0.05$ needles in a haystack) instead of maximum-entropy ~50/50 splits (or uniform $B$-way splits). *Grounded in Shannon's source/channel coding theorem (1948) and Bayesian optimal experimental design (Lindley, 1956); extends F33/F34 from batch width to per-query information return.*
  - **Rule of thumb:** *Respect information theory: identify the width of your channel and calibrate every test so information return is maximised (~50% positive for yes/no) — an obvious 95% pass or 1% needle test wastes almost all of your expert or experimental bandwidth.*
  - **Formal check:** Before running a human-expert evaluation, diagnostic test, or active-learning query: (1) explicitly identify the channel width $C = \log_2 B$ bits per query ($B = 2 \Rightarrow 1$ bit/item for yes/no; $B = k! \Rightarrow \log_2(k!)$ bits for ranking $k$ items; continuous readout bounded by $\frac{1}{2}\log_2(1 + \text{SNR})$) and verify $R$ rounds satisfy $B^R \ge N$ for the $N$ hypotheses to separate; (2) compute the expected marginal outcome distribution $P(Y)$ under current uncertainty and calibrate test difficulty/thresholds to maximize mutual information $I(\Theta; Y) = H(Y) - H(Y \mid \Theta)$ (targeting $P(Y=1) \approx 0.50$ for symmetric binary tests, or uniform across bins for $B$-way readouts; when false-positive/false-negative costs are strongly asymmetric, maximize expected value of information per unit cost); and (3) never spend a narrow expensive channel on saturated ($p \approx 0$ or $p \approx 1$) or redundant queries.
  - **Math & Lean 4 proof:** [MATH_REFERENCE.md#f47](proofs/MATH_REFERENCE.md#f47) · `f47_shannon_binary_entropy_strictly_maximized_at_half`, `f47_skewed_test_efficiency_collapse`, `f47_channel_width_caps_distinguishable_hypotheses`, `f47_constant_outcome_test_zero_information` in [FailureModes_F47_ChannelBandwidthEntropy.lean](proofs/FailureModes_F47_ChannelBandwidthEntropy.lean).
  - **Priority rationale:** Skewed or narrow-channel tests burn $3.5\times$ (at 95/5) to $12.4\times$ (at 99/1) more expert or experimental cycles per bit, stalling discovery under finite budgets (FN) and leaving distinct mechanisms unresolved behind apparent high pass rates (FP).

- **F49. False sphericality / noise-geometry mismatch (both).** Applying isotropic spherical noise subtraction (**F46**), plain PCA, unweighted Euclidean distances, or uniform $L_2$ shrinkage to measurements whose noise is **dimension-weighted / heteroscedastic** ($\Sigma_{\text{noise}} = \operatorname{diag}(\sigma_1^2, \dots, \sigma_d^2)$ — an axis-aligned **hyperellipsoid**), corrupted by **heavy-tailed glitches** (dead sensors / cosmic rays), or **correlated across channels** (rotated ellipsoid). Under dimension-weighted noise, loud nuisance channels ($\sigma_j \gg \sigma_{\text{med}}$) poke above the isotropic spherical threshold as false signal spikes while genuine high-SNR signal on quiet axes gets drowned and erased; under impulsive glitches, a single $25\sigma$ outlier hijacks any unguarded $L_2$ SVD. *Companion boundary to F46.*
  - **Rule of thumb:** *Never assume noise is an isotropic hypersphere — match subtraction to the actual noise geometry (whiten dimension-weighted hyperellipsoids and guard extreme glitches before applying isotropic thresholds).*
  - **Formal check:** Before applying isotropic **F46** hypersphere subtraction, plain PCA, or Euclidean distance kernels on high-dimensional measurements: (1) guard calibration against extreme $>8\,\mathrm{MAD}$ sparse glitches so a handful of dead sensors cannot hijack $L_2$ singular vectors; (2) check per-dimension noise anisotropy $\max \hat\sigma_j / \min \hat\sigma_j$ via unbiased off-diagonal covariance (**HeteroPCA**, Zhang, Cai & Wu, 2022) or known measurement error bars — when heteroscedastic ($\max\hat\sigma_j / \min\hat\sigma_j > 1.5$), whiten $\tilde{X} = X_c \operatorname{diag}(\hat\sigma)^{-1}$ onto an exact unit hypersphere before Marchenko–Pastur / Gavish–Donoho subtraction; and (3) never guess off-diagonal correlated noise without an explicit blank/dark-frame control $X_{\text{blank}}$ (since $S + \Sigma_{\text{noise}} = C$ is otherwise unidentifiable).
  - **Math & Lean 4 proof:** `f49_loud_noise_breaches_isotropic_threshold_while_quiet_signal_misses`, `f49_diagonal_whitening_maps_hyperellipsoid_to_unit_hypersphere`, `f49_whitening_reverses_false_ranking_and_separates_quiet_signal`, `f49_single_glitch_exceeds_arbitrary_l2_bound_while_clipped_stays_bounded`, `f49_correlated_noise_unidentifiable_without_blank_reference` in [FailureModes_F49_FalseSphericality.lean](proofs/FailureModes_F49_FalseSphericality.lean).
  - **Priority rationale:** Assuming sphericality on mixed-unit, multi-band, or glitch-contaminated measurements creates phantom noise dimensions (FP) while discarding quiet high-SNR mechanisms (FN) and crashing downstream models.

- **F50. Feedback-loop, cycle, lag, and exponential/hysteresis blindness (both).** Extrapolating a cyclic, lagged, or self-reinforcing system linearly as if it were a static acyclic DAG — missing positive feedback compounding, delayed negative-feedback oscillations, irreversible hysteresis, or regime tipping points. *Graph-complexity origin: discrete local mental models walk forward along short DAG paths and fail to unroll directed cycles ($A \to B \to C \to A$); see [GRAPH_TO_ERRORS_UNIFIED_THEORY.md](GRAPH_TO_ERRORS_UNIFIED_THEORY.md).*
  - **Rule of thumb:** *Ask whether the output feeds back into the input after a delay — linear acyclic intuition systematically underpredicts cycles, compounding, and tipping points.*
  - **Formal check:** Test residuals for lag-$k$ autocorrelation, phase-lagged cross-correlation, and nonlinear state-dependent feedback terms ($x_t x_{t-k}$, compounding ratios, path-dependent hysteresis) rather than fitting static one-step DAG models alone; simulate at least $t \ge 3$ unrolled feedback steps before extrapolating.
  - **Math & Lean 4 proof:** `f50_positive_feedback_strictly_exceeds_linear_dag` in [FailureModes_F50_F53_IterativeGraphErrors.lean](proofs/FailureModes_F50_F53_IterativeGraphErrors.lean).
  - **Priority rationale:** Missing feedback cycles hides true dynamical mechanisms (FN) while linear extrapolation fails catastrophically past tipping points (FP).

- **F51. Global constraint-satisfaction and Braess's Paradox blindness (both).** Assuming that locally adding a "helpful" edge, feature, shortcut, or constraint monotonically improves global performance — when in coupled equilibrium or collinear/regularised networks, adding a locally dominant pathway can strictly **worsen** global equilibrium or held-out performance (Braess's Paradox).
  - **Rule of thumb:** *A locally faster shortcut can slow down the whole network — always test leave-one-out removal, not only greedy addition.*
  - **Formal check:** Run explicit **leave-one-out / backward-pruning audits** on accepted features, constraints, and pathways on held-out confirmation data: if removing a locally appealing edge/term strictly lowers global OOS loss (or equilibrium latency), prune it even if its standalone marginal score looks favourable.
  - **Math & Lean 4 proof:** `f51_braess_paradox_zero_cost_shortcut_worsens_all_agents` in [FailureModes_F50_F53_IterativeGraphErrors.lean](proofs/FailureModes_F50_F53_IterativeGraphErrors.lean).
  - **Priority rationale:** Greedy-only addition traps systems in degraded coupled equilibria (FP) and hides cleaner, higher-performing pruned solutions (FN).

- **F52. Structural isomorphism / SC blindness / functional fixedness (lower).** Failing to recognise that two problems with different surface vocabularies or node labels share the exact same underlying relational/mathematical structure — blocking cross-domain Semantic Composer (SC) wormhole transfer. *The Type II dual of **F10** (false surface transfer).*
  - **Rule of thumb:** *Strip the surface labels and check the bare structure — the solution you already proved in another domain may be the exact same graph in different clothes.*
  - **Formal check:** Standardise and anonymise candidate residual structures before discovery; retrieve cross-domain templates by label-free relational / spectral / graph-invariant similarity rather than lexical name overlap, then verify any transferred candidate on untouched held-out data.
  - **Math & Lean 4 proof:** `f52_isomorphic_relabeling_preserves_all_paths_and_edges` in [FailureModes_F50_F53_IterativeGraphErrors.lean](proofs/FailureModes_F50_F53_IterativeGraphErrors.lean).
  - **Priority rationale:** Surface-label fixation locks discovery inside siloed vocabularies and misses already-solved structural wormholes (FN).

- **F53. Recursive / adversarial depth truncation and Winner's Curse (both).** Stopping after one-ply passive evaluation — either (a) taking the winning candidate from a multi-round search at face value without shrinking for selection bias (Winner's Curse), or (b) failing to model how an active environment, market, pathogen, or adversary adapts *after* observing your rule (going beyond passive **F20** proxy drift).
  - **Rule of thumb:** *The winner of a noisy search is almost always flattered by luck — and if the world can react to your rule, test at least one move ahead.*
  - **Formal check:** Shrink top-ranked effect estimates for selection multiplicity ($K_{\text{eff}}$) and re-estimate on untouched post-selection splits; in interactive/strategic settings, run worst-case regime-shift or counter-response stress tests before deploying a rule.
  - **Math & Lean 4 proof:** `f53_winners_curse_positive_overestimation`, `f53_adversarial_counter_response_breaks_static_rule` in [FailureModes_F50_F53_IterativeGraphErrors.lean](proofs/FailureModes_F50_F53_IterativeGraphErrors.lean).
  - **Priority rationale:** Unshrunk winners and passive-only evaluation overpromise effect sizes and collapse under deployment or strategic adaptation (FP).

---

## E. Beyond-2-Body & Higher-Complexity Graph Frontier (`F54–F56`)

*Separated intentionally from `F01–F53`: these three failure modes sit strictly one complexity tier above everyday 2-body graph and statistical traps — `#P`-hard degeneracy counting, NP-hard global system-boundary cuts, and higher-order hypergraph/sheaf obstructions where even an exact 2-body graph solver fails.*

- **F54. `#P` Witness-vs-Degeneracy / Explanation-Entropy Blindness (higher).** Confusing finding *one* plausible path or hypothesis that fits the data (`NP` witness, cheap to verify) with uniqueness — ignoring the `#P`-hard count $\Omega$ of distinct equally consistent explanations or microstates (Rashomon set / solution degeneracy).
  - **Rule of thumb:** *Finding one explanation that fits does not mean it is the only one — ask how many distinct models fit the exact same data.*
  - **Formal check:** Explicitly search for **distinct alternative hypotheses** (Rashomon set / adversarial second solution constrained orthogonal to the first winner) and report whether observational degeneracy $\Omega \ge 2$ remains unresolved before declaring unique mechanism identification.
  - **Math & Lean 4 proof:** `f54_single_witness_does_not_imply_uniqueness` in [FailureModes_F54_F56_HigherOrderGraphFrontier.lean](proofs/FailureModes_F54_F56_HigherOrderGraphFrontier.lean).
  - **Priority rationale:** Mistaking a single witness for a unique cause drives overconfident mechanistic claims (FP) and suppresses discriminating experiments (FN).

- **F55. Global System-Boundary / `Min-Cut` Hidden Bridge Blindness (both).** Slicing a coupled network into "independent" modules, subsystems, or experimental splits along convenient surface boundaries while severing high-weight hidden coupling edges (`Min-Cut` failure).
  - **Rule of thumb:** *Don't draw module boundaries by surface labels — check how much real coupling your cut just sliced through.*
  - **Formal check:** Measure cross-boundary coupling / residual flow across proposed module or train/test boundaries; compare candidate cuts against a `Min-Cut` / spectral modularity audit so strong internal cores are kept intact rather than split across arbitrary partitions.
  - **Math & Lean 4 proof:** `f55_naive_boundary_cut_severs_21x_more_coupling` in [FailureModes_F54_F56_HigherOrderGraphFrontier.lean](proofs/FailureModes_F54_F56_HigherOrderGraphFrontier.lean).
  - **Priority rationale:** Bad system cuts inject cross-module leakage (FP) and destroy intact mechanisms by slicing them in half (FN).

- **F56. Higher-Order Hypergraph & Sheaf Obstruction Blindness (both).** Assuming that because every local pairwise relationship is consistent, a global 2-body graph or linear ranking exists — missing **Condorcet/sheaf obstructions** (locally consistent cycles with no global winner) and **pure $k$-way hyperedges** (such as 3-way XOR where every pairwise marginal is identically 50/50 uniform with zero pairwise information).
  - **Rule of thumb:** *Pairwise consistency does not guarantee global consistency, and zero pairwise signal does not mean zero higher-order interaction.*
  - **Formal check:** Test explicitly for global transitivity / cycle obstructions (Condorcet / sheaf gluing checks) and probe higher-order $k \ge 3$ parity/synergy statistics whenever pairwise screens return uniform/null marginals on a residual with remaining variance.
  - **Math & Lean 4 proof:** `f56_condorcet_sheaf_obstruction_no_global_winner`, `f56_three_way_xor_has_zero_pairwise_marginals` in [FailureModes_F54_F56_HigherOrderGraphFrontier.lean](proofs/FailureModes_F54_F56_HigherOrderGraphFrontier.lean).
  - **Priority rationale:** 2-body graph myopia completely misses pure higher-order synergies (FN) and forces invalid global rankings onto intransitive systems (FP).

---

## F. Generating-System Reflections & Multi-Level Mechanistic Frontier (`F57–F59`)

*Distinct from `F52` (static same-level graph isomorphism) and `F01–F56`: these three failure modes govern **generating systems** that project algorithmic reflections across representations/scales (`F57`), **multi-level mechanistic systems** where causes and boundary gates operate across levels of abstraction (`F58`), and **generator-bounded phenotypic co-determination / finite quasi-cycles** (`F59`).*

- **F57. Kaleidoscope Blindness & Mirage / Algorithmic Reflection Error (both).** Failing to handle how a compact generating system reflects across representations and scales — in two symmetric directions: (a) **Algorithmic-Reflection Blindness (FN):** searching strictly inside one native representation when the generating rule is flat/scrambled there yet casts a sharp, sparse **algorithmic reflection** in a dual representation or neighboring scale (e.g., additive integer spacing vs. multiplicative prime structure $\leftrightarrow$ Riemann-zeta dual spectral comb; sequence motifs vs. 3D helical periodicity); or (b) **Kaleidoscope Mirage (FP):** double-counting $m$ mirrored reflections of a *single* generating rule or apparatus/discretization symmetry (e.g., echelle-order duplicates, instrument transit cadences, split-step aliasing, or order-invariant label reuse across scales) as if they were $m$ independent laws or a proven causal cross-scale hierarchy. *Extends F52 (static 1-to-1 isomorphism) and F31 (echoed agreement) to cross-representation and cross-scale generating systems.*
  - **Rule of thumb:** *A generating system casts kaleidoscope reflections across scales and representations — look in the dual mirror when one view goes blind, but test order permutations and apparatus nulls before counting a reflection as a second law.*
  - **Formal check:** (1) **Dual-reflection probe (lower/FN):** whenever native residuals look flat or random despite nonzero remaining variance, project into dual representations (Fourier/spectral comb, spacing lattice, structural dual, adjacent scale) to test for a sharp algorithmic reflection of the generator; (2) **Mirror & order-invariance audit (higher/FP):** whenever a pattern recurs across scales or representations, run **scale-order permutation controls** (does shuffling the scale order preserve the reuse score?), **apparatus/cadence peeling** (does the symmetry live in the detector or timestep?), and **generator bit accounting** (count unique generating rules, never $m$ reflections of one generator as $m$ independent confirmations).
  - **Math & Lean 4 proof:** `f57a_native_blind_vs_dual_reflection_sharp`, `f57b_kaleidoscope_mirage_permutation_invariance`, `f57c_mirror_copies_do_not_multiply_generator_bits` in [FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean](proofs/FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean).
  - **Priority rationale:** Staying inside one representation misses oblique dual signatures of the true generator (FN), while counting kaleidoscope echoes or order-invariant reuse as independent causal laws inflates false discovery (FP).

- **F58. Multi-Level Mechanistic Mismatch & Non-Closed Abstraction / Cross-Level Attribution Error (both).** Operating mechanistically across multiple levels of abstraction (e.g., DNA nucleotide $\to$ TF motif $\to$ 3D enhancer complex $\to$ chromatin domain $\to$ protein fold $\to$ cell state $\to$ tissue) while violating **dynamical closure** or **cross-level causal discipline** — via three distinct errors: (a) **Flat-Level Tunnel Vision (FN):** hunting for causes and consequences strictly at the measurement level while missing intermediate mechanisms or downward macro-context gates; (b) **Leaky Coarse-Graining (FP & FN):** treating a convenient macro-summary $Y = c(X)$ (e.g., total motif count, average expression, or naive spatial block-sums) as an autonomous causal variable when it fails **dynamical closure** (`∃ x z, c(x) = c(z) ∧ c(u(x)) ≠ c(u(z))` — colliding microstates diverge on the next step or under perturbation, leaking boundary bits $H(c(u(X))\mid c(X)) > 0$); or (c) **Constitutive-vs-Causal & Downward-Gating Confusion (FP & FN):** mistaking same-time vertical constitution (lower parts implementing a higher state) for time-ordered horizontal causation ($t \to t+1$), or assuming a micro-intervention `do(micro)` has a fixed sign when higher-level boundary conditions (chromatin accessibility, cell type, tissue tension) flip its effect. *Formalises Craver's multi-level mechanisms, Woodward's interventionist level-specificity, and exact dynamical closure (`Closed u c`).*
  - **Rule of thumb:** *Mechanisms live across levels, not on a single flat plane — zoom down one minimal seam variable whenever a coarse summary leaks colliding outcomes, zoom up whenever micro-details commute identically, and check whether macro-context flips the micro-cause.*
  - **Formal check:** (1) **Dynamical closure audit:** test whether distinct microstates sharing macro-state $c(x) = c(z)$ yield identical next-step or post-intervention outcomes $c(u(x)) = c(u(z))$, quantifying leaked boundary entropy $H(c(u(X))\mid c(X))$; (2) **Closure-guided zoom:** if leaky, descend to add the *minimal seam variable* that splits colliding microstates (e.g., 3D helical phase or 3-state folding stability $\Delta G_f$) rather than dropping blindly to raw micro-noise; if closed, ascend and compress; (3) **Downward boundary-gating check:** test `do(micro)` across at least two distinct macro-contexts (e.g., cell types or chromatin states) to catch sign-reversing downward gates; and (4) **Vertical-vs-horizontal separation:** keep same-time constitutive re-descriptions strictly separate from time-ordered etiological causes.
  - **Math & Lean 4 proof:** `f58a_non_closed_coarse_graining_forbids_macro_law`, `f58b_closed_coarse_graining_composes_cleanly`, `f58c_downward_context_gating_flips_micro_effect`, `f58d_minimal_seam_split_restores_closure` in [FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean](proofs/FailureModes_F57_F58_KaleidoscopeAndMultiLevelClosure.lean).
  - **Priority rationale:** Non-closed abstractions silently leak boundary mechanisms and produce irreproducible macro-interventions (FP + FN), while flat-level searches miss downward context gates and intermediate physical seams (FN).

- **F59. Phenotypic Independence / Molecular Spandrel Fallacy & Finite Quasi-Cycle Error (both).** Treating $M \gg G$ measured phenotypes, molecular interactions, transcripts, or dataset features produced by a finite $G$-bit generator (e.g., a genome compiled through physical laws) as if they were **uncorrelated, independently evolved, or independently tunable traits** — ignoring that $2^G < 2^M$ mathematically forces massive co-determination (**molecular spandrels**, Taipale *EMBO J.* 2018) — OR making the two companion errors: (a) **Inverse Overcorrection (FN):** concluding that because correlated phenotypes are spandrels, high-precision or dense phenotypic measurements are futile (forgetting that **physics supplies a free shared compiler**, combinatorial polymers *can* tune a small subset of parameters to high precision, and correlated measurements at oblique angles invert the low-dimensional generator via **F48**); or (b) **Perfect-Cycle Fallacy (FP/FN):** treating a living parent$\to$offspring lineage as an exact zero-error closed circle ($S^1$) rather than an **information-stabilized covering helix** whose cyclization requires contractive turnover + an inherited cytoplasmic bootstrap basin while carrying irreducible finite-energy copying holonomy ($\Delta g \neq 0$). *Extends F41 (generator-bit ceiling) and F08/F11 (sample correlation) to structural co-determination of phenotypic manifolds.*
  - **Rule of thumb:** *A finite genome cannot set millions of phenotypes independently — assume co-determined molecular spandrels by default, map phenotypes back to their shared generator (and use oblique correlations to invert it), and remember that real biological cycles are information-stabilized helices, not error-free circles.*
  - **Formal check:** (1) **Generator-vs-phenotype bit audit:** compare the effective bit budget of the shared causal generator ($G$, accounting for realistic finite-population selection + environmental noise dilution, not infinite-population idealisations) against the dimension $M$ of measured phenotypes; whenever $M \gg G$, treat isolated pairwise hits and even cross-species conserved interactions as **candidate co-determined spandrels** until separated by an explicit generator-level perturbation; (2) **Anti-overcorrection check (F48):** retain dense/high-precision correlated assays whenever they provide *oblique* angles that tighten inversion of the shared generator; and (3) **Quasi-cycle & turnover audit:** verify whether stability arises from explicit error-lookup repair (impossible when $|E| \gg 2^G$) vs. contractive turnover re-asserting $g$ inside a finite cytoplasmic bootstrap basin with non-zero copying holonomy $\Delta g$.
  - **Math & Lean 4 proof:** `f59a_finite_generator_forces_phenotypic_dependence`, `f59b_separable_switches_force_rank1_spandrels`, `f59c_correlated_spandrels_still_allow_oblique_inversion`, `f59d_living_cycle_is_nonclosing_covering_helix` in [FailureModes_F59_SpandrelIndependenceAndQuasiCycles.lean](proofs/FailureModes_F59_SpandrelIndependenceAndQuasiCycles.lean).
  - **Priority rationale:** Assuming phenotypic independence turns millions of co-determined molecular spandrels into false adaptive/mechanistic stories (FP), while overcorrecting into "correlated = useless" throws away oblique inversions of the true generator (FN).

---

## Reporting template

- **Claim:** precise, falsifiable statement.
- **Observation:** what was measured, at what unit, and with what selection.
- **Alternatives:** at least one credible competing mechanism, including null or measurement artifact.
- **Discriminating test:** an experiment whose predictions differ.
- **Uncertainty:** confidence intervals, power and dependence assumptions.
- **Failure condition:** observations that would overturn the claim.
- **Status:** proven mathematical fact / replicated empirical observation / provisional interpretation / conjecture.

For human escalation, candidate lifecycle and error measurement, see [REASONING_LAYERS.md](REASONING_LAYERS.md). Relevant literature is in [REFERENCES.md](REFERENCES.md).
