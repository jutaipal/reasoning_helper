"""Executable benchmark runner for evaluating the Reasoning Checker on F01-F41 + clean controls.

Measures:
- Recall (exact ID hit rate & acceptable-set hit rate on positive cases)
- Clean-control specificity / False Positive Rate (FPR)
- Precision & F1 across case-level detection
- Cross-section span linkage rate
- Latency & token provenance
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from reasoning_checker.engine import ReasoningChecker
from reasoning_checker.ingest import ingest_text
from reasoning_checker.models import AuditConfig


DEFAULT_CASES_PATH = Path(__file__).resolve().parent / "cases.jsonl"


@dataclass
class BenchmarkCase:
    id: str
    title: str
    document_kind: str
    expected_failure_modes: list[str]
    acceptable_failure_modes: list[str]
    is_clean_control: bool
    requires_cross_section: bool
    text: str


@dataclass
class CaseOutcome:
    case_id: str
    title: str
    is_clean_control: bool
    expected_modes: list[str]
    predicted_modes: list[str]
    exact_hit: bool
    acceptable_hit: bool
    false_alarm: bool
    linked_cross_section: bool
    elapsed_seconds: float
    finding_count: int


@dataclass
class BenchmarkReport:
    provider: str
    model: str
    total_cases: int
    positive_cases: int
    clean_controls: int
    exact_recall: float
    acceptable_recall: float
    clean_control_specificity: float
    clean_control_fpr: float
    case_precision: float
    case_f1: float
    cross_section_link_rate: float
    total_elapsed_seconds: float
    total_prompt_tokens: int
    total_completion_tokens: int
    outcomes: list[CaseOutcome] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_benchmark_cases(path: Path | None = None) -> list[BenchmarkCase]:
    target = path or DEFAULT_CASES_PATH
    cases: list[BenchmarkCase] = []
    for line in target.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        raw = json.loads(line)
        cases.append(BenchmarkCase(**raw))
    return cases


def run_benchmark(
    config: AuditConfig | None = None,
    cases_path: Path | None = None,
    api_key: str | None = None,
    limit: int | None = None,
) -> BenchmarkReport:
    """Run the benchmark suite and compute precision, recall, specificity, and cross-section linkage."""
    cfg = config or AuditConfig(provider="heuristic")
    checker = ReasoningChecker()
    cases = load_benchmark_cases(cases_path)
    if limit is not None:
        cases = cases[:limit]

    t0 = time.perf_counter()
    outcomes: list[CaseOutcome] = []
    total_prompt = 0
    total_completion = 0
    model_used = cfg.model or cfg.provider

    for case in cases:
        bundle = ingest_text(case.text, title=case.title, document_kind=case.document_kind)  # type: ignore[arg-type]
        result = checker.audit(bundle, config=cfg, api_key=api_key)
        model_used = result.metrics.model
        total_prompt += result.metrics.prompt_tokens
        total_completion += result.metrics.completion_tokens

        pred_ids = sorted({f.failure_mode_id for f in result.findings})
        expected_set = set(case.expected_failure_modes)
        acceptable_set = set(case.acceptable_failure_modes or case.expected_failure_modes)

        if case.is_clean_control:
            exact_hit = False
            acceptable_hit = False
            false_alarm = len(pred_ids) > 0
        else:
            exact_hit = bool(expected_set & set(pred_ids))
            acceptable_hit = bool(acceptable_set & set(pred_ids))
            false_alarm = False

        linked = any(len(f.related_spans) > 0 for f in result.findings)
        outcomes.append(
            CaseOutcome(
                case_id=case.id,
                title=case.title,
                is_clean_control=case.is_clean_control,
                expected_modes=case.expected_failure_modes,
                predicted_modes=pred_ids,
                exact_hit=exact_hit,
                acceptable_hit=acceptable_hit,
                false_alarm=false_alarm,
                linked_cross_section=linked,
                elapsed_seconds=result.metrics.elapsed_seconds,
                finding_count=len(result.findings),
            )
        )

    pos = [o for o in outcomes if not o.is_clean_control]
    neg = [o for o in outcomes if o.is_clean_control]
    tp = sum(1 for o in pos if o.acceptable_hit)
    exact_tp = sum(1 for o in pos if o.exact_hit)
    fp = sum(1 for o in neg if o.false_alarm)
    tn = len(neg) - fp

    exact_recall = exact_tp / len(pos) if pos else 1.0
    acceptable_recall = tp / len(pos) if pos else 1.0
    specificity = tn / len(neg) if neg else 1.0
    fpr = fp / len(neg) if neg else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    f1 = (2 * precision * acceptable_recall / (precision + acceptable_recall)) if (precision + acceptable_recall) > 0 else 0.0

    xs_cases = [c for c in cases if c.requires_cross_section and not c.is_clean_control]
    xs_ids = {c.id for c in xs_cases}
    xs_linked = sum(1 for o in outcomes if o.case_id in xs_ids and o.linked_cross_section)
    xs_rate = xs_linked / len(xs_cases) if xs_cases else 0.0

    return BenchmarkReport(
        provider=cfg.provider,
        model=model_used,
        total_cases=len(outcomes),
        positive_cases=len(pos),
        clean_controls=len(neg),
        exact_recall=round(exact_recall, 4),
        acceptable_recall=round(acceptable_recall, 4),
        clean_control_specificity=round(specificity, 4),
        clean_control_fpr=round(fpr, 4),
        case_precision=round(precision, 4),
        case_f1=round(f1, 4),
        cross_section_link_rate=round(xs_rate, 4),
        total_elapsed_seconds=round(time.perf_counter() - t0, 4),
        total_prompt_tokens=total_prompt,
        total_completion_tokens=total_completion,
        outcomes=outcomes,
    )


if __name__ == "__main__":
    rep = run_benchmark()
    print(json.dumps(rep.to_dict(), indent=2))
