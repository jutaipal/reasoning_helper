# Calibration Report — Anonymized 100-Paper Real-Literature & Synthetic Summary

> **Privacy & collegiality policy ([AGENTS.md](../AGENTS.md)):** No PMIDs, PMCIDs, DOIs, author names, journal identifiers, or verbatim excerpts from published literature are stored in this repository. All real-literature audits were executed locally on temporary files outside the repository and are reported here strictly as anonymized aggregate statistics, cohort descriptions, and general structural invariants.

## 1. Synthetic Ground-Truth Benchmark ([cases.jsonl](cases.jsonl))

24 controlled synthetic test cases with known ground truth across manuscripts, proposals, paired code + text, and short arguments (`19` injected error cases including `5` hard semantic LLM-only targets `F04`, `F11`, `F12`, `F19`, `F26`, plus `5` clean negative controls):

| Backend | Cases | Exact Recall | Acceptable Recall | Clean-Control Specificity (FPR) | Case Precision / F1 | Cross-Section Link Rate | Tokens (Prompt + Compl.) | Elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Offline heuristic (`offline-heuristic-v1`) | 24 (19 err, 5 clean) | 73.7% (14/19) | 73.7% (14/19) | 100.0% (0.0% FPR) | 100.0% / 84.9% | 50.0% | 0 + 0 | 0.06s |
| **Gemini (`gemini-3.5-flash-lite`, full 4-stage)** | **24 (19 err, 5 clean)** | **94.7% (18/19)** | **100.0% (19/19)** | **100.0% (0.0% FPR)** | **100.0% / 100.0%** | **100.0%** | **121,669 + 26,371** | **320.0s** *(Free Tier)* |

## 2. Anonymized 100-Paper Real-Literature Calibration (~1.35M Document Tokens)

To calibrate real-world false-positive rate, flag density, span anchoring, and domain behavior at scale, we evaluated both the offline heuristic baseline and `gemini-3.5-flash-lite` (`fast_mode=True`: combined Stage 1+2 pass, followed by Stage 3 precision filter whenever candidate findings exist) across **100 full-length open-access biomedical & ML articles (`1,347,494` estimated document tokens)**:

- **10 known-negative controls (`108,900` tokens):** 4 pre-registered ITT RCT / TOST equivalence studies, 3 clean external-validation ML studies, and 3 statistical methodology / meta-science primers (FP stress tests).
- **10 positive-enriched candidates (`156,552` tokens):** 4 ML studies matching leakage/test-set-tuning criteria and 6 experimental/clinical studies matching null-overstatement, nested-unit, or multiplicity criteria. *(Note: 8 of 10 were retrieved automatically by full-text search rather than full manual adjudication, so cohort flag rate is an empirical enrichment signal rather than a gold-standard recall ceiling.)*
- **80 unselected empirical articles across 5 domains (`1,082,042` tokens):** Genomics/bioinformatics (`20`), clinical trials (`20`), preclinical neuroscience (`18`), biomedical ML (`13`), and observational epidemiology (`9`).

### Cohort Comparison: Offline Heuristic vs. Gemini (`gemini-3.5-flash-lite`, `fast_mode=True`)

| Cohort | Docs | Doc Tokens | Offline Heuristic Flagged (Findings) | Gemini Flagged (Findings, Rate/Doc) | Gemini Layer Breakdown | Gemini Top Failure Modes |
|---|---:|---:|---|---|---|---|
| **Known Negatives** *(clean controls)* | 10 | 108,900 | **0/10 (0.0%)** · 0 | **1/10 (10.0%)** · 1 *(0.10/doc; minor severity only, 0 critical/major)* | `1` verification | `F17` (1) |
| **Known-Positive Candidates** | 10 | 156,552 | **5/10 (50.0%)** · 5 | **6/10 (60.0%)** · 10 *(1.00/doc)* | `9` verification, `1` discovery | `F17` (4), `F16` (2), `F02` (2), `F09` (1), `F13` (1) |
| **General Unselected Empirical** | 80 | 1,082,042 | **2/80 (2.5%)** · 2 | **29/80 (36.2%)** · 45 *(0.56/doc)* | `35` verification, `8` discovery, `2` structural | `F16` (13), `F09` (7), `F17` (6), `F15` (6), `F02` (5), `F05` (2) |
| **All 100 Papers Total** | **100** | **1,347,494** | **7/100 (7.0%)** · 7 | **36/100 (36.0%)** · 56 *(0.56/doc)* | `45` verification, `9` discovery, `2` structural | `F16` (15), `F17` (11), `F09` (8), `F02` (7), `F15` (6) |

### Stratified Domain & Control Breakdown (`gemini-3.5-flash-lite`)

| Stratum | Docs | Flagged (%) | Total Findings | Top Failure Modes |
|---|---:|---:|---:|---|
| `known_negatives / clean_rct_or_tost` | 4 | **0/4 (0.0%)** | 0 | — |
| `known_negatives / meta_science_primer` | 3 | **0/3 (0.0%)** | 0 | — *(Stage 3 filtered candidate FPs)* |
| `known_negatives / clean_ml_extval` | 3 | **1/3 (33.3%)** | 1 | `F17` (1, minor) |
| `known_positives / ml_leakage_or_tuning` | 4 | **3/4 (75.0%)** | 5 | `F17` (4), `F09` (1) |
| `known_positives / null_or_pseudorep_or_mtc` | 6 | **3/6 (50.0%)** | 5 | `F16` (2), `F02` (2), `F13` (1) |
| `general / biomedical_ml` | 13 | **7/13 (53.8%)** | 10 | `F17` (4), `F05` (2), `F02` (1), `F09` (1), `F16` (1) |
| `general / epidemiology_observational` | 9 | **4/9 (44.4%)** | 9 | `F16` (3), `F15` (2), `F09` (1), `F13` (1), `F22` (1) |
| `general / clinical_trials` | 20 | **8/20 (40.0%)** | 14 | `F16` (6), `F09` (2), `F11` (1), `F21` (1), `F17` (1) |
| `general / neuroscience_preclinical` | 18 | **7/18 (38.9%)** | 9 | `F16` (3), `F02` (2), `F09` (2), `F17` (1), `F15` (1) |
| `general / genomics_bioinformatics` | 20 | **3/20 (15.0%)** | 3 | `F02` (1), `F09` (1), `F15` (1) |

### System-Level Calibration Metrics (100 Papers, Gemini `fast_mode=True`)

- **Total API calls:** `171` (`1.71` calls/paper, vs. `3.0` in non-fast mode — 43% call reduction)
- **Token footprint:** `2,436,263` prompt tokens + `118,944` completion tokens (~24.4k prompt / ~1.2k completion per paper)
- **Stage 3 Adversarial Precision Filter impact:** Dropped **`55` false-positive candidates** out of `111` total raw candidates (**49.5% FP suppression rate**), holding known-negative specificity to **90.0% overall (100% on RCT/TOST and meta-science primers; 0 critical/major FPs across all 10 controls)**.
- **Exact span anchoring rate:** Improved from **`66.7%` (6/9)** in initial pilot testing to **`91.1%` (51/56)** across 100 full-length papers after adding Unicode dash/quote/thin-space normalization and ellipsis-segment fallback in [ingest.py](../reasoning_checker/ingest.py).
- **Cross-section link rate:** **`76.8%` (43/56)** of emitted findings linked to remote evidence spans in another section.
- **JSON reliability:** `169/170` calls succeeded before adding trailing-comma repair + 1 automatic JSON-parse retry in [providers.py](../reasoning_checker/providers.py), after which `100/100` papers completed cleanly.

## 3. General Structural Invariants Extracted Across Calibration Rounds

Following [AGENTS.md](../AGENTS.md) (*Transfer corrections*), calibration errors yielded reusable general invariants rather than paper-specific patches:

1. **Part-of-speech & section role (`F15`):** Noun phrases (*"leading cause of"*, *"multiple causes of"*), model-interpretability phrasing (*"drives the model toward"*), and textbook background prose in `Introduction`/`Background` are distinct from causal claims made by the study itself.
2. **Whole-notebook execution timeline (`F17`):** Multi-cell notebooks split global imputation (`df.fillna(df.mean())`), scaling, oversampling, and `train_test_split` across separate cells; leakage checks must trace execution order across all code blocks in the bundle.
3. **Tabular ID vs. repeated-measures grouping (`F17`):** A subject-ID column in a 1-row-per-subject table does not imply grouped-split leakage without evidence of clustered/repeated observations per unit or homology.
4. **Prose-level test-set selection leakage (`F17` / `F16`):** Varying hyperparameters, feature counts, fold counts, or test-split ratios directly against reported testing accuracy without nested validation is detectable in Results prose.
5. **Exact non-significant $p$-value & power anchoring (`F09`):** Cross-section links for non-significance-as-no-effect findings must anchor strictly to non-significant $p$-values ($p > 0.05$) and link to any stated minimum detectable effect / power calculation.
6. **Unicode & ellipsis-resilient span anchoring (`ingest.py`):** Normalizing Unicode typography and matching ellipsis-split segments raised real-paper anchoring from `66.7%` to `91.1%`.
7. **Stage 3 self-critique & cited-example filtering (`engine.py`):** Explicitly dropping findings where a methodology paper critiques cited errors or authors already transparently disclosed a limitation eliminated false alarms on `3/3` meta-science primers and `4/4` RCT/TOST controls.
8. **JSON repair + retry (`providers.py`):** Repairing trailing commas and retrying once on malformed JSON resolved rare (~0.6%) structured-output hiccups on 20k+ token manuscripts.

## 4. Running Anonymized Local Calibration

```bash
python3 -m benchmarks.corpus_calibration /path/to/local/papers --provider gemini
```
