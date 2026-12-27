"""Direct native PDF highlighting and popup comments via PyMuPDF (fitz).

Preserves the original PDF's exact layout, figures, tables, and equations while layering
standard ISO PDF Highlight annotations (with clickable popup comment notes) readable in
Apple Preview, Adobe Acrobat, Zotero, Paperpile, Chrome, and Firefox.

Known PDF variant compatibility notes:
- Scanned image-only PDFs (no embedded text layer) cannot be highlighted until OCR is run
  (e.g. `ocrmypdf input.pdf searchable.pdf`).
- Encrypted / comment-locked PDFs may block editing or require decryption first.
- Rare older LaTeX PDFs with broken ToUnicode / custom math-font tables can mangle
  individual glyphs; word-sequence fuzzy matching handles ligatures, hyphenated line wraps,
  and two-column layouts, and falls back to a native margin sticky-note comment so no
  finding is silently dropped.
- Unlike Google Docs, PDFs do not support Track Changes ("Accept / Reject" inline edits);
  proposed wording appears inside each highlight's popup comment note.
"""

from __future__ import annotations

import re
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .gdocs import format_finding_comment
from .ingest import infer_document_kind, ingest_bytes, ingest_text
from .models import AuditConfig, AuditResult, Finding
from .web_import import (
    SourceFetchError,
    _fetch_url_bytes,
    clean_pdf_to_markdown,
    is_url,
)

# Soft RGB highlight colors (0..1) chosen for readability over black text in Preview/Acrobat/Zotero
LAYER_RGB: dict[str, tuple[float, float, float]] = {
    "verification": (0.98, 0.72, 0.72),  # soft coral
    "discovery": (0.99, 0.87, 0.56),     # soft amber
    "structural": (0.84, 0.78, 0.99),    # soft lavender
    "aggregation": (0.68, 0.93, 0.89),   # soft teal
}

_LIGATURE_MAP = str.maketrans(
    {
        "\ufb00": "ff",
        "\ufb01": "fi",
        "\ufb02": "fl",
        "\ufb03": "ffi",
        "\ufb04": "ffl",
        "\ufb05": "st",
        "\ufb06": "st",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
        "\u00a0": " ",
        "\u2009": " ",
        "\u202f": " ",
    }
)


class PdfAnnotateError(RuntimeError):
    """Raised when a PDF cannot be opened, parsed, or annotated."""


@dataclass
class _IndexedToken:
    norm: str
    rects: list[tuple[float, float, float, float]]


@dataclass
class PdfAnnotationSummary:
    """Outcome summary of annotating a PDF."""

    output_path: Path
    page_count: int
    highlighted_count: int
    sticky_note_count: int
    total_findings: int
    compatibility_warnings: list[str] = field(default_factory=list)
    per_finding: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "output_path": str(self.output_path),
            "page_count": self.page_count,
            "highlighted_count": self.highlighted_count,
            "sticky_note_count": self.sticky_note_count,
            "total_findings": self.total_findings,
            "compatibility_warnings": list(self.compatibility_warnings),
            "per_finding": list(self.per_finding),
        }


def _require_fitz() -> Any:
    try:
        import pymupdf as fitz  # type: ignore[import-not-found]
        return fitz
    except ImportError:
        pass
    try:
        import fitz  # type: ignore[import-not-found]
        return fitz
    except ImportError as exc:
        raise PdfAnnotateError(
            "Direct PDF highlighting requires PyMuPDF. Install it with: pip install pymupdf"
        ) from exc


def _normalize_token(raw: str) -> str:
    text = unicodedata.normalize("NFKC", raw).translate(_LIGATURE_MAP).lower()
    return re.sub(r"[^a-z0-9]+", "", text)


def _tokenize_quote(quote: str) -> list[str]:
    text = unicodedata.normalize("NFKC", quote).translate(_LIGATURE_MAP)
    # Rejoin hyphenated breaks if present in the quote itself
    text = re.sub(r"(?<=[A-Za-z])-\s+(?=[a-z])", "", text)
    raw_words = re.findall(r"[A-Za-z0-9]+(?:['\-][A-Za-z0-9]+)*", text)
    tokens: list[str] = []
    for w in raw_words:
        # Split hyphenated compound words into pieces so "cross-sectional" matches both joined and split PDF runs
        for piece in re.split(r"[-']", w):
            norm = _normalize_token(piece)
            if norm:
                tokens.append(norm)
    return tokens


def _index_page_words(page: Any) -> list[_IndexedToken]:
    """Build an ordered, de-hyphenated token stream with bounding boxes for a PDF page."""
    # PyMuPDF words tuples: (x0, y0, x1, y1, word, block_no, line_no, word_no)
    # Reading order by (block_no, line_no, word_no) keeps two-column layouts intact!
    words = page.get_text("words", sort=False)
    words.sort(key=lambda w: (w[5], w[6], w[7]))

    indexed: list[_IndexedToken] = []
    i = 0
    n = len(words)
    while i < n:
        x0, y0, x1, y1, raw_w, blk, line_no, _ = words[i]
        rect = (float(x0), float(y0), float(x1), float(y1))
        cleaned = unicodedata.normalize("NFKC", raw_w).translate(_LIGATURE_MAP)

        # Merge line-end hyphenated word split across consecutive lines in the same block
        if (
            cleaned.endswith("-")
            and len(cleaned) >= 2
            and cleaned[-2].isalpha()
            and i + 1 < n
            and words[i + 1][5] == blk
            and words[i + 1][6] != line_no
        ):
            nx0, ny0, nx1, ny1, next_raw, _, _, _ = words[i + 1]
            next_clean = unicodedata.normalize("NFKC", next_raw).translate(_LIGATURE_MAP)
            if next_clean and next_clean[0].islower():
                merged = cleaned[:-1] + next_clean
                next_rect = (float(nx0), float(ny0), float(nx1), float(ny1))
                for piece in re.split(r"[-']", merged):
                    norm = _normalize_token(piece)
                    if norm:
                        indexed.append(_IndexedToken(norm=norm, rects=[rect, next_rect]))
                i += 2
                continue

        for piece in re.split(r"[-']", cleaned):
            norm = _normalize_token(piece)
            if norm:
                indexed.append(_IndexedToken(norm=norm, rects=[rect]))
        i += 1

    return indexed


def _merge_line_rects(rects: list[tuple[float, float, float, float]]) -> list[tuple[float, float, float, float]]:
    """Merge adjacent word bounding boxes on the same visual line into clean highlight strips."""
    if not rects:
        return []
    # Deduplicate and sort by line band (y0) then left-to-right (x0)
    unique = sorted(set(rects), key=lambda r: (round(r[1], 1), round(r[0], 1)))
    merged: list[list[float]] = []
    for x0, y0, x1, y1 in unique:
        if not merged:
            merged.append([x0, y0, x1, y1])
            continue
        prev = merged[-1]
        prev_h = max(4.0, prev[3] - prev[1])
        same_line = abs(y0 - prev[1]) <= prev_h * 0.55 and abs(y1 - prev[3]) <= prev_h * 0.55
        close_horizontally = (x0 - prev[2]) <= prev_h * 1.8 and x0 >= prev[0] - 2.0
        if same_line and close_horizontally:
            prev[0] = min(prev[0], x0)
            prev[1] = min(prev[1], y0)
            prev[2] = max(prev[2], x1)
            prev[3] = max(prev[3], y1)
        else:
            merged.append([x0, y0, x1, y1])
    return [(r[0], r[1], r[2], r[3]) for r in merged]


def _match_quote_in_page_tokens(
    page_tokens: list[_IndexedToken],
    quote_tokens: list[str],
) -> tuple[float, list[tuple[float, float, float, float]]] | None:
    """Return (score, merged_rects) if quote_tokens matches within page_tokens, else None."""
    if not page_tokens or not quote_tokens:
        return None

    m = len(quote_tokens)
    n = len(page_tokens)
    norms = [t.norm for t in page_tokens]

    # Tier 1: Exact contiguous token match (fastest and highest precision)
    if m <= n:
        first = quote_tokens[0]
        for idx in range(n - m + 1):
            if norms[idx] == first and norms[idx : idx + m] == quote_tokens:
                rects = [r for tok in page_tokens[idx : idx + m] for r in tok.rects]
                return 1.0, _merge_line_rects(rects)

    # Tier 2: Prefix exact match when a long quote crosses a page break or trailing punctuation glitch
    if m >= 6:
        prefix_len = min(m, max(5, m // 2))
        prefix = quote_tokens[:prefix_len]
        for idx in range(n - prefix_len + 1):
            if norms[idx] == prefix[0] and norms[idx : idx + prefix_len] == prefix:
                end_idx = min(n, idx + m)
                rects = [r for tok in page_tokens[idx:end_idx] for r in tok.rects]
                return 0.9, _merge_line_rects(rects)

    # Tier 3: Sliding-window fuzzy match (handles occasional garbled math/font glyphs)
    if m >= 4 and n >= 4:
        q_set = set(quote_tokens)
        win_len = min(n, max(4, int(m * 1.15)))
        best_score = 0.0
        best_span: tuple[int, int] | None = None

        # Only scan candidate start indices matching one of the first 3 quote tokens
        anchors = set(quote_tokens[:3])
        for idx in range(n - min(m, n) + 1):
            if norms[idx] not in anchors:
                continue
            end_idx = min(n, idx + win_len)
            window_tokens = norms[idx:end_idx]
            overlap = sum(1 for tok in q_set if tok in window_tokens)
            recall = overlap / max(1, len(q_set))
            if recall > best_score:
                best_score = recall
                best_span = (idx, min(n, idx + m))

        if best_span and best_score >= 0.78:
            s, e = best_span
            rects = [r for tok in page_tokens[s:e] for r in tok.rects]
            return best_score, _merge_line_rects(rects)

    return None


def _diagnose_pdf_compatibility(doc: Any, extracted_pages: list[str]) -> list[str]:
    """Detect common PDF variant quirks and return plain-English compatibility warnings."""
    fitz = _require_fitz()
    warnings: list[str] = []

    full_text = "\n".join(extracted_pages)
    total_chars = len(full_text.strip())
    if len(doc) > 0 and total_chars < 80:
        warnings.append(
            "This PDF appears to be a scanned image without an embedded text layer. "
            "Run OCR first (e.g. `ocrmypdf input.pdf searchable.pdf`) to enable sentence highlighting."
        )

    if total_chars > 0:
        bad_glyphs = sum(1 for ch in full_text if ch == "\ufffd" or ("\ue000" <= ch <= "\uf8ff"))
        if bad_glyphs / total_chars > 0.015:
            warnings.append(
                f"Detected {bad_glyphs} unmapped/custom-font glyphs in the PDF text layer; "
                "affected passages may fall back to margin sticky notes."
            )

    if hasattr(doc, "permissions") and hasattr(fitz, "PDF_PERM_ANNOTATE"):
        if doc.is_encrypted and not (doc.permissions & fitz.PDF_PERM_ANNOTATE):
            warnings.append(
                "Source PDF has an annotation restriction flag; saving an unlocked annotated copy."
            )

    return warnings


def _resolve_pdf_bytes(source: str | Path, timeout_s: int = 30) -> tuple[bytes, str, str]:
    """Load raw PDF bytes from a local path or web PDF URL (including arXiv /abs/ -> /pdf/)."""
    ref = str(source).strip()
    if is_url(ref):
        parsed = urllib.parse.urlparse(ref)
        fetch_url = ref
        if parsed.netloc.lower() in {"arxiv.org", "www.arxiv.org"} and parsed.path.startswith("/abs/"):
            paper_id = parsed.path[len("/abs/") :].strip("/")
            if paper_id:
                fetch_url = f"https://arxiv.org/pdf/{paper_id}.pdf"
        data, ctype, final_url = _fetch_url_bytes(fetch_url, timeout_s=timeout_s)
        if "application/pdf" not in ctype and data[:5] != b"%PDF-":
            raise PdfAnnotateError(
                f"URL '{ref}' did not return a PDF (Content-Type: '{ctype or 'unknown'}'). "
                "Use `import-gdoc` for HTML web articles, or pass a direct PDF link / local .pdf file."
            )
        stem = Path(urllib.parse.urlparse(final_url).path).stem or "paper"
        return data, f"{stem}.pdf", ref

    path = Path(ref)
    if not path.is_file():
        raise PdfAnnotateError(f"PDF file not found: {path}")
    data = path.read_bytes()
    if data[:5] != b"%PDF-":
        raise PdfAnnotateError(f"File '{path}' does not appear to be a valid PDF (missing %PDF- header).")
    return data, path.name, str(path)


def annotate_pdf_bytes(
    pdf_bytes: bytes,
    result: AuditResult,
    output_path: Path,
    *,
    add_summary_note: bool = True,
) -> PdfAnnotationSummary:
    """Apply native PDF highlights + popup comments for every Finding in result and save to output_path."""
    fitz = _require_fitz()
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise PdfAnnotateError(f"Could not open PDF: {exc}") from exc

    try:
        if doc.needs_pass:
            raise PdfAnnotateError(
                "This PDF is password-protected and cannot be opened without a password."
            )

        extracted_pages = [page.get_text("text") or "" for page in doc]
        compat_warnings = _diagnose_pdf_compatibility(doc, extracted_pages)
        page_token_index = [_index_page_words(page) for page in doc]

        highlighted_count = 0
        sticky_note_count = 0
        per_finding: list[dict[str, Any]] = []
        sticky_y_by_page: dict[int, float] = {}

        for finding in result.findings:
            quote = (finding.flagged_span.quote or "").strip()
            quote_tokens = _tokenize_quote(quote)
            comment_text = format_finding_comment(finding)
            rgb = LAYER_RGB.get(finding.layer, LAYER_RGB["verification"])

            best_page_idx: int | None = None
            best_score = 0.0
            best_rects: list[tuple[float, float, float, float]] = []

            if quote_tokens:
                for p_idx, p_tokens in enumerate(page_token_index):
                    matched = _match_quote_in_page_tokens(p_tokens, quote_tokens)
                    if matched and matched[0] > best_score:
                        best_score = matched[0]
                        best_page_idx = p_idx
                        best_rects = matched[1]
                        if best_score >= 1.0:
                            break

            if best_page_idx is not None and best_rects:
                page = doc[best_page_idx]
                fitz_rects = [fitz.Rect(*r) for r in best_rects]
                annot = page.add_highlight_annot(fitz_rects)
                annot.set_colors(stroke=rgb)
                annot.set_info(
                    title=f"Reasoning Helper · {finding.failure_mode_id}",
                    subject=f"{finding.layer.title()} ({finding.severity.upper()})",
                    content=comment_text,
                )
                annot.update()
                highlighted_count += 1
                per_finding.append(
                    {
                        "finding_id": finding.id,
                        "failure_mode_id": finding.failure_mode_id,
                        "mode": "highlight",
                        "page": best_page_idx + 1,
                        "match_score": round(best_score, 3),
                    }
                )
            else:
                # Fallback: attach a native sticky note on the matched section's page (or page 1)
                target_page_idx = 0
                sec_name = (finding.flagged_span.section or "").strip().lower()
                if sec_name and len(sec_name) >= 4:
                    for p_idx, p_txt in enumerate(extracted_pages):
                        if sec_name in p_txt.lower():
                            target_page_idx = p_idx
                            break

                page = doc[target_page_idx]
                y_offset = sticky_y_by_page.get(target_page_idx, 36.0)
                sticky_y_by_page[target_page_idx] = y_offset + 28.0
                point = fitz.Point(max(24.0, page.rect.width - 36.0), min(y_offset, page.rect.height - 36.0))
                note_body = comment_text
                if quote:
                    note_body = f'Target passage: "{quote[:160]}"\n\n{comment_text}'
                annot = page.add_text_annot(point, note_body, icon="Comment")
                annot.set_colors(stroke=rgb)
                annot.set_info(
                    title=f"Reasoning Helper · {finding.failure_mode_id}",
                    subject=f"{finding.layer.title()} ({finding.severity.upper()})",
                    content=note_body,
                )
                annot.update()
                sticky_note_count += 1
                per_finding.append(
                    {
                        "finding_id": finding.id,
                        "failure_mode_id": finding.failure_mode_id,
                        "mode": "sticky_note",
                        "page": target_page_idx + 1,
                        "match_score": 0.0,
                    }
                )

        if add_summary_note and len(doc) > 0:
            page0 = doc[0]
            summary_lines = [
                f"Reasoning Helper Audit Summary ({result.metrics.provider} / {result.metrics.model})",
                f"Findings: {len(result.findings)} ({highlighted_count} inline highlight(s), {sticky_note_count} margin sticky note(s))",
                "",
                result.summary,
            ]
            if compat_warnings:
                summary_lines.append("")
                summary_lines.append("PDF compatibility notes:")
                for w in compat_warnings:
                    summary_lines.append(f"- {w}")
            summary_annot = page0.add_text_annot(fitz.Point(24.0, 24.0), "\n".join(summary_lines), icon="Note")
            summary_annot.set_info(
                title="Reasoning Helper · Audit Summary",
                subject="Audit Summary",
                content="\n".join(summary_lines),
            )
            summary_annot.update()

        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_path), garbage=3, deflate=True)
        page_count = len(doc)
    finally:
        doc.close()

    return PdfAnnotationSummary(
        output_path=output_path,
        page_count=page_count,
        highlighted_count=highlighted_count,
        sticky_note_count=sticky_note_count,
        total_findings=len(result.findings),
        compatibility_warnings=compat_warnings,
        per_finding=per_finding,
    )


def audit_and_annotate_pdf(
    source: str | Path,
    *,
    output_path: Path | None = None,
    extra_files: list[str | Path] | None = None,
    config: AuditConfig | None = None,
    api_key: str | None = None,
    add_summary_note: bool = True,
) -> dict[str, Any]:
    """End-to-end filter: local/web PDF -> reasoning audit -> natively highlighted & commented PDF."""
    from .engine import ReasoningChecker

    fitz = _require_fitz()
    try:
        pdf_bytes, filename, source_ref = _resolve_pdf_bytes(source)
    except SourceFetchError as exc:
        raise PdfAnnotateError(str(exc)) from exc

    # Extract text with PyMuPDF for high layout fidelity before reflowing into clean sectioned Markdown
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise PdfAnnotateError(f"Could not open PDF '{filename}': {exc}") from exc

    try:
        if doc.needs_pass:
            raise PdfAnnotateError(
                f"PDF '{filename}' is password-protected and cannot be audited without a password."
            )
        page_texts = [page.get_text("text") or "" for page in doc]
        compat_warnings = _diagnose_pdf_compatibility(doc, page_texts)
    finally:
        doc.close()

    raw_text = "\n\n".join(page_texts).strip()
    if not raw_text:
        raise PdfAnnotateError(
            f"PDF '{filename}' contains no extractable text (likely a scanned image-only PDF). "
            "Run OCR first (e.g. `ocrmypdf input.pdf searchable.pdf`) and retry."
        )

    fallback_title = Path(filename).stem.replace("_", " ").replace("-", " ").strip() or "PDF Document"
    title, clean_md = clean_pdf_to_markdown(raw_text, fallback_title=fallback_title)

    if not extra_files:
        bundle = ingest_text(clean_md, title=title, filename=f"{title}.md")
        bundle.warnings.extend(compat_warnings)
    else:
        parts = [f"=== FILE: {filename} ===\n{clean_md}"]
        source_names = [filename]
        warnings = list(compat_warnings)
        for fpath in extra_files:
            p = Path(fpath)
            sub = ingest_bytes(p.read_bytes(), p.name, document_kind="auto")
            source_names.append(p.name)
            warnings.extend(sub.warnings)
            parts.append(f"=== FILE: {p.name} ===\n{sub.text}")
        combined = "\n\n".join(parts)
        inferred = infer_document_kind(combined, source_names, requested="auto")
        bundle = ingest_text(combined, title=f"{title} + {len(extra_files)} file(s)", document_kind=inferred)
        bundle.source_files = source_names
        bundle.warnings.extend(warnings)

    cfg = config if isinstance(config, AuditConfig) else AuditConfig(provider="gemini", fast_mode=True)
    result = ReasoningChecker().audit(bundle, config=cfg, api_key=api_key)

    if output_path is None:
        if not is_url(source_ref):
            p = Path(source_ref)
            out_path = p.with_name(f"{p.stem}_audited.pdf")
        else:
            out_path = Path(f"{Path(filename).stem}_audited.pdf")
    else:
        out_path = Path(output_path)

    ann_summary = annotate_pdf_bytes(
        pdf_bytes,
        result,
        out_path,
        add_summary_note=add_summary_note,
    )

    return {
        "title": title,
        "source_ref": source_ref,
        "output_path": str(ann_summary.output_path),
        "annotation_summary": ann_summary.to_dict(),
        "result": result,
    }
