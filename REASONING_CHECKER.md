# Reasoning Checker — Grammarly for Science & Reasoning

A long-context scientific reasoning checker (Web UI + CLI + Python API) grounded directly in [FAILURE_MODES.md](FAILURE_MODES.md) (`F01`–`F41`) and [REASONING_LAYERS.md](REASONING_LAYERS.md).

Unlike a sentence-level grammar checker, scientific reasoning errors usually live **across sections or across text and code** (for example, a causal claim in the Abstract contradicted by an observational design in Methods, a "no effect" claim in Discussion resting on an underpowered $p = 0.24$ in Results, or a reported AUROC of `0.96` invalidated by `StandardScaler().fit_transform(X)` before `train_test_split` in a paired Python script).

## Architecture

1. **Dynamic Catalog (`reasoning_checker/catalog.py`)** — Parses all 41 failure modes (`F01`–`F41`) live from [FAILURE_MODES.md](FAILURE_MODES.md) across four layers: Discovery (`FN`), Verification (`FP`), Structural (`both`), and Aggregation (`both`).
2. **Multi-Format Ingestion (`reasoning_checker/ingest.py`)** — Ingests Markdown, plain text, LaTeX (`.tex`), PDF (`.pdf`, via `pypdf`/`PyMuPDF`/`pdftotext` with a built-in pure-Python fallback), Jupyter notebooks (`.ipynb`), and **multi-file paired bundles** (e.g. `paper.tex` + `analysis.py`).
3. **4-Stage Layered Engine (`reasoning_checker/engine.py`)**:
   - **Stage 1 (Formalisation):** Builds a whole-document `EvidenceMap` (claims + claim types, biological vs. technical units, selection/filtering steps, statistical tests, independence assumptions, null controls, code artifacts).
   - **Stage 2 (Asymmetric Dual-Lens Audit):** Audits cross-section consistency separately for Verification (`FP`), Discovery (`FN`), and Structural/Aggregation errors, optionally seeded by the offline heuristic checker.
   - **Stage 3 (Adversarial Precision Filter):** Checks whether the document already qualifies or mitigates each caveat elsewhere (e.g. Limitations, Methods, TOST bounds, mixed-effects model) to suppress pedantic false alarms.
   - **Stage 4 (Exact Span Anchoring):** Anchors both `flagged_span` and cross-section `related_spans` to exact character and line offsets for inline Grammarly-style highlighting, jump links, and one-click rewrites.
   - **Long-Context Scaling:** Runs in **Full-Context Mode** when the bundle fits within 72% of the model's context window (e.g. Gemini's 1M+ token window) and automatically switches to **Hierarchical Map-Reduce Mode** (per-chunk evidence ledgers merged into a global ledger) for ultra-long multi-file bundles.
4. **Provider-Agnostic Backends (`reasoning_checker/providers.py`)**:
   - `heuristic` — Instant offline cross-section & code+text structural checker (zero API key required).
   - `gemini` — Google Gemini REST API (`GOOGLE_API_KEY` / `GEMINI_API_KEY`, default `gemini-3.5-flash-lite`, 1M+ context, Bearer auth + automatic 429/5xx backoff).
   - `anthropic` — Anthropic Messages API (`ANTHROPIC_API_KEY`, default `claude-sonnet-4-6`).
   - `openai` — OpenAI or any OpenAI-compatible endpoint (`OPENAI_API_KEY`, optional `OPENAI_BASE_URL` for local Ollama/vLLM).

## Quick Start

```bash
# Install in editable mode (optional `[pdf]` adds pypdf for complex PDFs)
pip install -e .

# Launch the Grammarly-style Web UI
python3 -m reasoning_checker serve --port 8000

# Audit a manuscript + paired analysis script from the CLI
python3 -m reasoning_checker check manuscript.tex analysis.py --format html -o audit.html

# Use a long-context LLM backend (set GOOGLE_API_KEY/GEMINI_API_KEY, ANTHROPIC_API_KEY, or OPENAI_API_KEY)
python3 -m reasoning_checker check preprint.pdf --provider gemini --format markdown

# Search the F01-F41 catalog
python3 -m reasoning_checker catalog --search leakage

# Run the F01-F41 benchmark suite (19 error cases + 5 clean negative controls)
python3 -m reasoning_checker benchmark --provider gemini
```

## Benchmark Baseline (`benchmarks/cases.jsonl`)

The curated synthetic benchmark spans all 4 target workflows (cross-section manuscripts, grant proposals, paired code + text, and short arguments), including 5 hard semantic cases (`F04`, `F11`, `F12`, `F19`, `F26`) designed specifically to distinguish shallow pattern matching from deep long-context reasoning, plus 5 clean negative controls to measure false-positive rate.

| Backend | Cases | Exact Recall | Acceptable Recall | Clean-Control Specificity (FPR) | Case Precision / F1 | Cross-Section Links | Elapsed |
|---|---|---|---|---|---|---|---|
| `heuristic` (`offline-heuristic-v1`) | 24 (19 error, 5 clean) | 73.7% (14/19) | 73.7% (14/19) | 100.0% (0.0% FPR) | 100.0% / 84.9% | 50.0% | 0.06s |
| `gemini` (`gemini-3.5-flash-lite`, 4-stage) | 24 (19 error, 5 clean) | 94.7% (18/19) | 100.0% (19/19) | 100.0% (0.0% FPR) | 100.0% / 100.0% | 100.0% | 320.0s *(Free Tier)* |

See [benchmarks/CALIBRATION_REPORT.md](benchmarks/CALIBRATION_REPORT.md) for anonymized aggregate summary statistics from the 100-paper local real-literature calibration (~1.35M tokens across three rigour strata: 10 higher-rigour articles, 80 unselected empirical articles across 5 domains, and 10 error-enriched articles, showing a 10x monotonic gradient of 0.10 -> 0.56 -> 1.00 findings/paper).

## Google Docs Integration

See [integrations/google_docs/README.md](integrations/google_docs/README.md) for clear step-by-step installation instructions across all workflows:
- **1-Click Template Doc ("Make a Copy"):** Share a `/copy` link to a pre-configured doc so colleagues get the sidebar and Google Docs API service automatically with zero code pasting.
- **1-File Install (`integrations/google_docs/Code.gs`):** Paste a single self-contained file into *Extensions → Apps Script* + enable **Services (+) → Google Docs API** for native **Track Changes (*Suggesting mode*)** edits with attached reasoning explanations, plus anchored margin comments for complex methodological issues.
- **Google Workspace Marketplace Add-on ([MARKETPLACE_SETUP.md](integrations/google_docs/MARKETPLACE_SETUP.md)):** Publish once (Private for a university/lab domain with no Google review wait, or Public) so **Reasoning Helper** appears under *Extensions → Reasoning Helper* in every Google Doc automatically.
- **PDF / Web Full-Text → Audited Google Doc Filter (`import-gdoc`):** Convert a local PDF/DOCX/LaTeX or open-access web article URL straight into a private Google Doc with native anchored comments.
- **CLI / Agent Connector (`reasoning-check gdoc <DOC_URL> [code.ipynb] --comment`):** Reads an existing Google Doc via `gdocs`, optionally pairs it with local analysis code, and posts findings back as duplicate-safe native anchored comments.

## Direct PDF Highlighting & Comments (`annotate-pdf`)

Highlight and comment directly on a PDF without altering its layout, figures, tables, or equations (requires `pip install pymupdf` or `pip install -e ".[pdf]"`):

```bash
# Directly highlight & add popup comments to a local PDF (writes paper_audited.pdf)
python3 -m reasoning_checker annotate-pdf paper.pdf

# Annotate a web PDF URL (or arXiv /abs/ link) to a custom path
python3 -m reasoning_checker annotate-pdf "https://arxiv.org/pdf/2401.00001.pdf" -o reviewed.pdf

# Pair a PDF manuscript with local analysis code to catch code-vs-text leakage too
python3 -m reasoning_checker annotate-pdf paper.pdf analysis.ipynb
```

Each finding becomes a standard color-coded ISO PDF **Highlight** (coral = Verification, amber = Discovery, lavender = Structural, teal = Aggregation) with a clickable **popup comment** readable in **Apple Preview, Adobe Acrobat, Zotero, Paperpile, Chrome, and Firefox**, plus an Audit Summary sticky note on page 1.

### PDF Compatibility Notes
- **Works best on:** Modern text-layer scientific PDFs (bioRxiv, arXiv, journal articles, Word/LaTeX-exported manuscripts and grants). Word-sequence matching handles **two-column layouts**, **ligatures** (`fi`/`fl`), **smart quotes**, and **hyphenated line wraps** across lines.
- **Scanned image-only PDFs:** PDFs without an embedded text layer cannot be highlighted directly; `annotate-pdf` detects this and tells you to run OCR first (e.g. `ocrmypdf input.pdf searchable.pdf`).
- **Password-protected / locked PDFs:** Password-protected PDFs cannot be opened without decryption; PDFs with an annotation-restriction flag emit a compatibility warning and save an unlocked annotated copy.
- **Custom/older math fonts & cross-page spans:** If a rare PDF has garbled `ToUnicode` font mappings (or a finding targets a paired code file), `annotate-pdf` automatically falls back to a native **margin sticky-note comment** on the relevant page rather than silently dropping the finding.
- **No Track Changes in PDF:** Unlike Google Docs (`Suggesting mode`), the PDF standard does not support clickable Accept/Reject inline rewrites — suggested rewording appears inside each highlight's popup comment note.




