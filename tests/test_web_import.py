"""Unit tests for the PDF / web full-text -> audited Google Doc filter pipeline."""

from __future__ import annotations

import http.server
import io
import json
import threading
import zipfile
from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from reasoning_checker.cli import main
from reasoning_checker.gdocs import import_and_audit_to_gdoc
from reasoning_checker.models import AuditConfig
from reasoning_checker.web_import import (
    SourceFetchError,
    clean_pdf_to_markdown,
    html_to_clean_markdown,
    load_source,
)


def _make_minimal_pdf(lines: list[str]) -> bytes:
    """Create a valid minimal uncompressed single-page synthetic PDF for offline testing."""
    ops = ["BT", "/F1 12 Tf", "72 720 Td"]
    for idx, line in enumerate(lines):
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        if idx > 0:
            ops.append("0 -16 Td")
        ops.append(f"({escaped}) Tj")
    ops.append("ET")
    stream = "\n".join(ops).encode("latin-1")
    return (
        b"%PDF-1.4\n1 0 obj << /Length "
        + str(len(stream)).encode("ascii")
        + b" >>\nstream\n"
        + stream
        + b"\nendstream\nendobj\n%%EOF\n"
    )


def _make_minimal_docx(paragraphs: list[tuple[str | None, str]]) -> bytes:
    """Create a minimal synthetic .docx archive in memory."""
    body_xml = []
    for style, text in paragraphs:
        ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        body_xml.append(f"<w:p>{ppr}<w:r><w:t>{text}</w:t></w:r></w:p>")
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(body_xml)}</w:body></w:document>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("word/document.xml", doc_xml.encode("utf-8"))
    return buf.getvalue()


def test_html_to_clean_markdown_extracts_article_and_strips_chrome() -> None:
    sample_html = """<!doctype html>
<html>
<head>
  <title>Ignored Site Title - PMC</title>
  <meta name="citation_title" content="Synthetic Sleep Cohort Study" />
  <style>.nav { display: none; }</style>
</head>
<body>
  <nav><a href="/">Home</a><a href="/login">Sign in</a></nav>
  <article>
    <h1>Synthetic Sleep Cohort Study</h1>
    <h2>Abstract</h2>
    <p>Irregular sleep directly causes elevated fasting insulin in adults.</p>
    <h2>Methods</h2>
    <p>We conducted a cross-sectional observational study of 300 adults with no intervention.</p>
    <table>
      <tr><th>Group</th><th>N</th></tr>
      <tr><td>Regular</td><td>150</td></tr>
      <tr><td>Irregular</td><td>150</td></tr>
    </table>
  </article>
  <footer>Copyright Example Publisher</footer>
  <script>console.log("tracking");</script>
</body>
</html>"""

    title, md = html_to_clean_markdown(sample_html)
    assert title == "Synthetic Sleep Cohort Study"
    assert "# Synthetic Sleep Cohort Study" in md
    assert "## Abstract" in md
    assert "## Methods" in md
    assert "| Group | N |" in md
    assert "Sign in" not in md
    assert "tracking" not in md
    assert "Copyright Example Publisher" not in md


def test_clean_pdf_to_markdown_reflows_and_promotes_headings() -> None:
    raw = (
        "Synthetic Biomarker Study\n\n"
        "ABSTRACT\n"
        "Irregular sleep directly causes ele-\nvated fasting insulin.\n\n"
        "Page 1 of 4\n\n"
        "Methods\n"
        "We ran an observational cohort of 200 adults.\n"
        "No randomization was performed.\n\n"
        "2\n\n"
        "Discussion\n"
        "These results prove no effect on inflammation (p = 0.24).\n"
    )
    title, md = clean_pdf_to_markdown(raw)
    assert title == "Synthetic Biomarker Study"
    assert "# Synthetic Biomarker Study" in md
    assert "## Abstract" in md
    assert "## Methods" in md
    assert "elevated fasting insulin." in md
    assert "Page 1 of 4" not in md
    assert "\n2\n" not in md


def test_load_source_docx_and_pdf_files(tmp_path: Path) -> None:
    docx_path = tmp_path / "draft.docx"
    docx_path.write_bytes(
        _make_minimal_docx(
            [
                ("Title", "Synthetic Cohort Draft"),
                ("Heading2", "Methods"),
                (None, "We conducted an observational cohort study of 180 adults."),
                ("Heading2", "Discussion"),
                (None, "Our findings prove that exposure X causes outcome Y."),
            ]
        )
    )
    loaded_docx = load_source(docx_path)
    assert loaded_docx.source_type == "docx"
    assert loaded_docx.title == "Synthetic Cohort Draft"
    assert "## Methods" in loaded_docx.markdown

    pdf_path = tmp_path / "draft.pdf"
    pdf_path.write_bytes(
        _make_minimal_pdf(
            [
                "Synthetic PDF Draft",
                "Methods",
                "We conducted an observational cohort study of 180 adults.",
                "Discussion",
                "Our cohort proves that exposure X causes outcome Y.",
            ]
        )
    )
    loaded_pdf = load_source(pdf_path)
    assert loaded_pdf.source_type == "pdf"
    assert "## Methods" in loaded_pdf.markdown
    assert "exposure X causes outcome Y" in loaded_pdf.markdown


def test_import_and_audit_to_gdoc_from_local_web_server_and_cli() -> None:
    html_body = (
        "<html><head><meta name='citation_title' content='Synthetic Web Manuscript'/></head>"
        "<body><article>"
        "<h1>Synthetic Web Manuscript</h1>"
        "<h2>Methods</h2><p>We ran an observational cohort study of 250 clinic adults with no intervention.</p>"
        "<h2>Discussion</h2><p>Our findings prove that factor X directly causes outcome Y.</p>"
        "</article></body></html>"
    ).encode("utf-8")

    bot_body = b"<html><head><title>Just a moment...</title></head><body>Enable JavaScript and cookies to continue</body></html>"

    class _Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/paper":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html_body)
            elif self.path == "/blocked":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(bot_body)
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        # 1. Anti-bot page should raise a clean SourceFetchError (no bypass attempted)
        with pytest.raises(SourceFetchError, match="anti-bot or CAPTCHA"):
            load_source(f"http://127.0.0.1:{port}/blocked")

        # 2. Full filter: web URL -> clean Markdown -> heuristic audit -> mocked Google Doc + anchored comments
        gdocs_calls: list[list[str]] = []

        def fake_gdocs(args: list[str], timeout_s: int = 60) -> str:
            gdocs_calls.append(args)
            if args[:2] == ["mutate", "import-md"]:
                return json.dumps(
                    {
                        "documentId": "1AbCdEfGhIjKlMnOpQrStUvWxYz",
                        "title": "Synthetic Web Manuscript",
                        "link": "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz/edit",
                    }
                )
            if args[:2] == ["readonly", "list-comments"]:
                return "[]"
            if args[:2] == ["mutate", "add-comment"]:
                return "{}"
            raise AssertionError(f"Unexpected gdocs call: {args}")

        with patch("reasoning_checker.gdocs._run_gdocs", side_effect=fake_gdocs):
            outcome = import_and_audit_to_gdoc(
                f"http://127.0.0.1:{port}/paper",
                config=AuditConfig(provider="heuristic"),
            )

        assert outcome["doc_id"] == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
        assert outcome["link"] == "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz/edit"
        assert len(outcome["result"].findings) >= 1
        assert outcome["comment_summary"]["posted_count"] >= 1
        assert any(call[:2] == ["mutate", "import-md"] for call in gdocs_calls)
        assert any(call[:2] == ["mutate", "add-comment"] and "--quote" in call for call in gdocs_calls)

        # 3. CLI `import-gdoc --dry-run` smoke test
        runner = CliRunner()
        cli_res = runner.invoke(
            main,
            ["import-gdoc", f"http://127.0.0.1:{port}/paper", "--provider", "heuristic", "--dry-run"],
        )
        assert cli_res.exit_code == 0, cli_res.output
        assert "Synthetic Web Manuscript" in cli_res.output
        assert "[DRY RUN]" in cli_res.output
    finally:
        server.shutdown()
        server.server_close()
