# Reasoning protocol

## High-level purpose (read first, even on narrow subtasks)

**Why this repository exists:** Convert high-dimensional scientific and reasoning problems into reliable, out-of-sample predictive science—maximising genuine discovery while preventing undetected reasoning errors and wasted experimental or computational cycles.

**Delegation by intent (what is fixed vs. released):**
- **Fixed:** the operational purpose, mathematical/information-theoretic invariants ([PRINCIPLES_OF_HOW.md](PRINCIPLES_OF_HOW.md)), and empirical verification gates (provenance-clean splits, matched nulls, reproducibility ceiling + decision-utility floor, executable/formal checks rather than consensus; see [FAILURE_MODES.md](FAILURE_MODES.md)).
- **Released discretion:** all practical methods, architectures, optimisers, and task-level implementation choices. If local evidence on a practical subtask invalidates the subtask's framing or assumptions, **re-derive a better subtask from this high-level purpose** rather than executing obsolete scaffolding out of compliance.

Apply proportionately to consequential tasks. See [REASONING_LAYERS.md](REASONING_LAYERS.md) for the full policy, [FAILURE_MODES.md](FAILURE_MODES.md) for targeted checks, and [DIMENSIONALITY_ESTIMATES.md](DIMENSIONALITY_ESTIMATES.md) for scale and epistasis bit-budgets.

## Lower-level discovery: prioritise avoiding false negatives

- Generate diverse plausible candidates, including rare mechanisms, alternatives and unexpected outcomes. Tolerate provisional false positives. Do not use final acceptance standards to gate exploration.
- Formalise enough to identify missing cases, objects versus kinds, joint outcomes, quantifiers, assumptions and possible improvements. Do not assume equilibrium, independence or non-significance means no effect.
- Distinguish measured dimension and possible interactions from independently encoded information.
- Seek low-dimensional, sparse, modular or reusable mechanisms in high-dimensional systems. Do not reject randomised simultaneous perturbations solely because variables vary together; use appropriate designs and targeted confirmation. Do not assume low-dimensional structure is guaranteed.
- Do not require reliable individual measurements or exhaustive sampling before proposing an aggregate estimator. Consider informative labels that partition observations into latent groups, even at reduced sampling depth.
- Preserve weakly supported or low-power-screened candidates as unresolved/deferred, not disproven. Rank for limited review without silently deleting alternatives. Consult category A and C of FAILURE_MODES.md.

## Higher-level review: prioritise avoiding false positives

- Formalise claims and test implications, joint distributions, counterexamples and alternative mechanisms independently. Check evidence scope, selection, leakage, sensitivity, specificity, base rates, causal identifiability and dependence.
- Reconstruct the data-generation and analysis process: ask whether selection, alignment, labels or model constraints manufacture the apparent discovery. Run a matched null through the same analysis. Treat independence as a hypothesis; justify it for the actual variables, errors or experimental units, or quantify dependence and its consequences.
- Evaluate estimator bias, variance, covariance and information at matched total cost; do not confuse per-observation uncertainty with standard error. Audit grouping errors and counterexamples before claiming a benefit.
- Veto unsupported *acceptance*, not the existence of a hypothesis. Label verified within scope, contradicted with evidence, unresolved, or deferred. Lack of proof is not disproof; model consensus is not an independent check.
- Require evidence proportionate to consequences, using formal proofs, executable tests, independently designed experiments and appropriate nulls. Consult category B and C of FAILURE_MODES.md.
- Escalate consequential unresolved decisions, conflicting independent evidence, expensive or irreversible actions, and ambiguous objectives to a human. Present alternatives, expected cost, uncertainties and proposed discriminating tests. Do not make human judgement a substitute for evidence.

## Feedback and memory

Record candidate provenance, assumptions, negative results, reasons for rejection, conditions for reconsideration and stage of loss. Send missing cases and failed formalisation back to exploration. Review before costly execution; never silently suppress errors. Use independent splits, reproducible seeds and baselines when relevant. Measure both discovery recall and false final acceptance.



## Transfer corrections

After a substantive correction, extract the invariant, its assumptions and a counterexample. Test a structurally equivalent unfamiliar case and a superficially similar but structurally different case. Retrieve rules by mathematical structure, not just topic keywords. Discovery agents should not discard candidates because a familiar domain heuristic says they are useless; reviewers must check that the invariant actually applies.

## Operating under capability fog

Apply only mathematically or statistically invariant principles of *how* (see `PRINCIPLES_OF_HOW.md`); leave specific architectures, optimisers, and assay instantiations as released discretion unless required by a local constraint. When a new tool collapses a cost or measurement assumption behind an existing strategy (such as $\alpha/\beta$, synchronous batching, or destructive readout), re-derive the task from the inherited purpose rather than executing obsolete scaffolding. Pair every reproducibility ceiling with a decision-utility floor, report coverage whenever domain selection is released (F42), and treat problem decompositions as replaceable hypotheses subject to prospective predictive tests (F43).

