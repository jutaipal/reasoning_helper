# Inference checker

Flags steps in a text where the reason does not support the conclusion, written as "argument from X to Y". Status, 2026-12-24: tool, benchmark and enrichment test work offline; Claude Opus 5.6 separated all 72 synthetic pairs in one blind run ([details](results/blind_opus56/README.md)), which shows that the test is too easy. **Accuracy on real papers is unknown.**

| File | Holds |
|---|---|
| `ARGUMENT_FORMS.md`, `catalogue.tsv` | 72 forms: the repository's 44 failure modes and 28 standard fallacies |
| `graded_controls.tsv` | 12 careful claims from weak evidence that should not be flagged |
| `pairs.tsv` | 72 matched pairs: same scheme and topic, one unsound and one sound |
| `detect.py` | the checker (text, JSON or highlighted HTML output) |
| `bench.py` | pair benchmark, wording-leak check, outside test |
| `web/` | the highlighter page: groups, major and minor flags scored separately, a comparison of two texts, suggested rewording (short and exact) that can be applied and rechecked, threshold slider and a built-in false-alarm test. `python web/build.py` rebuilds it from the TSV files. It asks Claude through a claude.ai artifact, so it checks nothing when opened as a local file |
| `pilot_literature/` | exploratory pilot on published abstracts, summaries only |
| `enrich.py` | tests whether error types are enriched between two sets of documents |
| `test_detector.py` | offline tests with fake models |

## Use

```
pip install -r requirements.txt
python test_detector.py
python detect.py paper.txt --cmd "claude -p" --html report.html --json report.json --log raw.jsonl
python bench.py pairs --cmd "claude -p" --log raw.jsonl --save items.json    # 12 model calls
python enrich.py documents.jsonl
```

`--cmd` takes any program that reads a prompt on stdin and prints a reply. The text is sent to whatever that program uses. Without `--cmd` a weak regular-expression baseline runs, for comparison only.

## What is known, and what it changed here

- **Detectors tend to recognise the scheme, not the error.** On valid arguments that use a fallacy's own scheme, a fine-tuned classifier's false-positive rate rose from 16.6% to 58.9%, and Claude Sonnet 5's from 24.1% to 37.6% ([Singh 2026](https://doi.org/10.48550/arXiv.2609.18644), preprint). So every item here has a sound twin, and the score that counts is the paired one.
- **People disagree too.** Average human F1 was 0.749 for "is there a fallacy" and 0.186 for its exact type, on 20 texts ([Helwe 2024](https://doi.org/10.18653/v1/2024.naacl-long.270)). So detection is scored apart from type, and "unresolved" is a permitted verdict.
- **Scientific fallacies are often implicit.** They sit between a study and the claim made from it, and annotators agreed only moderately on the class (α = 0.52) ([Glockner 2024](https://doi.org/10.18653/v1/2024.acl-long.240)). This tool sees only the text it is given, so it cannot catch a misreported source.
- **Pangram's lesson is hard negatives.** Repeatedly adding wrongly flagged human texts, each with a synthetic mirror, cut its false positives from 2.29% to 0.02% ([Emi 2024](https://doi.org/10.48550/arXiv.2402.14873), company report). The sound twins are such negatives, but 72 pairs are far too few to train on.
- **Related work:** larger labelled sets are LOGIC ([Jin 2022](https://doi.org/10.18653/v1/2022.findings-emnlp.532)) (not read in full) and CoCoLoFa ([Yeh 2024](https://doi.org/10.18653/v1/2024.emnlp-main.39)) (not read in full); causal overclaiming in science has its own detectors ([Yu 2019](https://doi.org/10.18653/v1/d19-1473)) (not read in full).
- **Similar tools:** Skeptik ([2025](https://doi.org/10.48550/arXiv.2508.18499), preprint) underlines nine fallacy types in news articles, and its authors report no direct accuracy measure. Iffy-Or-Not ([2025](https://doi.org/10.48550/arXiv.2503.14412), preprint) (not read in full) highlights fallacies on web pages. DeSpin ([Koroleva 2020](https://doi.org/10.18653/v1/2020.bionlp-1.5)) (not read in full) looks for spin in trial reports. RIGOURATE ([James 2026](https://doi.org/10.18653/v1/2026.findings-acl.1699)) scores claims in machine-learning papers from 0 to 1 against evidence in the paper itself, which this tool does not do.
- **Abstracts and causal wording:** in observational health papers, recommendations implied more causality than the sentence reporting the link in 44.5% ([Haber 2022](https://doi.org/10.1093/aje/kwac137)) (not read in full).
- **A risk for this tool:** 22 language models were all more swayed by spin than human experts; asking them to detect spin before interpreting the result reduced the effect ([Yun 2025](https://doi.org/10.48550/arXiv.2502.07963), preprint).
- **Beyond inference errors:** see `../theory/WAYS_TO_MISLEAD.md`.

Papers were read through an automatic summary of their full text; check exact numbers before reusing them.

## Rules are graded, not verdicts

Correlation is evidence for a cause; the error is to claim more than the remaining alternatives allow. The same holds for 45 of the 72 forms, marked `graded` in `catalogue.tsv`; the other 27 give no support as stated. Treating every named fallacy as worthless evidence would itself be F42. See `../theory/GRADED_RULES.md`. The literature pilot was coded before this change and has not been rescored.

## How it works

One prompt, two steps, following the repository's layers: list every inference, then ask that form's "sound when" question. Verdicts are unsound, sound or unresolved. The headline is flagged inferences over all inferences found. Replies with invented quotations, unknown IDs or missing passages raise an error.

## Results so far

| Check | Result |
|---|---|
| Baseline, own pairs | flags 28% of unsound and 14% of sound arguments (11 pairs against 1, p = 0.003) |
| Baseline, [MAFALDA](https://github.com/ChadiHelwe/MAFALDA) (200 texts) | 26% against 16%, p = 0.09: no clear signal |
| Wording leak | a word-count model picks the unsound twin in 66–70% of pairs (5 seeds, p = 0.01–0.05); chance is 50% |
| Enrichment test, no effect | 4–6% of runs reach p ≤ 0.05; a test that counts findings reaches it in 38–42% |
| Enrichment test, power | 40 documents per group: 38–43% for a twofold effect, 79–81% for threefold |
| Coverage | of 44 patch forms, 5 have a standard equivalent here, 20 overlap partly, 19 have none |

The baseline's result on the project's own pairs is optimistic, because one author (Claude) wrote both the rules and the pairs. The outside result is the fairer one.

## Limits

- **The pairs are synthetic, short and written by one AI.** They have had no independent human check. Fifteen were reworded once to reduce the wording leak, which began at 72–81%. Do not train on them; a trained detector must beat the leak figure, not 50%.
- **One pair per form.** Per-type accuracy cannot be estimated.
- **Coverage is not enrichment.** The 5/20/19 split is a judgement about definitions. Whether the patch errors are over-represented in real scientific or AI text needs documents, and has not been tested.
- **Enrichment needs a comparison group.** Compare the same detector on two sets. Within one set, the patch-to-standard ratio also reflects which errors the detector finds easily.
- **The simulation is one scenario.** It uses one plausible model of variation between documents; other models may change power.
- **A flag concerns the step, not the conclusion.** A true conclusion can rest on a bad argument.

## Next, in order

1. Done once: Opus 5.6 passed (72 of 72 pairs, no false alarms). The test is at its ceiling, so build harder items that others have labelled.
2. Have people who did not write the pairs label them blind; drop disputed ones.
3. Run on matched documents, for example human and AI discussion sections on the same papers, about 40 or more per group. Fix the groups, threshold and test in advance.

## Reproduce

`results/` holds the outputs, seeds in the file names (default 11). NumPy 2.5.3, SciPy 1.18.1, scikit-learn 1.9.1. Page prompt: `../prompts/INFERENCE_CHECK.md`; command-line prompt: in `detect.py`. MAFALDA commit `0df4344` is read from a path you supply and is not copied here, because its repository states no licence.
