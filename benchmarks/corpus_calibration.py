"""Generic anonymized corpus calibration runner for local directories of manuscripts/notebooks.

Audits local files (.md, .txt, .tex, .pdf, .ipynb, .py) and emits strictly aggregate
summary statistics without storing or printing article identifiers or verbatim excerpts.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from reasoning_checker import ReasoningChecker, ingest_files
from reasoning_checker.models import AuditConfig

_SUPPORTED_EXTS = {".md", ".txt", ".tex", ".pdf", ".ipynb", ".py", ".r", ".R"}


def run_anonymized_corpus_audit(
    corpus_dir: Path,
    config: AuditConfig | None = None,
    api_key: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """Audit all supported files in `corpus_dir` and return anonymized aggregate summary stats."""
    cfg = config or AuditConfig(provider="heuristic")
    checker = ReasoningChecker()

    files = sorted(
        p for p in corpus_dir.iterdir() if p.is_file() and p.suffix in _SUPPORTED_EXTS
    )
    if limit is not None:
        files = files[:limit]

    total_tokens = 0
    total_findings = 0
    docs_with_findings = 0
    by_mode: Counter[str] = Counter()
    by_layer: Counter[str] = Counter()
    by_severity: Counter[str] = Counter()
    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_elapsed = 0.0
    cross_linked_findings = 0

    for path in files:
        bundle = ingest_files([path])
        res = checker.audit(bundle, config=cfg, api_key=api_key)
        total_tokens += bundle.estimated_tokens
        total_elapsed += res.metrics.elapsed_seconds
        total_prompt_tokens += res.metrics.prompt_tokens
        total_completion_tokens += res.metrics.completion_tokens

        if res.findings:
            docs_with_findings += 1
        total_findings += len(res.findings)
        for f in res.findings:
            by_mode[f.failure_mode_id] += 1
            by_layer[f.layer] += 1
            by_severity[f.severity] += 1
            if f.related_spans:
                cross_linked_findings += 1

    n_docs = len(files)
    return {
        "provider": cfg.provider,
        "model": cfg.model or cfg.provider,
        "documents_audited": n_docs,
        "total_estimated_tokens": total_tokens,
        "mean_tokens_per_document": round(total_tokens / n_docs, 1) if n_docs else 0.0,
        "documents_with_findings": docs_with_findings,
        "documents_clean": n_docs - docs_with_findings,
        "total_findings": total_findings,
        "mean_findings_per_document": round(total_findings / n_docs, 3) if n_docs else 0.0,
        "cross_linked_findings": cross_linked_findings,
        "findings_by_layer": dict(sorted(by_layer.items())),
        "findings_by_severity": dict(sorted(by_severity.items())),
        "findings_by_failure_mode": dict(sorted(by_mode.items())),
        "total_prompt_tokens": total_prompt_tokens,
        "total_completion_tokens": total_completion_tokens,
        "total_elapsed_seconds": round(total_elapsed, 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run anonymized reasoning calibration on a local folder.")
    parser.add_argument("corpus_dir", type=Path, help="Local directory containing manuscripts/notebooks.")
    parser.add_argument("--provider", choices=["heuristic", "gemini", "anthropic", "openai"], default="heuristic")
    parser.add_argument("--model", type=str, default=None)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    cfg = AuditConfig(provider=args.provider, model=args.model)
    summary = run_anonymized_corpus_audit(args.corpus_dir, config=cfg, limit=args.limit)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
