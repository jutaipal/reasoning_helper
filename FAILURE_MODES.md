# Reasoning failure modes

Categorised by where the principal downstream harm occurs: missed discoveries (false negatives), unsupported accepted claims (false positives), or both. Stable IDs F01–F32 retain the previous catalogue numbering; F33–F35 add dimensionality, perturbation design and imposed-information concerns. These are operational priorities, not mutually exclusive psychological categories or measured rates. All layers should know the rules relevant to their task; do not require exhaustive expensive verification before a candidate can be proposed.

## A. Discovery: prevent false negatives (highest priority for lower-level agents)

These errors can prevent true hypotheses from ever reaching review. The agent should systematically broaden the candidate set, retain unusual possibilities and distinguish failure to detect from evidence against. A candidate remains provisional.

- **F06.** **Incomplete mental models / failure to iterate.** Considering only explicit scenarios rather than systematically enumerating alternatives and revising the model. Johnson-Laird's mental-model theory provides a framework; claims about a precise second-order-logic threshold in natural language remain hypotheses pending verification. **Check:** construct a full outcome matrix, countermodels, quantified propositions and counterfactuals. *Established broad phenomenon; specific explanation speculative.*
  - **Priority rationale:** Omitted possible worlds hide valid candidates.
- **F24.** **False dichotomies and omitted quadrants.** Considering A or B while ignoring both, neither, interactions or latent third factors. **Check:** enumerate the truth table and identify missing experiments.
  - **Priority rationale:** Missing cases never enter the search.
- **F21.** **Single-cause fixation / premature explanation.** Treating a plausible explanation as uniquely supported without contrasting alternatives. **Check:** compute competing predictions and look for discriminating measurements.
  - **Priority rationale:** A plausible explanation crowds out alternatives.
- **F30.** **Premature closure / belief bias.** A convincing explanation or familiar conclusion can halt search before alternatives are represented. Check formally equivalent problems with different semantic content.
  - **Priority rationale:** Familiarity prevents exploration of less familiar valid explanations.
- **F32.** **Premature hypothesis rejection.** A candidate failing a low-power screen is not disproven. Separate rejection on evidence from deferral, uncertainty or resource limits; measure discovery recall as well as final precision.
  - **Priority rationale:** Weak evidence is mistaken for disproof.
- **F09.** **Non-significance as evidence of no effect.** Failure to reject a null is not proof of the null. **Check:** report effect intervals, power or precision, equivalence bounds where appropriate, and the smallest scientifically relevant effect. *Established.*
  - **Priority rationale:** Low statistical power excludes real effects.
- **F23.** **Conflating absence of evidence and evidence of absence.** Negative evidence becomes meaningful only if the observation would probably have occurred under the hypothesised effect. **Check:** calculate detection probability under the alternative.
  - **Priority rationale:** Non-detection is used as a veto.
- **F07.** **Assumed optimality and premature trade-offs.** Treating observed conflicting objectives as fundamental without testing whether common improvement directions remain. **Check:** seek Pareto-improving directions and quantify local Pareto stationarity; distinguish constraints, objective geometry and distance to stationarity. *See TRADEOFFS.md; broad dynamic principle remains a hypothesis.*
  - **Priority rationale:** Potential joint improvements are never attempted.
- **F12.** **Survivorship and publication bias.** Inferring mechanism or success rates from visible successes while missing failed trials, unpublished negatives or discarded model runs. **Check:** account for the selection process and denominator.
  - **Priority rationale:** Unseen failures or mechanisms disappear from the evidence base.

- **F33.** **Ambient versus intrinsic dimensionality.** Assuming that every input variable or possible interaction requires separate inference because the ambient problem is high-dimensional. **Check:** seek sparse, low-order, modular or latent representations; compare mechanism discovery and prediction under matched sampling budgets. Preserve rare supported residual mechanisms and test dense/unstructured alternatives.
  - **Priority rationale:** Treating all dimensions as essential causes premature rejection of promising search strategies.
- **F34.** **One-factor-at-a-time dogma.** Rejecting simultaneous randomised or factorial perturbations as inherently unable to identify mechanisms. OFAT may miss interactions invisible at its baseline; randomised designs can estimate effects when coverage, identifiability and signal-to-noise suffice. **Check:** compare random/factorial/multi-context and single-variable designs; perform targeted validation of discoveries. Do not mistake randomisation for guaranteed identification.
  - **Priority rationale:** Real interactions and reusable general rules may never be tested.

## B. Verification: prevent false positives (highest priority for higher-level agents)

These errors can turn attractive but invalid ideas into accepted conclusions. Review demands formally valid inference and evidence appropriate to the claim; agreement or plausibility alone is insufficient. Retain unresolved candidates rather than rejecting them on missing evidence.

- **F02.** **Statistics-to-biology leap.** Treating statistical enrichment, or lack thereof, as direct evidence of biological mechanism or its absence. **Check:** write separate statements for measurement, test, power, causal inference and biological interpretation; consider assay sensitivity and relevant background. *Established inference concern.*
  - **Priority rationale:** Association is promoted to mechanism.
- **F04.** **Ecological fallacy.** Inferring individual-level associations from group-level summaries (and the converse error, atomistic fallacy). **Check:** specify aggregation level; test conclusions with appropriately matched individual data. *Established.*
  - **Priority rationale:** Group-level observations become unsupported individual claims.
- **F08.** **Independence as an unjustified default.** Treating independence as a methodological convention rather than a mathematical hypothesis. Real variables, samples and model errors frequently have common origins or constraints. Even tiny positive average covariance can destroy nominal precision at large n. **Check:** identify the asserted factorisation, its justification and consequences if it fails. Use dependence-aware inference, blocked/clustered resampling, appropriate experimental units and sensitivity analysis; do not infer independence from zero correlation. Independence may be a useful designed or approximate property. *Established statistical concern; universality of dependence is not assumed.*
  - **Priority rationale:** Multiple dependent observations may be mistakenly treated as independent evidence.
- **F11.** **Selection/collider bias.** Conditioning on inclusion in a dataset can induce an association that does not exist in the population. **Check:** draw a causal diagram and test how selection occurs.
  - **Priority rationale:** Selection-induced association is accepted as real.
- **F13.** **Pseudoreplication.** Treating technical replicates or nested samples as independent biological replicates. **Check:** specify experimental unit; use hierarchical modelling or cluster-aware inference.
  - **Priority rationale:** Replicate counts exaggerate certainty.
- **F14.** **Regression to the mean.** Misattributing natural reversion following extreme observations to an intervention. **Check:** compare with appropriate controls and repeated measurements.
  - **Priority rationale:** Natural reversion is misattributed to intervention.
- **F15.** **Confounding and reverse causation.** Interpreting an observed association as a causal effect without separating common causes and directionality. **Check:** explicit causal estimand, design and negative controls.
  - **Priority rationale:** Association is accepted as causal.
- **F16.** **Multiple testing / researcher degrees of freedom.** Selecting hypotheses, features or thresholds after observing the same data and reporting unadjusted significance. **Check:** predefine contrasts, report all selection steps, independently validate, control relevant error rates.
  - **Priority rationale:** Selected noise is declared signal.
- **F17.** **Data leakage and correlated evaluation splits.** Apparent out-of-sample performance caused by train/test overlap, correlated samples, shared origin, sequence similarity or selection using the test set. **Check:** split by biological independence and experimental provenance; compare against leakage-resistant baselines.
  - **Priority rationale:** Contamination inflates apparent generalisation.
- **F18.** **Base-rate neglect.** Ignoring prevalence when translating test sensitivity and specificity to the probability that a positive prediction is correct. **Check:** compute posterior predictive value with an explicit prior prevalence.
  - **Priority rationale:** Posterior confidence is overstated.
- **F20.** **Metric substitution / Goodhart effects.** Optimising an easy proxy while silently losing the property of interest. **Check:** independently audit intended outcomes, rare failures and distribution shifts.
  - **Priority rationale:** Proxy performance is mistaken for target success.
- **F22.** **Overconfidence from model expressivity.** A flexible model's fit does not show that its internal features correspond to genuine mechanisms. **Check:** intervention, replication, null-feature rejection, ablations, independent datasets.
  - **Priority rationale:** Predictive fit is mistaken for mechanistic truth.
- **F25.** **Dependence-blind null/permutation tests.** Permuting labels in ways that destroy valid dependencies and create invalid p-values. **Check:** preserve exchangeability blocks and cluster structure under the null.
  - **Priority rationale:** Invalid null distributions create misleading evidence.
- **F27.** **Conditional reversal and necessary versus sufficient conditions.** P(A|B) is not P(B|A); A → B does not entail B → A. Check both directions and base rates explicitly.
  - **Priority rationale:** An invalid converse is accepted.
- **F31.** **Correlated reviewer errors.** Agreement between agents with shared priors or training is not proof; use external evidence, formal verification or independent tests.
  - **Priority rationale:** Correlated judgement is treated as independent corroboration.

- **F35.** **Rediscovery of analysis-imposed information.** Generalising F03 beyond sequence analysis: features used to select, cluster, label, align or constrain objects may reappear in the output without supplying new evidence about the world. **Check:** track provenance of each claimed feature; reconstruct the mechanism-free generative model and run the entire adaptive analysis on appropriate null data; compare independently measured consequences. Conditioning-induced patterns can be real properties of the selected population without demonstrating the proposed mechanism.
  - **Priority rationale:** A representation's built-in assumptions can be reported as empirical discoveries.

## C. Both: structural representation errors (check early, audit formally at review)

These failures can either omit a true possibility or manufacture a false one. Discovery should use quick explicit representations without over-filtering; verification should check the representation itself and its implications.

- **F01.** **UMI / objects versus kinds (type–token confusion).** Confusing the number of observed objects, molecules or reads with the number of distinct types or mechanisms. Unique molecular identifiers estimate distinct original molecules under specific experimental assumptions; they do not directly count distinct sequence classes or biological mechanisms. **Check:** explicitly define the identity relation and denominator for each count. *Illustrative domain-specific observation.*
  - **Priority rationale:** Wrong counting units can omit genuine types or inflate their support.
- **F03.** **Conditional representation / imposed structure (Jolma et al., Cell 2013 Fig. 1B).** In a seed-matched set, counting bases fixed by the matching procedure as independent evidence for specificity is circular. The BARHL2 seed alignment looks specific even in the input library; the multinomial variable-position counts remove this particular imposed structure. **Check:** reconstruct how each observation entered the representation; use conditional counts or a matched null that repeats selection and preprocessing. An alignment can still be appropriate if evaluated against a matched null. *Figure supplied by project author; analytic null example in THEORETICAL_FOUNDATIONS.md.*
  - **Priority rationale:** An imposed pattern can become a false discovery or mask real conditional variation.
- **F05.** **Type I / Type II confusion and pathway coverage.** High precision or recovery of known positives does not imply high recall of unknown positives; absence of observed false positives says little about false negatives. Conversely, recovering all known pathway components does not, by itself, validate every additional candidate from the same assay. **Check:** distinguish sensitivity, specificity, positive predictive value, false discovery rate and sampling bias; calibrate on independently adjudicated labels. Not identical to failure to apply Bayes' rule, though base-rate neglect can compound it. *Established.*
  - **Priority rationale:** Confusing error rates can suppress discoveries or validate false positives.
- **F10.** **Irrelevant-context heuristic transfer.** Extending an approximation beyond the conditions that make it valid; for instance, an infinite decimal such as 8.888… is not equal to 9, despite superficial similarity to the mathematically exact identity 8.999… = 9. **Check:** state the exact transformation, limiting argument or invariant needed to generalise. *Project illustration.*
  - **Priority rationale:** An invalid analogy can both rule out an exception and accept a wrong claim.
- **F19.** **Simpson's paradox.** Aggregate trends reverse or change after stratifying by relevant groups. **Check:** compare stratified and pooled estimates with a causal account of which is appropriate.
  - **Priority rationale:** Aggregation can hide an effect or manufacture a marginal trend.
- **F26.** **Quantifier reversal.** ∀x ∃y P(x,y) does not entail ∃y ∀x P(x,y). Test with a two-element universe and P(x,y) meaning equality.
  - **Priority rationale:** Reversed quantifiers omit possible solutions or assert nonexistent ones.
- **F28.** **Noncommutativity.** Operations such as selection and aggregation, averaging and nonlinear transformations, or matrix multiplication need not commute. Check order on small exact examples.
  - **Priority rationale:** Changing operation order can erase signal or produce artifacts.
- **F29.** **Invalid composition.** Individually valid statements or locally optimal actions need not compose into a jointly valid or globally optimal result. Test interactions and constraints.
  - **Priority rationale:** Ignored interactions can conceal real mechanisms or validate incorrect combinations.

- **F36. Context-bound correction / failure of structural transfer.** A correct rule is accepted in one example but the original erroneous heuristic returns in another formally equivalent setting. **Check:** extract the invariant, map entities and assumptions, and test novel isomorphic and non-isomorphic cases. See REASONING_TRANSFER.md. **Priority:** both; discovery false negatives and verification false positives. *Project observation; related to established transfer and analogy research.*

## D. Statistical aggregation and informative partitions

- **F37. Individual reliability fallacy (lower).** Rejecting a population estimator because individual observations are noisy. **Check:** derive estimator uncertainty separately from observation uncertainty; assess bias and covariance.
- **F38. Assumed completeness requirement (lower).** Assuming each group or molecule must be exhaustively observed before aggregate inference is useful. **Check:** derive sampling probabilities and uncertainty for the target estimand; compare incomplete random sampling with exhaustive coverage.
- **F39. Failure to recognise informational partitions (both).** Treating labels identifying shared latent objects as useless overhead, without considering the partition they reveal. **Check:** compare labelled and unlabelled observation models at fixed cost and at reduced depth; account for collisions and label errors.
- **F40. Confusing random and systematic error (higher).** Assuming errors necessarily compound, or conversely that all errors average away. **Check:** calculate bias and covariance of the actual estimator; test shared errors and systematic bias.

- **F41. Confusing observed dimensionality with generative complexity (both).** Many measured dimensions or possible interactions do not imply many independently encoded mechanisms. **Check:** distinguish ambient and intrinsic dimension, identify information sources, and test simpler generative explanations. Kolmogorov complexity and minimum description length motivate this check; exact Kolmogorov complexity is uncomputable. Whether AI is less susceptible than humans is untested.

- **F42. Premature discretisation / qualitative substitution (both).** Replacing a probability, effect size, efficiency or degree of evidence with a binary predicate and then using the predicate as if it preserved quantitative information. Context-dependent thresholds can turn nonzero possibility into certainty, near certainty into ignorance, imperfection into ineffectiveness, or a nonzero mechanism into a quantitatively sufficient explanation. Related to F02, F09, F24 and F36. **Discovery check:** do not reject an imperfect method or partially supported hypothesis merely because its success is not guaranteed. **Verification check:** retain magnitudes, uncertainty, units and relevant denominators; propagate them through an explicit quantitative model and compare the predicted effect with the effect requiring explanation. If rounding, thresholding or a causal amplification is necessary, justify it and test sensitivity. Discrete actions based on justified decision thresholds are legitimate; replacing quantitative premises with binary labels is not generally inference-preserving. For example, if a mechanism explains 10% of an additive outcome and an intervention reduces that mechanism by 1%, the expected reduction is 0.1% of the total, not evidence for a large overall reduction (unless additional interactions or amplification are demonstrated). Imperfect screening can reduce transmission even if it misses infections; actual benefit depends on timing, frequency, behaviour and onward transmission prevented. *Related established literature:* [Kahneman & Tversky (1979), prospect theory](https://doi.org/10.2307/1914185); [Reyna (2008), fuzzy-trace theory](https://hdpublications.human.cornell.edu/hdpublic/docs/2008%20Reyna_ATheoryofMDMArt.pdf); [Wasserstein & Lazar (2016), ASA statement on p-values](https://doi.org/10.1080/00031305.2016.1154108); [Larremore et al. (2021), screening frequency and sensitivity](https://pmc.ncbi.nlm.nih.gov/articles/PMC7775777/). Their unification as an AI failure mode is a proposed framework, not an established common cognitive mechanism.

- **F43. Perfect-measurement fallacy / uncertainty-blind inference (both).** Treat every empirical measurement as having at least three conceptual components: the true value, systematic/structured error and measurement-specific uncorrelated noise. The structured term includes systematic bias and all correlated error components, including shared stochastic errors; it can depend on many variables and be multidimensional. These components may be unknown or unreported, but must not be assumed absent. Write an additive measurement model where appropriate: $Y_i=\theta_i+S_i+\varepsilon_i$, with zero-mean residual noise and $\operatorname{Cov}(\varepsilon_i,\varepsilon_j)=0$ for distinct measurements under the model. Uncorrelated residuals are a modelling objective to test, not a default assumption of independence; the decomposition need not be identifiable from the measurements alone. Only the uncorrelated component is guaranteed to contribute additively to the variance of an average; its variance decreases with sample size under bounded individual variances. Structured errors may persist, accumulate or cancel depending on their covariance and bias. **Check:** choose transformations and estimators based on the measurement model and error propagation, not algebraic equivalence on exact scalars. For example, in autoseed local-maximum scoring, $a>b$, $a-b>0$ and $a/b>1$ are equivalent when $b>0$, but differences and ratios can rank strengths differently; division by a small noisy denominator can amplify noise. Subtraction is better behaved under additive noise, whereas relative or multiplicative noise may justify other scores. Related to F02, F08, F37, F40, F42. **Discovery:** do not discard genuine effects because individual measurements are noisy. **Verification:** test systematic bias, residual dependence and transformation sensitivity before accepting a quantitative conclusion.

- **F44. Processing-induced structure / garbage-in–garbage-out violation (verification).** Mathematical transformations, selection, normalisation, smoothing and model fitting can produce apparent structure even from independent random inputs. For mutually independent $A,B,C$ with $C>0$ and finite relevant moments, $\operatorname{Cov}(A/C,B/C)=\mathbb E[A]\mathbb E[B]\operatorname{Var}(1/C)$, by factoring the joint expectation and subtracting the product of means. Positive means and a nonconstant common denominator therefore induce positive covariance without an underlying association. Fixed-sum normalisation, smoothing and conditioning can also induce dependencies. Related to F43 and imposed versus discovered structure. **Verification:** use permutation tests where exchangeability under the null is justified, or suitable simulated nulls; preserve relevant nuisance dependencies (e.g. blocks, repeated measures, sequence composition or shared experimental origin). Repeat the full discovery pipeline, including selection, tuning and multiplicity correction, on null inputs. Compare the claimed statistic against its null distribution; control false discovery rates or family-wise error where appropriate. A null-generated pattern is not itself a failure; interpreting it as evidence of a mechanism without adequate validation is. A failed significance test is not proof of absence. Common-denominator spurious correlation is established mathematics, not a novelty claim.

## Reporting template

- **Claim:** precise, falsifiable statement.
- **Observation:** what was measured, at what unit, and with what selection.
- **Alternatives:** at least one credible competing mechanism, including null or measurement artifact.
- **Discriminating test:** an experiment whose predictions differ.
- **Uncertainty:** confidence intervals, power and dependence assumptions.
- **Failure condition:** observations that would overturn the claim.
- **Status:** proven mathematical fact / replicated empirical observation / provisional interpretation / conjecture.


For human escalation, candidate lifecycle and error measurement, see REASONING_LAYERS.md. Relevant literature is in REFERENCES.md.


