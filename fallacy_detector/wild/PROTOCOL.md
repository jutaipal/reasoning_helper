# Two prompts in the wild, and a weaker model: protocol

Written and committed 2026-12-24, before any run.

**A. Do the long and short prompt spot the same problems in real abstracts?**
- 32 PubMed abstracts: the second pilot sample (four fields, 8 each). Papers are not identified here; only summaries are published.
- Opus 5.6: long prompt twice, short prompt twice, a separate instance each time. Agreement *between* prompts is judged against agreement *within* a prompt, because two runs of the same prompt also differ.
- Same abstract: flagged at 0.5 or not (percentage agreement, Cohen's kappa). Same place: a flag of one run overlaps a flag of the other (share of flags matched, both directions). Rank correlation of the highest confidence per abstract.
- Same name: for overlapping flags, the short prompt's free name is translated to a form ID (or a small family) **without sight of the long prompt's ID**, then compared. Chance level: IDs shuffled among the overlapping flags, 10,000 times.
- There are no true labels, so agreement is not accuracy. Both prompts run on one model and can share its errors.

**B. Does a weaker model gain more from the repo?** Claude Haiku 4.5 or later, as offered by the tool.
- The 32 abstracts, once with each prompt: agreement with the Opus runs.
- The 39 planted-error pairs (`hard_pairs/`), long against short: answers are known. Main result for B: pairs right, exact McNemar.
- The 20 open tasks and 8 logic problems (`open_tasks/`), twice with and twice without the repo's instructions. Same rubric, answers shuffled over arms before scoring.
- Opus results on the same material are already known, so Haiku's scores are compared with them descriptively.

**Expectation.** The two Opus prompts agree about as well as two runs of one prompt. Haiku has room to improve, so if the repo's text helps at all, it should show there.
