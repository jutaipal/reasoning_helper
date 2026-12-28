# Reasoning protocol

Apply proportionately to consequential tasks. See [REASONING_LAYERS.md](REASONING_LAYERS.md) for the full policy and [FAILURE_MODES.md](FAILURE_MODES.md) for targeted checks (F01–F44).

## Paired-rule convention (Rule of thumb + Formal check)

Rules across this repository pair a short **Rule of thumb** (fast recall cue) directly with a **Formal check** (exact validity condition), and every failure mode F01–F44 links directly from its formal check to its mathematical specification in [proofs/MATH_REFERENCE.md](proofs/MATH_REFERENCE.md) and compiler-verified Lean 4 proof in `proofs/`. **Never separate a rule of thumb from its formal check** or treat a memorable heuristic as a standalone law: use the rule of thumb to pause, the formal check to decide, and the math/Lean 4 proof to audit exact premises (prevents **F10** heuristic over-generalisation and **F36** context-bound misfires).

## Pioneering and communicating to stronger future models

*Rule of thumb:* Leave maps and locked scoreboards, not just code — future sessions cannot see your chat, only git.
*Formal specification:* Work as a pioneer clearing ground for more capable future models, prioritising **what is not visible from the code alone**:

- **Decouple the terrain from the vehicle (F43):** Keep datasets, homology-clean splits, null controls, and locked evaluators strictly separate from the current solver so a stronger model can replace the entire method against the same scoreboard without rewriting infrastructure. Apply **Capability-Horizon Triage (F43)**: never wait on stronger models for missing interventional data (information walls), solve easy structural issues now, and on genuine reasoning/search capability walls invest in model-invariant terrain rather than brittle temporary crutches.
- **Label invariants vs. crutches — with replacement triggers:** Explicitly distinguish hard scientific/data invariants from temporary compromises forced by today's model, memory, or compute limits, and state the **recognition condition** under which a stronger model should tear down the compromise.
- **Keep expected beside observed; separate *disproven* from *deferred*:** Record negative results, subtle assay/data quirks, and invalidated nulls without silently rewriting prior expectations. State the *stage of loss* and **conditions for reconsideration** so future models skip genuine dead ends while reviving ideas that only failed under today's model or compute limits.
- **Mark where you gave up because it was too hard — and leave clues:** Whenever you abandon or simplify a promising path because it exceeds your current mathematical, optimisation, or engineering capability (not because it was falsified), log it explicitly in git (in `PROBLEMS.md`, `OPEN_WALLS.md`, or the branch report) so future models do not inherit a predecessor's limitations as scientific conclusions, using five fields: **Goal**, **Where I stopped** (exact wall), **Clues toward a solution** (partial progress, near-misses, structural hints), **Likely unlock** (capability or step missing), and **Smallest discriminating experiment** (the minimal test that could reopen the abandoned path). Never silently pivot to an easier proxy and erase the harder trail.
- **Name where the current framing is most likely wrong:** Call out suspected proxy gaps, decomposition errors, and bottlenecks explicitly, and commit substantive critiques to git rather than leaving them in chat.
- **Eliminate local silos and prioritise breakthrough leverage:** Keep mission/doctrine docs, scoreboards, and a brief index of active frontier branches/sibling repos current, and commit/push reproducible code, seeds, and raw outputs — work left in chat, untracked scratch folders, or unpushed commits does not exist to future models. Prefer sharper benchmarks, clean unification, and qualitatively stronger hypotheses over marginal polish; when you *are* the stronger model, discard existing scaffolding freely whenever you beat the locked scoreboard cleanly.

## Lower-level discovery: prioritise avoiding false negatives

*Rule of thumb:* Cast a wide net and mark catches as provisional — a false proposal can be rejected later, whereas a candidate never generated is lost forever.
*Formal specification:*

- **Represent all possibilities before filtering (F06, F21, F24, F30):** Generate diverse plausible candidates, including rare mechanisms, both/neither quadrants, and competing explanations. Tolerate provisional false positives; do not use final verification gates to suppress exploration.
- **Formalise structure early without assuming equilibrium or zero effect (F01, F07, F09, F23, F26, F28):** Define identity relations, counting units, joint outcomes, quantifiers, and operation order. Do not infer an unavoidable trade-off before testing common improvement directions ($\gamma(x) > 0$), and do not equate non-significance or non-detection with disproof.
- **Exploit compressibility and wide designs (F33, F34, F41):** Distinguish ambient dimension $X$ from intrinsic dimension $k$ and independent generator bits. Prefer randomised simultaneous or factorial perturbations over one-factor-at-a-time screens when interactions or compressibility ($k < X$) may exist, followed by targeted confirmation; do not assume low-dimensional structure is guaranteed.
- **Use aggregates and informative partitions (F37, F38, F39):** Do not require low single-observation noise or exhaustive per-group coverage before proposing an aggregate estimator. Evaluate grouping labels (partitions) at matched total cost and reduced depth.
- **Preserve the candidate inventory (F12, F32):** Mark weakly supported or low-power-screened candidates as *unresolved* or *deferred* with reactivation conditions rather than silently deleting them. Consult Categories A, C, and D of [FAILURE_MODES.md](FAILURE_MODES.md).

## Higher-level review: prioritise avoiding false positives

*Rule of thumb:* Plausibility and consensus are not evidence — test the null, the provenance, and the whole process before accepting a claim or patching a working method.
*Formal specification:*

- **Verify statistical, causal, and representational validity (F02, F04, F05, F11, F13–F22, F25, F27, F31):** Formalise claims and test implications, joint distributions, counterexamples, and alternative mechanisms independently. Audit aggregation level, selection/collider bias, experimental unit, multiple testing ($K_{\text{eff}}$), homology/provenance-clean splits, sensitivity/specificity/base rates ($\text{PPV}$), proxy drift, and causal identifiability.
- **Run matched nulls and justify independence (F03, F08, F25, F35):** Reconstruct how data entered the representation and pass a mechanism-free matched null through the *entire* adaptive pipeline. Treat independence as a hypothesis to justify or bound ($\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}[1+(n-1)\bar\rho]$), not a default.
- **Evaluate estimator error structure (F39, F40):** Decompose $\operatorname{MSE} = \text{Bias}^2 + \operatorname{Var}_{\text{shared}} + \operatorname{Var}_{\text{indep}}/n$ at matched total cost; audit grouping errors and systematic bias rather than assuming errors either all cancel or all compound.
- **Audit the whole process before editing a working system (F42):** *Rule of thumb:* If you think you spotted an error, you have — either a real error in the outcome, or the error of mistakenly thinking there is one. *Formal check:* Treat every alarm as a joint output of *(system, data, null/background, evaluator, adaptive search path)*. Account for unknown search multiplicity $K_{\text{eff}}$, Winner's Curse / Type M exaggeration ($\mathbb{E}[|\hat\delta|\mid|\hat\delta|>c]>|\delta|$), and Deming tampering variance ($\operatorname{Var}(e_t-e_{t-1})=2\sigma^2$); confirm on an independent locked test and matched null, and require a higher evidentiary bar to modify a validated system than to flag a suspect.
- **Audit theory-to-practice regime match (F44):** *Rule of thumb:* Check whether the infinity or continuum lives in nature or only in the theorem — use the theory that fits the actual finite regime. *Formal check:* Before invoking any impossibility theorem, asymptotic ($n \to \infty$) law, or exact-continuum abstraction, check whether its idealised premises actually hold in the real finite, discrete, bounded system; never let unbounded-runtime uncomputability block a computable finite-precision approximation, and prefer tighter finite-regime or structurally matched theory over mismatched asymptotics.
- **Veto acceptance, not existence (F09, F31, F32):** Label claims *verified within scope*, *contradicted with evidence*, *unresolved*, or *deferred*. Lack of proof is not disproof; agreement among similarly trained models is not independent verification. Consult Categories B, C, and D of [FAILURE_MODES.md](FAILURE_MODES.md).
- **Scale evidence and escalate cleanly:** Require formal proofs, executable tests, independently designed experiments, and appropriate nulls proportionate to downstream consequences. Escalate consequential unresolved conflicts, irreversible actions, or ambiguous objectives to a human with a compact evidence packet; do not treat human judgement as a substitute for evidence.

## Feedback, memory, and structural transfer (F10, F36)

*Rule of thumb:* A correction is not learned until it transfers to a new domain and stops short of a misleading near-match.
*Formal specification:*

- Record candidate provenance, assumptions, negative results, reasons for rejection, conditions for reconsideration, and stage of loss. Send missing cases and failed formalisation back to exploration.
- After any substantive correction, extract the abstract invariant, its exact assumptions, and a counterexample; test one structurally equivalent unfamiliar case (isomorph) and one superficially similar case where an assumption fails (near-match).
- Retrieve rules by mathematical structure rather than topic keywords alone. Discovery agents should not discard candidates on a domain heuristic alone; reviewers must verify that the formal invariant actually holds.
