"""Google Docs integration via the official `gdocs` CLI.

Supports:
- Reading any Google Doc by URL or document ID (optionally paired with local code/notebooks).
- Formatting reasoning findings as concise, collegial Google Doc comments.
- Posting native text-anchored comments (`gdocs mutate add-comment --quote`) with duplicate detection
  so re-running on an edited draft never spams identical comments.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .ingest import DocumentBundle, infer_document_kind, ingest_bytes, ingest_text
from .models import AuditResult, Finding

_GDOC_URL_RE = re.compile(r"docs\.google\.com/document/(?:u/\d+/)?d/([A-Za-z0-9_-]+)")
_COMMENT_TAG_PREFIX = "[Reasoning Helper · "


class GoogleDocsError(RuntimeError):
    """Raised when a `gdocs` CLI operation fails or `gdocs` is unavailable."""


def extract_doc_id(doc_ref: str) -> str:
    """Extract a Google Doc ID from either a full docs.google.com URL or a raw ID."""
    ref = doc_ref.strip()
    m = _GDOC_URL_RE.search(ref)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{20,}", ref):
        return ref
    raise ValueError(
        f"Invalid Google Doc URL or ID: '{doc_ref}'. "
        "Expected a https://docs.google.com/document/d/<ID>/edit link or raw document ID."
    )


def _run_gdocs(args: list[str], timeout_s: int = 60) -> str:
    if not shutil.which("gdocs"):
        raise GoogleDocsError(
            "The `gdocs` CLI is not on PATH. Connect the Google Docs plugin or install `gdocs`."
        )
    proc = subprocess.run(
        ["gdocs", *args],
        capture_output=True,
        text=True,
        timeout=timeout_s,
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()[:600]
        raise GoogleDocsError(f"`gdocs {' '.join(args[:2])}` failed (exit {proc.returncode}): {err}")
    return proc.stdout


def read_google_doc(
    doc_ref: str,
    tab: str | None = None,
    extra_files: list[str | Path] | None = None,
) -> tuple[str, DocumentBundle]:
    """Fetch a Google Doc (and optional paired local code/data files) as a DocumentBundle."""
    doc_id = extract_doc_id(doc_ref)
    target_arg = doc_ref if "docs.google.com" in doc_ref else doc_id

    # Fetch title via readonly info (best effort)
    title = f"Google Doc ({doc_id[:8]})"
    try:
        info_raw = _run_gdocs(["readonly", "info", target_arg, "--json"])
        info_data = json.loads(info_raw)
        if isinstance(info_data, dict) and info_data.get("title"):
            title = str(info_data["title"]).strip()
    except Exception:
        pass

    read_args = ["readonly", "read", target_arg, "--comments=false", "--markdown=true"]
    if tab:
        read_args.extend(["--tab", tab])
    doc_markdown = _run_gdocs(read_args).strip()
    if not doc_markdown:
        raise GoogleDocsError(f"Google Doc '{title}' returned empty text.")

    if not extra_files:
        bundle = ingest_text(doc_markdown, title=title, filename=f"{title}.md")
        return doc_id, bundle

    # Combine Google Doc with paired local code/notebooks for cross-checking
    parts = [f"=== FILE: {title} (Google Doc) ===\n{doc_markdown}"]
    source_names = [f"gdoc:{doc_id}"]
    warnings: list[str] = []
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
    return doc_id, bundle


def _trim_words(text: str, max_chars: int) -> str:
    """Trim text cleanly at a word boundary without cutting words in half."""
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_chars:
        return clean
    clipped = clean[:max_chars]
    if " " in clipped:
        clipped = clipped.rsplit(" ", 1)[0]
    return clipped.rstrip(" ,;:")


def format_finding_comment(finding: Finding) -> str:
    """Format a Finding as a clear, collegial, compact Google Docs comment."""
    lines = [
        f"{_COMMENT_TAG_PREFIX}{finding.failure_mode_id} · {finding.layer.title()} · {finding.severity.upper()}]",
        finding.title,
        "",
        finding.explanation,
    ]
    if finding.related_spans:
        rs = finding.related_spans[0]
        rloc = rs.span.section or "elsewhere in document"
        snippet = _trim_words(rs.span.quote, 140)
        lines.append("")
        lines.append(f'Cross-reference ({rloc}): {rs.note} ("{snippet}")')
    if finding.suggested_rewrite:
        lines.append("")
        lines.append(f"Suggested wording: {finding.suggested_rewrite}")
    if finding.discriminating_test:
        lines.append("")
        lines.append(f"Suggested check / fix: {finding.discriminating_test}")
    return "\n".join(lines).strip()


def _list_existing_comment_signatures(doc_ref: str) -> set[str]:
    """Return normalized signatures of existing open Reasoning Helper comments to prevent duplicates."""
    try:
        raw = _run_gdocs(["readonly", "list-comments", doc_ref, "--json"])
        data = json.loads(raw)
    except Exception:
        return set()

    items = data if isinstance(data, list) else data.get("comments", []) if isinstance(data, dict) else []
    sigs: set[str] = set()
    for item in items:
        if not isinstance(item, dict) or item.get("resolved"):
            continue
        content = str(item.get("content", "")).strip()
        if content.startswith(_COMMENT_TAG_PREFIX):
            first_two = " | ".join(line.strip() for line in content.splitlines()[:2] if line.strip())
            sigs.add(first_two.lower())
    return sigs


def post_findings_as_comments(
    doc_ref: str,
    result: AuditResult,
    tab: str | None = None,
    dry_run: bool = False,
    max_comments: int = 15,
) -> dict[str, Any]:
    """Post audit findings back to a Google Doc as native anchored comments (idempotent)."""
    doc_id = extract_doc_id(doc_ref)
    target_arg = doc_ref if "docs.google.com" in doc_ref else doc_id
    existing = set() if dry_run else _list_existing_comment_signatures(target_arg)

    posted: list[dict[str, Any]] = []
    skipped_duplicates: list[str] = []
    failed: list[dict[str, str]] = []

    for finding in result.findings[:max_comments]:
        body = format_finding_comment(finding)
        sig = " | ".join(line.strip() for line in body.splitlines()[:2] if line.strip()).lower()
        if sig in existing:
            skipped_duplicates.append(finding.id)
            continue

        # Anchor on a concise single-line verbatim quote trimmed cleanly at a word boundary
        raw_quote = (finding.flagged_span.quote or "").strip()
        anchor_quote = _trim_words(raw_quote.splitlines()[0], 180) if raw_quote else ""

        cmd = ["mutate", "add-comment", target_arg, body, "--native"]
        if anchor_quote:
            cmd.extend(["--quote", anchor_quote])
        if tab:
            cmd.extend(["--tab", tab])

        if dry_run:
            posted.append({"finding_id": finding.id, "failure_mode_id": finding.failure_mode_id, "quote": anchor_quote, "dry_run": True})
            continue

        try:
            _run_gdocs(cmd)
            posted.append({"finding_id": finding.id, "failure_mode_id": finding.failure_mode_id, "quote": anchor_quote})
            existing.add(sig)
        except GoogleDocsError as exc:
            # Retry without --quote if the exact quote wasn't found in Docs AST (e.g., inside a paired local code file)
            if anchor_quote:
                try:
                    fallback_cmd = ["mutate", "add-comment", target_arg, body, "--native"]
                    if tab:
                        fallback_cmd.extend(["--tab", tab])
                    _run_gdocs(fallback_cmd)
                    posted.append({"finding_id": finding.id, "failure_mode_id": finding.failure_mode_id, "quote": ""})
                    existing.add(sig)
                    continue
                except GoogleDocsError as exc2:
                    failed.append({"finding_id": finding.id, "error": str(exc2)})
            else:
                failed.append({"finding_id": finding.id, "error": str(exc)})

    return {
        "doc_id": doc_id,
        "posted_count": len(posted),
        "skipped_duplicates": len(skipped_duplicates),
        "failed_count": len(failed),
        "posted": posted,
        "failed": failed,
    }


def create_google_doc_from_markdown(markdown: str, title: str) -> dict[str, str]:
    """Create a new private Google Doc from clean Markdown via `gdocs mutate import-md`."""
    import tempfile

    from .web_import import sanitize_for_gdocs_markdown

    clean_md = sanitize_for_gdocs_markdown(markdown)
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as tf:
        tf.write(clean_md)
        tmp_path = Path(tf.name)

    try:
        raw = _run_gdocs(
            ["mutate", "import-md", str(tmp_path), "--title", title, "--auto-fit-tables", "--json"],
            timeout_s=120,
        )
    finally:
        tmp_path.unlink(missing_ok=True)

    # Extract JSON object from stdout (in case gdocs emits extra log lines)
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end <= start:
        raise GoogleDocsError(f"Unexpected `gdocs mutate import-md` response: {raw[:300]}")
    data = json.loads(raw[start : end + 1])
    doc_id = str(data.get("documentId") or data.get("id") or "").strip()
    if not doc_id:
        raise GoogleDocsError(f"Missing documentId in `gdocs mutate import-md` output: {data}")
    link = str(data.get("link") or f"https://docs.google.com/document/d/{doc_id}/edit")
    return {
        "doc_id": doc_id,
        "title": str(data.get("title") or title),
        "link": link,
    }


def import_and_audit_to_gdoc(
    source: str | Path,
    *,
    extra_files: list[str | Path] | None = None,
    config: Any | None = None,
    title: str | None = None,
    dry_run: bool = False,
    post_comments: bool = True,
    max_comments: int = 15,
) -> dict[str, Any]:
    """Filter a PDF, web URL, or local manuscript into a private audited Google Doc with comments."""
    from .engine import ReasoningChecker
    from .models import AuditConfig
    from .web_import import is_url, load_source

    loaded = load_source(source, title=title)
    doc_title = (title or loaded.title or "Reasoning Audit").strip()
    if len(doc_title) > 120:
        doc_title = _trim_words(doc_title, 115)

    # Prepend concise provenance line after the top H1 heading
    lines = loaded.markdown.splitlines()
    if is_url(loaded.source_ref):
        prov = f"*Imported and audited with Reasoning Helper · Source: [{doc_title}]({loaded.source_ref})*"
    else:
        prov = f"*Imported and audited with Reasoning Helper · Source file: `{Path(loaded.source_ref).name}`*"

    if lines and lines[0].startswith("# "):
        doc_markdown = "\n".join([lines[0], "", prov, "", *lines[1:]]).strip()
    else:
        doc_markdown = f"# {doc_title}\n\n{prov}\n\n{loaded.markdown}".strip()

    # Build DocumentBundle (optionally pairing local code/notebooks for cross-checks)
    if not extra_files:
        bundle = ingest_text(doc_markdown, title=doc_title, filename=f"{doc_title}.md")
        bundle.warnings.extend(loaded.warnings)
    else:
        parts = [f"=== FILE: {doc_title} ===\n{doc_markdown}"]
        source_names = [loaded.source_ref]
        warnings = list(loaded.warnings)
        for fpath in extra_files:
            p = Path(fpath)
            sub = ingest_bytes(p.read_bytes(), p.name, document_kind="auto")
            source_names.append(p.name)
            warnings.extend(sub.warnings)
            parts.append(f"=== FILE: {p.name} ===\n{sub.text}")
        combined = "\n\n".join(parts)
        inferred = infer_document_kind(combined, source_names, requested="auto")
        bundle = ingest_text(combined, title=f"{doc_title} + {len(extra_files)} file(s)", document_kind=inferred)
        bundle.source_files = source_names
        bundle.warnings.extend(warnings)

    cfg = config if isinstance(config, AuditConfig) else AuditConfig(provider="gemini", fast_mode=True)
    result = ReasoningChecker().audit(bundle, config=cfg)

    created: dict[str, str] | None = None
    comment_summary: dict[str, Any] | None = None

    if not dry_run:
        created = create_google_doc_from_markdown(doc_markdown, title=doc_title)
        if post_comments and result.findings:
            comment_summary = post_findings_as_comments(
                created["link"],
                result,
                dry_run=False,
                max_comments=max_comments,
            )
        else:
            comment_summary = {
                "doc_id": created["doc_id"],
                "posted_count": 0,
                "skipped_duplicates": 0,
                "failed_count": 0,
                "posted": [],
                "failed": [],
            }

    return {
        "title": doc_title,
        "source_type": loaded.source_type,
        "source_ref": loaded.source_ref,
        "doc_id": created["doc_id"] if created else None,
        "link": created["link"] if created else None,
        "markdown": doc_markdown,
        "result": result,
        "comment_summary": comment_summary,
        "warnings": list(loaded.warnings),
    }

