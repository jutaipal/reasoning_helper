"""Command-line interface for the Reasoning Helper scientific reasoning checker."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Literal

import click

from .catalog import load_default_catalog
from .engine import ReasoningChecker
from .ingest import ingest_files, ingest_text
from .models import AuditConfig, AuditResult
from .providers import ProviderError


def format_result_text(result: AuditResult) -> str:
    """Format an AuditResult as a readable terminal report."""
    lines = [
        f"=== Reasoning Audit: {result.document_title} ===",
        f"Mode: {result.metrics.execution_mode} ({result.metrics.provider} / {result.metrics.model})",
        f"Size: ~{result.metrics.estimated_input_tokens:,} tokens ({result.metrics.total_chars:,} chars, {result.metrics.section_count} sections)",
        f"Summary: {result.summary}",
        "",
    ]
    if result.warnings:
        for w in result.warnings:
            lines.append(f"[WARNING] {w}")
        lines.append("")

    if not result.findings:
        lines.append("No reasoning issues flagged.")
        return "\n".join(lines)

    for f in result.findings:
        loc = f.flagged_span.section or "Document"
        if f.flagged_span.line_start:
            loc += f" (L{f.flagged_span.line_start})"
        lines.append(
            f"[{f.failure_mode_id} | {f.layer.upper()} | {f.severity.upper()} | {int(f.confidence * 100)}%] {f.title}"
        )
        lines.append(f"  Location: {loc}")
        if f.flagged_span.quote:
            lines.append(f'  Quote: "{f.flagged_span.quote}"')
        lines.append(f"  Diagnosis: {f.explanation}")
        for rs in f.related_spans:
            rloc = rs.span.section or "Document"
            if rs.span.line_start:
                rloc += f" L{rs.span.line_start}"
            lines.append(f'  Cross-link [{rloc}]: {rs.note} -> "{rs.span.quote[:140]}"')
        if f.suggested_rewrite:
            lines.append(f"  Suggested rewrite: {f.suggested_rewrite}")
        if f.discriminating_test:
            lines.append(f"  Discriminating test / fix: {f.discriminating_test}")
        lines.append("")

    return "\n".join(lines).rstrip()


def format_result_markdown(result: AuditResult) -> str:
    """Format an AuditResult as a structured Markdown review."""
    lines = [
        f"# Reasoning Audit: {result.document_title}",
        "",
        f"- **Summary:** {result.summary}",
        f"- **Engine:** `{result.metrics.provider}` / `{result.metrics.model}` (`{result.metrics.execution_mode}`)",
        f"- **Context size:** ~{result.metrics.estimated_input_tokens:,} tokens across {result.metrics.section_count} section(s)",
        "",
    ]
    if not result.findings:
        lines.append("No reasoning issues flagged.")
        return "\n".join(lines)

    lines.append("## Findings")
    lines.append("")
    for f in result.findings:
        loc = f.flagged_span.section or "Document"
        if f.flagged_span.line_start:
            loc += f" (L{f.flagged_span.line_start})"
        lines.append(f"### [{f.failure_mode_id}] {f.title}")
        lines.append(
            f"**Layer:** `{f.layer}` | **Severity:** `{f.severity}` | **Status:** `{f.status}` | **Confidence:** {int(f.confidence * 100)}% | **Location:** {loc}"
        )
        lines.append("")
        if f.flagged_span.quote:
            lines.append(f"> {f.flagged_span.quote}")
            lines.append("")
        lines.append(f.explanation)
        lines.append("")
        for rs in f.related_spans:
            lines.append(f"- **Cross-section link ({rs.span.section or 'Document'}):** {rs.note} (`{rs.span.quote[:120]}`)")
        if f.suggested_rewrite:
            lines.append(f"- **Suggested rewrite:** {f.suggested_rewrite}")
        if f.discriminating_test:
            lines.append(f"- **Discriminating test / fix:** {f.discriminating_test}")
        lines.append("")

    return "\n".join(lines).rstrip()


def format_result_html(result: AuditResult) -> str:
    """Emit a self-contained HTML report with inline highlights and finding cards."""
    text = result.text
    ranges = []
    for f in result.findings:
        sp = f.flagged_span
        if sp.start_char >= 0 and sp.end_char > sp.start_char:
            ranges.append((sp.start_char, sp.end_char, f))
    ranges.sort(key=lambda x: x[0])

    doc_parts: list[str] = []
    pos = 0
    for s, e, f in ranges:
        if s < pos:
            continue
        doc_parts.append(html.escape(text[pos:s]))
        doc_parts.append(
            f'<mark class="hl {f.layer}" title="{html.escape(f.failure_mode_id + ": " + f.title)}">'
            f"{html.escape(text[s:e])}</mark>"
        )
        pos = e
    doc_parts.append(html.escape(text[pos:]))

    cards = []
    for f in result.findings:
        rewrite = (
            f'<div class="rewrite"><b>Suggested rewrite:</b> {html.escape(f.suggested_rewrite)}</div>'
            if f.suggested_rewrite
            else ""
        )
        test = (
            f'<div class="test"><b>Discriminating test / fix:</b> {html.escape(f.discriminating_test)}</div>'
            if f.discriminating_test
            else ""
        )
        cards.append(
            f'<div class="card {f.layer}">'
            f'<div class="meta"><b>{html.escape(f.failure_mode_id)}</b> · {html.escape(f.layer)} · {html.escape(f.severity)} · {int(f.confidence * 100)}%</div>'
            f'<h3>{html.escape(f.title)}</h3>'
            f'<p>{html.escape(f.explanation)}</p>'
            f"{rewrite}{test}</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Reasoning Audit — {html.escape(result.document_title)}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; margin: 0; background: #f6f7fb; color: #162032; }}
header {{ background: #fff; border-bottom: 1px solid #dfe4ee; padding: 16px 24px; }}
.grid {{ display: grid; grid-template-columns: 1.35fr 1fr; gap: 20px; padding: 20px 24px; }}
.doc {{ background: #fff; border: 1px solid #dfe4ee; border-radius: 12px; padding: 24px; white-space: pre-wrap; font-family: Georgia, serif; line-height: 1.75; }}
mark.hl {{ padding: 1px 3px; border-radius: 4px; }}
mark.verification {{ background: rgba(220,38,38,.15); border-bottom: 2px solid #dc2626; }}
mark.discovery {{ background: rgba(217,119,6,.17); border-bottom: 2px solid #d97706; }}
mark.structural {{ background: rgba(124,58,237,.15); border-bottom: 2px solid #7c3aed; }}
mark.aggregation {{ background: rgba(13,148,136,.16); border-bottom: 2px solid #0d9488; }}
.card {{ background: #fff; border: 1px solid #dfe4ee; border-left: 4px solid #2563eb; border-radius: 10px; padding: 14px; margin-bottom: 12px; }}
.card.verification {{ border-left-color: #dc2626; }} .card.discovery {{ border-left-color: #d97706; }}
.card.structural {{ border-left-color: #7c3aed; }} .card.aggregation {{ border-left-color: #0d9488; }}
.meta {{ font-size: 12px; color: #5a677d; text-transform: uppercase; }}
.rewrite {{ background: #f0fdf4; border: 1px solid #bbf7d0; padding: 8px; border-radius: 6px; font-size: 13px; margin-top: 8px; }}
.test {{ background: #faf5ff; border: 1px solid #e9d5ff; padding: 8px; border-radius: 6px; font-size: 13px; margin-top: 8px; }}
</style></head><body>
<header><h1>Reasoning Audit: {html.escape(result.document_title)}</h1><p>{html.escape(result.summary)}</p></header>
<div class="grid"><div class="doc">{''.join(doc_parts)}</div><div>{''.join(cards) or '<p>No reasoning issues flagged.</p>'}</div></div>
</body></html>"""


@click.group()
def main() -> None:
    """Reasoning Helper — Grammarly-style scientific reasoning checker (F01-F41)."""


@main.command()
@click.argument("files", nargs=-1, type=click.Path(exists=True, path_type=Path))
@click.option("--provider", type=click.Choice(["heuristic", "gemini", "anthropic", "openai"]), default="heuristic", show_default=True)
@click.option("--model", type=str, default=None, help="Override default model for the chosen provider.")
@click.option("--base-url", type=str, default=None, help="Custom OpenAI-compatible base URL (e.g. Ollama/vLLM).")
@click.option("--kind", "document_kind", type=click.Choice(["auto", "manuscript", "proposal", "code_and_text", "argument"]), default="auto")
@click.option("--format", "output_format", type=click.Choice(["text", "markdown", "json", "html"]), default="text", show_default=True)
@click.option("--output", "-o", type=click.Path(path_type=Path), default=None, help="Write report to file instead of stdout.")
@click.option("--min-confidence", type=float, default=0.45, show_default=True)
def check(
    files: tuple[Path, ...],
    provider: Literal["heuristic", "gemini", "anthropic", "openai"],
    model: str | None,
    base_url: str | None,
    document_kind: Literal["auto", "manuscript", "proposal", "code_and_text", "argument"],
    output_format: Literal["text", "markdown", "json", "html"],
    output: Path | None,
    min_confidence: float,
) -> None:
    """Audit one or more files (e.g. paper.tex analysis.py, or manuscript.pdf). Reads stdin if no files given."""
    if files:
        bundle = ingest_files(list(files), document_kind=document_kind)
    else:
        stdin_text = click.get_text_stream("stdin").read()
        if not stdin_text.strip():
            raise click.UsageError("Provide one or more file paths or pipe text via stdin.")
        bundle = ingest_text(stdin_text, title="stdin", document_kind=document_kind)

    cfg = AuditConfig(
        provider=provider,
        model=model,
        base_url=base_url,
        document_kind=document_kind,
        min_confidence=min_confidence,
    )
    try:
        result = ReasoningChecker().audit(bundle, config=cfg)
    except ProviderError as exc:
        raise click.ClickException(str(exc)) from exc

    if output_format == "json":
        rendered = result.model_dump_json(indent=2)
    elif output_format == "markdown":
        rendered = format_result_markdown(result)
    elif output_format == "html":
        rendered = format_result_html(result)
    else:
        rendered = format_result_text(result)

    if output:
        output.write_text(rendered, encoding="utf-8")
        click.echo(f"Wrote {output_format} report to {output}")
    else:
        click.echo(rendered)


@main.command()
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--port", default=8000, type=int, show_default=True)
def serve(host: str, port: int) -> None:
    """Launch the Grammarly-style Reasoning Helper Web UI."""
    import uvicorn

    from .web.app import app

    click.echo(f"Starting Reasoning Helper Web UI on http://{host}:{port}")
    uvicorn.run(app, host=host, port=port)


@main.command()
@click.option("--provider", type=click.Choice(["heuristic", "gemini", "anthropic", "openai"]), default="heuristic", show_default=True)
@click.option("--model", type=str, default=None)
@click.option("--limit", type=int, default=None, help="Optional limit on number of benchmark cases.")
@click.option("--output", "-o", type=click.Path(path_type=Path), default=None, help="Save JSON benchmark results.")
def benchmark(
    provider: Literal["heuristic", "gemini", "anthropic", "openai"],
    model: str | None,
    limit: int | None,
    output: Path | None,
) -> None:
    """Run the F01-F41 benchmark suite (including clean negative controls)."""
    from benchmarks.evaluate import run_benchmark

    cfg = AuditConfig(provider=provider, model=model)
    rep = run_benchmark(config=cfg, limit=limit)
    payload = json.dumps(rep.to_dict(), indent=2)
    if output:
        output.write_text(payload, encoding="utf-8")
        click.echo(f"Saved benchmark report to {output}")
    else:
        click.echo(
            f"Provider: {rep.provider} ({rep.model})\n"
            f"Cases: {rep.total_cases} ({rep.positive_cases} error cases, {rep.clean_controls} clean controls)\n"
            f"Exact recall:        {rep.exact_recall:.1%}\n"
            f"Acceptable recall:   {rep.acceptable_recall:.1%}\n"
            f"Clean specificity:   {rep.clean_control_specificity:.1%} (FPR: {rep.clean_control_fpr:.1%})\n"
            f"Case precision / F1: {rep.case_precision:.1%} / {rep.case_f1:.1%}\n"
            f"Cross-section links: {rep.cross_section_link_rate:.1%}\n"
            f"Elapsed:             {rep.total_elapsed_seconds:.3f}s"
        )


@main.command()
@click.argument("doc_url_or_id")
@click.argument("extra_files", nargs=-1, type=click.Path(exists=True, path_type=Path))
@click.option("--provider", type=click.Choice(["heuristic", "gemini", "anthropic", "openai"]), default="gemini", show_default=True)
@click.option("--model", type=str, default=None)
@click.option("--fast", "fast_mode", is_flag=True, default=False, help="Use 2-call fast mode (fewer API calls).")
@click.option("--tab", type=str, default=None, help="Optional Google Doc tab ID.")
@click.option("--comment", "post_comments", is_flag=True, default=False, help="Post findings directly onto the Google Doc as anchored comments.")
@click.option("--dry-run", is_flag=True, default=False, help="Preview comments without modifying the Google Doc.")
@click.option("--format", "output_format", type=click.Choice(["text", "markdown", "json", "html"]), default="text", show_default=True)
@click.option("--output", "-o", type=click.Path(path_type=Path), default=None)
def gdoc(
    doc_url_or_id: str,
    extra_files: tuple[Path, ...],
    provider: Literal["heuristic", "gemini", "anthropic", "openai"],
    model: str | None,
    fast_mode: bool,
    tab: str | None,
    post_comments: bool,
    dry_run: bool,
    output_format: Literal["text", "markdown", "json", "html"],
    output: Path | None,
) -> None:
    """Audit a Google Doc by URL or ID (optionally paired with local code files) and optionally post comments."""
    from .gdocs import GoogleDocsError, post_findings_as_comments, read_google_doc

    try:
        _, bundle = read_google_doc(doc_url_or_id, tab=tab, extra_files=list(extra_files) or None)
    except (GoogleDocsError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc

    cfg = AuditConfig(provider=provider, model=model, fast_mode=fast_mode)
    try:
        result = ReasoningChecker().audit(bundle, config=cfg)
    except ProviderError as exc:
        raise click.ClickException(str(exc)) from exc

    if output_format == "json":
        rendered = result.model_dump_json(indent=2)
    elif output_format == "markdown":
        rendered = format_result_markdown(result)
    elif output_format == "html":
        rendered = format_result_html(result)
    else:
        rendered = format_result_text(result)

    if output:
        output.write_text(rendered, encoding="utf-8")
        click.echo(f"Wrote {output_format} report to {output}")
    else:
        click.echo(rendered)

    if post_comments or dry_run:
        summary = post_findings_as_comments(doc_url_or_id, result, tab=tab, dry_run=dry_run)
        mode_lbl = "DRY RUN" if dry_run else "POSTED"
        click.echo(
            f"\n[{mode_lbl}] Google Doc comments: {summary['posted_count']} added, "
            f"{summary['skipped_duplicates']} duplicate(s) skipped, {summary['failed_count']} failed."
        )


@main.command("import-gdoc")
@click.argument("source")
@click.argument("extra_files", nargs=-1, type=click.Path(exists=True, path_type=Path))
@click.option("--title", type=str, default=None, help="Custom Google Doc title (defaults to paper/page title).")
@click.option("--provider", type=click.Choice(["heuristic", "gemini", "anthropic", "openai"]), default="gemini", show_default=True)
@click.option("--model", type=str, default=None)
@click.option("--fast/--full", "fast_mode", default=True, show_default=True, help="Use fast 2-call mode (default) or full 4-stage mode.")
@click.option("--comment/--no-comment", "post_comments", default=True, show_default=True, help="Post verified findings as native anchored comments on the new Google Doc.")
@click.option("--dry-run", is_flag=True, default=False, help="Convert and audit locally without creating a Google Doc.")
@click.option("--format", "output_format", type=click.Choice(["text", "markdown", "json", "html"]), default="text", show_default=True)
@click.option("--output", "-o", type=click.Path(path_type=Path), default=None, help="Optional file path to also save the local report.")
def import_gdoc(
    source: str,
    extra_files: tuple[Path, ...],
    title: str | None,
    provider: Literal["heuristic", "gemini", "anthropic", "openai"],
    model: str | None,
    fast_mode: bool,
    post_comments: bool,
    dry_run: bool,
    output_format: Literal["text", "markdown", "json", "html"],
    output: Path | None,
) -> None:
    """Filter a local PDF/DOCX/text file or full-text web URL into an audited Google Doc with comments."""
    from .gdocs import GoogleDocsError, import_and_audit_to_gdoc
    from .web_import import SourceFetchError

    cfg = AuditConfig(provider=provider, model=model, fast_mode=fast_mode)
    try:
        outcome = import_and_audit_to_gdoc(
            source,
            extra_files=list(extra_files) or None,
            config=cfg,
            title=title,
            dry_run=dry_run,
            post_comments=post_comments,
        )
    except (SourceFetchError, GoogleDocsError, ProviderError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc

    result: AuditResult = outcome["result"]
    if output_format == "json":
        rendered = json.dumps(
            {
                "title": outcome["title"],
                "source_type": outcome["source_type"],
                "source_ref": outcome["source_ref"],
                "doc_id": outcome["doc_id"],
                "link": outcome["link"],
                "comment_summary": outcome["comment_summary"],
                "audit": result.model_dump(mode="json"),
            },
            indent=2,
        )
    elif output_format == "markdown":
        rendered = format_result_markdown(result)
    elif output_format == "html":
        rendered = format_result_html(result)
    else:
        rendered = format_result_text(result)

    if output:
        output.write_text(rendered, encoding="utf-8")
        click.echo(f"Wrote {output_format} report to {output}")
    else:
        click.echo(rendered)

    if outcome["link"]:
        cs = outcome["comment_summary"] or {}
        click.echo(f"\n[GOOGLE DOC] {outcome['title']}: {outcome['link']}")
        click.echo(
            f"[COMMENTS] {cs.get('posted_count', 0)} added, "
            f"{cs.get('skipped_duplicates', 0)} duplicate(s) skipped, "
            f"{cs.get('failed_count', 0)} failed."
        )
    else:
        click.echo(
            f"\n[DRY RUN] Converted {outcome['source_type']} '{outcome['title']}' "
            f"({len(outcome['markdown']):,} chars Markdown) — no Google Doc created."
        )


@main.command("annotate-pdf")
@click.argument("source")
@click.argument("extra_files", nargs=-1, type=click.Path(exists=True, path_type=Path))
@click.option("--output", "-o", type=click.Path(path_type=Path), default=None, help="Output annotated PDF path (default: <name>_audited.pdf).")
@click.option("--provider", type=click.Choice(["heuristic", "gemini", "anthropic", "openai"]), default="gemini", show_default=True)
@click.option("--model", type=str, default=None)
@click.option("--fast/--full", "fast_mode", default=True, show_default=True, help="Use fast 2-call mode (default) or full 4-stage mode.")
@click.option("--summary-note/--no-summary-note", "add_summary_note", default=True, show_default=True, help="Add an Audit Summary sticky note on page 1.")
@click.option("--format", "output_format", type=click.Choice(["text", "markdown", "json"]), default="text", show_default=True)
def annotate_pdf_cmd(
    source: str,
    extra_files: tuple[Path, ...],
    output: Path | None,
    provider: Literal["heuristic", "gemini", "anthropic", "openai"],
    model: str | None,
    fast_mode: bool,
    add_summary_note: bool,
    output_format: Literal["text", "markdown", "json"],
) -> None:
    """Directly highlight a local or web PDF and attach native PDF popup comments (requires PyMuPDF)."""
    from .pdf_annotate import PdfAnnotateError, audit_and_annotate_pdf

    cfg = AuditConfig(provider=provider, model=model, fast_mode=fast_mode)
    try:
        outcome = audit_and_annotate_pdf(
            source,
            output_path=output,
            extra_files=list(extra_files) or None,
            config=cfg,
            add_summary_note=add_summary_note,
        )
    except (PdfAnnotateError, ProviderError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc

    result: AuditResult = outcome["result"]
    ann = outcome["annotation_summary"]
    if output_format == "json":
        click.echo(
            json.dumps(
                {
                    "title": outcome["title"],
                    "output_path": outcome["output_path"],
                    "annotation_summary": ann,
                    "audit": result.model_dump(mode="json"),
                },
                indent=2,
            )
        )
        return

    rendered = format_result_markdown(result) if output_format == "markdown" else format_result_text(result)
    click.echo(rendered)
    click.echo(f"\n[ANNOTATED PDF] Saved: {outcome['output_path']}")
    click.echo(
        f"[PDF ANNOTATIONS] {ann['highlighted_count']} inline highlight(s), "
        f"{ann['sticky_note_count']} margin sticky note(s) across {ann['page_count']} page(s)."
    )
    for warn in ann.get("compatibility_warnings", []):
        click.echo(f"[PDF COMPATIBILITY NOTE] {warn}")


@main.command()
@click.option("--layer", type=click.Choice(["discovery", "verification", "structural", "aggregation"]), default=None)
@click.option("--search", "-s", type=str, default="")
def catalog(layer: str | None, search: str) -> None:
    """Inspect and search all 41 failure modes parsed from FAILURE_MODES.md."""
    cat = load_default_catalog()
    modes = cat.search(search) if search else cat.all()
    if layer:
        modes = [m for m in modes if m.layer == layer]
    for m in modes:
        click.echo(f"{m.id} [{m.layer}/{m.primary_harm}] {m.title}")
    click.echo(f"\nTotal: {len(modes)} failure mode(s)")


if __name__ == "__main__":
    main()
