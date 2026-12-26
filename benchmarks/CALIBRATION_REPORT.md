# Calibration Report — Anonymized Real-Literature & Synthetic Summary

> **Privacy & collegiality policy ([AGENTS.md](../AGENTS.md)):** No PMIDs, PMCIDs, DOIs, author names, journal identifiers, or verbatim excerpts from published literature are stored in this repository. All real-literature audits are run locally on temporary/user-supplied files and reported here strictly as anonymized aggregate statistics and general methodological invariants.

## 1. Synthetic Benchmark Summary ([cases.jsonl](cases.jsonl))

24 controlled synthetic test cases covering manuscripts, proposals, paired code + text, and short arguments (`19` injected error cases including `5` hard semantic LLM-only targets `F04`, `F11`, `F12`, `F19`, `F26`, plus `5` clean negative controls):

| Backend | Cases | Exact Recall | Acceptable Recall | Clean-Control Specificity (FPR) | Case Precision / F1 | Cross-Section Link Rate | Tokens (Prompt + Compl.) | Elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Offline heuristic (`offline-heuristic-v1`) | 24 (19 err, 5 clean) | 73.7% (14/19) | 73.7% (14/19) | 100.0% (0.0% FPR) | 100.0% / 84.9% | 50.0% | 0 + 0 | 0.06s |
| **Gemini (`gemini-3.5-flash-lite`, full 4-stage)** | **24 (19 err, 5 clean)** | **94.7% (18/19)** | **100.0% (19/19)** | **100.0% (0.0% FPR)** | **100.0% / 100.0%** | **100.0%** | **121,669 + 26,371** | **320.0s** *(Free Tier backoff)* |

Notes on Gemini synthetic run:
- Recovered all `5/5` hard semantic cases (`F19` Simpson's paradox, `F11` collider bias, `F04` ecological fallacy, `F26` quantifier reversal, and survivorship/selection bias labeled `F11`, which is in the case's acceptable set `["F12", "F11"]`).
- Zero false alarms across all `5/5` clean negative controls (observational study with TOST, leakage-free `Pipeline` + `StratifiedGroupKFold`, linear mixed-effects model, cycle-0 matched null, and pre-registered ITT RCT).

## 2. Anonymized Real-Literature Calibration Summary

To test real-world document length, formatting noise, and false-positive behavior outside synthetic examples, the checker was calibrated locally on an anonymized convenience sample of:
- **10 full-length open-access biomedical & machine-learning articles** (~8.7k–17.5k tokens each; ~113k tokens total):
  - 5 empirical ML/clinical prediction studies (including 1 paired with its published multi-cell analysis notebook, ~18.3k tokens across 197 sections; 11 bundles total = ~131k document tokens)
  - 1 experimental neuroscience study with nested hierarchical measurements
  - 4 statistical methodology / meta-science articles (false-positive stress tests discussing pseudoreplication, sample-size definitions, and equivalence testing)
- **5 long internal research / methodology documents** (~23k tokens total, audited offline)

### Aggregate Results Across the Anonymized Local Corpus

| Backend | Bundles Audited | Total Doc Tokens | Total Findings | Mean Findings / Doc | Cross-Linked Findings | Meta-Science Stress Tests (4 articles) | Clean ML Control (1 article) | API Tokens (Prompt + Compl.) | Elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Offline heuristic (pre-calibration) | 15 | ~154k | 3 *(0/3 TP)* | 0.20 | 2 | 0 findings | 1 FP | 0 | ~2.0s |
| Offline heuristic (post-calibration) | 15 | ~154k | 3 *(3/3 TP)* | 0.20 | 2 | 0 findings | 0 findings | 0 | ~2.0s |
| **Gemini (`gemini-3.5-flash-lite`, Phase 2)** | **11** *(10 articles + 1 paired notebook)* | **~131k** | **9** | **0.82** | **8 / 9 (88.9%)** | **2 findings across 4 docs** *(2 docs clean)* | **1 finding** *(flagged an already-disclosed limitation)* | **391,488 + 20,122** | **188.0s** |

Breakdown of the `9` Gemini findings by layer: `7` verification (`F17`×3, `F16`×1, `F15`×1, `F13`×1, `F22`×1), `2` discovery (`F09`×2).

### General Invariants Extracted (Applied to Both Offline Rules & LLM Prompts)

Following [AGENTS.md](../AGENTS.md) (*Transfer corrections*), each real-world error produced a general structural invariant rather than a case-specific patch:

1. **Part-of-speech & section role (`F15`):** Noun phrases (*"leading cause of"*, *"multiple causes of"*), model-interpretability verbs (*"drives the model toward"*), and textbook background prose in `Introduction`/`Background` are distinct from causal claims made by the study itself.
2. **Whole-notebook execution timeline (`F17`):** Multi-cell notebooks frequently split preprocessing (global mean/median imputation, scaling, oversampling) and train/test splitting across separate cells; leakage checks must trace execution order across all code blocks in the bundle rather than cell-by-cell.
3. **Tabular ID vs. repeated-measures grouping (`F17`):** A subject-ID column in a 1-row-per-subject table does not imply grouped-split leakage; group-split warnings require evidence of repeated/clustered observations per biological unit or sequence homology.
4. **Prose-level test-set selection leakage (`F17` / `F16`):** Varying hyperparameters, feature counts, fold counts, or test-split percentages directly against reported test accuracy without nested validation is detectable in Results prose.
5. **Exact non-significant $p$-value & power anchoring (`F09`):** Cross-section links for non-significance-as-no-effect findings must anchor strictly to non-significant $p$-values ($p > 0.05$) and link back to any stated minimum detectable effect / power calculation when present.
6. **Unicode & ellipsis-resilient span anchoring (`ingest.py`):** On 10k–20k token documents, LLMs occasionally emit ASCII hyphens/straight quotes for Unicode typography (`–`, `\u2009`, curly quotes) or shorten quotes with `...`; normalizing punctuation and matching ellipsis segments resolves anchor misses (`6/9` before fix).
7. **Stage 3 self-critique & cited-example filtering (`engine.py`):** Live real-corpus calibration showed that Stage 3 must explicitly drop findings where (a) a meta-science/review paper is *critiquing* that exact fallacy in cited work, or (b) the authors *already quantified and disclosed* a limitation (e.g., cross-cohort generalization drop) without overclaiming.

## 3. Running Anonymized Local Calibration

To run anonymized local corpus calibration on your own directory of manuscripts or notebooks (without committing source text or identifiers):

```bash
python3 -m benchmarks.corpus_calibration /path/to/local/papers --provider gemini
```
