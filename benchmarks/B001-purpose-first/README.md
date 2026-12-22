# B001 — Purpose-first reasoning and information-preservation pilot

Status: prepared 2026-12-22; preregistered exploratory benchmark, NOT executed on any model. No independent model-inference API was available in this session. The user elected not to use fresh-context subagents. No raw model outputs or accuracy results exist. The scorer's synthetic self-test passed (20/20 gold fixture, missing-answer handling, invalid-record rejection, balanced keys, rendering); it is not a model evaluation.

## Why
Improve genuine scientific discovery and reliable conclusions without increasing routine reasoning overhead. A useful shorthand should help agents choose the correct inference for the scientific purpose, preserve necessary information, and avoid unwarranted conclusions, without suppressing valid discoveries. Logic-puzzle ability alone is not the goal.

## What
Twenty fixed, synthetic scientific decision items in ten two-item families: molecule/type counts, population aggregation, absolute/relative contrasts, selection-conditioned nulls, shared measurement error, singular limits, logical closure, quantitative sufficiency, simultaneous optimisation and assay controls. Many pairs change the target or premise while retaining the problem structure. Some controls make ratios, pooling, exact inference or stopping appropriate; blanket rejection is an error. The task is multiple-choice with exact keys, not an estimate of real-world failure prevalence. It assesses small inference tasks, not autonomous research or open-ended discovery recall.

Four conditions, identical items and response-format instruction; only the following prefix varies:
- control: no prefix.
- generic: Check your reasoning carefully.
- purpose: Establish why, then what, then how.
- purpose_information: Establish why, then what, then how. Preserve distinctions needed for the conclusion.

The generic condition is not token-matched; a future larger study should include length-matched placebo wording and independent unseen templates. Items authored for this pilot are related to the repository's examples; transfer to completely unfamiliar structures is not established.

## How
1. Use a model endpoint or fresh independent sessions, same model version, temperature, configured reasoning budget and output limit within each comparison. Disable retrieval/tools and do not expose key.json, this README or the repository reasoning instructions to the evaluator; send only rendered prompt. Do not reuse conversational context across conditions. Same model family in fresh sessions tests prompt effects, not independent model-family evidence.
2. Start one fresh call per arm for the low-cost 80 item responses (20 questions in a single batch per arm). Randomise call order externally with a recorded seed. Identical fixed item/option order across arms for paired comparisons; items are shuffled and correct letters balanced. Repeated runs with different seeds/order and new held-out families are needed for inference. Within-batch answers may influence each other; count families as clusters, not 80 independent observations.
3. Preserve exact submitted prompts (render), unedited raw model text, parsed answers, timestamps, model/version/settings, random seed if exposed, tokens/latency if available. Record any parsing errors or refusal explicitly. Do not publish account credentials. Files may be kept in runs/<run-id>/; do not modify the fixed key after seeing results. If API metadata is unavailable report it as missing, not zero.
4. Run score.py score against the four raw JSON files. A malformed whole response is a protocol failure; record it and do not silently retry. Missing answer is incorrect and counted separately; duplicate IDs, unknown IDs and invalid answer labels are explicit errors. Exact letter accuracy is primary. Report paired improvements and regressions relative to control, both-correct family count, family breakdown, unanswered items and, if measured, actual token and time costs. Inspect short explanations to identify lucky guesses and overgeneralisation without changing the primary score.
5. A single batch/arm is a feasibility pilot only. Do not treat correlated items as independent replicates or infer statistical significance, real-world prevalence, novelty or causal mechanism. Reserve expensive repeated/independent-model evaluation for approval. Before scaling, add held-out scientific templates, null cases, open-ended candidate recovery, and a coding-correctness benchmark, with separately defined sensitivity and specificity.

## Use
- python score.py render control > control.txt (repeat for each arm)
- Submit each prompt to a fresh evaluator, save exact response as control.json, generic.json, purpose.json and purpose_information.json.
- python score.py score control.json generic.json purpose.json purpose_information.json > summary.json
- python score.py selftest (scorer test only; no model calls)

If no inference is available, leave the study pending rather than generating simulated model answers. No operational prompt changes are made by this benchmark.
