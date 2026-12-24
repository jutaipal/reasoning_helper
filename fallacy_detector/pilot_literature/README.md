# Pilot: error types in 32 published abstracts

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
