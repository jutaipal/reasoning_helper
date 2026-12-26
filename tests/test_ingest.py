"""Tests for multi-format document ingestion, span anchoring, and long-context chunking."""

from __future__ import annotations

import json
from pathlib import Path

from reasoning_checker.ingest import (
    anchor_span,
    chunk_document,
    ingest_bytes,
    ingest_files,
    ingest_text,
)


def test_latex_ingestion_and_sections() -> None:
    tex = r"""
\documentclass{article}
\begin{document}
\begin{abstract}
We show that \textbf{Factor X} causes phenotype Y.
\end{abstract}
\section{Methods}
% comment line ignored
We ran an observational study.
\section{Results}
Correlation was $r = 0.42$.
\end{document}
"""
    bundle = ingest_text(tex, title="tex_paper", filename="paper.tex")
    titles = [s.title for s in bundle.sections]
    assert "Abstract" in titles
    assert "Methods" in titles
    assert "Results" in titles
    assert "comment line ignored" not in bundle.text
    assert "Factor X causes phenotype Y" in bundle.text


def test_ipynb_ingestion() -> None:
    nb = {
        "metadata": {"kernelspec": {"language": "python"}},
        "cells": [
            {"cell_type": "markdown", "source": ["# Analysis\n", "We achieved 0.95 AUROC."]},
            {
                "cell_type": "code",
                "source": ["X = StandardScaler().fit_transform(X)\n", "train_test_split(X, y)\n"],
                "outputs": [{"text": ["AUROC: 0.95"]}],
            },
        ],
    }
    bundle = ingest_bytes(json.dumps(nb).encode("utf-8"), "experiment.ipynb")
    assert bundle.document_kind == "code_and_text"
    assert "StandardScaler().fit_transform(X)" in bundle.text
    assert "AUROC: 0.95" in bundle.text


def test_multi_file_paper_plus_code_bundle(tmp_path: Path) -> None:
    paper = tmp_path / "manuscript.md"
    code = tmp_path / "train.py"
    paper.write_text("# Results\nOur model achieved 0.94 AUROC across patients (patient_id).", encoding="utf-8")
    code.write_text("X = StandardScaler().fit_transform(X)\ntrain_test_split(X, y)\n", encoding="utf-8")

    bundle = ingest_files([paper, code])
    assert bundle.document_kind == "code_and_text"
    assert len(bundle.source_files) == 2
    assert "=== FILE: manuscript.md ===" in bundle.text
    assert "=== FILE: train.py ===" in bundle.text


def test_simple_pdf_fallback_extraction() -> None:
    minimal_pdf = b"%PDF-1.4\n1 0 obj <<>> stream\nBT (Hello scientific reasoning world) Tj ET\nendstream\n%%EOF"
    bundle = ingest_bytes(minimal_pdf, "mini.pdf")
    assert "Hello scientific reasoning world" in bundle.text


def test_span_anchoring_exact_and_whitespace_flexible() -> None:
    text = "# Abstract\nLine one.\n\n# Discussion\nThis proves\nno effect exists in the cohort."
    bundle = ingest_text(text)

    exact = anchor_span(bundle, "Line one.", hint_section="Abstract")
    assert exact.start_char >= 0
    assert exact.section == "Abstract"
    assert exact.line_start == 2

    flex = anchor_span(bundle, "This proves no effect exists")
    assert flex.start_char >= 0
    assert flex.section == "Discussion"


def test_long_document_chunking() -> None:
    long_text = "\n\n".join(f"## Section {i}\n" + ("word " * 500) for i in range(20))
    bundle = ingest_text(long_text)
    chunks = chunk_document(bundle, max_tokens_per_chunk=4000, overlap_chars=400)
    assert len(chunks) >= 3
    assert chunks[0][0] == 0
    assert chunks[-1][1] == len(bundle.text)


def test_span_anchoring_unicode_and_ellipsis_fallback() -> None:
    text = "# Results\nWe evaluated 20–30 samples\u2009with “exact” precision and found no significant shift across cohorts."
    bundle = ingest_text(text)

    # ASCII hyphen + straight quotes + regular space should still match Unicode en-dash/thin-space/curly quotes
    sp1 = anchor_span(bundle, '20-30 samples with "exact" precision')
    assert sp1.start_char >= 0

    # Ellipsis-shortened LLM quote should anchor onto the longest verbatim segment
    sp2 = anchor_span(bundle, "We evaluated 20-30 samples ... found no significant shift across cohorts.")
    assert sp2.start_char >= 0
