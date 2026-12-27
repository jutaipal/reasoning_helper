"""Convert local PDFs, DOCX/text/LaTeX files, or full-text web URLs into clean Google Docs Markdown.

Designed as a simple filter pipeline:
    PDF / Web Article URL / Local Manuscript -> Clean Sectioned Markdown -> Reasoning Audit -> Google Doc
"""

from __future__ import annotations

import html
import io
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

from .ingest import (
    _extract_ipynb_text,
    _extract_latex_text,
    _normalize_newlines,
    extract_pdf_bytes,
)

_DEFAULT_USER_AGENT = "ReasoningHelper/0.1 (+https://github.com/jutaipal/reasoning_helper)"

_SCIENTIFIC_HEADINGS = {
    "abstract",
    "summary",
    "significance",
    "significance statement",
    "introduction",
    "background",
    "results",
    "results and discussion",
    "methods",
    "materials and methods",
    "methods and materials",
    "experimental procedures",
    "experimental methods",
    "study design",
    "statistical analysis",
    "statistical methods",
    "discussion",
    "conclusion",
    "conclusions",
    "limitations",
    "data availability",
    "code availability",
    "acknowledgments",
    "acknowledgements",
    "references",
    "supplementary material",
    "supplementary methods",
}

_BOT_CHALLENGE_MARKERS = (
    "just a moment...",
    "cf-browser-verification",
    "cf-challenge",
    "enable javascript and cookies to continue",
    "attention required! | cloudflare",
    "are you a robot",
    "verify you are human",
    "recaptcha",
    "hcaptcha",
    "turnstile",
)


class SourceFetchError(RuntimeError):
    """Raised when a URL or local file cannot be fetched or converted."""


@dataclass
class LoadedSource:
    """Clean Markdown document extracted from a PDF, web URL, or local file."""

    title: str
    markdown: str
    source_ref: str
    source_type: str
    warnings: list[str] = field(default_factory=list)


def is_url(ref: str) -> bool:
    """Return True if ref looks like an http(s) URL."""
    parsed = urllib.parse.urlparse(ref.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


class _ArticleHTMLParser(HTMLParser):
    """Stdlib HTML-to-Markdown extractor tailored for scientific articles and web text."""

    _SKIP_TAGS = {
        "script",
        "style",
        "noscript",
        "svg",
        "nav",
        "footer",
        "aside",
        "form",
        "button",
        "iframe",
        "template",
        "select",
        "input",
        "textarea",
    }
    _HEADING_LEVELS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 4, "h6": 4}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.meta_title: str = ""
        self.page_title: str = ""
        self.first_h1: str = ""
        self._in_title = False
        self._skip_depth = 0
        self._heading_level: int | None = None
        self._heading_buf: list[str] = []
        self._para_buf: list[str] = []
        self._in_li = False
        self._in_table = False
        self._table_rows: list[list[str]] = []
        self._cur_row: list[str] = []
        self._in_cell = False
        self._cell_buf: list[str] = []
        self._in_code = False
        self.blocks: list[str] = []
        self._article_depth = 0
        self.article_blocks: list[str] = []

    def _emit_block(self, text: str) -> None:
        cleaned = re.sub(r"[ \t]+", " ", text).strip()
        if not cleaned:
            return
        self.blocks.append(cleaned)
        if self._article_depth > 0:
            self.article_blocks.append(cleaned)

    def _flush_para(self) -> None:
        if not self._para_buf:
            return
        joined = "".join(self._para_buf)
        self._para_buf.clear()
        joined = re.sub(r"[ \t]*\n[ \t]*", "\n", joined)
        joined = re.sub(r"[ \t]{2,}", " ", joined).strip()
        if not joined:
            return
        if self._in_li:
            self._emit_block(f"- {joined}")
        else:
            self._emit_block(joined)

    def _flush_table(self) -> None:
        if not self._table_rows:
            return
        rows = [r for r in self._table_rows if any(cell.strip() for cell in r)]
        self._table_rows.clear()
        if not rows:
            return
        col_count = max(len(r) for r in rows)
        if col_count == 0 or col_count > 16:
            return
        norm_rows = [r + [""] * (col_count - len(r)) for r in rows]
        header = "| " + " | ".join(c.replace("|", "\\|") for c in norm_rows[0]) + " |"
        sep = "| " + " | ".join("---" for _ in range(col_count)) + " |"
        body = [
            "| " + " | ".join(c.replace("|", "\\|") for c in r) + " |"
            for r in norm_rows[1:]
        ]
        self._emit_block("\n".join([header, sep, *body]))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "meta":
            name = (attr_map.get("name") or attr_map.get("property") or "").lower()
            if name in {"citation_title", "dc.title", "og:title"} and attr_map.get("content"):
                if not self.meta_title or name == "citation_title":
                    self.meta_title = attr_map["content"].strip()
            return

        if t == "title":
            self._in_title = True
            return

        if t in self._SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return

        # Skip obvious cookie/banner/nav chrome by role or class/id
        role = attr_map.get("role", "").lower()
        if role in {"navigation", "banner", "contentinfo", "search", "complementary"}:
            self._skip_depth += 1
            return

        if t in {"article", "main"}:
            self._article_depth += 1
            return

        if t in self._HEADING_LEVELS:
            self._flush_para()
            self._heading_level = self._HEADING_LEVELS[t]
            self._heading_buf.clear()
            return

        if t in {"p", "div", "section", "blockquote", "figcaption"}:
            self._flush_para()
            return

        if t == "li":
            self._flush_para()
            self._in_li = True
            return

        if t == "br":
            if self._in_cell:
                self._cell_buf.append(" ")
            else:
                self._para_buf.append("\n")
            return

        if t == "table":
            self._flush_para()
            self._in_table = True
            self._table_rows.clear()
            return

        if t == "tr" and self._in_table:
            self._cur_row = []
            return

        if t in {"th", "td"} and self._in_table:
            self._in_cell = True
            self._cell_buf.clear()
            return

        if t in {"code", "pre"}:
            self._in_code = True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self._in_title = False
            return

        if t in self._SKIP_TAGS:
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth > 0:
            return

        if t in {"article", "main"}:
            self._flush_para()
            if self._article_depth > 0:
                self._article_depth -= 1
            return

        if t in self._HEADING_LEVELS and self._heading_level is not None:
            heading_text = re.sub(r"\s+", " ", "".join(self._heading_buf)).strip()
            level = self._heading_level
            self._heading_level = None
            self._heading_buf.clear()
            if heading_text:
                if level == 1 and not self.first_h1:
                    self.first_h1 = heading_text
                hashes = "#" * min(4, max(1, level))
                self._emit_block(f"{hashes} {heading_text}")
            return

        if t in {"p", "div", "section", "blockquote", "figcaption"}:
            self._flush_para()
            return

        if t == "li":
            self._flush_para()
            self._in_li = False
            return

        if t in {"th", "td"} and self._in_cell:
            cell = re.sub(r"\s+", " ", "".join(self._cell_buf)).strip()
            self._cur_row.append(cell)
            self._cell_buf.clear()
            self._in_cell = False
            return

        if t == "tr" and self._in_table:
            if self._cur_row:
                self._table_rows.append(self._cur_row)
                self._cur_row = []
            return

        if t == "table" and self._in_table:
            self._flush_table()
            self._in_table = False
            return

        if t in {"code", "pre"}:
            self._in_code = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.page_title += data
            return
        if self._skip_depth > 0:
            return
        if not data:
            return
        if self._heading_level is not None:
            self._heading_buf.append(data)
        elif self._in_cell:
            self._cell_buf.append(data)
        else:
            self._para_buf.append(data)


def html_to_clean_markdown(html_text: str, fallback_title: str = "Web Article") -> tuple[str, str]:
    """Convert an HTML article or full-text webpage into clean, sectioned Markdown."""
    parser = _ArticleHTMLParser()
    parser.feed(html_text)
    parser.close()
    parser._flush_para()

    # Prefer <article>/<main> blocks when substantial; otherwise use full body blocks
    article_chars = sum(len(b) for b in parser.article_blocks)
    all_chars = sum(len(b) for b in parser.blocks)
    chosen = parser.article_blocks if article_chars >= max(300, int(all_chars * 0.25)) else parser.blocks

    raw_title = (
        parser.meta_title
        or parser.first_h1
        or re.sub(r"\s+", " ", parser.page_title).strip()
        or fallback_title
    )
    # Strip trailing site suffixes like " | Nature" or " - PMC"
    title = re.sub(r"\s*[\|\-–—]\s*(PMC|PubMed Central|bioRxiv|medRxiv|arXiv).*$", "", raw_title, flags=re.I).strip()
    title = html.unescape(title) or fallback_title

    # Deduplicate consecutive identical blocks and ensure top-level H1 title
    deduped: list[str] = []
    for block in chosen:
        if deduped and block == deduped[-1]:
            continue
        deduped.append(block)

    if not deduped or not deduped[0].startswith("# "):
        deduped.insert(0, f"# {title}")

    markdown = "\n\n".join(deduped).strip()
    return title, sanitize_for_gdocs_markdown(markdown)


def _is_pdf_section_heading(line: str) -> bool:
    """Heuristic detector for standalone scientific section headings in extracted PDF text."""
    s = line.strip()
    if not s or len(s) > 75:
        return False
    if s.endswith((".", ",", ";", ":")):
        return False
    lower = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", s).strip().lower()
    if lower in _SCIENTIFIC_HEADINGS:
        return True
    # ALL CAPS short heading like "METHODS" or "STATISTICAL ANALYSIS"
    if s.isupper() and 4 <= len(s) <= 45 and re.fullmatch(r"[A-Z0-9\s\-&/]+", s) and any(c.isalpha() for c in s):
        return True
    # Numbered title-case heading like "2. Experimental Design"
    if re.fullmatch(r"\d+(?:\.\d+)*\.?\s+[A-Z][A-Za-z0-9\s\-&/]{2,55}", s) and len(s.split()) <= 8:
        return True
    return False


def clean_pdf_to_markdown(raw_text: str, fallback_title: str = "PDF Document") -> tuple[str, str]:
    """Reflow raw PDF text (de-hyphenation, line wrap joining, heading promotion) into clean Markdown."""
    text = _normalize_newlines(raw_text)
    # Rejoin hyphenated line breaks across PDF lines
    text = re.sub(r"(?<=[A-Za-z])-\n(?=[a-z])", "", text)

    lines = text.splitlines()
    blocks: list[str] = []
    para_lines: list[str] = []

    def _flush() -> None:
        if not para_lines:
            return
        joined = " ".join(part.strip() for part in para_lines if part.strip())
        joined = re.sub(r"\s{2,}", " ", joined).strip()
        para_lines.clear()
        if joined:
            blocks.append(joined)

    for raw_line in lines:
        s = raw_line.strip()
        if not s:
            _flush()
            continue
        # Drop isolated page numbers / synthetic page headers
        if re.fullmatch(r"(?:#{1,3}\s*)?(?:page\s*)?\d+(?:\s*(?:/|of)\s*\d+)?", s, flags=re.I):
            continue
        if _is_pdf_section_heading(s):
            _flush()
            heading = s.title() if s.isupper() else s
            blocks.append(f"## {heading}")
            continue
        para_lines.append(s)
    _flush()

    title = fallback_title
    if blocks:
        first = blocks[0]
        if not first.startswith("#") and 8 <= len(first) <= 180 and not first.endswith("."):
            title = first
            blocks[0] = f"# {first}"
        elif not first.startswith("# "):
            blocks.insert(0, f"# {title}")
    else:
        blocks = [f"# {title}"]

    markdown = "\n\n".join(blocks).strip()
    return title, sanitize_for_gdocs_markdown(markdown)


def _extract_docx_bytes(data: bytes, fallback_title: str = "Word Document") -> tuple[str, str]:
    """Extract clean sectioned Markdown from a .docx archive using stdlib zipfile + XML."""
    w_ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            xml_bytes = zf.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as exc:
        raise SourceFetchError(f"Invalid .docx file: {exc}") from exc

    root = ET.fromstring(xml_bytes)
    blocks: list[str] = []
    title = fallback_title

    for p in root.iter(f"{w_ns}p"):
        texts = [t.text for t in p.iter(f"{w_ns}t") if t.text]
        line = "".join(texts).strip()
        if not line:
            continue
        style_val = ""
        p_style = p.find(f"{w_ns}pPr/{w_ns}pStyle")
        if p_style is not None:
            style_val = p_style.attrib.get(f"{w_ns}val", "")
        m_head = re.match(r"Heading(\d)", style_val, flags=re.I)
        if style_val.lower() == "title":
            title = line
            blocks.append(f"# {line}")
        elif m_head:
            lvl = min(4, max(1, int(m_head.group(1))))
            if lvl == 1 and title == fallback_title:
                title = line
            blocks.append(f"{'#' * lvl} {line}")
        else:
            blocks.append(line)

    if not blocks or not blocks[0].startswith("# "):
        blocks.insert(0, f"# {title}")
    return title, sanitize_for_gdocs_markdown("\n\n".join(blocks))


def _extract_jats_xml_to_markdown(xml_text: str, fallback_title: str = "Article") -> tuple[str, str]:
    """Convert PubMed Central / JATS XML full-text articles into clean sectioned Markdown."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return html_to_clean_markdown(xml_text, fallback_title=fallback_title)

    def _txt(elem: ET.Element | None) -> str:
        if elem is None:
            return ""
        return re.sub(r"\s+", " ", "".join(elem.itertext())).strip()

    title_el = root.find(".//article-title")
    title = _txt(title_el) or fallback_title
    blocks: list[str] = [f"# {title}"]

    abstract_el = root.find(".//abstract")
    if abstract_el is not None:
        abs_paras = [_txt(p) for p in abstract_el.findall(".//p") if _txt(p)]
        if abs_paras:
            blocks.append("## Abstract")
            blocks.extend(abs_paras)

    body_el = root.find(".//body")
    if body_el is not None:
        def _walk_sec(sec: ET.Element, depth: int = 2) -> None:
            for child in sec:
                tag = child.tag.split("}")[-1].lower()
                if tag == "title":
                    t = _txt(child)
                    if t:
                        blocks.append(f"{'#' * min(4, depth)} {t}")
                elif tag == "p":
                    p = _txt(child)
                    if p:
                        blocks.append(p)
                elif tag == "sec":
                    _walk_sec(child, depth + 1)

        _walk_sec(body_el, 2)

    return title, sanitize_for_gdocs_markdown("\n\n".join(blocks))


def sanitize_for_gdocs_markdown(markdown: str) -> str:
    """Clean Markdown so `gdocs mutate import-md` imports cleanly without mangling text."""
    text = _normalize_newlines(markdown)
    # Remove HTML comments
    text = re.sub(r"<!--[\s\S]*?-->", "", text)
    # Escape bare tag-like tokens (e.g. <gene_name>) outside code blocks while keeping `p < 0.05` untouched
    text = re.sub(r"<([A-Za-z][A-Za-z0-9_:-]{1,30})>", r"\\<\1\\>", text)
    # Collapse excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _detect_bot_block(html_text: str) -> bool:
    low = html_text[:6000].lower()
    return any(marker in low for marker in _BOT_CHALLENGE_MARKERS)


def _rewrite_arxiv_abs_url(url: str) -> str:
    """If given an arXiv /abs/<id> page, prefer the full-text HTML version at /html/<id>."""
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc.lower() in {"arxiv.org", "www.arxiv.org"} and parsed.path.startswith("/abs/"):
        paper_id = parsed.path[len("/abs/") :].strip("/")
        if paper_id:
            return f"https://arxiv.org/html/{paper_id}"
    return url


def _fetch_url_bytes(url: str, timeout_s: int = 30) -> tuple[bytes, str, str]:
    """Fetch a URL politely and return (bytes, content_type, final_url)."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": _DEFAULT_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/pdf,application/xml,text/plain;q=0.9,*/*;q=0.5",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            final_url = resp.geturl() or url
            data = resp.read()
            return data, ctype, final_url
    except urllib.error.HTTPError as exc:
        if exc.code in {401, 403, 429}:
            raise SourceFetchError(
                f"The website returned HTTP {exc.code} (access restricted or rate-limited) for {url}. "
                "Download the PDF or full text in your browser and pass the local file path instead."
            ) from exc
        raise SourceFetchError(f"Failed to fetch {url}: HTTP {exc.code} {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise SourceFetchError(f"Could not reach {url}: {exc.reason}") from exc


def load_source(
    source: str | Path,
    title: str | None = None,
    timeout_s: int = 30,
) -> LoadedSource:
    """Load a local file (.pdf, .docx, .html, .md, .txt, .tex, .ipynb) or web URL into clean Markdown."""
    ref_str = str(source).strip()
    warnings: list[str] = []

    if is_url(ref_str):
        fetch_url = _rewrite_arxiv_abs_url(ref_str)
        try:
            data, ctype, final_url = _fetch_url_bytes(fetch_url, timeout_s=timeout_s)
        except SourceFetchError:
            # If arXiv /html/<id> wasn't available, fall back cleanly to /pdf/<id>
            if fetch_url != ref_str and "/html/" in fetch_url:
                pdf_url = fetch_url.replace("/html/", "/pdf/")
                data, ctype, final_url = _fetch_url_bytes(pdf_url, timeout_s=timeout_s)
            else:
                raise

        fallback_title = title or Path(urllib.parse.urlparse(final_url).path).stem or "Web Document"

        if "application/pdf" in ctype or data[:5] == b"%PDF-":
            raw_pdf, pdf_warn = extract_pdf_bytes(data, Path(urllib.parse.urlparse(final_url).path).name or "paper.pdf")
            warnings.extend(pdf_warn)
            if not raw_pdf.strip():
                raise SourceFetchError(
                    "Downloaded PDF had no extractable text (it may be scanned or require `pip install pypdf`)."
                )
            inferred_title, md = clean_pdf_to_markdown(raw_pdf, fallback_title=fallback_title)
            return LoadedSource(
                title=title or inferred_title,
                markdown=md,
                source_ref=ref_str,
                source_type="pdf",
                warnings=warnings,
            )

        decoded = data.decode("utf-8", errors="replace")
        if "xml" in ctype and "<article" in decoded[:1500].lower():
            inferred_title, md = _extract_jats_xml_to_markdown(decoded, fallback_title=fallback_title)
            return LoadedSource(
                title=title or inferred_title,
                markdown=md,
                source_ref=ref_str,
                source_type="html",
                warnings=warnings,
            )

        if "html" in ctype or "<html" in decoded[:1000].lower() or "<body" in decoded[:2000].lower():
            if _detect_bot_block(decoded):
                raise SourceFetchError(
                    f"The website ({ref_str}) returned an anti-bot or CAPTCHA gate. "
                    "Please download the PDF or save the article locally and pass the file path instead."
                )
            inferred_title, md = html_to_clean_markdown(decoded, fallback_title=fallback_title)
            return LoadedSource(
                title=title or inferred_title,
                markdown=md,
                source_ref=ref_str,
                source_type="html",
                warnings=warnings,
            )

        # Plain text / Markdown URL
        md = sanitize_for_gdocs_markdown(decoded)
        inferred_title = title or fallback_title
        if md.startswith("# "):
            inferred_title = title or md.splitlines()[0].lstrip("# ").strip()
        else:
            md = f"# {inferred_title}\n\n{md}"
        return LoadedSource(
            title=inferred_title,
            markdown=md,
            source_ref=ref_str,
            source_type="markdown",
            warnings=warnings,
        )

    # Local file path
    path = Path(ref_str)
    if not path.is_file():
        raise SourceFetchError(f"File not found: {path}")

    data = path.read_bytes()
    ext = path.suffix.lower()
    fallback_title = title or path.stem.replace("_", " ").replace("-", " ").strip() or "Document"

    if ext == ".pdf" or data[:5] == b"%PDF-":
        raw_pdf, pdf_warn = extract_pdf_bytes(data, path.name)
        warnings.extend(pdf_warn)
        if not raw_pdf.strip():
            raise SourceFetchError(
                f"Could not extract text from PDF '{path.name}'. "
                "Install `pypdf` (`pip install pypdf`) or `pdftotext` for compressed/complex PDFs."
            )
        inferred_title, md = clean_pdf_to_markdown(raw_pdf, fallback_title=fallback_title)
        return LoadedSource(
            title=title or inferred_title,
            markdown=md,
            source_ref=str(path),
            source_type="pdf",
            warnings=warnings,
        )

    if ext == ".docx":
        inferred_title, md = _extract_docx_bytes(data, fallback_title=fallback_title)
        return LoadedSource(
            title=title or inferred_title,
            markdown=md,
            source_ref=str(path),
            source_type="docx",
            warnings=warnings,
        )

    decoded = data.decode("utf-8", errors="replace")
    if ext in {".html", ".htm"}:
        inferred_title, md = html_to_clean_markdown(decoded, fallback_title=fallback_title)
        return LoadedSource(
            title=title or inferred_title,
            markdown=md,
            source_ref=str(path),
            source_type="html",
            warnings=warnings,
        )

    if ext == ".xml" and "<article" in decoded[:1500].lower():
        inferred_title, md = _extract_jats_xml_to_markdown(decoded, fallback_title=fallback_title)
        return LoadedSource(
            title=title or inferred_title,
            markdown=md,
            source_ref=str(path),
            source_type="html",
            warnings=warnings,
        )

    if ext in {".tex", ".latex"}:
        md = sanitize_for_gdocs_markdown(_extract_latex_text(decoded))
        if not md.startswith("# "):
            md = f"# {fallback_title}\n\n{md}"
        return LoadedSource(
            title=title or fallback_title,
            markdown=md,
            source_ref=str(path),
            source_type="latex",
            warnings=warnings,
        )

    if ext == ".ipynb":
        md = sanitize_for_gdocs_markdown(_extract_ipynb_text(decoded, path.name))
        return LoadedSource(
            title=title or fallback_title,
            markdown=md,
            source_ref=str(path),
            source_type="markdown",
            warnings=warnings,
        )

    # Markdown / plain text
    md = sanitize_for_gdocs_markdown(decoded)
    inferred_title = title or fallback_title
    if md.startswith("# "):
        inferred_title = title or md.splitlines()[0].lstrip("# ").strip()
    else:
        md = f"# {inferred_title}\n\n{md}"
    return LoadedSource(
        title=inferred_title,
        markdown=md,
        source_ref=str(path),
        source_type="markdown" if ext == ".md" else "text",
        warnings=warnings,
    )
