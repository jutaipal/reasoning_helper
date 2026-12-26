"""Unit tests for the Google Docs connector and comment posting logic."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from reasoning_checker.engine import check_text
from reasoning_checker.gdocs import (
    extract_doc_id,
    format_finding_comment,
    post_findings_as_comments,
    read_google_doc,
)


def test_extract_doc_id_from_urls_and_raw_ids() -> None:
    url = "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz/edit?tab=t.0"
    assert extract_doc_id(url) == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
    assert extract_doc_id("1AbCdEfGhIjKlMnOpQrStUvWxYz") == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
    with pytest.raises(ValueError):
        extract_doc_id("not-a-valid-doc")


def test_read_google_doc_with_paired_code(tmp_path: Path) -> None:
    code_file = tmp_path / "train.py"
    code_file.write_text("X = StandardScaler().fit_transform(X)\ntrain_test_split(X, y)\n", encoding="utf-8")

    def fake_run(args: list[str], timeout_s: int = 60) -> str:
        if args[:2] == ["readonly", "info"]:
            return json.dumps({"title": "Lab Draft"})
        if args[:2] == ["readonly", "read"]:
            return "# Results\nOur classifier achieved 0.95 AUROC."
        raise AssertionError(f"Unexpected gdocs call: {args}")

    with patch("reasoning_checker.gdocs._run_gdocs", side_effect=fake_run):
        doc_id, bundle = read_google_doc(
            "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz/edit",
            extra_files=[code_file],
        )

    assert doc_id == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
    assert bundle.document_kind == "code_and_text"
    assert "Lab Draft (Google Doc)" in bundle.text
    assert "StandardScaler().fit_transform(X)" in bundle.text


def test_post_findings_as_comments_is_idempotent() -> None:
    doc_text = (
        "# Study\n## Methods\nWe ran an observational cohort study of 200 adults.\n"
        "## Discussion\nOur cohort proves that exposure X causes outcome Y.\n"
    )
    result = check_text(doc_text)
    assert len(result.findings) == 1
    comment_body = format_finding_comment(result.findings[0])
    assert "[Reasoning Helper · F15" in comment_body

    posted_calls: list[list[str]] = []
    existing_comments: list[dict] = []

    def fake_run(args: list[str], timeout_s: int = 60) -> str:
        if args[:2] == ["readonly", "list-comments"]:
            return json.dumps(existing_comments)
        if args[:2] == ["mutate", "add-comment"]:
            posted_calls.append(args)
            existing_comments.append({"content": args[3], "resolved": False})
            return "{}"
        raise AssertionError(f"Unexpected call: {args}")

    with patch("reasoning_checker.gdocs._run_gdocs", side_effect=fake_run):
        s1 = post_findings_as_comments("1AbCdEfGhIjKlMnOpQrStUvWxYz", result)
        s2 = post_findings_as_comments("1AbCdEfGhIjKlMnOpQrStUvWxYz", result)

    assert s1["posted_count"] == 1
    assert s1["skipped_duplicates"] == 0
    assert "--quote" in posted_calls[0]
    assert s2["posted_count"] == 0
    assert s2["skipped_duplicates"] == 1
