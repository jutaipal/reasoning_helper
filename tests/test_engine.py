"""Tests for the 4-stage layered ReasoningChecker engine (heuristic, full-context LLM, map-reduce LLM)."""

from __future__ import annotations

from typing import Any

from benchmarks.evaluate import run_benchmark
from reasoning_checker.engine import ReasoningChecker, check_text
from reasoning_checker.ingest import ingest_text
from reasoning_checker.models import AuditConfig
from reasoning_checker.providers import LLMProvider, LLMResponse


class MockLLMProvider(LLMProvider):
    """Deterministic mock LLM provider returning scripted JSON responses per call."""

    provider_name = "gemini"

    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self.model = "mock-long-context-v1"
        self._responses = list(responses)
        self.calls: list[tuple[str, str]] = []

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_output_tokens: int = 8192,
    ) -> LLMResponse:
        self.calls.append((system_prompt, user_prompt))
        idx = min(len(self.calls) - 1, len(self._responses) - 1)
        return LLMResponse(
            data=self._responses[idx],
            raw_text="{}",
            prompt_tokens=1000,
            completion_tokens=200,
            model=self.model,
        )


def test_full_context_4stage_llm_pipeline_and_fp_filter() -> None:
    doc = (
        "# Study\n\n"
        "## Abstract\n"
        "Drug A cures condition Z.\n\n"
        "## Methods\n"
        "We performed an observational survey of 100 patients.\n"
    )
    bundle = ingest_text(doc, title="Mock Paper")

    mock = MockLLMProvider(
        responses=[
            # Stage 1: EvidenceMap
            {
                "document_kind": "manuscript",
                "claims": [
                    {
                        "claim": "Drug A cures condition Z",
                        "claim_type": "causation",
                        "section": "Abstract",
                        "quote": "Drug A cures condition Z.",
                    }
                ],
                "experimental_units": ["100 patients"],
                "statistical_methods": ["observational survey"],
            },
            # Stage 2: 2 candidate findings (1 real, 1 bogus false positive)
            {
                "summary": "Initial audit found 2 candidates.",
                "findings": [
                    {
                        "failure_mode_id": "F15",
                        "severity": "critical",
                        "status": "verified_error",
                        "confidence": 0.92,
                        "title": "Causal claim from observational survey",
                        "explanation": "Abstract claims cure while Methods is an observational survey.",
                        "flagged_quote": "Drug A cures condition Z.",
                        "flagged_section": "Abstract",
                        "related_spans": [
                            {
                                "role": "contradicting_evidence",
                                "note": "Methods specifies an observational survey.",
                                "quote": "We performed an observational survey of 100 patients.",
                                "section": "Methods",
                            }
                        ],
                        "suggested_rewrite": "Drug A use was associated with improved condition Z outcomes.",
                        "discriminating_test": "Run a randomized controlled trial.",
                    },
                    {
                        "failure_mode_id": "F01",
                        "severity": "minor",
                        "status": "unresolved_question",
                        "confidence": 0.55,
                        "title": "Pedantic UMI complaint",
                        "explanation": "No UMIs mentioned.",
                        "flagged_quote": "100 patients",
                    },
                ],
            },
            # Stage 3: Precision filter drops F01 and keeps F15
            {
                "summary": "1 verified causal overclaim after filtering 1 false alarm.",
                "dropped_count": 1,
                "kept_findings": [
                    {
                        "failure_mode_id": "F15",
                        "severity": "critical",
                        "status": "verified_error",
                        "confidence": 0.93,
                        "title": "Causal claim from observational survey",
                        "explanation": "Abstract claims cure while Methods is an observational survey.",
                        "flagged_quote": "Drug A cures condition Z.",
                        "flagged_section": "Abstract",
                        "related_spans": [
                            {
                                "role": "contradicting_evidence",
                                "note": "Methods specifies an observational survey.",
                                "quote": "We performed an observational survey of 100 patients.",
                                "section": "Methods",
                            }
                        ],
                        "suggested_rewrite": "Drug A use was associated with improved condition Z outcomes.",
                        "discriminating_test": "Run a randomized controlled trial.",
                        "caveat_check": "Verified no interventional design or causal disclaimer exists.",
                    }
                ],
            },
        ]
    )

    checker = ReasoningChecker(provider_override=mock)
    res = checker.audit(bundle, config=AuditConfig(provider="gemini", enable_precision_filter=True))

    assert res.metrics.execution_mode == "full_context_llm"
    assert res.metrics.api_calls == 3
    assert res.metrics.filtered_false_positives == 1
    assert len(res.findings) == 1
    f = res.findings[0]
    assert f.failure_mode_id == "F15"
    assert f.flagged_span.start_char >= 0
    assert f.flagged_span.section == "Abstract"
    assert len(f.related_spans) == 1
    assert f.related_spans[0].span.section == "Methods"
    assert f.related_spans[0].span.start_char >= 0


def test_hierarchical_map_reduce_triggers_above_context_limit() -> None:
    # Build a document of ~12,000 tokens and force max_context_tokens=6000
    long_doc = "\n\n".join(
        f"## Section {i}\n" + ("Scientific observation detail across cohort samples. " * 60)
        for i in range(15)
    )
    bundle = ingest_text(long_doc, title="Huge Supplement")
    mock = MockLLMProvider(
        responses=[
            {"document_kind": "manuscript", "claims": [], "statistical_methods": ["regression"]},
        ]
    )
    checker = ReasoningChecker(provider_override=mock)
    res = checker.audit(
        bundle,
        config=AuditConfig(
            provider="gemini",
            max_context_tokens=6000,
            enable_precision_filter=False,
            include_heuristic_seeds=False,
        ),
    )
    assert res.metrics.execution_mode == "hierarchical_map_reduce_llm"
    assert res.metrics.chunk_count >= 2
    assert res.metrics.api_calls == res.metrics.chunk_count * 2


def test_heuristic_benchmark_zero_false_positives_on_clean_controls() -> None:
    report = run_benchmark(config=AuditConfig(provider="heuristic"))
    assert report.clean_controls == 5
    assert report.clean_control_fpr == 0.0
    assert report.clean_control_specificity == 1.0
    assert report.case_precision == 1.0
    assert report.exact_recall >= 0.70  # 14/19 positive cases including 5 hard semantic LLM-only cases


def test_check_text_convenience_function() -> None:
    res = check_text("We tested 40 genes and 3 had p < 0.05.")
    assert any(f.failure_mode_id == "F16" for f in res.findings)


def test_real_paper_calibration_invariants() -> None:
    # 1. Cross-cell notebook global mean imputation leakage
    nb_like = (
        "# Clinical Classifier\n## Results\nOur model achieved accuracy at 96%.\n"
        "## Cell 1 (Code - python)\n```python\ndf.fillna(df.mean(), inplace=True)\n```\n"
        "## Cell 2 (Code - python)\n```python\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)\n```\n"
    )
    res_nb = check_text(nb_like)
    f17s = [f for f in res_nb.findings if f.failure_mode_id == "F17"]
    assert len(f17s) == 1
    assert "imputation" in f17s[0].title.lower()
    assert any(rs.span.section and "Cell 2" in rs.span.section for rs in f17s[0].related_spans)

    # 2. 1-row-per-subject ID column without repeated measures should NOT trigger grouped-split FP
    one_row_per_patient = (
        "# Tabular Cohort\n## Methods\nWe included 500 subjects (one record per subject with Patient_ID).\n"
        "```python\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)\n```\n"
    )
    res_tab = check_text(one_row_per_patient)
    assert not any(f.failure_mode_id == "F17" for f in res_tab.findings)

    # 3. Intro noun "cause/causes" and SHAP "drives the model" must NOT trigger F15 false positives
    intro_and_shap = (
        "# Diagnostic Model\n## Introduction\nCondition Z is a leading cause of mortality, and given the multiple causes of disease, biomarkers are needed.\n"
        "## Methods\nThis retrospective study analyzed 500 patients.\n"
        "## Model interpretability\nHigh biomarker values yielded positive SHAP values, suggesting this drives the model toward a positive classification.\n"
    )
    res_fp = check_text(intro_and_shap)
    assert not any(f.failure_mode_id == "F15" for f in res_fp.findings)

    # 4. Prose-level test-set hyperparameter tuning triggers F17
    test_tune = (
        "# ML Diagnosis\n## Results\nThe linear kernel parameter c was varied and the best testing accuracy was found at c = 1.0.\n"
    )
    res_tune = check_text(test_tune)
    assert any(f.failure_mode_id == "F17" for f in res_tune.findings)

    # 5. F09 anchors strictly to p > 0.05 (never p < 0.05) and links power calculation
    f09_doc = (
        "# Synthetic Morphology Study\n## Statistics\nWe powered the study to detect a difference of 30% in arbor complexity.\n"
        "## Results\nInteraction was significant (p = 0.0002), while total length was p = 0.5440. "
        "Loss of GeneX does not affect arbor complexity in Region B.\n"
    )
    res_f09 = check_text(f09_doc)
    f09s = [f for f in res_f09.findings if f.failure_mode_id == "F09"]
    assert len(f09s) == 1
    assert any("0.5440" in rs.span.quote for rs in f09s[0].related_spans)
    assert any("30%" in rs.span.quote for rs in f09s[0].related_spans)


def test_fast_mode_and_json_repair() -> None:
    from reasoning_checker.providers import extract_json_object

    # Trailing commas inside model JSON should repair cleanly
    repaired = extract_json_object('```json\n{"summary": "ok", "findings": [1, 2,],}\n```')
    assert repaired["summary"] == "ok"
    assert repaired["findings"] == [1, 2]

    # fast_mode=True should combine Stage 1+2 into 1 call and skip Stage 3 when findings are empty
    bundle = ingest_text("# Clean Study\n## Methods\nRandomized trial.\n## Results\nEffect was +0.4 (95% CI 0.2-0.6).")
    mock = MockLLMProvider(
        responses=[
            {
                "summary": "Clean randomized study.",
                "evidence_map": {"document_kind": "manuscript", "claims": [], "statistical_methods": ["RCT"]},
                "findings": [],
            }
        ]
    )
    checker = ReasoningChecker(provider_override=mock)
    res = checker.audit(bundle, config=AuditConfig(provider="gemini", fast_mode=True, include_heuristic_seeds=False))
    assert res.metrics.api_calls == 1
    assert len(res.findings) == 0
