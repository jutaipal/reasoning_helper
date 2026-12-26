"""4-stage layered scientific reasoning checker engine.

Implements REASONING_LAYERS.md over long-context documents:
  Stage 1: Formalisation — extract whole-document EvidenceMap (claims, units, selection, stats, code).
  Stage 2: Asymmetric Dual-Lens Audit — run Verification (FP), Discovery (FN), and Structural checks
           against FAILURE_MODES.md (F01-F41) with full cross-section visibility.
  Stage 3: Adversarial Precision Filter — verify quotes, check whether caveats already exist elsewhere
           in the document, remove false alarms, and calibrate epistemic status.
  Stage 4: Exact Span Anchoring — bind flagged claims and cross-section evidence links to exact
           character and line coordinates for Grammarly-style UI and diffs.
"""

from __future__ import annotations

import json
import time
from typing import Any

from .catalog import FailureModeCatalog, load_default_catalog
from .heuristics import run_heuristic_audit
from .ingest import DocumentBundle, anchor_span, chunk_document, ingest_text
from .models import (
    AuditConfig,
    AuditMetrics,
    AuditResult,
    ClaimRecord,
    EvidenceMap,
    Finding,
    LayerType,
    RelatedSpan,
)
from .providers import (
    DEFAULT_CONTEXT_LIMITS,
    DEFAULT_MODELS,
    LLMProvider,
    build_provider,
)

_STAGE1_SYSTEM = """You are Stage 1 (Formalisation) of a scientific reasoning checker grounded in REASONING_LAYERS.md.
Your job is to build an accurate, compact, whole-document EvidenceMap before any errors are judged.
Pay special attention to cross-section structure:
- What claims are made in Title/Abstract/Results/Discussion, and what type is each claim
  (measurement, association, prediction, causation, mechanism, null_impossibility)?
- What are the true biological/experimental units vs. sub-replicates/technical replicates?
- What selection, filtering, alignment, clustering, or preprocessing steps are applied (including in any code)?
- What statistical tests, multiple-testing corrections, equivalence bounds, power calculations, or train/test splits are used?
- What independence assumptions or matched null controls are present?

Return a JSON object matching this exact schema:
{
  "document_kind": "manuscript|proposal|code_and_text|argument",
  "claims": [
    {"claim": "...", "claim_type": "measurement|association|prediction|causation|mechanism|null_impossibility", "section": "...", "quote": "exact verbatim quote", "evidence_summary": "..."}
  ],
  "experimental_units": ["..."],
  "selection_and_preprocessing": ["..."],
  "statistical_methods": ["..."],
  "independence_assumptions": ["..."],
  "null_controls": ["..."],
  "code_artifacts": ["..."]
}"""

_STAGE2_SYSTEM = """You are Stage 2 (Layered Scientific Reasoning Audit) of a "Grammarly for Science & Reasoning" tool.
You are auditing a scientific document (which may include paired analysis code or Jupyter notebooks) using the FAILURE_MODES.md catalog (F01-F41).

Core scientific principles (calibrated on real published papers):
1. Cross-section & cross-cell checking is your superpower: compare Abstract/Discussion claims directly against Methods, Results, Figures, and paired Code across ALL notebook cells in execution order.
2. Check specifically for subtle real-world flaws:
   - Global imputation (`df.fillna(df.mean())`), scaling (`StandardScaler`), oversampling (`SMOTE`/`ADASYN`), or feature selection occurring in an earlier notebook cell BEFORE `train_test_split` / CV (`F17`).
   - Test-set tuning: varying hyperparameters, feature counts, CV fold `k`, or test split ratios directly to maximize reported test accuracy (`F17`/`F16`).
   - Code-vs-Methods discrepancies (e.g., paper states a feature was excluded or a split was stratified, while paired code does the opposite).
   - Non-significant results declared as "does not affect" / "unchanged" when study power only covers large effects and no equivalence test (TOST/ROPE) was run (`F09`).
3. Separate Verification (prevent false positives / overstated claims) from Discovery (prevent false negatives / premature dismissal, OFAT dogma, false dichotomies, assumed trade-offs) and Structural/Aggregation issues.
4. Avoid real-paper false positives:
   - Do NOT flag textbook background statements in Introduction/Background (or noun phrases like "leading cause of death" / "multiple causes of disease") as the authors' own observational causal overclaims.
   - Do NOT flag meta-science, statistics primers, or methodology papers merely because they quote or critique examples of pseudoreplication or p-value misuse.
   - Do NOT flag a `Patient_ID` column for grouped-split leakage unless multiple rows/cells/visits exist per patient (1 row per patient is independent across patients).
   - If the document already includes proper equivalence bounds (TOST), mixed-effects models, matched nulls, train-only preprocessing + external validation, or explicit causal disclaimers, return an empty or minimal findings list.
5. Every finding MUST include:
   - An EXACT verbatim substring `flagged_quote` copied character-for-character from the document so it can be highlighted inline.
   - Optional `related_spans`: exact verbatim quotes from OTHER sections or code cells that contradict or contextualize the flagged quote!
   - A concise, concrete `suggested_rewrite` when an in-place wording correction improves accuracy, AND/OR a `discriminating_test` when a methodological fix/control/experiment is required.

Return ONLY a JSON object with this schema:
{
  "summary": "2-3 sentence executive summary of the document's reasoning quality.",
  "findings": [
    {
      "failure_mode_id": "F09",
      "severity": "critical|major|minor|suggestion",
      "status": "verified_error|likely_issue|unresolved_question|discovery_opportunity",
      "confidence": 0.85,
      "title": "Short Grammarly-style card headline",
      "explanation": "Concrete diagnosis citing the document's actual methods/results/code.",
      "flagged_quote": "EXACT verbatim substring from the document",
      "flagged_section": "Section title if known",
      "related_spans": [
        {
          "role": "contradicting_evidence|missing_context|code_implementation|supporting_context",
          "note": "Why this remote passage is relevant",
          "quote": "EXACT verbatim substring from Methods/Results/Code",
          "section": "Section title"
        }
      ],
      "suggested_rewrite": "Drop-in replacement for flagged_quote (or null if methodological fix only)",
      "discriminating_test": "Concrete control, re-analysis, or discriminating experiment (or null)"
    }
  ]
}"""

_STAGE3_SYSTEM = """You are Stage 3 (Adversarial Precision Filter) of a scientific reasoning checker.
Your job is to prevent false alarms and keep the tool trustworthy and pleasant to use.

For each candidate finding:
1. Verify whether the author ALREADY addressed, qualified, or mitigated the concern elsewhere in the document (e.g. in Limitations, Methods, TOST equivalence tests, linear mixed models, external validation, or explicit causal disclaimers). If the author themselves transparently quantified and reported a limitation (such as cross-cohort performance drop) without overclaiming in the Abstract/Conclusion, DROP the finding.
2. Drop any finding where the document is a review, tutorial, or meta-science audit that is *diagnosing or critiquing* that exact fallacy in OTHER cited studies rather than committing it itself.
3. Drop any finding that flags Introduction background facts, noun uses of "cause", 1-row-per-patient ID columns mistaken for repeated measures, or duplicates.
4. Ensure every kept finding's `flagged_quote` is a clean, contiguous verbatim substring (no "..." ellipses) copied from the document.
5. Keep genuine Verification errors, Structural/Code flaws, and high-value Discovery opportunities, adjusting `confidence`, `severity`, and `status` honestly.
6. For every kept finding, record a short `caveat_check` explaining what you verified in the rest of the document.

Return ONLY a JSON object:
{
  "summary": "Updated concise summary after precision filtering.",
  "dropped_count": 0,
  "kept_findings": [ ...same finding objects, each with an added "caveat_check" string... ]
}"""


def _merge_evidence_maps(maps: list[EvidenceMap], bundle: DocumentBundle) -> EvidenceMap:
    """Merge per-chunk EvidenceMaps into a single whole-document ledger."""
    merged = EvidenceMap(
        document_kind=bundle.document_kind,
        sections_detected=[s.title for s in bundle.sections],
    )
    seen_claims: set[str] = set()
    for em in maps:
        for c in em.claims:
            key = c.claim.strip().lower()[:100]
            if key and key not in seen_claims:
                seen_claims.add(key)
                merged.claims.append(c)
        for field_name in (
            "experimental_units",
            "selection_and_preprocessing",
            "statistical_methods",
            "independence_assumptions",
            "null_controls",
            "code_artifacts",
        ):
            existing = getattr(merged, field_name)
            for item in getattr(em, field_name):
                if item and item not in existing:
                    existing.append(item)
    return merged


def _parse_evidence_map(data: dict[str, Any], bundle: DocumentBundle) -> EvidenceMap:
    claims: list[ClaimRecord] = []
    valid_types = {
        "measurement",
        "association",
        "prediction",
        "causation",
        "mechanism",
        "null_impossibility",
    }
    for raw in data.get("claims", []) or []:
        if not isinstance(raw, dict):
            continue
        ct = str(raw.get("claim_type", "association"))
        if ct not in valid_types:
            ct = "association"
        claims.append(
            ClaimRecord(
                claim=str(raw.get("claim", "")).strip(),
                claim_type=ct,  # type: ignore[arg-type]
                section=raw.get("section"),
                quote=str(raw.get("quote", "")).strip(),
                evidence_summary=str(raw.get("evidence_summary", "")).strip(),
            )
        )

    def _str_list(key: str) -> list[str]:
        val = data.get(key, [])
        return [str(x).strip() for x in val if str(x).strip()] if isinstance(val, list) else []

    return EvidenceMap(
        document_kind=str(data.get("document_kind") or bundle.document_kind),
        sections_detected=[s.title for s in bundle.sections],
        claims=claims,
        experimental_units=_str_list("experimental_units"),
        selection_and_preprocessing=_str_list("selection_and_preprocessing"),
        statistical_methods=_str_list("statistical_methods"),
        independence_assumptions=_str_list("independence_assumptions"),
        null_controls=_str_list("null_controls"),
        code_artifacts=_str_list("code_artifacts"),
    )


def _materialize_findings(
    raw_findings: list[dict[str, Any]],
    bundle: DocumentBundle,
    catalog: FailureModeCatalog,
    min_confidence: float,
    source: str = "llm",
) -> list[Finding]:
    """Convert raw JSON finding dicts into validated, span-anchored Finding models."""
    findings: list[Finding] = []
    seen_keys: set[tuple[str, int]] = set()
    valid_sev = {"critical", "major", "minor", "suggestion"}
    valid_status = {"verified_error", "likely_issue", "unresolved_question", "discovery_opportunity"}
    valid_roles = {"contradicting_evidence", "missing_context", "code_implementation", "supporting_context"}

    for idx, item in enumerate(raw_findings, start=1):
        if not isinstance(item, dict):
            continue
        mode_id = str(item.get("failure_mode_id", "")).strip().upper()
        mode = catalog.get(mode_id)
        if mode is None:
            continue

        try:
            confidence = float(item.get("confidence", 0.7))
        except (TypeError, ValueError):
            confidence = 0.7
        confidence = max(0.0, min(1.0, confidence))
        if confidence < min_confidence:
            continue

        flagged_quote = str(item.get("flagged_quote") or item.get("quote") or "").strip()
        flagged_span = anchor_span(bundle, flagged_quote, hint_section=item.get("flagged_section"))

        dedup_key = (mode.id, flagged_span.start_char)
        if flagged_span.start_char >= 0 and dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        related: list[RelatedSpan] = []
        for rel in item.get("related_spans", []) or []:
            if not isinstance(rel, dict):
                continue
            r_quote = str(rel.get("quote", "")).strip()
            if not r_quote:
                continue
            r_role = str(rel.get("role", "contradicting_evidence"))
            if r_role not in valid_roles:
                r_role = "contradicting_evidence"
            r_span = anchor_span(bundle, r_quote, hint_section=rel.get("section"))
            related.append(
                RelatedSpan(
                    role=r_role,  # type: ignore[arg-type]
                    note=str(rel.get("note", "")).strip() or "Cross-referenced context.",
                    span=r_span,
                )
            )

        sev = str(item.get("severity", "major")).lower()
        if sev not in valid_sev:
            sev = "major"
        status = str(item.get("status", "likely_issue")).lower()
        if status not in valid_status:
            status = "likely_issue"

        findings.append(
            Finding(
                id=f"R{idx:02d}",
                failure_mode_id=mode.id,
                failure_mode_title=mode.title,
                layer=mode.layer,
                severity=sev,  # type: ignore[arg-type]
                status=status,  # type: ignore[arg-type]
                confidence=confidence,
                title=str(item.get("title", mode.title)).strip(),
                explanation=str(item.get("explanation", "")).strip(),
                flagged_span=flagged_span,
                related_spans=related,
                suggested_rewrite=item.get("suggested_rewrite") or None,
                discriminating_test=item.get("discriminating_test") or None,
                caveat_check=item.get("caveat_check") or None,
                source=source,  # type: ignore[arg-type]
            )
        )

    findings.sort(key=lambda f: (f.flagged_span.start_char if f.flagged_span.start_char >= 0 else 10**9, f.id))
    return findings


class ReasoningChecker:
    """Orchestrates the 4-stage layered scientific reasoning checker."""

    def __init__(
        self,
        catalog: FailureModeCatalog | None = None,
        provider_override: LLMProvider | None = None,
    ) -> None:
        self.catalog = catalog or load_default_catalog()
        self._provider_override = provider_override

    def _active_layers(self, config: AuditConfig) -> list[LayerType]:
        layers: list[LayerType] = []
        if config.enable_verification_lens:
            layers.append("verification")
        if config.enable_discovery_lens:
            layers.append("discovery")
        if config.enable_structural_lens:
            layers.extend(["structural", "aggregation"])
        return layers

    def audit(
        self,
        bundle: DocumentBundle,
        config: AuditConfig | None = None,
        api_key: str | None = None,
    ) -> AuditResult:
        """Run a full reasoning audit on an ingested DocumentBundle."""
        cfg = config or AuditConfig()
        t0 = time.perf_counter()

        # Offline heuristic mode (zero API calls)
        if cfg.provider == "heuristic" and self._provider_override is None:
            emap, findings = run_heuristic_audit(
                bundle=bundle,
                catalog=self.catalog,
                enable_discovery=cfg.enable_discovery_lens,
                enable_verification=cfg.enable_verification_lens,
                enable_structural=cfg.enable_structural_lens,
            )
            findings = [f for f in findings if f.confidence >= cfg.min_confidence]
            summary = self._summarize_findings(findings, mode_label="offline heuristic")
            elapsed = round(time.perf_counter() - t0, 4)
            return AuditResult(
                document_title=bundle.title,
                source_files=bundle.source_files,
                text=bundle.text,
                evidence_map=emap,
                findings=findings,
                summary=summary,
                warnings=list(bundle.warnings),
                metrics=AuditMetrics(
                    provider="heuristic",
                    model=DEFAULT_MODELS["heuristic"],
                    execution_mode="offline_heuristic",
                    estimated_input_tokens=bundle.estimated_tokens,
                    total_chars=len(bundle.text),
                    section_count=len(bundle.sections),
                    elapsed_seconds=elapsed,
                ),
            )

        # Long-context LLM mode
        provider = self._provider_override or build_provider(
            provider_name=cfg.provider,
            model=cfg.model,
            api_key=api_key,
            base_url=cfg.base_url,
        )
        effective_limit = min(
            cfg.max_context_tokens,
            DEFAULT_CONTEXT_LIMITS.get(provider.provider_name, cfg.max_context_tokens),
        )
        active_layers = self._active_layers(cfg)
        catalog_prompt = self.catalog.format_for_prompt(layers=active_layers)

        # Optional offline seed hypotheses to ensure high recall on code/structural traps
        seed_findings: list[Finding] = []
        if cfg.include_heuristic_seeds:
            _, seed_findings = run_heuristic_audit(
                bundle=bundle,
                catalog=self.catalog,
                enable_discovery=cfg.enable_discovery_lens,
                enable_verification=cfg.enable_verification_lens,
                enable_structural=cfg.enable_structural_lens,
            )

        api_calls = 0
        prompt_tokens = 0
        completion_tokens = 0
        filtered_fps = 0

        # Choose Full-Context vs Hierarchical Map-Reduce based on context window
        use_full_context = bundle.estimated_tokens <= int(effective_limit * 0.72)

        if use_full_context:
            execution_mode = "full_context_llm"
            chunk_count = 1
            seed_json = json.dumps(
                [
                    {
                        "failure_mode_id": sf.failure_mode_id,
                        "title": sf.title,
                        "flagged_quote": sf.flagged_span.quote,
                        "note": sf.explanation,
                    }
                    for sf in seed_findings
                ],
                indent=2,
            )
            if cfg.fast_mode:
                combined_system = (
                    _STAGE2_SYSTEM
                    + '\n\nALSO include a compact `"evidence_map"` object in the same JSON response with keys: '
                    '"document_kind", "claims" (list of {claim, claim_type, section, quote}), '
                    '"experimental_units", "selection_and_preprocessing", "statistical_methods", "null_controls".'
                )
                combined_prompt = (
                    f"### ACTIVE FAILURE MODES CATALOG (FAILURE_MODES.md)\n{catalog_prompt}\n\n"
                    f"### OPTIONAL HEURISTIC SEED LEADS (verify or reject independently — do not trust blindly)\n{seed_json}\n\n"
                    f"### FULL DOCUMENT ({bundle.title}, kind={bundle.document_kind})\n{bundle.text}"
                )
                s12 = provider.complete_json(
                    system_prompt=combined_system,
                    user_prompt=combined_prompt,
                    temperature=cfg.temperature,
                )
                api_calls += 1
                prompt_tokens += s12.prompt_tokens
                completion_tokens += s12.completion_tokens
                evidence_map = _parse_evidence_map(s12.data.get("evidence_map") or {}, bundle)
                raw_candidates = list(s12.data.get("findings", []) or [])
                summary = str(s12.data.get("summary", "")).strip()
            else:
                # Stage 1: Whole-document EvidenceMap
                s1 = provider.complete_json(
                    system_prompt=_STAGE1_SYSTEM,
                    user_prompt=f"Document title: {bundle.title}\nDocument kind: {bundle.document_kind}\n\n{bundle.text}",
                    temperature=cfg.temperature,
                )
                api_calls += 1
                prompt_tokens += s1.prompt_tokens
                completion_tokens += s1.completion_tokens
                evidence_map = _parse_evidence_map(s1.data, bundle)

                # Stage 2: Layered Dual-Lens Audit over the entire document
                s2_prompt = (
                    f"### ACTIVE FAILURE MODES CATALOG (FAILURE_MODES.md)\n{catalog_prompt}\n\n"
                    f"### STAGE 1 EVIDENCE MAP\n{evidence_map.model_dump_json(indent=2)}\n\n"
                    f"### OPTIONAL HEURISTIC SEED LEADS (verify or reject independently — do not trust blindly)\n{seed_json}\n\n"
                    f"### FULL DOCUMENT ({bundle.title})\n{bundle.text}"
                )
                s2 = provider.complete_json(
                    system_prompt=_STAGE2_SYSTEM,
                    user_prompt=s2_prompt,
                    temperature=cfg.temperature,
                )
                api_calls += 1
                prompt_tokens += s2.prompt_tokens
                completion_tokens += s2.completion_tokens
                raw_candidates = list(s2.data.get("findings", []) or [])
                summary = str(s2.data.get("summary", "")).strip()
        else:
            execution_mode = "hierarchical_map_reduce_llm"
            chunks = chunk_document(
                bundle,
                max_tokens_per_chunk=max(12_000, int(effective_limit * 0.45)),
                overlap_chars=cfg.chunk_overlap_chars,
            )
            chunk_count = len(chunks)
            chunk_maps: list[EvidenceMap] = []
            for idx, (_, _, chunk_text) in enumerate(chunks, start=1):
                s1 = provider.complete_json(
                    system_prompt=_STAGE1_SYSTEM,
                    user_prompt=(
                        f"Document title: {bundle.title} (Chunk {idx}/{chunk_count})\n\n{chunk_text}"
                    ),
                    temperature=cfg.temperature,
                )
                api_calls += 1
                prompt_tokens += s1.prompt_tokens
                completion_tokens += s1.completion_tokens
                chunk_maps.append(_parse_evidence_map(s1.data, bundle))
            evidence_map = _merge_evidence_maps(chunk_maps, bundle)

            raw_candidates = []
            summaries: list[str] = []
            for idx, (_, _, chunk_text) in enumerate(chunks, start=1):
                s2_prompt = (
                    f"### ACTIVE FAILURE MODES CATALOG\n{catalog_prompt}\n\n"
                    f"### GLOBAL WHOLE-DOCUMENT EVIDENCE MAP (cross-reference this chunk against the entire paper)\n"
                    f"{evidence_map.model_dump_json(indent=2)}\n\n"
                    f"### DOCUMENT CHUNK {idx}/{chunk_count}\n{chunk_text}"
                )
                s2 = provider.complete_json(
                    system_prompt=_STAGE2_SYSTEM,
                    user_prompt=s2_prompt,
                    temperature=cfg.temperature,
                )
                api_calls += 1
                prompt_tokens += s2.prompt_tokens
                completion_tokens += s2.completion_tokens
                raw_candidates.extend(s2.data.get("findings", []) or [])
                if s2.data.get("summary"):
                    summaries.append(str(s2.data["summary"]))
            summary = " ".join(summaries[:2]).strip()

        # Stage 3: Adversarial Precision Filter (suppress false alarms & check caveats)
        if cfg.enable_precision_filter and raw_candidates:
            doc_for_filter = bundle.text if use_full_context else evidence_map.model_dump_json(indent=2)
            s3_prompt = (
                f"### CANDIDATE FINDINGS TO VERIFY\n{json.dumps(raw_candidates, indent=2)}\n\n"
                f"### DOCUMENT CONTEXT FOR CAVEAT CHECKING\n{doc_for_filter}"
            )
            s3 = provider.complete_json(
                system_prompt=_STAGE3_SYSTEM,
                user_prompt=s3_prompt,
                temperature=0.0,
            )
            api_calls += 1
            prompt_tokens += s3.prompt_tokens
            completion_tokens += s3.completion_tokens
            kept = s3.data.get("kept_findings")
            if isinstance(kept, list):
                filtered_fps = max(0, len(raw_candidates) - len(kept))
                raw_candidates = kept
            if s3.data.get("summary"):
                summary = str(s3.data["summary"]).strip()

        # Stage 4: Anchor spans to exact character & line offsets
        findings = _materialize_findings(
            raw_candidates,
            bundle=bundle,
            catalog=self.catalog,
            min_confidence=cfg.min_confidence,
            source="hybrid" if seed_findings else "llm",
        )
        if not summary:
            summary = self._summarize_findings(findings, mode_label=provider.model)

        elapsed = round(time.perf_counter() - t0, 4)
        return AuditResult(
            document_title=bundle.title,
            source_files=bundle.source_files,
            text=bundle.text,
            evidence_map=evidence_map,
            findings=findings,
            summary=summary,
            warnings=list(bundle.warnings),
            metrics=AuditMetrics(
                provider=provider.provider_name,
                model=provider.model,
                execution_mode=execution_mode,  # type: ignore[arg-type]
                estimated_input_tokens=bundle.estimated_tokens,
                total_chars=len(bundle.text),
                section_count=len(bundle.sections),
                chunk_count=chunk_count,
                api_calls=api_calls,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                elapsed_seconds=elapsed,
                filtered_false_positives=filtered_fps,
            ),
        )

    @staticmethod
    def _summarize_findings(findings: list[Finding], mode_label: str) -> str:
        if not findings:
            return f"No reasoning errors flagged ({mode_label}). Claims appear consistent with the stated methods and caveats."
        by_layer: dict[str, int] = {}
        for f in findings:
            by_layer[f.layer] = by_layer.get(f.layer, 0) + 1
        parts = [f"{cnt} {layer}" for layer, cnt in sorted(by_layer.items())]
        return f"Flagged {len(findings)} reasoning item(s) ({', '.join(parts)}) using {mode_label}."


def check_text(
    text: str,
    title: str = "Untitled Draft",
    config: AuditConfig | None = None,
    api_key: str | None = None,
) -> AuditResult:
    """Convenience helper to audit a raw text/Markdown/LaTeX string in one call."""
    bundle = ingest_text(text, title=title, document_kind=(config.document_kind if config else "auto"))
    return ReasoningChecker().audit(bundle, config=config, api_key=api_key)
