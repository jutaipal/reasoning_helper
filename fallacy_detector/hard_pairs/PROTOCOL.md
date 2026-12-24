# Harder paired test of the patch errors: protocol

Written and committed 2026-12-24, before any reader saw the passages.

**Passages.** `items.txt`: one pair for each of the 39 patch-only forms, written by Claude from the repo's own definitions. `[[a||b]]` is the only difference between the unsound (a) and sound (b) version; `<<...>>` is the target conclusion. In all pairs but F07 the target sentence is identical in both versions, so only the evidence tells them apart.

**Known bias.** The passages come from the list in the long prompt, so the long prompt has a home advantage. A tie or a short-prompt win is therefore informative; a long-prompt win is not proof that the list helps on independent text. The same model family wrote and reads them.

**Readers.** Four Claude instances: long prompt (`prompts/INFERENCE_CHECK.md`) and short prompt (`mafalda_test/PLAIN_PROMPT.md`), two halves each. The two versions of a pair are in different halves, so no reader sees both.

**Scoring, at confidence 0.5.** A passage counts as flagged when a flag's quotation overlaps the target conclusion.
1. Main: pairs judged correctly (unsound flagged and sound not flagged), long against short, exact McNemar test.
2. Unsound flagged, sound flagged, with Wilson intervals; AUC by passage; the same with any flag anywhere.
3. Every disagreement and every error is listed.

**Expectation.** If the model already reasons well, the short prompt will catch most of the 39.
