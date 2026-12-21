# Reasoning failure modes

Each entry gives the failure, a corrective check, and its epistemic status.

## Originally identified or emphasised in this project

1. **UMI / objects versus kinds (type–token confusion).** Confusing the number of observed objects, molecules or reads with the number of distinct types or mechanisms. Unique molecular identifiers estimate distinct original molecules under specific experimental assumptions; they do not directly count distinct sequence classes or biological mechanisms. **Check:** explicitly define the identity relation and denominator for each count. *Illustrative domain-specific observation.*
2. **Statistics-to-biology leap.** Treating statistical enrichment, or lack thereof, as direct evidence of biological mechanism or its absence. **Check:** write separate statements for measurement, test, power, causal inference and biological interpretation; consider assay sensitivity and relevant background. *Established inference concern.*
3. **Diagonal versus multinomial representation (Jolma et al., Cell Fig. 1b).** Mistaking a simplified diagonal or independent-position model for an adequate joint multinomial description when interactions matter. **Check:** examine which joint outcomes the model excludes; compare likelihood or predictive fit on held-out observations. The exact paper/figure interpretation should be independently checked before presenting it as established. *Project observation requiring source verification.*
4. **Ecological fallacy.** Inferring individual-level associations from group-level summaries (and the converse error, atomistic fallacy). **Check:** specify aggregation level; test conclusions with appropriately matched individual data. *Established.*
5. **Type I / Type II confusion and pathway coverage.** High precision or recovery of known positives does not imply high recall of unknown positives; absence of observed false positives says little about false negatives. Conversely, recovering all known pathway components does not, by itself, validate every additional candidate from the same assay. **Check:** distinguish sensitivity, specificity, positive predictive value, false discovery rate and sampling bias; calibrate on independently adjudicated labels. Not identical to failure to apply Bayes' rule, though base-rate neglect can compound it. *Established.*
6. **Incomplete mental models / failure to iterate.** Considering only explicit scenarios rather than systematically enumerating alternatives and revising the model. Johnson-Laird's mental-model theory provides a framework; claims about a precise second-order-logic threshold in natural language remain hypotheses pending verification. **Check:** construct a full outcome matrix, countermodels, quantified propositions and counterfactuals. *Established broad phenomenon; specific explanation speculative.*
7. **Assumed optimality and premature trade-offs.** Treating observed conflicting objectives as fundamental without testing whether common improvement directions remain. **Check:** seek Pareto-improving directions and quantify local Pareto stationarity; distinguish constraints, objective geometry and distance to stationarity. *Mathematical results below; broad dynamic principle remains a hypothesis.*
8. **Unjustified independence.** Treating correlated reads, replicates, genes, experiments, samples or model predictions as independent evidence. **Check:** identify independent sampling units and preserve dependencies in uncertainty estimates and permutation schemes. *Established.*
9. **Non-significance as evidence of no effect.** Failure to reject a null is not proof of the null. **Check:** report effect intervals, power or precision, equivalence bounds where appropriate, and the smallest scientifically relevant effect. *Established.*
10. **Irrelevant-context heuristic transfer.** Extending an approximation beyond the conditions that make it valid; for instance, an infinite decimal such as 8.888… is not equal to 9, despite superficial similarity to the mathematically exact identity 8.999… = 9. **Check:** state the exact transformation, limiting argument or invariant needed to generalise. *Project illustration.*

## Additional established or well-supported failure modes to test

11. **Selection/collider bias.** Conditioning on inclusion in a dataset can induce an association that does not exist in the population. **Check:** draw a causal diagram and test how selection occurs.
12. **Survivorship and publication bias.** Inferring mechanism or success rates from visible successes while missing failed trials, unpublished negatives or discarded model runs. **Check:** account for the selection process and denominator.
13. **Pseudoreplication.** Treating technical replicates or nested samples as independent biological replicates. **Check:** specify experimental unit; use hierarchical modelling or cluster-aware inference.
14. **Regression to the mean.** Misattributing natural reversion following extreme observations to an intervention. **Check:** compare with appropriate controls and repeated measurements.
15. **Confounding and reverse causation.** Interpreting an observed association as a causal effect without separating common causes and directionality. **Check:** explicit causal estimand, design and negative controls.
16. **Multiple testing / researcher degrees of freedom.** Selecting hypotheses, features or thresholds after observing the same data and reporting unadjusted significance. **Check:** predefine contrasts, report all selection steps, independently validate, control relevant error rates.
17. **Data leakage and correlated evaluation splits.** Apparent out-of-sample performance caused by train/test overlap, correlated samples, shared origin, sequence similarity or selection using the test set. **Check:** split by biological independence and experimental provenance; compare against leakage-resistant baselines.
18. **Base-rate neglect.** Ignoring prevalence when translating test sensitivity and specificity to the probability that a positive prediction is correct. **Check:** compute posterior predictive value with an explicit prior prevalence.
19. **Simpson's paradox.** Aggregate trends reverse or change after stratifying by relevant groups. **Check:** compare stratified and pooled estimates with a causal account of which is appropriate.
20. **Metric substitution / Goodhart effects.** Optimising an easy proxy while silently losing the property of interest. **Check:** independently audit intended outcomes, rare failures and distribution shifts.
21. **Explaining away / single-cause fixation.** Treating a plausible explanation as uniquely supported without contrasting alternatives. **Check:** compute competing predictions and look for discriminating measurements.
22. **Overconfidence from model expressivity.** A flexible model's fit does not show that its internal features correspond to genuine mechanisms. **Check:** intervention, replication, null-feature rejection, ablations, independent datasets.
23. **Conflating absence of evidence and evidence of absence.** Negative evidence becomes meaningful only if the observation would probably have occurred under the hypothesised effect. **Check:** calculate detection probability under the alternative.
24. **False dichotomies and omitted quadrants.** Considering A or B while ignoring both, neither, interactions or latent third factors. **Check:** enumerate the truth table and identify missing experiments.
25. **Dependence-blind null/permutation tests.** Permuting labels in ways that destroy valid dependencies and create invalid p-values. **Check:** preserve exchangeability blocks and cluster structure under the null.

## Additional structural concerns

26. **Quantifier reversal.** ∀x ∃y P(x,y) does not entail ∃y ∀x P(x,y). Test with a two-element universe and P(x,y) meaning equality.
27. **Conditional reversal and necessary versus sufficient conditions.** P(A|B) is not P(B|A); A → B does not entail B → A. Check both directions and base rates explicitly.
28. **Noncommutativity.** Operations such as selection and aggregation, averaging and nonlinear transformations, or matrix multiplication need not commute. Check order on small exact examples.
29. **Invalid composition.** Individually valid statements or locally optimal actions need not compose into a jointly valid or globally optimal result. Test interactions and constraints.
30. **Premature closure / belief bias.** A convincing explanation or familiar conclusion can halt search before alternatives are represented. Check formally equivalent problems with different semantic content.
31. **Correlated reviewer errors.** Agreement between agents with shared priors or training is not proof; use external evidence, formal verification or independent tests.
32. **Premature hypothesis rejection.** A candidate failing a low-power screen is not disproven. Separate rejection on evidence from deferral, uncertainty or resource limits; measure discovery recall as well as final precision.

## Reporting template

- **Claim:** precise, falsifiable statement.
- **Observation:** what was measured, at what unit, and with what selection.
- **Alternatives:** at least one credible competing mechanism, including null or measurement artifact.
- **Discriminating test:** an experiment whose predictions differ.
- **Uncertainty:** confidence intervals, power and dependence assumptions.
- **Failure condition:** observations that would overturn the claim.
- **Status:** proven mathematical fact / replicated empirical observation / provisional interpretation / conjecture.
