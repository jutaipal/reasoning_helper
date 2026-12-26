"""Reasoning Checker: long-context scientific reasoning linter and suggestion tool.

Grounded in FAILURE_MODES.md (F01-F41) and REASONING_LAYERS.md.
"""

from .catalog import FailureMode, FailureModeCatalog, load_default_catalog
from .engine import ReasoningChecker, check_text
from .ingest import DocumentBundle, DocumentSection, ingest_files, ingest_text
from .models import (
    AuditConfig,
    AuditResult,
    ClaimRecord,
    EvidenceMap,
    Finding,
    RelatedSpan,
    TextSpan,
)

__all__ = [
    "AuditConfig",
    "AuditResult",
    "ClaimRecord",
    "DocumentBundle",
    "DocumentSection",
    "EvidenceMap",
    "FailureMode",
    "FailureModeCatalog",
    "Finding",
    "ReasoningChecker",
    "RelatedSpan",
    "TextSpan",
    "check_text",
    "ingest_files",
    "ingest_text",
    "load_default_catalog",
]
