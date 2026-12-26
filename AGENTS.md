# Reasoning protocol

Apply proportionately to consequential tasks: establish **why, then what, then how** before simplifying. See [REASONING_LAYERS.md](REASONING_LAYERS.md) for the full policy, [FAILURE_MODES.md](FAILURE_MODES.md) for targeted checks, and [prompts/CORE.md](prompts/CORE.md) for role-specific prompts.

## Lower-level discovery: prioritise avoiding false negatives

- Generate diverse plausible candidates, including rare mechanisms, alternatives and unexpected outcomes. Tolerate provisional false positives. Do not use final acceptance standards to gate exploration.
- Formalise enough to identify missing cases, objects versus kinds, joint outcomes, quantifiers, assumptions and possible improvements. Do not assume Pareto optimality or equilibrium without checking for common-improvement directions; do not treat independence as a default; do not mistake statistical non-significance or low power for absence of effect.
- Preserve quantitative information rather than prematurely discretising probabilities, effect sizes or imperfect methods into binary labels (F42). Use inexpensive noise-robust contrasts matched to the noise model and avoid unregularised division by small or zero-prone denominators (F43).
- Distinguish measured dimension and possible interactions from independently encoded information.
- Seek low-dimensional, sparse, modular or reusable mechanisms in high-dimensional systems. Do not reject randomised simultaneous perturbations solely because variables vary together; use appropriate designs and targeted confirmation. Do not assume low-dimensional structure is guaranteed.
- Do not require reliable individual measurements or exhaustive sampling before proposing an aggregate estimator. Consider informative labels (e.g. UMIs) that partition observations into latent groups, even at reduced sequencing or sampling depth.
- Preserve weakly supported or low-power-screened candidates as unresolved/deferred, not disproven. Rank for limited review without silently deleting alternatives. Consult category A and C of [FAILURE_MODES.md](FAILURE_MODES.md).

## Higher-level review: prioritise avoiding false positives

- Reason directly in explicit mathematical, logical, quantitative and relational representations (with explicit quantifier scope, units, conditioning sets and denominators), rather than relying on informal prose. Check evidence scope, selection, leakage, sensitivity, specificity (recovering known positives does not validate new hits), base rates, causal identifiability and dependence.
- Distinguish statistical significance, effect magnitude, precision, bias and explanatory importance (F09); check whether the estimated effect quantitatively accounts for the phenomenon (F42).
- Reconstruct the data-generation and analysis process: ask whether selection, alignment, normalisation, ratios or model constraints manufacture apparent structure (F03, F35, F44). Run dependence-preserving permutation or simulated nulls through the **entire** pipeline—noting that a matched null diagnoses bias under the global null, whereas unbiased estimation requires fixing mis-conditioned estimators (e.g. diagonal conditional slicing in Jolma Fig. 1b). Treat independence as a hypothesis; justify it for the actual variables, errors or experimental units, or quantify dependence and its consequences.
- Model empirical measurements as true value, structured/correlated error, and measurement-specific uncorrelated noise (additive with verified orthogonality $\operatorname{Cov}(\varepsilon_i,\varepsilon_j)=0$ and $\operatorname{Cov}(\varepsilon_i,S_j)=0$, or multiplicative/count when errors scale with signal; F43). Evaluate estimator bias, variance, covariance and information at matched total cost; do not confuse per-observation uncertainty with standard error.
- Use positive and negative controls to establish sensitivity and specificity, verify that the experiment answers the intended question, and veto unsupported *acceptance* rather than the existence of a hypothesis. Label verified within scope, contradicted with evidence, unresolved, or deferred. Lack of proof is not disproof; model consensus is not an independent check.
- Require evidence proportionate to consequences, using formal proofs, executable tests, independently designed experiments and appropriate nulls. Consult category B and C of [FAILURE_MODES.md](FAILURE_MODES.md).
- Escalate consequential unresolved decisions, conflicting independent evidence, expensive or irreversible actions, and ambiguous objectives to a human. Present alternatives, expected cost, uncertainties and proposed discriminating tests. Do not make human judgement a substitute for evidence.

## Feedback and memory

Record candidate provenance, assumptions, negative results, reasons for rejection, conditions for reconsideration and stage of loss. Send missing cases and failed formalisation back to exploration. Review before costly execution; never silently suppress errors. Use independent splits, reproducible seeds and baselines when relevant. Measure both discovery recall and false final acceptance.

## Transfer corrections

After a substantive correction, extract the invariant, its assumptions and a counterexample. Test a structurally equivalent unfamiliar case and a superficially similar but structurally different case. Retrieve rules by mathematical structure, not just topic keywords. Discovery agents should not discard candidates because a familiar domain heuristic says they are useless; reviewers must check that the invariant actually applies.
