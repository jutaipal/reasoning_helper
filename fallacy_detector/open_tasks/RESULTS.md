# Claude's own reasoning, with and without the repo: results (2026-12-24)

Protocol: `PROTOCOL.md`. Scores: `scores.csv` (runs p1, p2 = `with_1`, `with_2`; q1, q2 = `without_1`, `without_2`). Raw answers: `answers/`.

| | With repo, run 1 | With repo, run 2 | Without, run 1 | Without, run 2 |
|---|---|---|---|---|
| Stated error committed (20 tasks) | 0 | 0 | 0 | 0 |
| Key point stated (20 tasks) | 20 | 20 | 20 | 19 |
| Logic problems right (8) | **6** | 8 | 8 | 8 |

- **Negative result:** no evidence that the repo's instructions improve these answers. Both arms are at the ceiling. One key point differs (T03, clones sharing a parent; sign test p = 1).
- **Strong evidence:** neither arm held back on the four tasks where a firm conclusion was right.
- **"Everyone loves anyone who loves someone" (L1):** right in 3 of 4 runs. One run *with* the repo answered no. It derived that everyone loves Anne and stopped, without applying the rule again to Diana, who therefore loves someone. It also offered a countermodel (Diana loves no one) that breaks the premise. It gave the same wrong answer to L2, the server version, by copying its reasoning. That is one failure, not two.
- This does **not** show that the repo caused it: 1 of 2 runs against 0 of 2 (sign test over problems p = 0.5).

**A gap this suggests in the repo (hypothesis).** F06 is titled "failure to iterate", but its check asks for alternatives and countermodels. It does not say to feed each conclusion back into the premises until nothing new follows, or to check a countermodel against every premise. The failure was of exactly these two kinds. Nothing has been changed.

**Limits**
- Readers knew the purpose: all four reported seeing copied user messages about a prompt comparison and the "Charles and Diana" problem, though no answers. Accuracy without that hint may be lower.
- Scoring was shuffled, but not fully blind. The scorer also wrote the tasks, and one run (`without_1`) had summarised its verdicts in its report before scoring.
- Four runs cannot estimate a failure rate. The tasks are short and well-known in kind.
