# Reasoning protocol

Apply proportionately to consequential tasks. See REASONING_LAYERS.md for the full policy and FAILURE_MODES.md for targeted checks.

## Lower-level discovery: prioritise avoiding false negatives

- Generate diverse plausible candidates, including rare mechanisms, alternatives and unexpected outcomes. Tolerate provisional false positives. Do not use final acceptance standards to gate exploration.
- Formalise enough to identify missing cases, objects versus kinds, joint outcomes, quantifiers, assumptions and possible improvements. Do not assume equilibrium, independence or non-significance means no effect.
- Preserve weakly supported or low-power-screened candidates as unresolved/deferred, not disproven. Rank for limited review without silently deleting alternatives. Consult category A and C of FAILURE_MODES.md.

## Higher-level review: prioritise avoiding false positives

- Formalise claims and test implications, joint distributions, counterexamples and alternative mechanisms independently. Check evidence scope, selection, leakage, sensitivity, specificity, base rates, causal identifiability and dependence.
- Veto unsupported *acceptance*, not the existence of a hypothesis. Label verified within scope, contradicted with evidence, unresolved, or deferred. Lack of proof is not disproof; model consensus is not an independent check.
- Require evidence proportionate to consequences, using formal proofs, executable tests, independently designed experiments and appropriate nulls. Consult category B and C of FAILURE_MODES.md.
- Escalate consequential unresolved decisions, conflicting independent evidence, expensive or irreversible actions, and ambiguous objectives to a human. Present alternatives, expected cost, uncertainties and proposed discriminating tests. Do not make human judgement a substitute for evidence.

## Feedback and memory

Record candidate provenance, assumptions, negative results, reasons for rejection, conditions for reconsideration and stage of loss. Send missing cases and failed formalisation back to exploration. Review before costly execution; never silently suppress errors. Use independent splits, reproducible seeds and baselines when relevant. Measure both discovery recall and false final acceptance.

