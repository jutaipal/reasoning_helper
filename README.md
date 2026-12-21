# Reasoning Helper

## Objective

Improve AI reasoning, scientific discovery and autonomous research using layers of reasoning with different objectives and error tolerances. The aim is to discover more genuine solutions, reduce undetected reasoning errors and avoid unnecessary computation, without requiring a human to continually correct autonomous agents.

AI trained on human-generated text may inherit systematic human reasoning defects, including errors rarely recognised by humans themselves. Agreement between agents trained on similar data is not independent verification. Learned linguistic plausibility is a useful source of hypotheses, not a substitute for formal reasoning.

## Layers of reasoning for optimal discovery

Discovery and verification require different objectives. Early exploration should maximise sensitivity and diversity; final evaluation should demand evidence appropriate to the claim.

| Layer | Objective | Method |
|---|---|---|
| Exploration | High recall, including rare possibilities | Heuristics, analogies, diverse candidate generation |
| Formalisation | Represent the problem correctly | Define quantities, assumptions, joint outcomes and quantifiers |
| Falsification | Reject demonstrably invalid candidates | Counterexamples, alternative mechanisms, discriminating tests |
| Verification | High specificity of accepted conclusions | Proofs, independent data and executable tests |
| Integration | Accumulate and generalise reliable knowledge | Retain evidence, revise heuristics and identify missing possibilities |

**False positives at the exploration layer are explicitly tolerated.** A plausible but false hypothesis can be discarded later; a genuine hypothesis prematurely discarded may never be recovered. Higher layers must have authority to reject lower-level heuristics, but inability to verify is not falsification. Maintain verified, contradicted and unresolved candidates separately. Do not let a false positive at discovery become an unsupported final claim.

Layers describe functions, not necessarily different agents or models. Iterate: verification or falsification can identify missing possibilities, trigger new exploration and improve heuristics. Escalate reasoning effort according to uncertainty and downstream consequences. More careful reasoning may reduce total computation by preventing costly pursuit of invalid approaches; this is a testable hypothesis, not an established general law.

## Principal reasoning concerns

- **Cardinality versus multiplicity:** Number of objects versus number of distinct kinds (e.g. UMIs).
- **Statistics versus mechanism:** Enrichment or lack of enrichment does not uniquely identify biological function.
- **Incomplete representations:** Missing joint outcomes, diagonal versus multinomial models (Jolma figure example; exact interpretation requires checking).
- **Ecological fallacy:** Transferring inferences across levels of aggregation.
- **Asymmetric errors:** Sensitivity is not specificity; absence of false positives says nothing by itself about false negatives. Recovery of known pathway components cannot establish that additional candidates belong to the pathway.
- **Incomplete logical reasoning:** Failure to iterate, enumerate possibilities, consider countermodels or handle quantifiers. A hypothesised limit of natural-language reasoning with higher-order logic requires testing.
- **Implicit optimality/equilibrium:** Treating a trade-off as fundamental before testing common improvement opportunities.
- **Unjustified independence:** Factorising probabilities or counting evidence without accounting for shared origins.
- **Absence of evidence:** Interpreting non-significance as evidence of no meaningful effect.
- **Heuristic overgeneralisation:** Transferring a rule on the basis of irrelevant similarities; e.g. 8.888… is not 9.
- **Shared reasoning defects:** Correlated AI errors cannot be ruled out by agent consensus alone.

## Operational use

Start with [AGENTS.md](AGENTS.md). Retrieve [CHECKLIST.md](CHECKLIST.md) or [FAILURE_MODES.md](FAILURE_MODES.md) when relevant rather than loading all notes routinely. See [TRADEOFFS.md](TRADEOFFS.md) for mathematical work and [REFERENCES.md](REFERENCES.md) for initial literature pointers.

## Research programme

Compare heuristic-only, conventional review and layered reasoning under matched computational budgets. Use unseen, semantically varied scientific problems, including rare valid mechanisms, tempting false hypotheses, and noise-only inputs. Measure discovery recall, false acceptance, false rejection, abstention, time, tokens, total compute and undetected errors. Record failures by layer and test ablations. Avoid treating agreement between agents as ground truth.

Status: preliminary operational guide and research programme; effectiveness and originality are not yet established.
