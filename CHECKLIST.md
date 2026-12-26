# AI reasoning checklist

Use only the relevant section; scale review to the downstream consequence.

## Lower: avoid missed discoveries

- Are all relevant possible worlds, outcomes and alternatives represented, including both/neither and rare mechanisms?
- Do identity, counting units, aggregation or joint outcome models exclude genuine possibilities?
- Have we mistaken insufficient power or non-significance for disproof, or assumed an untested trade-off is necessary?
- Is assumed mechanism complexity justified by independent information sources rather than measured dimensions or possible interactions?
- Could a sparse, modular or low-dimensional mechanism explain a high-dimensional problem? Would randomised simultaneous perturbations reveal interactions missed by a one-variable-at-a-time screen? Compare coverage and identification under equal budgets.
- Are unusual candidates retained as unresolved rather than discarded on plausibility alone? Can a later agent recover the candidate inventory?

- Could noisy individual observations or incomplete sampling still yield a precise aggregate? Would labels identifying shared objects improve inference without more observations?

## Higher: avoid unsupported acceptance

- Is the claim measurement, association, prediction, causation or mechanism? Does the evidence identify it?
- Verify both implication directions, quantifier scope, joint probabilities, base rates, sensitivity and specificity.
- Check selection, aggregation, independent sampling, multiple testing, causal confounders, leakage and valid permutation/null design.
- What structure is imposed by conditioning, matching, alignment, labels or model architecture? Apply the identical analysis to a mechanism-free matched null, including adaptive selection where necessary.
- Which variables or observations are assumed independent, and why? Consider weak but cumulative covariance, shared causes and selection-created dependence; test sensitivity to deviations.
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

## Capability fog and anti-Goodhart audit

- Have new tools or changed cost ratios ($\alpha/\beta$, streaming closed-loop labs, simulation substitution) invalidated an assumption behind the current strategy? If so, re-derive from the inherited *Why* rather than obeying obsolete scaffolding (see [PRINCIPLES_OF_HOW.md](PRINCIPLES_OF_HOW.md)).
- **Non-stationary frontier & dynamic systems (H6, F44):** Are we retrying a method simply because it worked on earlier high-scope discoveries, when the remaining undiscovered residual or an evolving/adaptive system has shifted away from what that method can see?
- **Single-question particulars vs. noise (H7c):** Could a candidate discarded as "noise" be a genuine $g = 1$ particular that is unidentifiable from cross-sectional covariance alone, and would replication above the noise floor or targeted intervention separate it?
- **Calibration vs. repeatability (H9):** When pooling data across labs or batches, is inter-source calibration variance ($\tau_{\text{lab}}^2$) dominating contrasts? Would a unified high-repeatability assay (with $O(1)$ absolute anchors where needed) avoid an $\Omega(L)$ calibration tax?
- Is every reproducibility ceiling paired with a decision-utility / signal-to-noise floor, and is coverage reported when domain or dataset selection is released (F42)?
- Could a different problem decomposition or state-variable ontology beat the current one prospectively on provenance-clean held-out splits (F43)?

