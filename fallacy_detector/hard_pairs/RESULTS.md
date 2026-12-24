# Harder paired test: results (2026-12-24)

Four Claude Opus 5.6 instances; 39 patch-only forms, one unsound and one sound version each. Protocol: `PROTOCOL.md`. Raw answers: `answers/`.

| At confidence 0.5 | Long prompt | Short prompt |
|---|---|---|
| Unsound conclusions flagged | 38/39 (87–99.5%) | 38/39 (87–99.5%) |
| Sound twins flagged | 0/39 (0–9%) | 0/39 (0–9%) |
| Pairs right | 38/39 | 38/39 |
| AUC by passage | 0.998 | 0.987 |

- **Negative result:** the long prompt found nothing that the short one missed. The two agreed on every pair at 0.5 (no discordant pairs, so McNemar p = 1).
- **Shared miss:** F06 (unlisted possibilities). The long prompt gave it 0.17, the short one 0. The passage is also the weakest item: its conclusion is a reasonable reading of the evidence. The label was not changed after the run.
- **What the list does add:** one fixed name per error (37 of 39 matched the intended form; F30 was named F27, F06 was named F24). The short prompt described the same errors in its own words, such as "survivorship bias" and "pseudoreplication".

**Limits**
- The readers were **not blind to the purpose**. All four reported that copied user messages in their context said this was a short-against-long test with problematic arguments made from the repo. They had no list of error types and no `AGENTS.md`. They therefore expected planted errors.
- The passages are short, each has at most one planted error, and the same model family wrote and read them. Both prompts are at the ceiling, so a small difference would not show.
- This tests **finding errors when asked to look**. It does not test whether the model avoids them, or notices omitted alternatives, when reasoning for itself, which is what the repo is meant to improve.
