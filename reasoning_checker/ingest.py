"""Multi-format document ingestion, section indexing, span anchoring, and long-context chunking.

Supports Markdown, plain text, LaTeX, PDF, Jupyter notebooks (.ipynb), and paired code+text bundles.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import zlib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from .models import DocumentKind, TextSpan

_CODE_EXTS = {".py", ".r", ".jl", ".sh", ".js", ".ts", ".sql", ".stan", ".lean"}
_MD_HEADER_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
_TEX_SECTION_RE = re.compile(r"^\\(part|chapter|section|subsection|subsubsection)\*?\{(.+?)\}")
_PLAIN_SECTION_RE = re.compile(
    r"^(Abstract|Introduction|Background|Methods|Materials and Methods|Experimental Design|"
    r"Results|Discussion|Conclusion|Conclusions|Limitations|Supplementary|Appendix|Code|Analysis)\s*:?$",
    re.IGNORECASE,
)


class DocumentSection(BaseModel):
    """A logical section or code block inside an ingested document."""

    title: str
    start_char: int
    end_char: int
    line_start: int
    line_end: int
    kind: Literal["prose", "code", "mixed"] = "prose"
    source_file: str | None = None


class DocumentBundle(BaseModel):
    """Normalized representation of one or more input files ready for long-context auditing."""

    title: str
    text: str
    source_files: list[str] = Field(default_factory=list)
    document_kind: DocumentKind = "manuscript"
    sections: list[DocumentSection] = Field(default_factory=list)
    estimated_tokens: int = 0
    warnings: list[str] = Field(default_factory=list)

    def section_for_offset(self, char_offset: int) -> str | None:
        """Return the section title containing `char_offset`, if any."""
        if char_offset < 0:
            return None
        for sec in self.sections:
            if sec.start_char <= char_offset < sec.end_char:
                return sec.title
        return self.sections[-1].title if self.sections else None

    def line_numbers_for_span(self, start_char: int, end_char: int) -> tuple[int, int]:
        """Return 1-indexed (line_start, line_end) for a character span."""
        if start_char < 0 or end_char < start_char:
            return (1, 1)
        line_start = self.text.count("\n", 0, start_char) + 1
        line_end = self.text.count("\n", 0, max(start_char, end_char - 1)) + 1
        return (line_start, line_end)


def estimate_tokens(text: str) -> int:
    """Fast, conservative token count estimate (~3.6 chars per token for scientific text/code)."""
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 3.6))


def _normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _extract_latex_text(raw: str) -> str:
    """Convert LaTeX to clean readable Markdown-like prose while preserving sections and math."""
    text = _normalize_newlines(raw)
    # Strip comments (unescaped %)
    text = re.sub(r"(?<!\\)%.*$", "", text, flags=re.MULTILINE)
    # Drop preamble before \begin{document} if present
    begin_doc = text.find(r"\begin{document}")
    if begin_doc != -1:
        text = text[begin_doc + len(r"\begin{document}") :]
    end_doc = text.find(r"\end{document}")
    if end_doc != -1:
        text = text[:end_doc]

    # Convert section headers to markdown headers
    def _sec_repl(m: re.Match[str]) -> str:
        cmd, title = m.group(1), m.group(2).strip()
        level = {"part": 1, "chapter": 1, "section": 2, "subsection": 3, "subsubsection": 4}.get(cmd, 2)
        return f"\n{'#' * level} {title}\n"

    text = re.sub(r"\\(part|chapter|section|subsection|subsubsection)\*?\{([^{}]+)\}", _sec_repl, text)
    text = re.sub(r"\\begin\{abstract\}", "\n## Abstract\n", text)
    text = re.sub(r"\\end\{abstract\}", "\n", text)
    text = re.sub(r"\\caption\{([^{}]+)\}", r"\nCaption: \1\n", text)
    # Unwrap simple inline formatting commands
    for cmd in ("textbf", "textit", "emph", "texttt", "underline", "textrm"):
        text = re.sub(rf"\\{cmd}\{{([^{{}}]*)\}}", r"\1", text)
    # Clean common spacing/label commands
    text = re.sub(r"\\(label|ref|eqref|cite|citep|citet)\*?\{([^{}]*)\}", r"[\1:\2]", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_ipynb_text(raw: str, filename: str) -> str:
    """Convert a Jupyter notebook JSON payload into interleaved Markdown and Code sections."""
    nb = json.loads(raw)
    cells = nb.get("cells", [])
    parts: list[str] = [f"# Notebook: {filename}\n"]
    lang = nb.get("metadata", {}).get("kernelspec", {}).get("language", "python")
    for idx, cell in enumerate(cells, start=1):
        cell_type = cell.get("cell_type", "raw")
        src = "".join(cell.get("source", [])) if isinstance(cell.get("source"), list) else str(cell.get("source", ""))
        src = src.strip()
        if not src:
            continue
        if cell_type == "markdown":
            parts.append(f"## Cell {idx} (Markdown)\n{src}")
        elif cell_type == "code":
            parts.append(f"## Cell {idx} (Code - {lang})\n```{lang}\n{src}\n```")
            # Include short text outputs if present
            outputs = cell.get("outputs", [])
            out_lines: list[str] = []
            for out in outputs[:3]:
                if "text" in out:
                    t = "".join(out["text"]) if isinstance(out["text"], list) else str(out["text"])
                    out_lines.append(t.strip()[:400])
                elif "data" in out and "text/plain" in out["data"]:
                    d = out["data"]["text/plain"]
                    t = "".join(d) if isinstance(d, list) else str(d)
                    out_lines.append(t.strip()[:400])
            if out_lines:
                parts.append("Output:\n" + "\n".join(out_lines))
        else:
            parts.append(f"## Cell {idx} ({cell_type})\n{src}")
    return "\n\n".join(parts)


def _extract_pdf_bytes_fallback(data: bytes) -> str:
    """Best-effort pure-Python text extractor for simple/FlateDecode PDFs when pypdf is absent."""
    chunks: list[str] = []
    # Collect Flate-decoded or uncompressed streams (without duplicating raw file bytes)
    raw_streams: list[bytes] = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, flags=re.DOTALL):
        stream_bytes = m.group(1)
        try:
            raw_streams.append(zlib.decompress(stream_bytes))
        except zlib.error:
            raw_streams.append(stream_bytes)
    if not raw_streams:
        raw_streams = [data]

    def _decode_pdf_str(raw: bytes) -> str:
        s_clean = raw.replace(rb"\(", b"(").replace(rb"\)", b")").replace(rb"\\", b"\\")
        return s_clean.decode("latin-1", errors="ignore")

    for stream in raw_streams:
        for bt in re.finditer(rb"BT(.*?)ET", stream, flags=re.DOTALL):
            block = bt.group(1)
            # Split into visual lines on PDF text-positioning operators (Td, TD, Tm, T*)
            segments = re.split(rb"\b(?:T\*|Td|TD|Tm)\b", block)
            for seg in segments:
                strings = re.findall(rb"\(([^()\\]*(?:\\.[^()\\]*)*)\)", seg)
                if strings:
                    line = "".join(_decode_pdf_str(s) for s in strings).strip()
                    if line:
                        chunks.append(line)
    return "\n".join(chunks).strip()


def extract_pdf_bytes(data: bytes, filename: str = "document.pdf") -> tuple[str, list[str]]:
    """Extract text from PDF bytes using pypdf, PyMuPDF, pdftotext, or pure-Python fallback."""
    warnings: list[str] = []

    try:
        import io
        from pypdf import PdfReader  # type: ignore[import-not-found]

        reader = PdfReader(io.BytesIO(data))
        pages = [f"## Page {idx}\n{(page.extract_text() or '').strip()}" for idx, page in enumerate(reader.pages, start=1) if (page.extract_text() or "").strip()]
        if pages:
            return "\n\n".join(pages).strip(), warnings
    except Exception:
        pass

    try:
        try:
            import pymupdf as fitz  # type: ignore[import-not-found]
        except ImportError:
            import fitz  # type: ignore[import-not-found]

        doc = fitz.open(stream=data, filetype="pdf")
        try:
            pages = [f"## Page {idx}\n{page.get_text('text').strip()}" for idx, page in enumerate(doc, start=1) if page.get_text("text").strip()]
        finally:
            doc.close()
        if pages:
            return "\n\n".join(pages).strip(), warnings
    except Exception:
        pass

    if shutil.which("pdftotext"):
        proc = subprocess.run(
            ["pdftotext", "-", "-"],
            input=data,
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.decode("utf-8", errors="replace").strip(), warnings

    # Pure-Python fallback
    text = _extract_pdf_bytes_fallback(data)
    if text:
        warnings.append(
            f"Extracted '{filename}' with built-in fallback PDF parser. "
            "Install `pypdf` (`pip install pypdf`) for full layout and font-encoding fidelity."
        )
        return text, warnings

    raise RuntimeError(
        f"Unable to extract text from PDF '{filename}'. Install `pypdf` (`pip install pypdf`) "
        "or `poppler-utils` (`pdftotext`) for full PDF support."
    )


def infer_document_kind(text: str, source_files: list[str], requested: DocumentKind = "auto") -> DocumentKind:
    """Infer whether the bundle is a manuscript, proposal, code+text bundle, or short argument."""
    if requested != "auto":
        return requested
    exts = {Path(f).suffix.lower() for f in source_files}
    has_code_file = bool(exts & (_CODE_EXTS | {".ipynb"}))
    has_code_fence = "```python" in text.lower() or "```r" in text.lower() or "def " in text and "import " in text
    if has_code_file or (has_code_fence and len(text) > 300):
        return "code_and_text"
    lower = text.lower()
    if any(k in lower for k in ("specific aim", "grant proposal", "experimental plan", "proposed experiment", "power analysis")):
        return "proposal"
    if len(text) < 2200 and not any(k in lower for k in ("## methods", "materials and methods", "## results")):
        return "argument"
    return "manuscript"


def detect_sections(text: str, default_source: str | None = None) -> list[DocumentSection]:
    """Split normalized text into sections with exact character and line offsets."""
    lines = text.splitlines(keepends=True)
    sections: list[DocumentSection] = []

    current_title = "Document"
    current_start = 0
    current_line_start = 1
    current_source = default_source
    offset = 0
    in_fence = False

    for line_idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence

        new_title: str | None = None
        if not in_fence:
            file_banner = re.match(r"^===\s*FILE:\s*(.+?)\s*===$", stripped)
            if file_banner:
                current_source = file_banner.group(1).strip()
                new_title = f"File: {current_source}"
            else:
                md_match = _MD_HEADER_RE.match(stripped)
                if md_match:
                    new_title = md_match.group(2).strip()
                else:
                    tex_match = _TEX_SECTION_RE.match(stripped)
                    if tex_match:
                        new_title = tex_match.group(2).strip()
                    elif _PLAIN_SECTION_RE.match(stripped):
                        new_title = stripped.rstrip(":")

        if new_title is not None:
            if offset > current_start:
                body = text[current_start:offset]
                kind = _classify_section_kind(body, current_title)
                sections.append(
                    DocumentSection(
                        title=current_title,
                        start_char=current_start,
                        end_char=offset,
                        line_start=current_line_start,
                        line_end=max(current_line_start, line_idx - 1),
                        kind=kind,
                        source_file=current_source,
                    )
                )
            current_title = new_title
            current_start = offset
            current_line_start = line_idx

        offset += len(raw_line)

    if offset > current_start or not sections:
        body = text[current_start:offset]
        sections.append(
            DocumentSection(
                title=current_title,
                start_char=current_start,
                end_char=offset,
                line_start=current_line_start,
                line_end=max(current_line_start, len(lines)),
                kind=_classify_section_kind(body, current_title),
                source_file=current_source,
            )
        )

    return sections


def _classify_section_kind(body: str, title: str) -> Literal["prose", "code", "mixed"]:
    has_fence = "```" in body
    title_l = title.lower()
    if any(title_l.endswith(ext) for ext in _CODE_EXTS) or "code -" in title_l:
        return "code"
    if has_fence:
        return "mixed"
    return "prose"


def ingest_bytes(
    data: bytes,
    filename: str,
    document_kind: DocumentKind = "auto",
) -> DocumentBundle:
    """Ingest a single uploaded file from raw bytes."""
    ext = Path(filename).suffix.lower()
    warnings: list[str] = []

    if ext == ".pdf":
        text, pdf_warnings = extract_pdf_bytes(data, filename=filename)
        warnings.extend(pdf_warnings)
    elif ext == ".ipynb":
        text = _extract_ipynb_text(data.decode("utf-8", errors="replace"), filename)
    elif ext == ".tex":
        text = _extract_latex_text(data.decode("utf-8", errors="replace"))
    elif ext in _CODE_EXTS:
        lang = ext.lstrip(".")
        raw_code = _normalize_newlines(data.decode("utf-8", errors="replace")).strip()
        text = f"## Code ({filename})\n```{lang}\n{raw_code}\n```"
    else:
        text = _normalize_newlines(data.decode("utf-8", errors="replace")).strip()

    kind = infer_document_kind(text, [filename], requested=document_kind)
    sections = detect_sections(text, default_source=filename)
    return DocumentBundle(
        title=Path(filename).stem,
        text=text,
        source_files=[filename],
        document_kind=kind,
        sections=sections,
        estimated_tokens=estimate_tokens(text),
        warnings=warnings,
    )


def ingest_text(
    text: str,
    title: str = "Untitled Draft",
    document_kind: DocumentKind = "auto",
    filename: str = "draft.md",
) -> DocumentBundle:
    """Ingest pasted Markdown, plain text, or LaTeX text directly."""
    normalized = _normalize_newlines(text).strip()
    if filename.lower().endswith(".tex") or (
        r"\begin{document}" in normalized and r"\section" in normalized
    ):
        normalized = _extract_latex_text(normalized)
    kind = infer_document_kind(normalized, [filename], requested=document_kind)
    sections = detect_sections(normalized, default_source=filename)
    return DocumentBundle(
        title=title,
        text=normalized,
        source_files=[filename],
        document_kind=kind,
        sections=sections,
        estimated_tokens=estimate_tokens(normalized),
    )


def ingest_files(
    paths: list[str | Path],
    document_kind: DocumentKind = "auto",
) -> DocumentBundle:
    """Ingest one or more files (e.g., manuscript.md + analysis.py) into a single cross-checkable bundle."""
    if not paths:
        raise ValueError("At least one input file path is required.")

    path_objs = [Path(p) for p in paths]
    if len(path_objs) == 1:
        p = path_objs[0]
        return ingest_bytes(p.read_bytes(), p.name, document_kind=document_kind)

    parts: list[str] = []
    source_names: list[str] = []
    warnings: list[str] = []
    for p in path_objs:
        sub = ingest_bytes(p.read_bytes(), p.name, document_kind="auto")
        source_names.append(p.name)
        warnings.extend(sub.warnings)
        parts.append(f"=== FILE: {p.name} ===\n{sub.text}")

    combined = "\n\n".join(parts)
    kind = infer_document_kind(combined, source_names, requested=document_kind)
    sections = detect_sections(combined)
    return DocumentBundle(
        title=" + ".join(p.name for p in path_objs[:3]),
        text=combined,
        source_files=source_names,
        document_kind=kind,
        sections=sections,
        estimated_tokens=estimate_tokens(combined),
        warnings=warnings,
    )


def _normalize_for_anchor(s: str) -> str:
    """Normalize curly quotes, Unicode dashes, and exotic whitespace while preserving 1:1 char length."""
    return (
        s.replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2212", "-")
        .replace("\u00a0", " ")
        .replace("\u2009", " ")
        .replace("\u202f", " ")
    )


def anchor_span(
    bundle: DocumentBundle,
    quote: str,
    hint_section: str | None = None,
) -> TextSpan:
    """Anchor a verbatim (or nearly verbatim) quote to exact character and line offsets."""
    clean_quote = quote.strip().strip('"').strip("'")
    if not clean_quote:
        return TextSpan(quote="", start_char=-1, end_char=-1, section=hint_section)

    text = bundle.text
    norm_text = _normalize_for_anchor(text)
    norm_quote = _normalize_for_anchor(clean_quote)

    def _finish(s: int, e: int) -> TextSpan:
        ls, le = bundle.line_numbers_for_span(s, e)
        return TextSpan(
            quote=text[s:e],
            start_char=s,
            end_char=e,
            line_start=ls,
            line_end=le,
            section=bundle.section_for_offset(s) or hint_section,
        )

    def _try_locate(q_norm: str) -> tuple[int, int] | None:
        if not q_norm:
            return None
        # 1. Exact match (prefer inside hint_section if given)
        if hint_section:
            for sec in bundle.sections:
                if hint_section.lower() in sec.title.lower():
                    idx = norm_text.find(q_norm, sec.start_char, sec.end_char)
                    if idx != -1:
                        return (idx, idx + len(q_norm))
        idx = norm_text.find(q_norm)
        if idx != -1:
            return (idx, idx + len(q_norm))

        # 2. Case-insensitive exact match
        idx_ci = norm_text.lower().find(q_norm.lower())
        if idx_ci != -1:
            return (idx_ci, idx_ci + len(q_norm))

        # 3. Whitespace-flexible regex match (handles line wraps / double spaces)
        tokens = q_norm.split()
        if len(tokens) >= 3:
            pattern = r"\s+".join(re.escape(tok) for tok in tokens[:25])
            m = re.search(pattern, norm_text, flags=re.IGNORECASE)
            if m:
                return (m.start(), m.end())
        return None

    loc = _try_locate(norm_quote)
    if loc is not None:
        return _finish(*loc)

    # 4. Ellipsis-segment fallback (LLMs sometimes shorten long quotes with "..." or "…")
    if "..." in norm_quote or "\u2026" in norm_quote:
        segments = [seg.strip() for seg in re.split(r"\.{3,}|\u2026", norm_quote) if len(seg.strip()) >= 12]
        segments.sort(key=len, reverse=True)
        for seg in segments:
            loc = _try_locate(seg)
            if loc is not None:
                return _finish(*loc)

    return TextSpan(quote=clean_quote, start_char=-1, end_char=-1, section=hint_section)


def chunk_document(
    bundle: DocumentBundle,
    max_tokens_per_chunk: int = 24_000,
    overlap_chars: int = 2_000,
) -> list[tuple[int, int, str]]:
    """Split an ultra-long document along section boundaries with overlap.

    Returns list of (start_char, end_char, chunk_text).
    """
    max_chars = max(4_000, int(max_tokens_per_chunk * 3.4))
    text = bundle.text
    if len(text) <= max_chars:
        return [(0, len(text), text)]

    chunks: list[tuple[int, int, str]] = []
    pos = 0
    n = len(text)
    while pos < n:
        end = min(n, pos + max_chars)
        if end < n:
            # Prefer snapping to a paragraph or newline boundary
            snap = text.rfind("\n\n", pos + int(max_chars * 0.6), end)
            if snap == -1:
                snap = text.rfind("\n", pos + int(max_chars * 0.75), end)
            if snap != -1:
                end = snap
        chunks.append((pos, end, text[pos:end]))
        if end >= n:
            break
        pos = max(pos + 1, end - overlap_chars)
    return chunks
