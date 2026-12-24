# Outside test on MAFALDA: protocol

Written and committed 2026-12-24, before any model saw the texts in this project.

**Data.** MAFALDA gold standard, commit `0df4344`: 200 English texts, 137 with at least one labelled fallacy and 63 with none. Its repository states no licence, so no text is copied here. `split.json` lists row numbers (from 0).

**Split, to limit overfitting**
- **Development set (60 texts: 30 with a fallacy, 30 without).** Treated as contaminated from the first run. It may be reused to choose prompts and thresholds. Its results are optimistic by design.
- **Locked set (140 texts: 107 with, 33 without).** Not read, not shown to any model and not scored until one prompt and one threshold are frozen in a commit. Then used **once**. If anything changes after that, it is spent.
- Already seen before the split: the keyword baseline was scored on all 200 texts, and label counts and text lengths were looked at. Neither was used to change a prompt.
- Not controllable: MAFALDA has been public since 2023, so it may be in the models' training data. This affects both prompts alike, but could inflate both.

**Comparison.** Full prompt (`prompts/INFERENCE_CHECK.md`, kind "other") against `PLAIN_PROMPT.md`. Four separate Claude instances: two halves of the development set, each judged once with each prompt. Labels are not shown. The balance is not disclosed.

**Score of a text:** the highest confidence among its flags whose quotation is in the text; 0 if none.

**Analysis**
1. Main: area under the ROC curve (AUC) for text-level detection, for each prompt, with a bootstrap 95% interval over texts, and the paired difference.
2. At confidence 0.5: share of texts with and without a labelled fallacy that are flagged, with Wilson intervals; exact McNemar test between prompts on correct decisions.
3. The threshold with most mutual information, on this set only. It is a candidate, not a result.
4. Sensitivity: leave out texts where annotators also accepted "nothing" as a label.

**Expectations.** The full prompt should raise fewer false alarms, because it asks for the best defence. It may also miss more: MAFALDA counts appeals to emotion and ridicule, which our prompt does not target. If the paired AUC interval includes 0, there is no evidence that the long prompt helps.

**Limits.** Sixty texts can show only large differences. Labels are subjective, so a "false alarm" may be a fair criticism. Everyday arguments, not science.
