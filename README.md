# Reasoning Helper

## Objective

Improve AI reasoning, scientific discovery and autonomous research using layers of reasoning with different objectives and error tolerances. The aim is to discover more genuine solutions, reduce undetected reasoning errors and avoid unnecessary computation, without requiring a human to continually correct autonomous agents.

AI trained on human-generated text may inherit systematic human reasoning defects, including errors rarely recognised by humans themselves. Agreement between agents trained on similar data is not independent verification. Learned linguistic plausibility is a useful source of hypotheses, not a substitute for formal reasoning.

## Scope and rationale

This repository is intended as a targeted patch to reasoning, not a comprehensive account of rational thought. It focuses on common, persistent or particularly harmful failure modes in otherwise capable reasoning systems.

Systematic failures in human reasoning are experimentally documented ([Johnson-Laird, 2010](https://doi.org/10.1073/pnas.1012933107)), and several of these failure patterns are reproduced by large language models ([Lampinen et al., 2024](https://doi.org/10.1093/pnasnexus/pgae233); [Eisape et al., 2024](https://doi.org/10.18653/v1/2024.naacl-long.466)). Such shared defects may be particularly difficult for human supervisors to detect, motivating targeted corrective reasoning procedures. Similarity of errors does not by itself establish that they were causally inherited from human training data.

Much scientific knowledge has already been discovered through conventional reasoning applied to available data. The remaining undiscovered mechanisms and solutions may therefore be disproportionately enriched in those obscured by systematic reasoning errors. Correcting these errors could yield substantial benefits even if they affect only a small fraction of reasoning tasks.

Most of the failure modes catalogued here relate to three complementary mechanisms:

- **Premature information loss:** discarding distinctions, dimensions, quantitative differences or possible outcomes before establishing whether they matter (e.g. F01, F42, F43).
- **Unjustified information gain:** introducing apparent knowledge through unsupported assumptions, conditioning, selection, model structure, processing artifacts or heuristic inference (e.g. F03, F08, F35, F44).
- **Unsound operators on preserved information:** applying invalid logical, probabilistic or algebraic operations even when no information was lost or fabricated—such as quantifier reversal (F26), conditional reversal $P(A\mid B)\neq P(B\mid A)$ (F27), noncommutativity (F28), incomplete logical closure (F06), or wrong causal estimands (F19).

All three mechanisms can generate false positives and false negatives. Establish the purpose (*why, then what, then how*) before simplifying a problem, distinguish information supplied by the evidence from information imposed by its representation or analysis, and verify operator validity explicitly.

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

## Prioritise errors by layer

- **Lower-level agents: avoid false negatives.** Premature closure, omitted possible worlds, false dichotomies, assumed necessary trade-offs, non-detection treated as disproof, and over-restrictive screens are especially damaging because a true discovery may never reach a reviewer.
- **Higher-level agents: avoid false positives.** Invalid causal and statistical inference, wrong denominators, independence assumptions, data leakage, unjustified extrapolation, and treating consensus as proof can turn candidates into false conclusions.
- **Both:** errors in representation (types versus tokens, quantifiers, joint outcome spaces, aggregation, premature discretisation, noise-model contrasts and operation order) should be checked early and formally audited later. Some failures generate both error types.
- **Human oversight:** route consequential unresolved choices or conflicting independent validation to a human with a compact evidence packet. Keep an auditable inventory of hypotheses not accepted; inability to verify is not evidence against.

See [REASONING_LAYERS.md](REASONING_LAYERS.md) for stage-specific gates, review authority, human escalation and metrics. [FAILURE_MODES.md](FAILURE_MODES.md) groups all 44 concerns by primary priority. The categories are operational, not mutually exclusive.

## Foundational principles: generative reasoning

These principles concern how information enters a representation, how evidence depends on its origin, and how discoverable structure relates to the dimensionality of a problem.

1. **Distinguish imposed structure from discovered structure.** Reconstruct the selection, conditioning and transformation steps before interpreting a result. In Jolma et al. (2013), Fig. 1B, selecting sequences around the BARHL2 seed TAATTG creates a seed-like conventional alignment logo even in the input library (cycle 0). Counting the varying positions in their respective matched sequence sets (the diagonal cells `(j,j)` of the wildcard-query-by-position table) avoids counting bases fixed by construction as evidence. Comparing a pooled alignment against a matched cycle-0 null diagnoses bias under the *global* null (no binding anywhere), but does **not** de-bias position-specific estimates once other positions have non-uniform binding—for quantitative position-specific estimation, fix the conditioning slice itself (see [THEORETICAL_FOUNDATIONS.md](THEORETICAL_FOUNDATIONS.md)).
2. **Independence is a hypothesis, not a default.** Real observations often share origins, common causes, constraints or selection. Even very weak dependence can dominate uncertainty in large datasets. Identify what must be independent (variables, errors, experimental units, training/test examples) and justify that assumption or bound its consequences. Independence can be designed or approximated; do not equate zero correlation with independence. Fisher's own randomisation and factorial design work is not the source of the one-factor-at-a-time restriction.
3. **Seek lower-dimensional general solutions before accepting combinatorial barriers.** The number of possible input configurations is not the intrinsic dimension of the predictive mechanism. Randomised simultaneous perturbations can discover relevant variables, interactions and reusable rules without exhaustive enumeration. Do not insist on varying one variable at a time or that every possible interaction must be independently evaluated. Assess sparsity, modularity, low-order interactions or latent structure, and test against dense/rare-interaction counterexamples. Local controlled perturbations remain useful for confirmation.
4. **Garbage in–garbage out (F44).** Distinguish genuine signal from structure induced by mathematical transformations, common-denominator ratios, normalisation, selection or modelling. Even independent random inputs can produce apparently meaningful patterns. Use dependence-preserving permutation tests or simulated nulls run through the entire discovery pipeline.
5. **Purpose-dependent information preservation (F42).** Establish why before what and how. Preserve distinctions that can change subsequent inference; subtraction, multiplication and normalisation can amplify small quantities. Assess absolute and relative magnitudes and simplify only when the representation remains sufficient for the intended conclusion.

These principles apply asymmetrically: principles 1, 2 and 4 primarily protect verification from false positives, while principle 3 protects exploration from false negatives, and principle 5 protects both. See [THEORETICAL_FOUNDATIONS.md](THEORETICAL_FOUNDATIONS.md) and [theory/](theory/) for proofs, counterexamples, assumptions and test plans.

## Principal reasoning concerns

- **Cardinality versus multiplicity:** Number of objects versus number of distinct kinds (e.g. UMIs).
- **Statistics versus mechanism:** Enrichment or lack of enrichment does not uniquely identify biological function.
- **Incomplete representations:** Missing joint outcomes, diagonal (variable-position) versus pooled alignment counts in the Jolma Fig. 1B example.
- **Ecological fallacy:** Transferring inferences across levels of aggregation.
- **Asymmetric errors:** Sensitivity is not specificity; absence of false positives says nothing by itself about false negatives. Recovery of known pathway components cannot establish that additional candidates belong to the pathway.
- **Incomplete logical reasoning:** Failure to iterate, enumerate possibilities, consider countermodels or handle quantifiers. Natural language fails in chain-of-thought primarily through untyped ambiguity and collapsed quantifier/conditioning scope rather than a formal second-order expressivity ceiling.
- **Implicit optimality/equilibrium:** Treating a trade-off as fundamental before testing common improvement opportunities.
- **Perfect-measurement fallacy (F43):** Treat experimental values as uncertain measurements rather than exact scalars. Use noise-model-matched contrasts during discovery and explicitly model structured/correlated errors and measurement-specific uncorrelated noise during formalisation and verification.
- **Unjustified independence:** Treating independence as a default rather than a property to justify; factorising probabilities without accounting for shared origins.
- **Significance versus effect magnitude and importance (F09):** Statistical significance is not effect size, precision is not absence of bias, and a detectable effect need not explain a scientifically important fraction of the phenomenon. Non-significance is not evidence of absence without adequate precision.
- **Heuristic overgeneralisation:** Transferring a rule on the basis of irrelevant similarities; e.g. 8.888… is not 9.
- **Shared reasoning defects:** Correlated AI errors cannot be ruled out by agent consensus alone.

## Statistical aggregation and informative partitions

A recurring reasoning error is to demand reliable individual measurements before accepting a reliable aggregate, or to assume that adding molecular identifiers requires deeper sequencing. Neither follows mathematically. Random errors can average out; labels can reveal which observations belong to the same latent object, clip PCR duplicate jackpots even at low sequencing depth, and expose sampling rates. Incomplete sampling of groups need not prevent inference. Systematic bias, dependence, label collisions and read-budget costs must nevertheless be evaluated explicitly.

Discovery agents should propose aggregate estimators and informative partitions without requiring exhaustive coverage; verification agents should compare bias, variance and cost against appropriate baselines. See [INFORMATIVE_PARTITIONS.md](INFORMATIVE_PARTITIONS.md) for exact proofs (including molecular counting under PCR noise) and the proposed research programme.

## Generative complexity

Do not equate measured dimensionality or possible interactions with independently encoded information. A DNA sequence of L bases has at most 2L bits in its nucleotide identities; a computable deterministic generator cannot increase Kolmogorov complexity beyond its inputs and description (up to a constant). Account for environmental inputs, randomness and cellular machinery. Low description length does not guarantee easy discovery. See F41.

## Theory of experimental science (wide experiments vs. concepts)

When an $X$-dimensional system has a compressible predictive solution of strictly lower dimension $k < X$ and both **cycles (time)** and **budget** matter, running wide, high-information experiments ("wide $\to$ think $\to$ wide") beats both 1-cycle exhaustive testing (impractical $m^X$ budget) and narrow concept-extracting / Popperian wedges (excessive cycles, interaction blindness, and lossy non-compositional concepts). See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) (including the distinction between Newton-like high-sufficiency laws and linguistics-like low-sufficiency concepts under feature-injection overhead) and its compiler-verified Lean 4 proofs in [optimal_active_learning/OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean).

## Operational use

Start with [AGENTS.md](AGENTS.md) or the concise role prompts in [prompts/CORE.md](prompts/CORE.md). Retrieve [CHECKLIST.md](CHECKLIST.md) or [FAILURE_MODES.md](FAILURE_MODES.md) when relevant rather than loading all notes routinely. See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md), [THEORETICAL_FOUNDATIONS.md](THEORETICAL_FOUNDATIONS.md), [TRADEOFFS.md](TRADEOFFS.md), and [theory/](theory/) for mathematical work, and [REFERENCES.md](REFERENCES.md) for annotated literature on human and AI reasoning.

## Research programme

Compare heuristic-only, conventional review and layered reasoning under matched computational budgets. Use unseen, semantically varied scientific problems, including rare valid mechanisms, tempting false hypotheses, and noise-only inputs. Measure discovery recall, false acceptance, false rejection, abstention, time, tokens, total compute and undetected errors. Record failures by layer and test ablations. Avoid treating agreement between agents as ground truth.

The distinction between rapid default responses and higher-order reasoning is related to dual-process accounts; the mental-model literature motivates checking alternatives, and signal detection theory motivates explicit error costs. These do not themselves establish optimality of this architecture.

Status: preliminary operational guide and research programme; effectiveness and originality are not yet established.



## Transfer of reasoning corrections

A correction is not fully learned until it transfers to unfamiliar contexts with the same formal structure. Distinguish under-generalisation from overgeneralisation based on superficial similarity. See [worked examples and transfer tests](REASONING_TRANSFER.md), including the original Jolma et al. Figure 1b panel. The project reports repeated initial errors by humans and AI (including ChatGPT and Claude); this is an anecdotal observation, not a measured universal failure rate.

## References for scope and rationale

- Johnson-Laird, P. N. (2010). [Mental models and human reasoning](https://doi.org/10.1073/pnas.1012933107). *PNAS*, 107, 18243–18250.
- Lampinen, A. K. et al. (2024). [Language models, like humans, show content effects on reasoning tasks](https://doi.org/10.1093/pnasnexus/pgae233). *PNAS Nexus*, 3, pgae233.
- Eisape, T. et al. (2024). [A systematic comparison of syllogistic reasoning in humans and language models](https://doi.org/10.18653/v1/2024.naacl-long.466). *NAACL*, 8425–8444.
