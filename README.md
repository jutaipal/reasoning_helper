# Reasoning Helper

## Objective

Improve AI reasoning, scientific discovery and autonomous research using layers of reasoning with different objectives and error tolerances. The aim is to discover more genuine solutions, reduce undetected reasoning errors and avoid unnecessary computation, without requiring a human to continually correct autonomous agents.

AI trained on human-generated text may inherit systematic human reasoning defects, including errors rarely recognised by humans themselves. Agreement between agents trained on similar data is not independent verification. Learned linguistic plausibility is a useful source of hypotheses, not a substitute for formal reasoning.

## Scope and rationale

This repository is intended as a targeted patch to reasoning, not a comprehensive account of rational thought. It focuses on common, persistent or particularly harmful failure modes in otherwise capable reasoning systems.

Systematic failures in human reasoning are experimentally documented ([Johnson-Laird, 2010](https://doi.org/10.1073/pnas.1012933107)), and several of these failure patterns are reproduced by large language models ([Lampinen et al., 2024](https://doi.org/10.1093/pnasnexus/pgae233); [Eisape et al., 2024](https://doi.org/10.18653/v1/2024.naacl-long.466)). Such shared defects may be particularly difficult for human supervisors to detect, motivating targeted corrective reasoning procedures. Similarity of errors does not by itself establish that they were causally inherited from human training data.

Much scientific knowledge has already been discovered through conventional reasoning applied to available data. The remaining undiscovered mechanisms and solutions may therefore be disproportionately enriched in those obscured by systematic reasoning errors. Correcting these errors could yield substantial benefits even if they affect only a small fraction of reasoning tasks.

Most of the failure modes catalogued here relate to two complementary processes:

- **Premature information loss:** discarding distinctions, dimensions, quantitative differences or possible outcomes before establishing whether they matter.
- **Unjustified information gain:** introducing apparent knowledge through unsupported assumptions, conditioning, selection, model structure or heuristic inference.

Both processes can generate false positives and false negatives. Establish the purpose before simplifying a problem, and distinguish information supplied by the evidence from information imposed by its representation or analysis.

## Paired format: Rule of thumb + Formal check + Lean 4 proof

Every principle, checklist item, and failure mode in this repository uses a **strictly paired inline format**:

- **Rule of thumb:** a short, memorable human trigger (cognitive forcing cue; [Croskerry, 2003](https://doi.org/10.1067/mem.2003.22); [Gigerenzer & Gaissmaier, 2011](https://doi.org/10.1146/annurev-psych-120709-145346)) that fires quickly during live work. It is deliberately compact and **imperfect on its own**.
- **Formal check / specification:** the exact logical, statistical, or experimental criterion immediately alongside it, so that reading both leaves no ambiguity.
- **Math & Lean 4 proof:** every failure mode (**F01–F42**) links directly from its formal check to its mathematical formulation in [proofs/MATH_REFERENCE.md](proofs/MATH_REFERENCE.md) and its **compiler-verified pure Lean 4.37.1 proof** (`proofs/FailureModes*.lean` and [OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean)).

**Why heuristics are never split into a separate file:** separating fast rules of thumb from their formal validity conditions invites heuristic over-generalisation (**F10**), context-bound misfires (**F36**), and premature rejection (**F32**). Use the rule of thumb to pause, the formal check to decide, and the Lean 4 proofs to audit exact mathematical premises.

## Layers of reasoning for optimal discovery

*Rule of thumb:* Don't grade early exploration with the final court's standard of proof — and don't publish an exploratory guess without passing the court.
*Formal specification:* Discovery and verification require different objectives. Early exploration should maximise sensitivity and diversity; final evaluation should demand evidence appropriate to the claim.

| Layer | Objective | Method |
|---|---|---|
| Exploration | High recall, including rare possibilities | Heuristics, analogies, diverse candidate generation |
| Formalisation | Represent the problem correctly | Define quantities, assumptions, joint outcomes and quantifiers |
| Falsification | Reject demonstrably invalid candidates | Counterexamples, alternative mechanisms, discriminating tests |
| Verification | High specificity of accepted conclusions | Proofs, independent data and executable tests |
| Integration | Accumulate and generalise reliable knowledge | Retain evidence, revise paired rules and identify missing possibilities |

**False positives at the exploration layer are explicitly tolerated.** A plausible but false hypothesis can be discarded later; a genuine hypothesis prematurely discarded may never be recovered. Higher layers must have authority to reject lower-level heuristics, but inability to verify is not falsification. Maintain verified, contradicted and unresolved candidates separately. Do not let a false positive at discovery become an unsupported final claim.

Layers describe functions, not necessarily different agents or models. Iterate: verification or falsification can identify missing possibilities, trigger new exploration and improve heuristics. Escalate reasoning effort according to uncertainty and downstream consequences. More careful reasoning may reduce total computation by preventing costly pursuit of invalid approaches; this is a testable hypothesis, not an established general law.

## Prioritise errors by layer

- **Lower-level agents: avoid false negatives.** Premature closure, omitted possible worlds, false dichotomies, assumed necessary trade-offs, non-detection treated as disproof, and over-restrictive screens are especially damaging because a true discovery may never reach a reviewer.
- **Higher-level agents: avoid false positives.** Invalid causal and statistical inference, wrong denominators, independence assumptions, data leakage, unjustified extrapolation, treating consensus as proof, and over-correcting audited-free alarms (**F42**) can turn noise into false conclusions or harmful patches.
- **Both:** errors in representation (types versus tokens, quantifiers, joint outcome spaces, aggregation and operation order) should be checked early and formally audited later. Some failures generate both error types.
- **Human oversight:** route consequential unresolved choices or conflicting independent validation to a human with a compact evidence packet. Keep an auditable inventory of hypotheses not accepted; inability to verify is not evidence against.

See [REASONING_LAYERS.md](REASONING_LAYERS.md) for stage-specific gates, review authority, human escalation and metrics. [FAILURE_MODES.md](FAILURE_MODES.md) groups all 42 concerns (**F01–F42**) by primary priority in paired `Rule of thumb` + `Formal check` format. The categories are operational, not mutually exclusive.

## Foundational principles: generative reasoning

These principles concern how information enters a representation, how evidence depends on its origin, how discoverable structure relates to problem dimensionality, and how apparent errors should be audited.

1. **Distinguish imposed structure from discovered structure (F03, F35).**
   - *Rule of thumb:* Never trust a pattern until you run the exact same pipeline on matched noise and watch it disappear.
   - *Formal specification:* Reconstruct the selection, conditioning, and transformation steps before interpreting a result. In Jolma et al. (2013), Fig. 1B, selecting sequences around the BARHL2 seed `TAATTG` creates a seed-like conventional alignment logo even in the input library (cycle 0); counting the varying positions in their respective matched sequence sets avoids counting bases fixed by construction as evidence. An alignment compared against an identically selected matched null can still be informative. The formal question is whether the same pattern appears under a mechanism-free matched generative null.
2. **Independence is a hypothesis, not a default (F08, F13, F25).**
   - *Rule of thumb:* Never assume observations are independent just because nothing looks correlated — ask what origin or constraint they share.
   - *Formal specification:* Real observations often share origins, common causes, constraints, or selection; even tiny positive average covariance $\bar\rho > 0$ prevents $\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}[1+(n-1)\bar\rho]$ from vanishing at large $n$. Identify what must be independent (variables, errors, experimental units, train/test splits) and justify that factorisation or bound its consequences; never equate zero correlation with independence. Fisher's randomisation and factorial design work is not the source of the one-factor-at-a-time restriction.
3. **Seek lower-dimensional general solutions before accepting combinatorial barriers (F33, F34, F41).**
   - *Rule of thumb:* A million knobs do not mean a million independent rules, and moving one knob at a time is blind to interactions.
   - *Formal specification:* The ambient number of configurations ($m^X$) is not the intrinsic predictive dimension $k$. Randomised simultaneous perturbations can discover relevant variables, interactions, and reusable rules without exhaustive enumeration. Assess sparsity, modularity, low-order interactions, or latent structure under matched sampling budgets, test against dense/rare-interaction counterexamples, and use local controlled perturbations for confirmation.
4. **Audit the whole process before blaming or patching from a flagged error (F42).**
   - *Rule of thumb:* If you think you spotted an error, you have — either a real error in the outcome, or the error of mistakenly thinking there is one; audit the whole process (outcome, diagnostic, null, and search) before patching the method.
   - *Formal specification:* Adaptive error search introduces an unknown effective multiplicity $K_{\text{eff}}$ (Gelman & Loken, 2013/2014) and Winner's Curse / Type M exaggeration conditional on crossing an attention threshold ($\mathbb{E}[|\hat\delta|\mid|\hat\delta|>c]>|\delta|$; Ioannidis, 2008; Gelman & Carlin, 2014), while patching a stable process in response to common-cause noise inflates variance (tampering; Shewhart, 1931; Deming, 1986). Separate error discovery from confirmation via locked independent tests and matched nulls (Berk et al., 2013), and apply a higher evidentiary bar to edit a validated system than to flag a suspect.

These principles apply asymmetrically: principles 1, 2, and 4 primarily protect verification from false positives and tampering, while principle 3 protects exploration from false negatives. Each can also affect the other error type. *(Extended derivations for principles 1–3 also appear on the `consolidate-prompts-and-audit-fixes` research branch.)*

## Principal reasoning concerns

Each concern below pairs a quick recall cue with its formal distinction (see [FAILURE_MODES.md](FAILURE_MODES.md) for all 42 entries):

- **Cardinality versus multiplicity (F01):** *Count kinds, not just copies* — specify equivalence relations and denominators explicitly (e.g. UMI molecules vs. distinct sequence classes).
- **Statistics versus mechanism (F02):** *A significant number is a measurement fact, not a mechanism* — separate measurement, test, power, causal identification, and biological interpretation.
- **Incomplete representations & imposed structure (F03, F06, F35):** *Draw the full outcome table and pass matched noise through the same pipeline* — separate variable-position evidence from bases fixed by selection (Jolma et al. Fig. 1B).
- **Ecological fallacy (F04):** *Group averages do not dictate individual trends* — match the level of inference to the level of measurement.
- **Asymmetric errors (F05, F18):** *Zero false alarms says nothing about misses, and rare targets dilute precision* — distinguish recall, specificity, FDR, and prevalence-adjusted $\text{PPV}$.
- **Incomplete logical reasoning & composition (F06, F24, F26, F27, F28, F29):** *Check both/neither, quantifier order, converse direction, operation order, and whether valid parts compose* — construct explicit truth tables, countermodels, and joint-constraint tests.
- **Implicit optimality / equilibrium (F07):** *Never accept a trade-off before testing a joint improvement* — compute $\gamma(x)$ and local Pareto stationarity ([TRADEOFFS.md](TRADEOFFS.md)).
- **Unjustified independence (F08, F13, F25):** *Ask what origin your samples share* — justify factorisations, preserve nuisance blocks in nulls, and match degrees of freedom to experimental units.
- **Absence of evidence (F09, F23, F32):** *Non-significance is a "not yet," not zero* — report effect intervals, power $P(\text{detect}\mid H_1)$, and equivalence bounds.
- **Heuristic over-generalisation & context-bound fixes (F10, F36):** *Check the exact premise in a new domain* — $8.888\dots \neq 9$ despite $8.999\dots = 9$; verify both an isomorph and a misleading near-match.
- **Shared reasoning defects (F31):** *Similar agents agreeing is an echo, not proof* — verify with external data, executable tests, or formal proofs.
- **Error overestimation & tampering (F42):** *Audit the whole process, not just the flagged outcome* — account for $K_{\text{eff}}$, Winner's Curse inflation, and tampering variance; confirm on locked tests before editing a validated method.

## Statistical aggregation and informative partitions (F37–F40)

*Rule of thumb:* Judge the estimator, not one noisy observation; treat shared-object labels as signal rather than overhead; separate averaging noise from non-averaging bias.
*Formal specification:* Reliable aggregate inference does not require reliable individual measurements or exhaustive per-group sampling. Random errors average down as $\operatorname{Var}_{\text{indep}}/n$, whereas systematic bias and shared covariance do not ($\operatorname{MSE} = \text{Bias}^2 + \operatorname{Var}_{\text{shared}} + \operatorname{Var}_{\text{indep}}/n$). Labels revealing which observations share a latent object induce an informative partition that can improve estimator precision at fixed total cost, provided collisions, label errors, and read-budget costs are explicitly modelled.

Discovery agents should propose aggregate estimators and informative partitions without requiring exhaustive coverage; verification agents should compare bias, variance, covariance, and cost against appropriate baselines.

## Generative complexity (F41)

*Rule of thumb:* Count the bits of the generator, not the size of the printout.
*Formal specification:* Do not equate measured dimensionality or possible interactions with independently encoded information. A DNA sequence of $L$ bases has at most $2L$ bits in its nucleotide identities; a computable deterministic generator cannot increase Kolmogorov complexity beyond its inputs and description (up to a constant). Account for environmental inputs, randomness, and cellular machinery. Low description length does not guarantee easy discovery.

## Theory of experimental science (wide experiments vs. concepts)

*Rule of thumb:* On a compressible system when time matters, run wide experiments and fit a predictive model — never crawl through narrow verbal-concept wedges.
*Formal specification:* When an $X$-dimensional system has a compressible predictive solution of strictly lower dimension $k < X$ and both **cycles (time)** and **budget** matter, running wide, high-information experiments ("wide $\to$ think $\to$ wide") strictly dominates both 1-cycle exhaustive testing (impractical $m^X$ budget) and narrow concept-extracting / Popperian wedges (excessive cycles, interaction blindness, and lossy non-compositional concepts). See [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) and its compiler-verified Lean 4 proofs in [optimal_active_learning/OptimalActiveLearning.lean](optimal_active_learning/OptimalActiveLearning.lean).

## Operational use

Start with [AGENTS.md](AGENTS.md). Retrieve [CHECKLIST.md](CHECKLIST.md) or [FAILURE_MODES.md](FAILURE_MODES.md) when relevant rather than loading all notes routinely; never extract rules of thumb out of their paired formal checks. See [proofs/MATH_REFERENCE.md](proofs/MATH_REFERENCE.md) for the mathematical specifications and **compiler-verified Lean 4.37.1 proofs** covering all **F01–F42**, [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md) and [TRADEOFFS.md](TRADEOFFS.md) for extended mathematical work, and [REFERENCES.md](REFERENCES.md) for annotated literature.

To re-verify all pure Lean 4 proofs locally (zero external dependencies, zero `sorry`, standard axioms only):

```bash
lean proofs/FailureModesA_Discovery.lean
lean proofs/FailureModesB_Verification.lean
lean proofs/FailureModesC_Structure.lean
lean proofs/FailureModesD_Aggregation.lean
lean optimal_active_learning/OptimalActiveLearning.lean
```

## Research programme

Compare heuristic-only, conventional review, and layered paired-rule reasoning under matched computational budgets. Use unseen, semantically varied scientific problems, including rare valid mechanisms, tempting false hypotheses, and noise-only inputs. Measure discovery recall, false acceptance, false rejection, abstention, tampering regressions, time, tokens, total compute, and undetected errors. Record failures by layer and test ablations. Avoid treating agreement between agents as ground truth.

The distinction between rapid default responses and higher-order reasoning is related to dual-process accounts; mental-model theory motivates checking alternatives; signal detection theory motivates explicit error costs; cognitive forcing and ecological heuristics motivate paired rule-of-thumb + formal-check formatting. These do not themselves establish optimality of this architecture.

Status: preliminary operational guide and research programme; effectiveness and originality are not yet established.

## Transfer of reasoning corrections (F36)

*Rule of thumb:* A correction is not learned until it spots the same bug in unfamiliar clothes and rejects a misleading near-match.
*Formal specification:* After fixing a failure mode, state the abstract invariant and its validity boundaries, then test both a novel isomorphic problem (same mathematical structure, different domain vocabulary) and a near-match where one premise fails. *(Worked transfer examples, including the original Jolma et al. Figure 1B panel, are tracked on the `consolidate-prompts-and-audit-fixes` research branch.)* The project reports repeated initial errors by humans and AI (including ChatGPT and Claude); this is an anecdotal observation, not a measured universal failure rate.

## Testing whether a system follows the comparison

*Rule of thumb.* Reverse the requested comparison on the same evidence.
*Formal check.* On a binary task without ties, preserve the correct answer
under an irrelevant reorder and require the answer to reverse under the
inverse instruction. Score both instructions jointly against truth.
[Worked example, raw trials and proofs](experiments/contrast_readouts/README.md)
show how a frequency preference can survive both instructions, and how to
test whether a possible subtraction is wired downstream.

## References for scope and rationale

- Johnson-Laird, P. N. (2010). [Mental models and human reasoning](https://doi.org/10.1073/pnas.1012933107). *PNAS*, 107, 18243–18250.
- Lampinen, A. K. et al. (2024). [Language models, like humans, show content effects on reasoning tasks](https://doi.org/10.1093/pnasnexus/pgae233). *PNAS Nexus*, 3, pgae233.
- Eisape, T. et al. (2024). [A systematic comparison of syllogistic reasoning in humans and language models](https://doi.org/10.18653/v1/2024.naacl-long.466). *NAACL*, 8425–8444.
- Croskerry, P. (2003). [Cognitive forcing strategies in clinical decisionmaking](https://doi.org/10.1067/mem.2003.22). *Annals of Emergency Medicine*, 41(1), 110–120.
- Gigerenzer, G. & Gaissmaier, W. (2011). [Heuristic decision making](https://doi.org/10.1146/annurev-psych-120709-145346). *Annual Review of Psychology*, 62, 451–482.
