# MAFALDA development set: results (2026-12-24)

Four separate Claude Opus 5.6 instances, 60 texts (30 with a labelled fallacy, 30 without). Protocol: `PROTOCOL.md`. The 140 locked texts were not used. Rerun: `python score.py dev_scores.csv`.

| | Full prompt | Plain prompt |
|---|---|---|
| AUC (95% interval) | 0.934 (0.862–0.988) | 0.926 (0.853–0.983) |
| Flagged at 0.5, fallacy labelled | 27/30 (74–97%) | 25/30 (66–93%) |
| Flagged at 0.5, none labelled | 3/30 (3–26%) | 2/30 (2–21%) |
| Flags given in total | 57 | 32 |
| Threshold with most information, this set only | 0.5 | 0.3 |

- **Demonstrated:** both prompts separate the texts far better than shuffled labels (10,000 shuffles, p = 0.0001 each).
- **Negative result:** no evidence that the full prompt beats the plain one. AUC difference 0.009 (−0.017 to 0.040); only the full prompt right on 2 texts, only the plain one on 1 (McNemar p = 1.0).
- **Prediction not supported:** the full prompt was expected to raise fewer false alarms. It raised 3 against 2 at 0.5, and 10 against 3 at 0.3.
- Leaving out two texts whose annotators also accepted "nothing" or "to clean" changes little (0.931 against 0.923).
- The full prompt's three flags on unlabelled texts at 0.5 were all from the standard list (S01, S05, S19), none from the patch.

**Limits.** Sixty texts can show only large differences. MAFALDA is public, so the models may have seen it. Detection is scored per text; whether the right sentence and type were flagged is not. MAFALDA covers everyday arguments and standard fallacies, so this says nothing on the patch forms or on scientific papers. One run per prompt and half, so run-to-run variation is unknown.

**Added later on 2026-12-24.** Readers in a later test reported that copied user messages were visible in their context. The readers here were probably in the same position and were not asked. They did not see the labels, but may have known the purpose of the test.
