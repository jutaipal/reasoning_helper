# Layer-specific reasoning priorities

## Why separate objectives?

*Rule of thumb:* Don't grade early exploration with the final court's standard of proof — and don't publish an exploratory guess without passing the court.
*Formal specification:* Generating a hypothesis is not claiming that it is true. Discovery should maximise the probability that genuine possibilities enter the candidate set (high recall / low FN); review should maximise the reliability of accepted claims (high specificity / low FP). A missed candidate can remain invisible to all downstream agents and human reviewers, whereas a proposed false candidate is reversible if explicitly tagged and routed to testing. Uncontrolled candidate explosion still consumes budget, so prefer diversity and expected information value over near-duplicates.

This architecture draws on mental-model theory (Johnson-Laird, 2010), dual-process reasoning (Evans & Stanovich, 2013), signal detection theory (Green & Swets, 1966), hypothesis-testing strategies (Wason, 1960; Klayman & Ha, 1987), cognitive forcing and ecological heuristics (Croskerry, 2003; Gigerenzer & Gaissmaier, 2011), and studies of human-like reasoning patterns in language models (Lampinen et al., 2024; Eisape et al., 2024). See [REFERENCES.md](REFERENCES.md). Allocating asymmetric error costs across autonomous layers is an operational design hypothesis, not a theorem proven by those studies.

| Layer | Primary harm to prevent | Rule of thumb (fast trigger) | Formal gate / required output |
|---|---|---|---|
| Exploration (lower) | FN: genuine candidate not generated | *Cast wide and keep unusual suspects alive.* | Diverse provisional candidates, full outcome spaces, alternatives, and missing cases |
| Representation / formalisation (lower or middle) | FN and FP: incorrect problem structure | *Define units, order, and scope before computing.* | Explicit quantities, identity relations, joint outcome space, assumptions, and testable consequences |
| Falsification (higher) | FP: unsupported claim accepted; FN: unjustified rejection | *Seek the test that separates rivals, not one that flatters a favourite.* | Counterexamples, discriminating tests where $P(O\mid H_1)\neq P(O\mid H_2)$, and explicit failure conditions |
| Verification (higher) | FP: invalid final claim or unwarranted tampering (F42) | *Trust the proof, the locked split, and the matched null — never just plausibility or an unaudited alarm.* | Proof, executable test, or independent replication with scope, uncertainty, null control, and residual alternatives |
| Human oversight (when warranted) | High-consequence errors, wrong objectives, irreversible actions | *Escalate decisions with evidence packets, not rubber stamps.* | Decision packet with alternatives, uncertainty, discriminating test, cost, and recorded rationale |
| Integration (all) | Repeated errors, tampering drift, and lost unresolved ideas | *Record invariants and graveyards so later work starts higher.* | Evidence ledger, revised paired rules (heuristic + formal check), and feedback to discovery |

## Candidate states and gates

*Rule of thumb:* Failing a check blocks acceptance; it does not prove impossibility.
*Formal specification:* Maintain five disjoint candidate states rather than collapsing everything into "true" vs. "false":

- **Proposed:** candidate only; not authorised as an established premise.
- **Unresolved:** plausible or logically possible, but evidence is inadequate; retain with the missing discriminating test.
- **Deferred:** not evaluated due to resources, priority, or redundancy; retain reason and explicit reactivation conditions.
- **Contradicted:** a specific assumption or prediction is inconsistent with adequate evidence or logic; document its scope and possible revisions.
- **Verified within scope:** the stated claim meets the predeclared evidence standard; do not extrapolate outside that scope.

Reviewers may request additional exploration rather than close search. Retain the pre-review candidate inventory and trace every discard or deferral. Distinguish genuinely distinct mechanisms from duplicate paraphrases; do not count redundancy as discovery diversity. When a verification alarm flags an apparent bug in an already validated method, audit the whole process (outcome, diagnostic, null, and adaptive search path $K_{\text{eff}}$) and confirm on a locked independent test before patching (**F42**).

## Human escalation

*Rule of thumb:* Escalate irreversible stakes and genuine deadlocks, never routine verification.
*Formal specification:* Escalate when unresolved assumptions materially alter the conclusion, independent checks conflict, validation is unavailable for a consequential claim, the next step is costly or irreversible, or the objective/error-cost trade-off is ambiguous. Provide a compact decision packet: claim, strongest supporting and opposing evidence, neglected possibilities, proposed discriminating test, estimated cost, and the decision requested. Preserve the unresolved inventory for audit; human agreement is not independent proof.

## Measuring errors

*Rule of thumb:* Measure misses and false alarms separately on clean denominators — never collapse them into one uncalibrated score.
*Formal specification:* Define the target and independently labelled candidate universe before benchmarking. In synthetic benchmarks, vary rarity, distractors, priors, and semantic presentation. In real tasks where ground truth is incomplete, report *unknown* labels explicitly rather than counting all unverified proposals as false.

- **Discovery recall** $= \frac{\text{true targets proposed}}{\text{all true targets}}$; **discovery FN rate** $= 1 - \text{discovery recall}$.
- **Final recall** $= \frac{\text{true targets accepted}}{\text{all true targets}}$; **final false acceptance rate** $= \frac{\text{labelled false targets accepted}}{\text{all labelled false targets}}$. Report **false discovery proportion** among accepted claims separately (different denominator).
- **Gate-by-gate survival:** Record conditional true-target survival at every gate. If survival events are nested, total recall equals the product of conditional survival fractions (chain rule; no independence assumption). When generation recurs, track first generation and reactivation explicitly rather than applying a one-pass model blindly.
- **Cost & baseline accounting:** Distinguish explicit rejection from deferral and abstention. Report verification cost of provisional false positives, wall time, compute, and human interventions. Because precision depends on prevalence $\pi$, always report known positive and negative denominators.
- **Matched-budget evaluation:** Compare against a single-agent baseline, a reviewer-only baseline, and layered systems with symmetric vs. asymmetric gates under matched compute/assay budgets. Include null-only, rare-signal, and adversarial cases; use independent splits without correlated ground-truth leakage (**F17**).

Weighting missed discoveries more heavily at early layers and false acceptance more heavily at late layers is a strong default, not a universal optimum: in safety-critical or tightly budget-constrained settings, even forwarding a provisional candidate carries a cost that must enter the decision threshold.
