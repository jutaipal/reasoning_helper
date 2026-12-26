# AI reasoning checklist

Use only the relevant section; establish **why, then what, then how**, and scale review to the downstream consequence.

## Lower: avoid missed discoveries

- Are all relevant possible worlds, outcomes and alternatives represented, including both/neither and rare mechanisms?
- Do identity, counting units, aggregation, premature discretisation (F42) or joint outcome models exclude genuine possibilities?
- Have we mistaken insufficient power or non-significance for disproof (F09/F23), or assumed an untested trade-off is necessary (F07)?
- Are exploratory contrasts matched to the noise model without unregularised division by small or zero-prone denominators (F43)?
- Is assumed mechanism complexity justified by independent information sources rather than measured dimensions or possible interactions (F41)?
- Could a sparse, modular or low-dimensional mechanism explain a high-dimensional problem? Would randomised simultaneous perturbations reveal interactions missed by a one-variable-at-a-time screen (F33/F34)? Compare coverage and identification under equal budgets.
- Are unusual candidates retained as unresolved rather than discarded on plausibility alone? Can a later agent recover the candidate inventory?
- Could noisy individual observations or incomplete sampling still yield a precise aggregate? Would labels identifying shared objects (e.g. UMIs) improve inference even at lower depth (F37–F39)?

## Higher: avoid unsupported acceptance

- Is the claim measurement, association, prediction, causation or mechanism? Does the evidence identify it? Does the experiment answer the intended question, with positive and negative controls?
- Verify both implication directions, quantifier scope, units, denominators, joint probabilities, base rates, sensitivity and specificity (recovering known positives does not validate new hits; F05, F26, F27).
- Distinguish statistical significance, effect magnitude, precision, bias and explanatory sufficiency (F09, F42): does the estimated effect quantitatively account for the phenomenon?
- Check selection, aggregation, independent sampling, multiple testing, causal confounders, leakage and dependence-preserving permutation/null design (F44).
- What structure is imposed by conditioning, matching, alignment, ratios, normalisation, labels or model architecture (F03, F35, F44)? Run the identical pipeline on a dependence-preserving null—and remember that a matched null diagnoses global-null bias but does not de-bias a mis-conditioned estimator (fix the conditioning slice instead).
- Which variables or observations are assumed independent, and why (F08)? Account for true value, structured/correlated error, and measurement-specific uncorrelated noise (checking $\operatorname{Cov}(\varepsilon_i,S_j)=0$ in additive models or using multiplicative/count models where appropriate; F43).
- Test alternative mechanisms, counterexamples and the boundaries of heuristic transfer. Use independent data/proofs/tests rather than consensus.
- Label verified within scope, contradicted with evidence, unresolved or deferred. Do not infer impossibility from failure to verify.
- Compare estimator bias, covariance, variance and total cost with and without grouping labels; do not require per-group consensus unless the estimand requires it.

## Escalation and record

- For high consequence, unresolved conflicts or costly actions, present evidence and alternatives for human review; human agreement is not verification.
- Preserve claims, independent evidence, negative results, candidate losses, rationale and reproducibility metadata. Report discovery recall and final false acceptance separately when ground truth permits.



## Transfer audit

- What abstract rule explains the correction? Which assumptions matter?
- Would the same reasoning hold if objects, domain and vocabulary changed? Test an isomorphic example and a misleading near-match.
- Is a previously corrected error recurring in a new context? Record the invariant, not merely the answer.
