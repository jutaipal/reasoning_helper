# Pilot: error types in published abstracts

## Second pass: new sample and graded flags (2026-12-24)

The first pass (below) used yes/no codes and had likely false positives. A new sample of 32 abstracts was drawn from the same frame, leaving out the first. For every doubtful step the coder wrote the authors' best defence, then a confidence from 0 to 1 that an independent expert would still agree with the flag. The first sample was rescored the same way. Numbers are in `results2.json`.

Abstracts with at least one flag, of 32 (reasoning helper only / standard or shared / any):

| Minimum confidence | New sample | First sample, rescored |
|---|---|---|
| 0.3 | 8 / 12 / 18 | 14 / 12 / 23 |
| 0.5 | 4 / 6 / 9 | 7 / 9 / 15 |
| 0.7 | 2 / 1 / 3 | 5 / 2 / 7 |

![Error rates by field and threshold](literature_pilot_sample2.svg)

- **Still no sign that either kind is commoner** (both samples, paired exact p = 0.52 at 0.5 and 0.87 at 0.3).
- **The threshold matters more than the kind of error.** Raising it from 0.3 to 0.7 cuts flagged abstracts in the new sample from 18 to 3.
- **The machine-learning excess shrank:** 7 of 8 abstracts with a reasoning-helper-only flag at 0.3 in the first sample, 4 of 8 in the new one. Its flags are mostly evaluation errors (leakage, base rates, replicate counts), which the standard list has no names for; none was correlation to cause.
- **Confidences are one coder's judgement and are not calibrated.** The coder, field knowledge and other limits below still apply. The papers are not identified here.

## First pass: 32 abstracts, yes/no codes

Exploratory, 2026-12-24. Rules in `PROTOCOL.md`; summary numbers in `results.json`. Source: PubMed. Only summaries are published; the papers are deliberately not identified, so this pilot cannot be re-checked paper by paper from the repository.

| Abstracts with at least one item | Unsound | Unsound or unresolved |
|---|---|---|
| Any error | 12 of 32 (95% CI 23–55%) | 24 of 32 (58–87%) |
| Patch only | 6 of 32 (9–35%) | 15 of 32 (31–64%) |
| Shared or standard | 7 of 32 (11–39%) | 12 of 32 (23–55%) |

![Error rates by field](literature_pilot.svg)

- **No evidence that patch-only errors are commoner or rarer than standard ones** (paired exact p = 1.0 unsound; 0.66 with unresolved).
- **The commonest unsound forms** were correlation to cause (F15, 5 of 13 items) and statistics to biology (F02, 3 of 13).
- **Fields.** Machine-learning abstracts had only patch-only items, psychology mostly shared ones. The between-field p values (0.03 for each kind, with unresolved items) are two of six tests and would not survive correction.
- **How new the patch is.** 7 of the 13 unsound items are standard fallacies or have an exact standard equivalent; 3 more (F02) overlap with false cause. Only F17, F18 and F20 have none in the S list.

## Limits

One coder (Claude), who also wrote the argument forms, knew the field of each paper and the question. No human check and no second coder, so reliability is unknown. Abstracts leave out methods and limitations, so a flag concerns the wording of the abstract and not the quality of the study. Eight papers per field cannot show anything but very large differences. The machine-learning group is biomedical. `detect.py` was not used: no model was available, and its baseline is too weak.

`PROTOCOL.md` says the records were not tagged as reviews in the query; the psychology query lacked that filter, and one of its papers also carries the Review tag. One paper has a published correction whose content was not read.
