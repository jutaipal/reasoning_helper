# Calibration Report — Anonymized Real-Literature & Synthetic Summary

> **Privacy & collegiality policy:** No PMIDs, PMCIDs, author names, journal identifiers, or verbatim excerpts from published literature are stored in this repository. All real-literature audits are run locally on user-supplied or temporary files and reported here strictly as anonymized aggregate statistics and general methodological invariants.

## 1. Synthetic Benchmark Summary ([cases.jsonl](cases.jsonl))

24 controlled synthetic test cases covering manuscripts, proposals, paired code + text, and short arguments (`19` injected error cases including `5` hard semantic LLM-only targets `F04`, `F11`, `F12`, `F19`, `F26`, plus `5` clean negative controls):

| Backend | Cases | Exact Recall | Clean-Control Specificity (FPR) | Case Precision / F1 | Cross-Section Link Rate | Elapsed |
|---|---:|---:|---:|---:|---:|---:|
| Offline heuristic (`offline-heuristic-v1`) | 24 (19 error, 5 clean) | 73.7% (14/19) | 100.0% (0.0% FPR) | 100.0% / 84.9% | 50.0% | 0.062s |
| Live long-context LLM (`gemini` / `anthropic` / `openai`) | 24 | *Pending API run* | *Pending API run* | *Pending* | *Pending* | — |

## 2. Anonymized Real-Literature Calibration Summary (Phase 1: Offline Baseline)

To test real-world document length, formatting noise, and false-positive behavior outside synthetic examples, the checker was calibrated locally on an anonymized convenience sample of:
- **10 full-length open-access biomedical & machine-learning articles** (~8.7k–17.5k tokens each; ~115k tokens total):
  - 5 empirical ML/clinical prediction studies (including 1 paired with its published multi-cell analysis notebook, ~18.3k tokens across 197 sections)
  - 1 experimental neuroscience study with nested hierarchical measurements
  - 4 statistical methodology / meta-science articles (false-positive stress tests discussing pseudoreplication, sample-size definitions, and equivalence testing)
- **5 long internal research / methodology documents** (~23k tokens total)

### Aggregate Before vs. After Calibration (`offline-heuristic-v1`, ~138k tokens total)

| Metric | Pre-Calibration | Post-Calibration |
|---|---:|---:|
| Total documents / bundles audited | 15 (10 articles + 1 paired notebook + 5 docs) | 15 |
| Total findings emitted | 3 | 3 |
| Hand-verified true positives | 0 / 3 (0.0% precision) | 3 / 3 (100.0% precision) |
| False positives on empirical clean controls | 2 | 0 |
| False positives on meta-science stress tests (4 articles) | 0 | 0 |
| False positives on long methodology docs (5 docs) | 0 | 0 |
| Over-triggers on 1-row-per-subject tabular IDs | 1 | 0 |

### General Invariants Extracted (Applied to Both Offline Rules & LLM Prompts)

Following [AGENTS.md](../AGENTS.md) (*Transfer corrections*), each real-world error produced a general structural invariant rather than a case-specific patch:

1. **Part-of-speech & section role (`F15`):** Noun phrases (*"leading cause of"*, *"multiple causes of"*), model-interpretability verbs (*"drives the model toward"*), and textbook background prose in `Introduction`/`Background` are distinct from causal claims made by the study itself.
2. **Whole-notebook execution timeline (`F17`):** Multi-cell notebooks frequently split preprocessing (global mean/median imputation, scaling, oversampling) and train/test splitting across separate cells; leakage checks must trace execution order across all code blocks in the bundle rather than cell-by-cell.
3. **Tabular ID vs. repeated-measures grouping (`F17`):** A subject-ID column in a 1-row-per-subject table does not imply grouped-split leakage; group-split warnings should require evidence of repeated/clustered observations per biological unit or sequence homology.
4. **Prose-level test-set selection leakage (`F17` / `F16`):** Varying hyperparameters, feature counts, fold counts, or test-split percentages directly against reported test accuracy without nested validation is detectable in Results prose.
5. **Exact non-significant $p$-value & power anchoring (`F09`):** Cross-section links for non-significance-as-no-effect findings must anchor strictly to non-significant $p$-values ($p > 0.05$) and link back to any stated minimum detectable effect / power calculation when present.

## 3. Scope of Remaining Gaps for Phase 2 (Live Long-Context LLM Calibration)

Manual audit of the local calibration corpus identified three classes of higher-order cross-section issues that require live long-context LLM reasoning rather than offline rules:
- **Code-vs-Methods feature mismatches** (a feature stated as excluded in Methods prose yet retained in the paired training script).
- **Internal arithmetic / split-ratio inconsistencies** across Methods and Tables.
- **Evaluation terminology & deep semantic fallacies** (e.g., calling an internal random split "external validation", Simpson's paradox in tables `F19`, collider bias `F11`, ecological fallacy `F04`, quantifier reversal `F26`, and survivorship bias `F12`).

To run anonymized local corpus calibration on your own directory of manuscripts or notebooks (never committing source text or identifiers):

```bash
python3 -m benchmarks.corpus_calibration /path/to/local/papers --provider gemini
```
