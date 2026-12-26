"""Offline cross-section and code+text structural reasoning checker.

Serves two roles:
1. Fast zero-API baseline & local Grammarly-like feedback when no LLM key is configured.
2. High-recall seed hypotheses fed into the LLM verification/precision pipeline.

Explicitly checks whole-document context (including whether caveats, equivalence bounds,
hierarchical models, or matched nulls are already present) to minimize false positives.
"""

from __future__ import annotations

import re
from typing import Iterable

from .catalog import FailureModeCatalog
from .ingest import DocumentBundle, anchor_span
from .models import ClaimRecord, EvidenceMap, Finding, RelatedSpan, TextSpan


_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9#`\"'(\\])|\n{2,}|\n(?=#{1,6}\s)")


def _iter_sentences(text: str) -> Iterable[tuple[int, int, str]]:
    """Yield (start_char, end_char, sentence_text) across non-code prose."""
    pos = 0
    for block in re.split(r"(```[\s\S]*?```)", text):
        block_len = len(block)
        if not block.startswith("```"):
            cursor = 0
            for part in _SENTENCE_SPLIT_RE.split(block):
                idx = block.find(part, cursor)
                if idx == -1:
                    continue
                cursor = idx + len(part)
                cleaned = part.strip()
                if len(cleaned) >= 15:
                    lead = len(part) - len(part.lstrip())
                    s_start = pos + idx + lead
                    s_end = s_start + len(cleaned)
                    yield (s_start, s_end, cleaned)
        pos += block_len


def _make_span(bundle: DocumentBundle, start: int, end: int) -> TextSpan:
    ls, le = bundle.line_numbers_for_span(start, end)
    return TextSpan(
        quote=bundle.text[start:end],
        start_char=start,
        end_char=end,
        line_start=ls,
        line_end=le,
        section=bundle.section_for_offset(start),
    )


def _find_first_match(bundle: DocumentBundle, pattern: str, flags: int = re.IGNORECASE) -> TextSpan | None:
    m = re.search(pattern, bundle.text, flags=flags)
    if not m:
        return None
    # Expand to surrounding sentence or line for readability
    text = bundle.text
    line_start = text.rfind("\n", 0, m.start()) + 1
    line_end = text.find("\n", m.end())
    if line_end == -1:
        line_end = len(text)
    snippet = text[line_start:line_end].strip()
    if len(snippet) > 320:
        s0 = max(line_start, m.start() - 80)
        s1 = min(line_end, m.end() + 140)
        return _make_span(bundle, s0, s1)
    real_start = text.find(snippet, line_start, line_end)
    return _make_span(bundle, real_start, real_start + len(snippet))


def build_heuristic_evidence_map(bundle: DocumentBundle) -> EvidenceMap:
    """Extract a lightweight whole-document EvidenceMap offline."""
    text = bundle.text
    lower = text.lower()
    claims: list[ClaimRecord] = []

    for s_start, s_end, sent in _iter_sentences(text):
        sl = sent.lower()
        sec = bundle.section_for_offset(s_start)
        if re.search(r"\b(causes?|drives?|directly regulates?|proves? that|establishes? that)\b", sl):
            claims.append(
                ClaimRecord(
                    claim=sent[:200],
                    claim_type="causation",
                    section=sec,
                    quote=sent,
                )
            )
        elif re.search(r"\b(no effect|no difference|rules? out|proves? no|no impact|no association)\b", sl):
            claims.append(
                ClaimRecord(
                    claim=sent[:200],
                    claim_type="null_impossibility",
                    section=sec,
                    quote=sent,
                )
            )
        elif re.search(r"\b(outperforms?|achieves? (?:an? )?(?:auc|auroc|accuracy|r2|r\^2))\b", sl):
            claims.append(
                ClaimRecord(
                    claim=sent[:200],
                    claim_type="prediction",
                    section=sec,
                    quote=sent,
                )
            )
        if len(claims) >= 12:
            break

    units: list[str] = []
    for pat, label in (
        (r"\b(\d+)\s+(mice|patients|donors|subjects|animals|participants)\b", "biological_subjects"),
        (r"\b(\d+)\s+(cells|nuclei|wells|fields of view|technical replicates|measurements)\b", "sub_replicates"),
        (r"\b(UMIs?|unique molecular identifiers?)\b", "UMI_molecules"),
    ):
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            units.append(f"{m.group(0)} ({label})")
            if len(units) >= 8:
                break

    selection: list[str] = []
    for pat in (
        r"(?:filtered|selected|aligned|matched|clustered|subsetted)[^.\n]{5,120}",
        r"(?:seed[- ]matched|top\s+\d+\s+(?:genes|features|motifs))[^.\n]{0,100}",
    ):
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            selection.append(m.group(0).strip())
            if len(selection) >= 6:
                break

    stats: list[str] = []
    for kw in (
        "t-test",
        "ttest_ind",
        "ANOVA",
        "Mann-Whitney",
        "mixed-effects",
        "linear mixed model",
        "Benjamini-Hochberg",
        "Bonferroni",
        "FDR",
        "TOST",
        "equivalence",
        "permutation",
        "GroupKFold",
        "train_test_split",
        "KFold",
        "StandardScaler",
    ):
        if kw.lower() in lower:
            stats.append(kw)

    nulls: list[str] = []
    for kw in ("matched null", "cycle 0", "input library", "negative control", "placebo", "shuffled", "equivalence bound"):
        if kw in lower:
            nulls.append(kw)

    indep: list[str] = []
    for m in re.finditer(r"[^.\n]*(?:assumed? independent|independently sampled|i\.i\.d\.|independent observations)[^.\n]*", text, flags=re.IGNORECASE):
        indep.append(m.group(0).strip())
        if len(indep) >= 4:
            break

    code_blocks = re.findall(r"```(\w+)?\n([\s\S]*?)```", text)
    code_artifacts = [f"Code block #{i+1} ({lang or 'text'}, {len(code.splitlines())} lines)" for i, (lang, code) in enumerate(code_blocks)]

    return EvidenceMap(
        document_kind=bundle.document_kind,
        sections_detected=[s.title for s in bundle.sections],
        claims=claims,
        experimental_units=units,
        selection_and_preprocessing=selection,
        statistical_methods=stats,
        independence_assumptions=indep,
        null_controls=nulls,
        code_artifacts=code_artifacts,
    )


def run_heuristic_audit(
    bundle: DocumentBundle,
    catalog: FailureModeCatalog,
    enable_discovery: bool = True,
    enable_verification: bool = True,
    enable_structural: bool = True,
) -> tuple[EvidenceMap, list[Finding]]:
    """Run context-aware offline checks across the whole document bundle."""
    emap = build_heuristic_evidence_map(bundle)
    text = bundle.text
    lower = text.lower()
    findings: list[Finding] = []
    counter = 0

    def _add(
        mode_id: str,
        severity: str,
        status: str,
        confidence: float,
        title: str,
        explanation: str,
        span: TextSpan,
        related: list[RelatedSpan] | None = None,
        rewrite: str | None = None,
        discriminating_test: str | None = None,
        caveat_check: str | None = None,
    ) -> None:
        nonlocal counter
        mode = catalog.get(mode_id)
        if mode is None:
            return
        if mode.layer == "discovery" and not enable_discovery:
            return
        if mode.layer == "verification" and not enable_verification:
            return
        if mode.layer in ("structural", "aggregation") and not enable_structural:
            return
        counter += 1
        findings.append(
            Finding(
                id=f"H{counter:02d}",
                failure_mode_id=mode.id,
                failure_mode_title=mode.title,
                layer=mode.layer,
                severity=severity,  # type: ignore[arg-type]
                status=status,  # type: ignore[arg-type]
                confidence=confidence,
                title=title,
                explanation=explanation,
                flagged_span=span,
                related_spans=related or [],
                suggested_rewrite=rewrite,
                discriminating_test=discriminating_test,
                caveat_check=caveat_check,
                source="heuristic",
            )
        )

    # 1. F09 / F23: Non-significance treated as proof of no effect
    has_equivalence = bool(
        re.search(
            r"\b(equivalence\s+(?:test|bound|margin|interval)|TOST|ROPE|smallest\s+(?:effect|scientifically\s+relevant)|"
            r"minimum\s+detectable\s+effect|could\s+not\s+rule\s+out|insufficient\s+power|underpowered)\b",
            lower,
        )
    )
    # Detect meta-science/tutorial papers discussing statistical fallacies rather than committing them
    is_meta_stats_paper = bool(
        re.search(
            r"\b(pseudoreplication\s+occurs\s+when|practical\s+primer\s+for|methodological\s+review|"
            r"prevalence\s+of\s+pseudoreplication|survey\s+of\s+published\s+(?:animal|clinical|neuroscience)\s+experiments|"
            r"guidelines\s+for\s+reporting\s+statistics)\b",
            lower,
        )
    )
    nonsig_match = _find_first_match(
        bundle,
        r"(?:p\s*[=>]\s*0\.(?:0[6-9]|[1-9]\d*)|p\s*>\s*0\.05|not\s+statistically\s+significant|non-?significant)",
    )
    if nonsig_match and not has_equivalence and not is_meta_stats_paper:
        # Check if p-value is actually > 0.05
        p_vals = [float(x) for x in re.findall(r"p\s*[=>]\s*(0\.\d+)", lower)]
        has_nonsig_p = any(p > 0.05 for p in p_vals) or ("not statistically significant" in lower or "non-significant" in lower)
        if has_nonsig_p:
            for s_start, s_end, sent in _iter_sentences(text):
                if re.search(
                    r"\b(demonstrates?\s+(?:that\s+[^.,;]{1,60}\s+)?(?:has|have|had)\s+no\s+(?:effect|impact|difference|role)|"
                    r"proves?\s+(?:there\s+is\s+)?no\s+(?:effect|difference|association)|"
                    r"rules?\s+out\s+(?:any\s+)?(?:effect|role|impact|involvement|regulatory\s+role)|"
                    r"confirms?\s+(?:that\s+[^.,;]{1,60}\s+)?(?:has|have|had)\s+no\s+(?:effect|difference)|"
                    r"therefore\s+[^.,;]{1,50}\b(?:has|have|had)\s+no\s+(?:effect|impact|role)|"
                    r"we\s+conclude\s+that\s+[^.,;]{1,60}\b(?:has\s+no|does\s+not\s+affect|had\s+no)|"
                    r"(?:loss\s+of\s+\w+|deletion\s+of\s+\w+|knockout\s+of\s+\w+|treatment)\s+does\s+not\s+affect\s+[^.,;]{3,60})\b",
                    sent,
                    flags=re.IGNORECASE,
                ) and not re.search(r"\b(statistically\s+significant|within\s+equivalence|power\s+to\s+detect)\b", sent, flags=re.IGNORECASE):
                    span = _make_span(bundle, s_start, s_end)
                    related = []
                    if nonsig_match.start_char != span.start_char:
                        related.append(
                            RelatedSpan(
                                role="contradicting_evidence",
                                note="Non-significant test result reported without equivalence bounds (e.g., TOST).",
                                span=nonsig_match,
                            )
                        )
                    power_span = _find_first_match(bundle, r"\bpowered\s+(?:the\s+study\s+)?to\s+detect\s+[^.\n]{5,120}")
                    if power_span and power_span.start_char != span.start_char:
                        related.append(
                            RelatedSpan(
                                role="missing_context",
                                note="Study power calculation specifies a minimum detectable effect; smaller effects cannot be ruled out.",
                                span=power_span,
                            )
                        )
                    _add(
                        mode_id="F09",
                        severity="major",
                        status="verified_error" if re.search(r"\b(proves?|demonstrates?|rules?\s+out)\b", sent, flags=re.I) else "likely_issue",
                        confidence=0.88 if re.search(r"\b(proves?|demonstrates?|rules?\s+out)\b", sent, flags=re.I) else 0.78,
                        title="Non-significant result interpreted as evidence of no effect",
                        explanation=(
                            "This sentence states that no effect exists based on non-significant statistical tests, "
                            "without reporting an equivalence bound (e.g., TOST) or specifying the smallest "
                            "scientifically relevant effect ruled out by the confidence interval."
                        ),
                        span=span,
                        related=related,
                        rewrite=(
                            "We did not detect a statistically significant effect under our sample size and "
                            "assay precision (report effect estimate and 95% CI); however, these data do not "
                            "rule out smaller effects within the confidence interval."
                        ),
                        discriminating_test=(
                            "Report the effect-size 95% confidence interval and run a two one-sided equivalence "
                            "test (TOST) against a pre-specified smallest scientifically relevant effect size."
                        ),
                        caveat_check="No equivalence bounds or TOST test detected elsewhere in document.",
                    )
                    break

    # 2. F15 / F02: Cross-section causal claim from observational/correlational methods
    obs_span = _find_first_match(
        bundle,
        r"\b(observational\s+(?:cohort|study|data|design)|cross-?sectional\s+(?:study|survey|cohort|analysis)|"
        r"retrospective\s+(?:cohort|study|analysis)|correlational\s+(?:study|analysis))\b",
    )
    has_intervention = bool(
        re.search(
            r"\b(randomized\s+controlled|RCT|knockout|CRISPR|perturbation|overexpression|siRNA|shRNA|"
            r"Mendelian\s+randomization|instrumental\s+variable|difference-in-differences|interventional)\b",
            lower,
        )
    )
    has_causal_disclaimer = bool(
        re.search(
            r"\b(do\s+not\s+(?:prove|establish)\s+caus(?:ality|ation)|cannot\s+(?:prove|establish)\s+caus(?:ality|ation)|"
            r"not\s+establish\s+caus(?:ality|ation))\b",
            lower,
        )
    )
    if obs_span and not has_intervention and not has_causal_disclaimer and not is_meta_stats_paper:
        for s_start, s_end, sent in _iter_sentences(text):
            sec = (bundle.section_for_offset(s_start) or "").lower()
            # Skip generic background/literature statements in Introduction unless explicitly claiming this study's result
            is_intro = any(k in sec for k in ("introduction", "background"))
            is_self_claim = bool(re.search(r"\b(we\s+(?:show|demonstrate|find|prove|establish)|our\s+(?:study|findings|results|data|cohort)|here\s+we)\b", sent, flags=re.IGNORECASE))
            if is_intro and not is_self_claim:
                continue
            # Exclude noun uses of "cause/causes" and ML interpretability phrases ("drives the model/prediction")
            sent_clean = re.sub(
                r"\b(?:a|the|leading|major|primary|main|common|multiple|underlying|root|potential|known|various)\s+causes?\s+of\b",
                "factor_noun",
                sent,
                flags=re.IGNORECASE,
            )
            sent_clean = re.sub(
                r"\bdrives\s+(?:the\s+)?(?:model|classifier|prediction|predictions|algorithm|score|output|SHAP)\b",
                "influences_model_output",
                sent_clean,
                flags=re.IGNORECASE,
            )
            if re.search(
                r"\b(directly\s+causes?|causes\s+(?!of\b)|drives\s+|proves?\s+that\s+[^.,;]{1,45}\b(?:leads?\s+to|increases?|reduces?|triggers?)|"
                r"causally\s+(?:drives?|increases?|reduces?|regulates?)|establishes?\s+that\s+[^.,;]{1,45}\b(?:causes?|drives?|leads?\s+to))\b",
                sent_clean,
                flags=re.IGNORECASE,
            ) and not re.search(r"\b(cannot\s+establish\s+caus|not\s+causal|correlat|associat|may\s+not\s+cause|can\s+cause|may\s+cause)\b", sent, flags=re.IGNORECASE):
                if s_start <= obs_span.start_char <= s_end:
                    continue
                span = _make_span(bundle, s_start, s_end)
                _add(
                    mode_id="F15",
                    severity="critical",
                    status="verified_error",
                    confidence=0.86,
                    title="Causal claim unsupported by observational study design",
                    explanation=(
                        f"The text in '{span.section or 'this section'}' uses causal language, but the study "
                        "design is described as observational/retrospective without interventional validation "
                        "or an explicit causal identification strategy (confounding and reverse causation remain open)."
                    ),
                    span=span,
                    related=[
                        RelatedSpan(
                            role="contradicting_evidence",
                            note="Methods/design indicates an observational or retrospective design without intervention.",
                            span=obs_span,
                        )
                    ],
                    rewrite=re.sub(
                        r"\b(directly\s+causes?|causes|drives|causally\s+\w+)\b",
                        "is associated with",
                        sent,
                        flags=re.IGNORECASE,
                    ),
                    discriminating_test=(
                        "Specify a causal DAG, check negative-control outcomes/exposures, or test the putative "
                        "cause directly via randomized perturbation / longitudinal intervention."
                    ),
                    caveat_check=f"Checked whole document ({sec or 'document'}): no interventional design or causal disclaimer found.",
                )
                break

    # 3. F17: Data leakage across code blocks/notebook cells OR prose-level test-set tuning
    code_blocks = list(re.finditer(r"```[\w-]*\n([\s\S]*?)```", text))
    # Build a timeline of preprocessing and split events across ALL code cells (handles multi-cell .ipynb!)
    first_split_pos: int | None = None
    first_split_span: TextSpan | None = None
    first_split_name: str = ""
    has_group_split_anywhere = False
    has_pipeline_anywhere = False
    pre_split_leaks: list[tuple[int, str, TextSpan]] = []

    for cb in code_blocks:
        code = cb.group(1)
        code_offset = cb.start(1)
        if re.search(r"\b(?:GroupKFold|StratifiedGroupKFold|GroupShuffleSplit|LeaveOneGroupOut)\b", code):
            has_group_split_anywhere = True
        if re.search(r"\b(?:Pipeline|make_pipeline)\s*\(", code):
            has_pipeline_anywhere = True

        for sm in re.finditer(r"\b(train_test_split|KFold|StratifiedKFold|cross_val_score)\s*\(", code):
            abs_pos = code_offset + sm.start()
            if first_split_pos is None or abs_pos < first_split_pos:
                first_split_pos = abs_pos
                first_split_name = sm.group(1)
                le = text.find("\n", abs_pos)
                first_split_span = _make_span(bundle, abs_pos, le if le != -1 else abs_pos + 50)

        # 3a. Sklearn fit_transform on full matrix
        for fm in re.finditer(
            r"^[^\n#]*\b(?:StandardScaler|MinMaxScaler|RobustScaler|SimpleImputer|KNNImputer|PCA|SelectKBest|TfidfVectorizer)"
            r"\s*\([^)]*\)\.fit_transform\s*\(\s*([A-Za-z_]\w*)",
            code,
            flags=re.MULTILINE,
        ):
            abs_pos = code_offset + fm.start()
            arg_var = fm.group(1).lower()
            if "train" in arg_var:
                continue
            le = text.find("\n", abs_pos)
            pre_split_leaks.append(("sklearn_fit_transform", abs_pos, _make_span(bundle, abs_pos, le if le != -1 else code_offset + fm.end())))

        # 3b. Pandas global imputation on full dataframe: df.fillna(df.mean() / median() / mode())
        for pm in re.finditer(
            r"^[^\n#]*\b([A-Za-z_]\w*)\.fillna\s*\(\s*[A-Za-z_]\w*\.(?:mean|median|mode)\s*\(",
            code,
            flags=re.MULTILINE,
        ):
            abs_pos = code_offset + pm.start()
            df_var = pm.group(1).lower()
            if "train" in df_var:
                continue
            le = text.find("\n", abs_pos)
            pre_split_leaks.append(("global_fillna", abs_pos, _make_span(bundle, abs_pos, le if le != -1 else code_offset + pm.end())))

        # 3c. SMOTE / ADASYN oversampling on full dataset before split
        for om in re.finditer(
            r"^[^\n#]*\b(?:SMOTE|ADASYN|RandomOverSampler|SMOTENC)\s*\([^)]*\)\.fit_resample\s*\(\s*([A-Za-z_]\w*)",
            code,
            flags=re.MULTILINE,
        ):
            abs_pos = code_offset + om.start()
            arg_var = om.group(1).lower()
            if "train" in arg_var:
                continue
            le = text.find("\n", abs_pos)
            pre_split_leaks.append(("oversample_before_split", abs_pos, _make_span(bundle, abs_pos, le if le != -1 else code_offset + om.end())))

    # Emit verified pre-split leakage findings across single-file or multi-cell notebooks
    if first_split_pos is not None and first_split_span is not None:
        reported_leak_kinds: set[str] = set()
        for leak_kind, leak_pos, leak_span in sorted(pre_split_leaks, key=lambda x: x[1]):
            if leak_pos >= first_split_pos or leak_kind in reported_leak_kinds:
                continue
            if leak_kind == "sklearn_fit_transform" and has_pipeline_anywhere:
                continue
            reported_leak_kinds.add(leak_kind)
            related = [
                RelatedSpan(
                    role="code_implementation",
                    note=f"Train/test split (`{first_split_name}`) occurs AFTER this whole-dataset preprocessing step.",
                    span=first_split_span,
                )
            ]
            perf_pat = r"\b(?:AUC|AUROC|accuracy|F1|R\^?2)\s*(?:of|at|=|:)?\s*(?:0\.\d+|\d{2,3}(?:\.\d+)?%)|(?:\d{2,3}(?:\.\d+)?%)\s+accuracy"
            perf_span = None
            for sec in bundle.sections:
                if any(k in sec.title.lower() for k in ("abstract", "result")):
                    m_perf = re.search(perf_pat, text[sec.start_char : sec.end_char], flags=re.IGNORECASE)
                    if m_perf:
                        abs_p = sec.start_char + m_perf.start()
                        ls = text.rfind("\n", 0, abs_p) + 1
                        le = text.find("\n", abs_p)
                        perf_span = _make_span(bundle, ls, le if le != -1 else len(text))
                        break
            if perf_span is None:
                perf_span = _find_first_match(bundle, perf_pat)
            if perf_span and perf_span.start_char != leak_span.start_char:
                related.append(
                    RelatedSpan(
                        role="contradicting_evidence",
                        note="Reported out-of-sample performance may be inflated by pre-split preprocessing leakage.",
                        span=perf_span,
                    )
                )
            if leak_kind == "global_fillna":
                title_msg = "Global mean/median imputation before train/test split (data leakage)"
                expl_msg = (
                    "Missing values are imputed using summary statistics (`mean`/`median`/`mode`) computed "
                    "across the entire dataset BEFORE splitting into training and test sets, leaking test-set "
                    "distribution information into training."
                )
                rew_msg = (
                    "# Split first, then fit SimpleImputer strictly on X_train:\n"
                    "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y)\n"
                    "imp = SimpleImputer(strategy='mean')\n"
                    "X_train = imp.fit_transform(X_train)\n"
                    "X_test = imp.transform(X_test)"
                )
            elif leak_kind == "oversample_before_split":
                title_msg = "Oversampling (SMOTE/ADASYN) applied before train/test split"
                expl_msg = (
                    "Synthetic oversampling is fitted on the full dataset before splitting, creating near-duplicate "
                    "synthetic minority examples that span both training and test sets."
                )
                rew_msg = "# Apply SMOTE/ADASYN strictly inside training folds (e.g. imblearn.pipeline.make_pipeline)."
            else:
                title_msg = "Preprocessing data leakage before train/test split"
                expl_msg = (
                    "A transformer (`fit_transform`) is fitted on the full dataset before splitting into "
                    "training and test folds, leaking test-set distribution statistics (or selected features) "
                    "into training and inflating apparent generalization."
                )
                rew_msg = (
                    "# Fit preprocessing inside each training fold using sklearn.pipeline.Pipeline:\n"
                    "pipe = make_pipeline(StandardScaler(), model)\n"
                    "scores = cross_val_score(pipe, X, y, cv=cv)"
                )
            _add(
                mode_id="F17",
                severity="critical",
                status="verified_error",
                confidence=0.94,
                title=title_msg,
                explanation=expl_msg,
                span=leak_span,
                related=related,
                rewrite=rew_msg,
                discriminating_test=(
                    "Move all imputation, scaling, oversampling, PCA, and feature selection inside an sklearn/imblearn "
                    "Pipeline fitted strictly on training folds, then re-evaluate held-out performance."
                ),
                caveat_check="Verified across code execution order: preprocessing precedes split without Pipeline.",
            )

        # 3d. Random split ignoring grouped units — require evidence of repeated/clustered observations per unit
        if not has_group_split_anywhere:
            group_col = re.search(
                r"\b(patient_id|donor_id|subject_id|mouse_id|cluster_id|family_id|protein_family|homolog)\b",
                text,
                flags=re.IGNORECASE,
            )
            has_repeated_units = bool(
                re.search(
                    r"(?:\b(?:cells|nuclei|segments|images|patches|slices|samples|recordings|visits|rows)\s+"
                    r"(?:from|across|per)\s+(?:\d+\s+)?(?:patients?|donors?|subjects?|mice|animals|individuals)\b|"
                    r"\b(?:multiple|repeated)\s+(?:samples|cells|visits|measurements|images|observations)\s+(?:per|from)\s+(?:the\s+same\s+)?(?:patient|donor|subject|mouse)\b|"
                    r"\b(?:homolog(?:s|ous)?|protein_family|family_id|cluster_id)\b)",
                    lower,
                )
            )
            if group_col and has_repeated_units:
                g_span = _find_first_match(bundle, r"\b(patient_id|donor_id|subject_id|mouse_id|cluster_id|family_id|protein_family|homolog)\b")
                _add(
                    mode_id="F17",
                    severity="critical",
                    status="likely_issue",
                    confidence=0.86,
                    title="Random split ignores grouped/correlated biological units",
                    explanation=(
                        f"The code uses a random split (`{first_split_name}`), while the document indicates "
                        f"repeated or clustered observations per biological unit (`{group_col.group(0)}`). "
                        "Observations from the same subject, donor, or homologous family can leak across train and test sets."
                    ),
                    span=first_split_span,
                    related=[
                        RelatedSpan(
                            role="missing_context",
                            note="Document indicates grouped or homologous observations requiring group-aware splits.",
                            span=g_span,
                        )
                    ]
                    if g_span
                    else [],
                    rewrite="cv = StratifiedGroupKFold(n_splits=5)  # split strictly by biological/homology group",
                    discriminating_test=(
                        "Re-run evaluation with StratifiedGroupKFold (or homology-clustered splits) and compare "
                        "against the random-split score to quantify leakage."
                    ),
                    caveat_check="Verified repeated/clustered biological units present and no GroupKFold/GroupShuffleSplit used.",
                )

    # 3e. Prose-level test-set tuning / hyperparameter or split-ratio selection on the test set (F17/F16)
    has_nested_or_val = bool(
        re.search(
            r"\b(nested\s+cross-?validation|separate\s+validation\s+set|external\s+validation\s+(?:set|cohort)|"
            r"validation\s+set\s+(?:was|were)\s+used\s+(?:for|to)\s+(?:tune|select)|within\s+the\s+training\s+set)\b",
            lower,
        )
    )
    if not has_nested_or_val and not is_meta_stats_paper:
        test_tune_span = _find_first_match(
            bundle,
            r"(?:(?:parameter|value\s+of)\s+\w+\s+(?:was|were)\s+varied[^.\n]{0,80}(?:best|highest)\s+testing\s+accuracy|"
            r"for\s+k\s*=\s*\d+,?\s+the\s+testing\s+accuracy\s+is\s+the\s+highest|"
            r"different\s+proportion\s+of\s+test\s+samples[^.\n]{0,100}(?:best|highest)\s+(?:testing\s+)?accuracy|"
            r"(?:best|highest)\s+testing\s+accuracy[^.\n]{0,80}when\s+\d+%\s+(?:of\s+)?(?:the\s+total\s+)?samples\s+are\s+used\s+for\s+testing)",
        )
        if test_tune_span:
            _add(
                mode_id="F17",
                severity="critical",
                status="verified_error",
                confidence=0.89,
                title="Model selection / hyperparameter or split tuning performed directly on the test set",
                explanation=(
                    "Hyperparameters, feature counts, CV fold count (k), or the train/test split ratio appear to be "
                    "selected by maximizing performance on the test set itself without a separate nested validation "
                    "split or untouched external test cohort. This leaks test-set information into model selection."
                ),
                span=test_tune_span,
                rewrite=(
                    "All hyperparameters, feature subsets, and preprocessing choices should be tuned strictly inside "
                    "nested cross-validation (or a dedicated validation split), and the held-out test set evaluated once."
                ),
                discriminating_test=(
                    "Lock model selection inside nested CV on the training split and evaluate the final locked pipeline "
                    "once on an untouched external or held-out test set."
                ),
                caveat_check="No nested CV or untouched external validation set detected for these tuning comparisons.",
            )

    # 4. F13: Pseudoreplication (nested sub-replicates analyzed with flat tests without mixed model)
    has_mixed_model = bool(
        re.search(
            r"\b(mixed[- ]effects?|linear\s+mixed\s+model|LMM|GLMM|hierarchical\s+model|"
            r"nested\s+ANOVA|cluster[- ]robust|mouse[- ]level\s+(?:mean|average)|donor[- ]level|"
            r"pseudobulk|random\s+(?:intercept|effect))\b",
            lower,
        )
    )
    subrep_span = _find_first_match(
        bundle,
        r"(?:\b\d[\d,]*\s+(?:[\w-]+\s+){0,2}(?:cells|nuclei|neurons|segments|spines|wells|fields\s+of\s+view|ROIs|technical\s+replicates|slices|images|measurements)\s+"
        r"(?:from|across|per)\s+\d+\s+(?:[\w-]+\s+){0,2}(?:mice|animals|patients|donors|subjects|biological\s+replicates)\b|"
        r"\b(?:technical\s+replicates|cells|segments)\s+were\s+treated\s+as\s+independent\b|"
        r"\bpooling\s+(?:all\s+)?(?:cells|segments|technical\s+replicates)\s+(?:across|from)\b)",
    )
    flat_test_span = _find_first_match(
        bundle,
        r"\b(two-sample\s+t-test|Student'?s?\s+t-test|unpaired\s+t-test|Welch'?s?\s+t-test|"
        r"Mann-?Whitney|Wilcoxon\s+rank-?sum|one-way\s+ANOVA|ttest_ind|mannwhitneyu)\b",
    )
    if subrep_span and flat_test_span and not has_mixed_model:
        _add(
            mode_id="F13",
            severity="critical",
            status="verified_error",
            confidence=0.90,
            title="Potential pseudoreplication: flat test on nested sub-replicates",
            explanation=(
                "Multiple nested observations (e.g., cells, wells, or technical replicates) were collected "
                "from a small number of biological units (mice/donors/subjects), yet inference uses a "
                "flat test assuming independent samples without hierarchical/mixed-effects modeling or "
                "biological-unit aggregation."
            ),
            span=flat_test_span,
            related=[
                RelatedSpan(
                    role="contradicting_evidence",
                    note="Nested experimental design (sub-replicates per biological unit) described here.",
                    span=subrep_span,
                )
            ]
            if subrep_span.start_char != flat_test_span.start_char
            else [],
            rewrite=(
                "We analyzed nested sub-replicates using a linear mixed-effects model with a random intercept "
                "for biological unit (or aggregated to biological-unit summaries prior to hypothesis testing)."
            ),
            discriminating_test=(
                "Refit with biological unit as the experimental unit (pseudobulk / mixed-effects model with "
                "random intercept per mouse/donor) and check whether the effect survives."
            ),
            caveat_check="No mixed-effects, hierarchical model, or biological-unit aggregation found.",
        )

    # 5. F27: Conditional reversal / p-value inversion
    for s_start, s_end, sent in _iter_sentences(text):
        if re.search(
            r"\b(?:probability\s+that\s+the\s+null\s+hypothesis\s+is\s+true|"
            r"chance\s+that\s+the\s+(?:result|effect)\s+(?:occurred\s+)?by\s+chance\s+(?:alone\s+)?is\s+(?:less\s+than\s+)?(?:p\s*=|0\.|\d+%)|"
            r"p\s*[<=>]\s*0\.\d+[^.]{0,50}means?\s+(?:a\s+)?\d+(?:\.\d+)?%\s+(?:probability|chance)\s+that\s+the\s+(?:hypothesis|effect)\s+is\s+(?:true|real))\b",
            sent,
            flags=re.IGNORECASE,
        ):
            span = _make_span(bundle, s_start, s_end)
            _add(
                mode_id="F27",
                severity="major",
                status="verified_error",
                confidence=0.94,
                title="Conditional probability reversal (misinterpreted p-value)",
                explanation=(
                    "A p-value is P(data at least this extreme | H0), NOT P(H0 | data). Equating 1 - p "
                    "with the probability that the alternative hypothesis is true reverses the conditional "
                    "and neglects the prior base rate."
                ),
                span=span,
                rewrite=(
                    "Under the null hypothesis, data as extreme as or more extreme than observed would occur "
                    "with probability p (note: this is not the posterior probability of the null or alternative hypothesis)."
                ),
                discriminating_test="Compute posterior probability explicitly via Bayes' theorem using a stated prior prevalence.",
            )
            break

    # 6. F03 / F35: Seed-matched alignment without matched null OR circular feature selection ("double dipping")
    has_matched_null = bool(
        re.search(
            r"\b(matched\s+null|cycle\s*0|input\s+library\s+control|multinomial\s+variable-?position|"
            r"held-?out\s+(?:set|cohort|fold)|nested\s+cross-?validation|selective\s+inference|independent\s+validation\s+cohort)\b",
            lower,
        )
    )
    seed_span = _find_first_match(
        bundle,
        r"(?:align(?:ed|ing|ment)\s+[^.\n]{0,60}seed|seed-?matched\s+(?:sequences?|reads?|alignment)|"
        r"selected\s+(?:the\s+)?top\s+\d+\s+(?:most\s+significant\s+|differentially\s+expressed\s+)?(?:genes|features)[^.\n]{0,90}(?:same\s+data|and\s+then\s+(?:tested|evaluated|computed)))",
    )
    if seed_span and not has_matched_null:
        is_seed = "seed" in seed_span.quote.lower()
        _add(
            mode_id="F03" if is_seed else "F35",
            severity="critical",
            status="likely_issue",
            confidence=0.86,
            title=(
                "Seed-matched alignment evaluated without a matched null"
                if is_seed
                else "Potential circular selection (rediscovery of analysis-imposed information)"
            ),
            explanation=(
                "Selecting or aligning sequences around a seed sequence imposes the seed pattern by "
                "construction; without a matched mechanism-free null (e.g., cycle 0 / input library "
                "processed identically) or variable-position multinomial counts, the apparent motif "
                "specificity can be an artifact of selection."
                if is_seed
                else "Features selected using outcomes on the full dataset and then tested/evaluated on "
                "the same observations rediscover selection-imposed structure (double dipping)."
            ),
            span=seed_span,
            rewrite=(
                "To avoid counting seed-fixed bases as evidence of binding specificity, we evaluated "
                "flanking and single-mismatch variable positions against a matched input-library (cycle 0) null."
                if is_seed
                else "Feature selection was performed strictly inside each training fold / discovery split "
                "and evaluated on an independent held-out confirmation set."
            ),
            discriminating_test=(
                "Run the identical seed-matching and logo-construction pipeline on the unselected input "
                "library (cycle 0) or random sequences and compare against the enriched library."
                if is_seed
                else "Repeat the exact selection + test pipeline on permuted/null labels and verify that "
                "held-out confirmation data were never touched during selection."
            ),
            caveat_check="No matched null, cycle-0 baseline, or nested/held-out confirmation detected.",
        )

    # 7. F16: Multiple testing without correction
    has_mtc = bool(
        re.search(
            r"\b(Benjamini[- ]Hochberg|Bonferroni|Holm|FDR|false\s+discovery\s+rate|q-?value|"
            r"adjusted\s+p-?value|p_adj|multipletests|multiple[- ]testing\s+correction|FWER)\b",
            lower,
        )
    )
    many_tests_span = _find_first_match(
        bundle,
        r"\b(?:tested|screened|evaluated|compared|assessed)\s+(?:over\s+|more\s+than\s+)?(\d{2,6})\s+"
        r"(?:[\w-]+\s+){0,2}(?:genes|proteins|metabolites|endpoints|subgroups|hypotheses|candidates|variants|correlations|features)\b",
    )
    raw_p_span = _find_first_match(bundle, r"\bp\s*<\s*0\.05\b")
    if many_tests_span and not has_mtc and raw_p_span:
        related_f16 = []
        if raw_p_span.start_char != many_tests_span.start_char:
            related_f16.append(
                RelatedSpan(
                    role="contradicting_evidence",
                    note="Significance claimed at unadjusted p < 0.05 without multiplicity correction.",
                    span=raw_p_span,
                )
            )
        _add(
            mode_id="F16",
            severity="major",
            status="likely_issue",
            confidence=0.84,
            title="Multiple hypotheses tested at raw p < 0.05 without multiplicity correction",
            explanation=(
                "Dozens or more hypotheses/features are screened while reporting significance at unadjusted "
                "p < 0.05 without FDR, Bonferroni, or independent confirmation, inflating false discoveries."
            ),
            span=many_tests_span,
            related=related_f16,
            rewrite=(
                "Across all tested hypotheses, we controlled the false discovery rate using "
                "Benjamini-Hochberg correction (reporting both raw p-values and q-values) and validated "
                "top hits in an independent cohort."
            ),
            discriminating_test="Apply Benjamini-Hochberg FDR or family-wise error control over the full family of tested hypotheses.",
            caveat_check="No FDR, Bonferroni, Holm, or adjusted p-value mentioned in document.",
        )

    # 8. F08: Unjustified independence default
    indep_span = _find_first_match(
        bundle,
        r"(?:assum(?:ed?|ing)\s+(?:that\s+)?(?:all\s+)?(?:observations?|samples?|errors?|sites?|mutations?|reads?)\s+(?:are|were)\s+independent|"
        r"treated\s+(?:all\s+)?(?:observations?|samples?|sites?)\s+as\s+independent)",
    )
    has_dep_check = bool(
        re.search(
            r"\b(autocorrelation|covariance\s+structure|phylogenetic|block(?:ed)?\s+(?:bootstrap|permutation)|"
            r"cluster[- ]robust|sensitivity\s+analysis\s+for\s+dependence|exchangeability\s+blocks)\b",
            lower,
        )
    )
    if indep_span and not has_dep_check:
        _add(
            mode_id="F08",
            severity="major",
            status="unresolved_question",
            confidence=0.78,
            title="Independence assumed without justification or dependence sensitivity check",
            explanation=(
                "Independence is asserted as a default rather than justified as a mathematical hypothesis. "
                "Even small positive average covariance across samples sharing an origin, batch, time course, "
                "or evolutionary ancestry can severely understate standard errors at large n."
            ),
            span=indep_span,
            rewrite=(
                "We explicitly evaluated potential dependence arising from shared provenance/clustering "
                "using cluster-robust or blocked resampling rather than assuming strict independence."
            ),
            discriminating_test="Estimate intra-cluster / residual covariance and compare nominal SEs against blocked or clustered resampling.",
        )

    # 9. F34: OFAT dogma (Discovery / FN)
    for s_start, s_end, sent in _iter_sentences(text):
        if re.search(
            r"\b(?:only\s+one\s+(?:variable|factor|parameter|mutation|gene)\s+(?:at\s+a\s+time|should\s+be\s+varied|can\s+be\s+changed)|"
            r"varying\s+multiple\s+(?:variables?|factors?|genes?)\s+simultaneously\s+(?:is\s+)?(?:impossible|uninterpretable|invalid|confounded)|"
            r"must\s+vary\s+(?:each\s+)?(?:factor|variable)\s+individually)\b",
            sent,
            flags=re.IGNORECASE,
        ):
            span = _make_span(bundle, s_start, s_end)
            _add(
                mode_id="F34",
                severity="major",
                status="discovery_opportunity",
                confidence=0.87,
                title="One-factor-at-a-time (OFAT) restriction may miss interactions",
                explanation=(
                    "Insisting on varying only one factor at a time can miss epistatic or combinatorial "
                    "interactions invisible at the baseline state, and is often less sample-efficient than "
                    "randomized simultaneous / factorial perturbations when intrinsic dimensionality is low."
                ),
                span=span,
                rewrite=(
                    "We will combine randomized simultaneous / factorial perturbations to screen main effects "
                    "and low-order interactions efficiently, followed by targeted single-factor confirmation."
                ),
                discriminating_test=(
                    "Compare recovery of main effects and pairwise interactions under matched experimental "
                    "budgets between OFAT and randomized factorial / multiplexed perturbation designs."
                ),
            )
            break

    # 10. F24: False dichotomy / omitted quadrants (Discovery / FN)
    for s_start, s_end, sent in _iter_sentences(text):
        if re.search(
            r"\b(?:must\s+be\s+either\s+[^.,;]{3,60}\s+or\s+[^.,;]{3,60}|"
            r"rules?\s+out\s+[\w\s]{2,35},?\s+(?:leaving|confirming|proving)\s+[\w\s]{2,40}\s+as\s+the\s+only|"
            r"only\s+two\s+(?:possibilities|mechanisms|explanations)\s+exist)\b",
            sent,
            flags=re.IGNORECASE,
        ) and not re.search(r"\b(both|neither|combination|interaction|third\s+factor|joint)\b", sent, flags=re.IGNORECASE):
            span = _make_span(bundle, s_start, s_end)
            _add(
                mode_id="F24",
                severity="minor",
                status="discovery_opportunity",
                confidence=0.76,
                title="Possible false dichotomy (omitted joint/neither cases)",
                explanation=(
                    "Framing two mechanisms as mutually exclusive and exhaustive omits the 'both' "
                    "(additive or synergistic interaction), 'neither', and latent-third-factor quadrants."
                ),
                span=span,
                rewrite=(
                    "In addition to mechanisms A and B individually, we should explicitly test joint "
                    "contributions (both A and B), their interaction, and the possibility that neither explains the phenotype."
                ),
                discriminating_test="Enumerate the 2x2 truth table (A only, B only, both, neither) and design a perturbation separating all four cells.",
            )
            break

    # 11. F01: UMI / objects vs kinds
    umi_span = _find_first_match(
        bundle,
        r"(?:UMIs?\s+(?:directly\s+)?(?:count|measure|quantify)\s+(?:the\s+number\s+of\s+)?distinct\s+(?:motifs?|mechanisms?|sequence\s+classes?|binding\s+modes?)|"
        r"number\s+of\s+UMIs?\s+equals?\s+(?:the\s+)?number\s+of\s+distinct\s+(?:sequences?|motifs?|types?))",
    )
    if umi_span:
        _add(
            mode_id="F01",
            severity="major",
            status="verified_error",
            confidence=0.91,
            title="Type-token confusion: UMI count equated with distinct kinds",
            explanation=(
                "Unique molecular identifiers (UMIs) estimate the count of distinct original molecules "
                "(tokens), not the number of distinct sequence motifs, classes, or biological mechanisms (types)."
            ),
            span=umi_span,
            rewrite=(
                "UMIs estimate distinct captured molecule instances (subject to collision/error models), "
                "whereas distinct sequence classes or mechanisms must be counted after defining an explicit type equivalence relation."
            ),
        )

    # 12. F18: Base-rate neglect (supports both single-sentence and cross-sentence claims)
    sens_span = _find_first_match(
        bundle,
        r"\b\d{2,3}(?:\.\d+)?%\s+(?:sensitive|sensitivity|accurate|specificity)\b",
    )
    if sens_span and not re.search(r"\b(prevalence|base\s+rate|prior|Bayes|PPV|positive\s+predictive\s+value)\b", lower):
        for s_start, s_end, sent in _iter_sentences(text):
            if re.search(
                r"\b(?:tests?\s+positive[^.]{0,60}\d{2,3}(?:\.\d+)?%\s+(?:probability|chance|likely)|"
                r"(?:means?|implies?|therefore)[^.]{0,60}\d{2,3}(?:\.\d+)?%\s+(?:probability|chance|likely)\s+(?:of|that)\s+(?:having|a\s+true|the\s+patient))",
                sent,
                flags=re.IGNORECASE,
            ):
                span = _make_span(bundle, s_start, s_end)
                related_f18 = []
                if sens_span.start_char != span.start_char:
                    related_f18.append(
                        RelatedSpan(
                            role="missing_context",
                            note="Test sensitivity/specificity stated without population prevalence / base rate.",
                            span=sens_span,
                        )
                    )
                _add(
                    mode_id="F18",
                    severity="major",
                    status="verified_error",
                    confidence=0.90,
                    title="Base-rate neglect when translating test accuracy to posterior probability",
                    explanation=(
                        "Sensitivity and specificity alone do not determine positive predictive value (PPV). "
                        "When disease/event prevalence is low, even a 99%-accurate test can yield mostly false positives."
                    ),
                    span=span,
                    related=related_f18,
                    rewrite=(
                        "Given sensitivity Se, specificity Sp, and population prevalence pi, the positive "
                        "predictive value is PPV = (Se * pi) / (Se * pi + (1 - Sp) * (1 - pi))."
                    ),
                )
                break

    # 13. F37: Individual reliability fallacy (Aggregation / FN)
    for s_start, s_end, sent in _iter_sentences(text):
        if re.search(
            r"\b(?:because\s+individual\s+(?:measurements?|cells?|reads?|observations?)\s+are\s+(?:too\s+)?noisy[^.]{0,90}"
            r"(?:cannot|impossible\s+to|unreliable\s+to)\s+(?:estimate|infer|measure)\s+(?:the\s+)?(?:population|group|average|aggregate|mean)|"
            r"discarded\s+(?:the\s+)?(?:dataset|assay)\s+because\s+single-?(?:cell|molecule)\s+(?:noise|error)\s+is\s+high)\b",
            sent,
            flags=re.IGNORECASE,
        ):
            span = _make_span(bundle, s_start, s_end)
            _add(
                mode_id="F37",
                severity="minor",
                status="discovery_opportunity",
                confidence=0.83,
                title="Individual reliability fallacy: noisy single observations can still yield precise aggregates",
                explanation=(
                    "High per-observation noise does not invalidate a population or group estimator: "
                    "zero-mean random errors average down at rate O(1/sqrt(n)) provided bias and covariance are controlled."
                ),
                span=span,
                rewrite=(
                    "Although individual observations have high variance, the standard error of the aggregate "
                    "estimator depends on sample size, systematic bias, and error covariance, and should be evaluated directly."
                ),
            )
            break

    # 14. F07: Assumed optimality / premature trade-off (Discovery / FN)
    for s_start, s_end, sent in _iter_sentences(text):
        if re.search(
            r"\b(?:fundamental|inherent|unavoidable|inevitable)\s+trade-?off\s+between\b",
            sent,
            flags=re.IGNORECASE,
        ) and not re.search(r"\b(Pareto|frontier|bound|theorem|proved|information-theoretic)\b", lower):
            span = _make_span(bundle, s_start, s_end)
            _add(
                mode_id="F07",
                severity="suggestion",
                status="discovery_opportunity",
                confidence=0.72,
                title="Trade-off asserted as fundamental without testing Pareto-improving directions",
                explanation=(
                    "Observed negative correlation between two objectives in existing systems does not "
                    "prove the system sits on a fundamental Pareto frontier; joint improvements may remain available."
                ),
                span=span,
                rewrite=(
                    "Under current designs we observe a trade-off between these objectives; whether this "
                    "reflects a fundamental constraint or sub-Pareto operating point remains to be tested."
                ),
            )
            break

    # Sort findings by position in document so inline UI feels natural
    findings.sort(key=lambda f: (f.flagged_span.start_char if f.flagged_span.start_char >= 0 else 10**9, f.id))
    return emap, findings
