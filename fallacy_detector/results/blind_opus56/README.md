# Blind test, Claude Opus 5.6, 2026-12-24

**Setup.** Two separate Claude instances (model ID reported by them: `claude-opus-5-6`), without the conversation in which the test was written. Each got the page's prompt (`prompts/INFERENCE_CHECK.md`) and 78 passages in one request: one twin from every pair, plus 6 careful weak claims. No instance saw both twins. They were told to open only their own file, and each reported doing so and used two tool calls. One run.

| Minimum confidence | Unsound flagged (72) | Sound flagged (72) | Careful weak claims flagged (12) |
|---|---|---|---|
| 0.1 | 100% | 4% | 0 |
| 0.3 to 0.8 | 100% | 0% | 0 |
| 0.9 | 92% | 0% | 0 |

At 0.5: 72 of 72 (95% CI 95–100%) and 0 of 72 (0–5%). The unsound twin scored higher in all 72 pairs. The exact form was named for 70 of 72.

**What it shows.** The model tells sound from unsound arguments with the same scheme, on these passages. It is not merely recognising the scheme, and it did not flag careful weak claims.

**What it does not show.**
- **The test is at its ceiling.** With no errors, it cannot rank models or prompts, or show whether the prompt helps.
- **It is not independent.** A Claude model wrote the pairs, and the prompt lists the "sound when" condition that each pair was built around.
- **It does not set a threshold.** Every value from 0.3 to 0.8 gives the same result, so 0.5 is neither supported nor contradicted.
- **It says little about real papers,** where reasons are implicit, passages are long and people disagree. The pilot's confidences cluster near 0.5; these cluster near 0 and 1.
- Severity was not tested. The page itself, which sends 12 passages at a time, was not used.

**Next.** Harder, independent items: texts labelled by people who did not write them, with disagreements kept. Then compare the full prompt with a plain "find the unsupported conclusions".

Files: `answers_part1.json`, `answers_part2.json` (raw answers), `key.json`, `scores.json`. The passages are in `pairs.tsv` and `graded_controls.tsv`.

**Added later on 2026-12-24.** Readers in a later test reported that copied user messages were visible in their context. The readers here were probably in the same position and were not asked. They did not see the labels, but may have known the purpose of the test.
