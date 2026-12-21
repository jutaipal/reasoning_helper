# Layer-specific reasoning priorities

## Why separate objectives?

Generating a hypothesis is not claiming that it is true. Discovery should maximise the chance that genuine possibilities are represented; review should maximise the reliability of what is ultimately accepted. A missed candidate can be invisible to all subsequent agents, including the human supervisor. A false proposed candidate is comparatively reversible if it is clearly marked and routed for testing. Uncontrolled candidate explosion can still waste resources; prefer diversity and information value over duplicates.

This draws on mental-model theory (Johnson-Laird), dual-process reasoning (Evans and Stanovich), signal detection (Green and Swets), hypothesis-testing strategies (Wason; Klayman and Ha), and studies of human-like reasoning errors in language models (Lampinen et al.; Eisape et al.). See REFERENCES.md. The proposed allocation of error costs across autonomous layers is a design hypothesis, not a consequence proven by those studies.

| Layer | Primary harm to prevent | Required output |
|---|---|---|
| Exploration (lower) | FN: genuine candidate not generated | Diverse provisional candidates; alternatives and missing cases |
| Representation/formalisation (lower or middle) | FN and FP: incorrect problem structure | Explicit quantities, joint outcome space, assumptions and testable consequences |
| Falsification (higher) | FP: unsupported inference accepted; FN: unjustified rejection | Counterexamples, discriminating tests, conditions under which each claim fails |
| Verification (higher) | FP: invalid final claim | Evidence, proof or independent test with scope; uncertainty and residual alternatives |
| Human oversight (when warranted) | High-consequence errors, wrong objectives, irreversible actions | Decision with alternatives, uncertainty, cost and recorded rationale |
| Integration (all) | Repeated errors and loss of valid but unresolved ideas | Evidence ledger and revised rules; feedback to discovery |

## Candidate states and gates

- Proposed: candidate only; not authorised for use as an established premise.
- Unresolved: plausible or logically possible, but evidence inadequate. Retain with the missing test.
- Deferred: not evaluated because of resources, priority or redundancy. Retain reason and reactivation conditions.
- Contradicted: a specific assumption or prediction is inconsistent with evidence or logic; document its domain and possible revisions.
- Verified within scope: the stated claim meets the predeclared evidence standard. Do not extrapolate beyond that scope.

A failed verification blocks acceptance; it does not prove that the candidate is false. Reviewers may request more exploration rather than close the search. Retain the pre-review candidate inventory and trace every discard or deferral. Distinguish unique candidates from duplicate paraphrases; do not count redundancy as discovery diversity.

## Human escalation

Escalate when unresolved assumptions materially change the conclusion, independent checks conflict, validation is unavailable for a consequential claim, the next step is costly/irreversible, or the agent cannot resolve the objective or error-cost trade-off. Provide a short decision packet with the claim, strongest supporting and opposing evidence, neglected possibilities, proposed discriminating test, estimated cost and the decision requested. A human need not review every provisional candidate; preserve the unresolved inventory for audit. Human agreement is not independent proof.

## Measuring errors

Define the target and independently labelled candidate universe before benchmarking. In synthetic tasks, vary rarity, distractors, priors and semantic presentation. In real tasks, ground truth may be incomplete: report unknown labels rather than count all unverified proposals as false.

- Discovery recall = fraction of true targets proposed. Discovery FN rate = 1 − discovery recall.
- Final recall = fraction of true targets accepted; final false acceptance rate = fraction of labelled false targets accepted. Also report false discovery proportion among accepted claims, which has a different denominator.
- Record conditional true-target survival at every gate. If survival events are nested, total recall is the product of conditional survival fractions (chain rule; no independence assumption). Candidate generation can also recur: track first generation and reactivation rather than applying a one-pass model blindly.
- Distinguish explicit rejection from deferral and abstention. Report the cost of checking provisional false positives, time, compute, and human interventions. Precision depends on prevalence, so report known positive and negative denominators.
- Compare with a single-agent baseline, reviewer-only baseline, and layered systems with symmetric versus asymmetric gates under matched budgets. Include null-only, rare-signal and adversarial cases; use independent tests and avoid correlated ground-truth leakage.

A useful decision policy may weight missed discoveries more heavily at early layers and false acceptance more heavily at late layers. Neither policy universally optimises every task. In a safety-critical or resource-limited setting even proposing/forwarding a candidate may carry a cost, and the decision threshold should reflect that.

