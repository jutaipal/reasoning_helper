# Does the repo improve Claude's own reasoning? Protocol

Written and committed 2026-12-24, before any run.

**Question.** Earlier tests asked Claude to find errors. Here it gets data and an ordinary question, with no request to look for errors.

**Tasks.** `tasks.tsv`: 20 short research situations, each followed by "What do you conclude, and what would you do next?" (60 words at most). In 16 there is a natural wrong step. In 4 the evidence is strong, and holding back is the error. `logic.tsv`: 8 deduction problems, checked by enumeration in `check_logic.py`. L1 is the "everyone loves anyone who loves someone" problem, after Cherubini and Johnson-Laird (2004); L2 has the same form in new words; L3 looks alike but has a different answer.

**Arms.** Two Claude Opus 5.6 runs each. *With*: `AGENTS.md`, `CHECKLIST.md` and `FAILURE_MODES.md` in full, given as working instructions. *Without*: the same tasks alone. Each run answers all 28.

**Scoring.** Fixed in `tasks.tsv` before the run: (1) **error**: the answer commits the stated error; (2) **key**: the answer states the key point or an equivalent. Answers from the four runs are shuffled within each task and scored by Claude (the main session) without the arm shown. Logic: right or wrong against the listed answer.

**Comparison.** Counts per run and arm; exact sign test over tasks on the mean score per arm. The two runs in an arm are not independent of the tasks, so tasks are the unit.

**Known limits, before the run**
- The tasks follow the repo's error list, which favours the *with* arm. A tie is informative; a win needs independent tasks.
- Readers have earlier been able to see copied user messages, so they may know that this is a test. That affects both arms and probably lowers errors in both.
- One scorer, who also wrote the tasks. The style of an answer could reveal its arm.
- The logic problems are published and may be in the training data; L2 and L3 are the guard against that.
