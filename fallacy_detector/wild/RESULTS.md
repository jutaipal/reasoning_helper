# Two prompts in the wild, and a weaker model: results (2026-12-24)

Protocol: `PROTOCOL.md`. The abstracts, quotations and per-paper results are not published.

## A. Real abstracts (32, Opus 5.6)

| Pair of runs | Abstracts flagged at 0.5 or not: agreement (kappa) | Rank correlation of top confidence |
|---|---|---|
| Long and long | 91% (0.76) | 0.72 |
| Short and short | 94% (0.83) | 0.93 |
| Long and short, four pairings | 88–97% (0.67–0.92) | 0.61–0.90 |

- **Same problems:** the prompts agree with each other about as well as each agrees with itself. At 0.5 each run flags 8 or 9 of 32 abstracts.
- **Same place:** of the short prompt's flags (any confidence), 15 of 16, 16 of 16, 16 of 19 and 19 of 19 overlap a flag of the long prompt. This comparison is generous, because the long prompt reports more flags (84 and 62, against 16 and 19): it asks for everything from 0.1 up.
- **Same name:** the short prompt's free name, translated without sight of the other's ID, fell in the same small family in 11/15, 11/16, 11/16 and 12/19 overlapping flags, against about 3 by chance (p = 0.0001 each; the four are not independent). The exact ID matched in 6, 10, 6 and 11, against 1 to 2.5 by chance.
- Names are unstable even within the long prompt: two runs gave the same ID to 23 of 52 overlapping flags.
- Agreement is not accuracy: there are no true labels, and one model can share its errors.

## B. Claude Haiku 5.5

| 39 planted-error pairs, at 0.5 | Long prompt | Short prompt |
|---|---|---|
| Unsound conclusions flagged | 32 | 26 |
| Sound twins flagged | 1 | 1 |
| Pairs right (main result) | 31 | 25 |
| AUC by passage | 0.97 | 0.86 |
| Unsound scored above its twin | 38 | 29 |

- **Main result, pairs right: suggestive only.** Only the long prompt right on 7, only the short one on 1 (exact McNemar p = 0.07).
- **Secondary, chosen after seeing the data:** paired ranking 9 to 0 (p = 0.004); AUC difference 0.11 (0.05 to 0.19, bootstrap over pairs). Caught by the long prompt only: F03, F07, F10, F16, F25, F34, F37.
- **Opus 5.6** scored 38 of 39 with either prompt, so a gain is seen only in the weaker model.
- **Home advantage:** the passages were written from the list in the long prompt. This does not show a gain on independent text. One run per prompt and half.
- Haiku is less confident: with the long prompt, a threshold of 0.3 gives 37 of 39 unsound and 4 of 39 sound flagged. Thresholds should be set per model.
- **Real abstracts:** at 0.5 Haiku flags only 2 of 32 with either prompt, against 8 or 9 for Opus. At 0.3 its long prompt flags 18 and its short one 9.

**Open tasks and logic (two runs each)**

| | With repo | Without |
|---|---|---|
| Research tasks: errors; key points | 0, 0; 20, 20 of 20 | 0, 0; 20, 20 of 20 |
| Logic problems right, of 8 | 7, 6 | 5, 6 |

- **L1 ("everyone loves anyone who loves someone"): wrong in all four Haiku runs, with or without the repo.** Each stopped after "everyone loves Anne". L2, the same problem about servers, was right in one of four (with the repo).
- So the repo's present text does not cure the failure to iterate. Whether an explicit rule would is untested.

**Limits.** Readers could see copied user messages, so they may have known the purpose. The scorer wrote the passages, tasks and name translations; the open tasks were scored with the arm hidden. The research tasks are too easy for both models.
