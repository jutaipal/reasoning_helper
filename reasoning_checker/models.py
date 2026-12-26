"""Core Pydantic data models for documents, evidence maps, and reasoning findings."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


LayerType = Literal["discovery", "verification", "structural", "aggregation"]
SeverityType = Literal["critical", "major", "minor", "suggestion"]
FindingStatus = Literal[
    "verified_error",
    "likely_issue",
    "unresolved_question",
    "discovery_opportunity",
]
DocumentKind = Literal[
    "manuscript",
    "proposal",
    "code_and_text",
    "argument",
    "auto",
]


class TextSpan(BaseModel):
    """Exact character-offset span anchored in the normalized document text."""

    quote: str = Field(..., description="Verbatim excerpt from the document.")
    start_char: int = Field(-1, description="0-indexed inclusive start character offset (-1 if unanchored).")
    end_char: int = Field(-1, description="0-indexed exclusive end character offset (-1 if unanchored).")
    line_start: int | None = Field(None, description="1-indexed starting line number.")
    line_end: int | None = Field(None, description="1-indexed ending line number.")
    section: str | None = Field(None, description="Section title or file name containing this span.")


class RelatedSpan(BaseModel):
    """A cross-document evidence span linked to a finding (e.g., Methods or Code contradicting Discussion)."""

    role: Literal["contradicting_evidence", "missing_context", "code_implementation", "supporting_context"] = (
        "contradicting_evidence"
    )
    note: str = Field(..., description="Why this remote span matters for the flagged claim.")
    span: TextSpan


class Finding(BaseModel):
    """A single spotted scientific reasoning error or discovery opportunity."""

    id: str = Field(..., description="Unique finding identifier within the audit.")
    failure_mode_id: str = Field(..., description="Failure mode ID from FAILURE_MODES.md (e.g. F09, F17).")
    failure_mode_title: str = Field(..., description="Human-readable title of the failure mode.")
    layer: LayerType = Field(..., description="Reasoning layer: verification, discovery, structural, or aggregation.")
    severity: SeverityType = Field(..., description="Impact severity.")
    status: FindingStatus = Field(..., description="Epistemic status following REASONING_LAYERS.md.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Calibrated confidence score in [0, 1].")
    title: str = Field(..., description="Short headline summarizing the issue.")
    explanation: str = Field(..., description="Concrete diagnosis referencing the document's actual methods/data.")
    flagged_span: TextSpan
    related_spans: list[RelatedSpan] = Field(
        default_factory=list,
        description="Remote spans in Methods, Results, or Code that establish or contextualize this finding.",
    )
    suggested_rewrite: str | None = Field(
        None,
        description="Optional Grammarly-style drop-in replacement for flagged_span.quote.",
    )
    discriminating_test: str | None = Field(
        None,
        description="Methodological fix, control, or discriminating experiment when wording alone cannot fix the flaw.",
    )
    caveat_check: str | None = Field(
        None,
        description="Result of checking whether the document already addresses or qualifies this caveat elsewhere.",
    )
    source: Literal["llm", "heuristic", "hybrid"] = "llm"


class ClaimRecord(BaseModel):
    """A major scientific claim extracted during Stage 1 (Formalisation)."""

    claim: str
    claim_type: Literal["measurement", "association", "prediction", "causation", "mechanism", "null_impossibility"]
    section: str | None = None
    quote: str = ""
    evidence_summary: str = ""


class EvidenceMap(BaseModel):
    """Whole-document structured representation built before auditing individual claims."""

    document_kind: str = "manuscript"
    sections_detected: list[str] = Field(default_factory=list)
    claims: list[ClaimRecord] = Field(default_factory=list)
    experimental_units: list[str] = Field(default_factory=list)
    selection_and_preprocessing: list[str] = Field(default_factory=list)
    statistical_methods: list[str] = Field(default_factory=list)
    independence_assumptions: list[str] = Field(default_factory=list)
    null_controls: list[str] = Field(default_factory=list)
    code_artifacts: list[str] = Field(default_factory=list)


class AuditConfig(BaseModel):
    """Configuration options for running the reasoning checker."""

    provider: Literal["heuristic", "gemini", "anthropic", "openai"] = "heuristic"
    model: str | None = None
    base_url: str | None = None
    document_kind: DocumentKind = "auto"
    enable_discovery_lens: bool = True
    enable_verification_lens: bool = True
    enable_structural_lens: bool = True
    enable_precision_filter: bool = True
    fast_mode: bool = False
    include_heuristic_seeds: bool = True
    min_confidence: float = Field(0.45, ge=0.0, le=1.0)
    max_context_tokens: int = Field(200_000, ge=4_000)
    chunk_overlap_chars: int = Field(2_000, ge=0)
    temperature: float = Field(0.1, ge=0.0, le=1.0)


class AuditMetrics(BaseModel):
    """Runtime provenance and token statistics."""

    provider: str
    model: str
    execution_mode: Literal["offline_heuristic", "full_context_llm", "hierarchical_map_reduce_llm"]
    estimated_input_tokens: int
    total_chars: int
    section_count: int
    chunk_count: int = 1
    api_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    elapsed_seconds: float = 0.0
    filtered_false_positives: int = 0


class AuditResult(BaseModel):
    """Complete output of a reasoning check run."""

    document_title: str
    source_files: list[str] = Field(default_factory=list)
    text: str = Field(..., description="Normalized full text against which spans are anchored.")
    evidence_map: EvidenceMap
    findings: list[Finding] = Field(default_factory=list)
    summary: str = ""
    metrics: AuditMetrics
    warnings: list[str] = Field(default_factory=list)
