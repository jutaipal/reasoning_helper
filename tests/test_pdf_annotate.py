"""End-to-end tests for native PDF highlighting & popup comments via PyMuPDF."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from reasoning_checker.cli import main
from reasoning_checker.models import AuditConfig
from reasoning_checker.pdf_annotate import (
    PdfAnnotateError,
    audit_and_annotate_pdf,
)


def _require_pymupdf():
    return pytest.importorskip("pymupdf")


def _build_two_column_pdf(path: Path) -> None:
    """Create a realistic 2-column synthetic scientific PDF with line wraps and hyphenation."""
    pymupdf = _require_pymupdf()
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)  # A4

    # Title across top
    page.insert_textbox(
        pymupdf.Rect(50, 40, 545, 85),
        "Synthetic Two-Column Biomarker Study",
        fontsize=16,
    )

    # Left column: Abstract + Methods (with wrapped lines and hyphenated word)
    left_text = (
        "Abstract\n\n"
        "Here we show that irregular sleep directly causes ele-\n"
        "vated insulin resistance in adults aged 24 to 68.\n\n"
        "Methods\n\n"
        "We conducted an observational cohort study of 420\n"
        "community-dwelling adults measured at a single\n"
        "clinic visit.\n\n"
        "We tested 85 serum metabolites between cases and\n"
        "controls using two-sided t-tests."
    )
    page.insert_textbox(pymupdf.Rect(50, 100, 285, 760), left_text, fontsize=10.5)

    # Right column: Results + Discussion
    right_text = (
        "Results\n\n"
        "In a small pilot subset of 14 adults, serum IL-6\n"
        "was not statistically significant (p = 0.24).\n"
        "Four metabolites reached p < 0.05 and were\n"
        "declared significant biomarkers.\n\n"
        "Discussion\n\n"
        "Because the IL-6 difference was non-significant\n"
        "(p = 0.24), this demonstrates there is no effect\n"
        "of sleep timing on systemic inflammation."
    )
    page.insert_textbox(pymupdf.Rect(310, 100, 545, 760), right_text, fontsize=10.5)

    doc.save(str(path))
    doc.close()


def test_annotate_two_column_pdf_creates_native_highlights_and_comments(tmp_path: Path) -> None:
    pymupdf = _require_pymupdf()
    in_pdf = tmp_path / "synthetic_paper.pdf"
    out_pdf = tmp_path / "synthetic_paper_audited.pdf"
    _build_two_column_pdf(in_pdf)

    outcome = audit_and_annotate_pdf(
        in_pdf,
        output_path=out_pdf,
        config=AuditConfig(provider="heuristic"),
    )
    assert out_pdf.is_file()
    ann = outcome["annotation_summary"]
    assert ann["total_findings"] >= 2
    assert ann["highlighted_count"] >= 2
    assert ann["sticky_note_count"] == 0

    # Reopen the saved PDF and inspect native ISO PDF annotations directly
    annotated = pymupdf.open(str(out_pdf))
    try:
        page0 = annotated[0]
        annots = list(page0.annots() or [])
        highlights = [a for a in annots if a.type[1] == "Highlight"]
        notes = [a for a in annots if a.type[1] == "Text"]

        assert len(highlights) == ann["highlighted_count"]
        assert len(notes) == 1  # Page 1 Audit Summary note
        assert "Reasoning Helper · Audit Summary" in (notes[0].info.get("title") or "")

        titles = [a.info.get("title") or "" for a in highlights]
        contents = [a.info.get("content") or "" for a in highlights]
        assert any("Reasoning Helper · F" in t for t in titles)
        assert any("[Reasoning Helper · F" in c for c in contents)
    finally:
        annotated.close()


def test_annotate_pdf_paired_code_falls_back_to_sticky_note_and_cli_works(tmp_path: Path) -> None:
    pymupdf = _require_pymupdf()
    in_pdf = tmp_path / "ml_paper.pdf"
    code_py = tmp_path / "train.py"

    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.insert_textbox(
        pymupdf.Rect(50, 50, 545, 400),
        "ML Biomarker Study\n\nResults\nOur classifier achieved 0.96 AUROC on held-out test data.\n",
        fontsize=11,
    )
    doc.save(str(in_pdf))
    doc.close()

    code_py.write_text(
        "from sklearn.preprocessing import StandardScaler\n"
        "from sklearn.model_selection import train_test_split\n"
        "X = StandardScaler().fit_transform(X)\n"
        "X_tr, X_te, y_tr, y_te = train_test_split(X, y)\n",
        encoding="utf-8",
    )

    out_pdf = tmp_path / "ml_paper_out.pdf"
    runner = CliRunner()
    res = runner.invoke(
        main,
        ["annotate-pdf", str(in_pdf), str(code_py), "--provider", "heuristic", "-o", str(out_pdf)],
    )
    assert res.exit_code == 0, res.output
    assert "[ANNOTATED PDF]" in res.output
    assert out_pdf.is_file()

    # Finding anchored inside train.py (not in PDF text) must fall back to a margin sticky note, never crash
    annotated = pymupdf.open(str(out_pdf))
    try:
        page0 = annotated[0]
        annots = list(page0.annots() or [])
        text_notes = [a for a in annots if a.type[1] == "Text"]
        assert any("F17" in (a.info.get("title") or "") for a in text_notes)
    finally:
        annotated.close()


def test_annotate_pdf_detects_scanned_image_only_pdf(tmp_path: Path) -> None:
    pymupdf = _require_pymupdf()
    scanned_pdf = tmp_path / "scanned_empty.pdf"
    doc = pymupdf.open()
    doc.new_page(width=595, height=842)  # Blank page (no text layer)
    doc.save(str(scanned_pdf))
    doc.close()

    with pytest.raises(PdfAnnotateError, match="scanned image-only PDF"):
        audit_and_annotate_pdf(scanned_pdf, config=AuditConfig(provider="heuristic"))
