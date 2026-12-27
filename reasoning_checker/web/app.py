"""FastAPI backend for the Grammarly-style Reasoning Helper Web UI."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from ..catalog import load_default_catalog
from ..engine import ReasoningChecker
from ..ingest import ingest_bytes, ingest_text
from ..models import AuditConfig, AuditResult, DocumentKind
from ..providers import DEFAULT_MODELS, ProviderError

STATIC_DIR = Path(__file__).resolve().parent / "static"

BUILTIN_EXAMPLES: list[dict[str, str]] = [
    {
        "id": "manuscript_cross_section",
        "label": "Manuscript: Cross-Section Contradictions (F15 + F09 + F16)",
        "document_kind": "manuscript",
        "title": "Microbiome & Enhancer Manuscript Draft",
        "text": (
            "# Gut Microbiome Signatures and Enhancer Activity in Metabolic Syndrome\n\n"
            "## Abstract\n"
            "Here we show that reduced Bifidobacterium abundance directly causes insulin resistance in adults aged 40-65. "
            "In addition, deletion of Enhancer-7 proves there is no effect on downstream IRS2 transcription.\n\n"
            "## Methods\n"
            "We analyzed stool 16S rRNA profiles and fasting glucose in an observational cohort of 420 clinic patients recruited during routine annual checkups. "
            "We tested 85 serum metabolites between cases and controls using two-sided Wilcoxon tests. "
            "For Enhancer-7 validation, we measured IRS2 mRNA by RT-qPCR in n = 4 wild-type and n = 4 deletion replicates.\n\n"
            "## Results\n"
            "Participants in the lowest quartile of Bifidobacterium had higher HOMA-IR (beta = 0.42, p = 0.0002). "
            "Six metabolites reached p < 0.05 and were declared significant biomarkers. "
            "Enhancer-7 deletion decreased mean IRS2 expression by 19%, which was not statistically significant (p = 0.23).\n\n"
            "## Discussion\n"
            "Because the IRS2 expression change was non-significant, this demonstrates that Enhancer-7 has no effect on IRS2 regulation and rules out any regulatory role. "
            "Furthermore, our cohort establishes that loss of Bifidobacterium drives metabolic deterioration."
        ),
    },
    {
        "id": "code_and_paper_leakage",
        "label": "Code + Paper: ML Leakage & Pseudoreplication (F17 + F13)",
        "document_kind": "code_and_text",
        "title": "Single-Cell Drug Response + Spine Analysis",
        "text": (
            "# Predicting Drug Response and Synaptic Remodeling\n\n"
            "## Results\n"
            "Our single-cell classifier predicts patient response with an AUROC of 0.96 on held-out data. "
            "In parallel imaging experiments, drug treatment dramatically increased dendritic spine density (p = 1.2e-14).\n\n"
            "## Methods\n"
            "We profiled 12,000 cells from 18 patients (indexed by patient_id). "
            "For imaging, we quantified 600 dendritic segments from 3 treated mice and 600 dendritic segments from 3 control mice, "
            "and compared all pooled segments using an unpaired two-sample t-test.\n\n"
            "## Code (analysis_pipeline.py)\n"
            "```python\n"
            "from sklearn.preprocessing import StandardScaler\n"
            "from sklearn.feature_selection import SelectKBest\n"
            "from sklearn.model_selection import train_test_split\n"
            "from sklearn.linear_model import LogisticRegression\n"
            "from scipy.stats import ttest_ind\n\n"
            "# 1. Single-cell classifier (12,000 cells from 18 patients)\n"
            "X_scaled = StandardScaler().fit_transform(X)\n"
            "X_sel = SelectKBest(k=50).fit_transform(X_scaled, y)\n"
            "X_train, X_test, y_train, y_test = train_test_split(X_sel, y, test_size=0.2, random_state=42)\n"
            "clf = LogisticRegression().fit(X_train, y_train)\n\n"
            "# 2. Spine density comparison (1,200 segments from 6 mice)\n"
            "t_stat, p_val = ttest_ind(drug_segments, ctrl_segments)\n"
            "```"
        ),
    },
    {
        "id": "proposal_discovery",
        "label": "Proposal: Discovery & Design Traps (F34 + F24 + F37 + F07)",
        "document_kind": "proposal",
        "title": "Grant Proposal — Combinatorial Regulatory Grammar",
        "text": (
            "# Specific Aim 2: Dissecting Combinatorial Enhancer Grammar\n\n"
            "## Experimental Plan\n"
            "Because the locus contains 14 candidate transcription factor binding motifs, we will mutate each motif individually. "
            "Only one variable at a time should be varied, because varying multiple factors simultaneously is uninterpretable and confounded.\n\n"
            "## Mechanistic Hypothesis\n"
            "Promoter activation must be either mediated by long-range chromatin looping or driven by local condensate formation. "
            "Our preliminary Hi-C assay rules out looping, leaving condensate formation as the only viable mechanism.\n\n"
            "## Assay Feasibility\n"
            "Because individual cells are too noisy in low-depth scRNA-seq, it is impossible to estimate the population mean expression shift across 50,000 cells, so we will exclude scRNA-seq.\n\n"
            "## Modeling Strategy\n"
            "Prior benchmarks showed a fundamental trade-off between interpretability and predictive accuracy."
        ),
    },
    {
        "id": "clean_control",
        "label": "Clean Control: Well-Reasoned Study (Expect 0 False Alarms)",
        "document_kind": "code_and_text",
        "title": "Well-Controlled Study (Negative Control)",
        "text": (
            "# Observational Cohort and Patient-Held-Out Classifier\n\n"
            "## Abstract\n"
            "In an observational cohort of 1,200 adults, shorter sleep duration was associated with elevated morning cortisol. "
            "Because this design is observational, these findings do not establish causation.\n\n"
            "## Methods\n"
            "Multiplicity across 15 secondary endpoints was controlled via Benjamini-Hochberg FDR. "
            "For evening melatonin, we performed a two one-sided equivalence test (TOST) with equivalence bounds of +/-0.15 SD. "
            "For nested imaging measurements across 8 treated and 8 control mice, we fitted a linear mixed-effects model with a random intercept for mouse_id. "
            "To prevent patient_id leakage, all scaling was fitted strictly inside StratifiedGroupKFold.\n\n"
            "## Code (train_clean.py)\n"
            "```python\n"
            "from sklearn.pipeline import make_pipeline\n"
            "from sklearn.preprocessing import StandardScaler\n"
            "from sklearn.model_selection import StratifiedGroupKFold, cross_val_score\n"
            "from sklearn.linear_model import LogisticRegression\n\n"
            "pipe = make_pipeline(StandardScaler(), LogisticRegression())\n"
            "cv = StratifiedGroupKFold(n_splits=5)\n"
            "scores = cross_val_score(pipe, X, y, cv=cv, groups=patient_id, scoring='roc_auc')\n"
            "```\n\n"
            "## Results\n"
            "Evening melatonin difference was -0.02 SD (95% CI -0.09 to 0.05, p = 0.58; TOST p = 0.004), supporting equivalence within +/-0.15 SD. "
            "Patient-held-out AUROC was 0.81 (95% CI 0.76-0.86)."
        ),
    },
]


class CheckRequest(BaseModel):
    text: str = Field(..., min_length=1)
    title: str = "Untitled Draft"
    filename: str = "draft.md"
    config: AuditConfig = Field(default_factory=AuditConfig)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Reasoning Helper — Science & Reasoning Checker",
        version="0.1.0",
        description="Long-context scientific reasoning checker grounded in FAILURE_MODES.md (F01-F41).",
    )
    catalog = load_default_catalog()
    checker = ReasoningChecker(catalog=catalog)

    @app.get("/", response_class=HTMLResponse)
    def serve_index() -> Any:
        index_path = STATIC_DIR / "index.html"
        if not index_path.is_file():
            raise HTTPException(status_code=500, detail="Web UI index.html not found.")
        return FileResponse(index_path)

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "catalog_count": len(catalog),
            "configured_env_providers": {
                "gemini": bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")),
                "anthropic": bool(os.environ.get("ANTHROPIC_API_KEY")),
                "openai": bool(os.environ.get("OPENAI_API_KEY")),
            },
            "default_models": DEFAULT_MODELS,
        }

    @app.get("/api/catalog")
    def get_catalog(layer: str | None = None, q: str | None = None) -> dict[str, Any]:
        modes = catalog.search(q) if q else catalog.all()
        if layer:
            modes = [m for m in modes if m.layer == layer]
        return {"count": len(modes), "modes": [m.model_dump() for m in modes]}

    @app.get("/api/examples")
    def get_examples() -> dict[str, Any]:
        return {"examples": BUILTIN_EXAMPLES}

    @app.post("/api/check", response_model=AuditResult)
    def check_document(
        req: CheckRequest,
        x_api_key: str | None = Header(default=None),
    ) -> AuditResult:
        bundle = ingest_text(
            req.text,
            title=req.title,
            document_kind=req.config.document_kind,
            filename=req.filename,
        )
        try:
            return checker.audit(bundle, config=req.config, api_key=x_api_key)
        except ProviderError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/ingest")
    async def upload_and_ingest(
        files: list[UploadFile] = File(...),
        document_kind: DocumentKind = Form(default="auto"),
    ) -> dict[str, Any]:
        """Ingest one or more uploaded files (.md, .tex, .pdf, .ipynb, .py, .R) into a unified editable text bundle."""
        if not files:
            raise HTTPException(status_code=400, detail="No files uploaded.")
        parts: list[str] = []
        names: list[str] = []
        warnings: list[str] = []
        for uf in files:
            data = await uf.read()
            fname = uf.filename or "upload.txt"
            try:
                sub = ingest_bytes(data, fname, document_kind="auto")
            except RuntimeError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            names.append(fname)
            warnings.extend(sub.warnings)
            if len(files) == 1:
                parts.append(sub.text)
            else:
                parts.append(f"=== FILE: {fname} ===\n{sub.text}")

        combined = "\n\n".join(parts)
        bundle = ingest_text(
            combined,
            title=" + ".join(names[:3]),
            document_kind=document_kind,
            filename=names[0],
        )
        from ..ingest import infer_document_kind

        inferred_kind = infer_document_kind(combined, names, requested=document_kind)
        return {
            "title": bundle.title,
            "source_files": names,
            "document_kind": inferred_kind,
            "estimated_tokens": bundle.estimated_tokens,
            "section_count": len(bundle.sections),
            "warnings": warnings,
            "text": bundle.text,
        }

    class UrlImportRequest(BaseModel):
        url: str = Field(..., min_length=8)
        title: str | None = None

    class ImportGdocRequest(BaseModel):
        source_url: str = Field(..., min_length=8)
        title: str | None = None
        config: AuditConfig = Field(default_factory=lambda: AuditConfig(provider="gemini", fast_mode=True))
        post_comments: bool = True
        dry_run: bool = False

    @app.post("/api/import-url")
    def import_url(req: UrlImportRequest) -> dict[str, Any]:
        """Fetch a web PDF or full-text article URL and convert it to clean Markdown for the editor."""
        from ..web_import import SourceFetchError, is_url, load_source

        if not is_url(req.url):
            raise HTTPException(status_code=400, detail="Expected an http:// or https:// URL.")
        try:
            loaded = load_source(req.url, title=req.title)
        except SourceFetchError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        bundle = ingest_text(loaded.markdown, title=loaded.title, filename=f"{loaded.title}.md")
        return {
            "title": loaded.title,
            "source_type": loaded.source_type,
            "source_ref": loaded.source_ref,
            "estimated_tokens": bundle.estimated_tokens,
            "section_count": len(bundle.sections),
            "warnings": loaded.warnings,
            "text": loaded.markdown,
        }

    @app.post("/api/import-gdoc")
    def import_url_to_gdoc(req: ImportGdocRequest) -> dict[str, Any]:
        """Filter a web PDF or full-text article URL directly into an audited private Google Doc."""
        from ..gdocs import GoogleDocsError, import_and_audit_to_gdoc
        from ..web_import import SourceFetchError, is_url

        if not is_url(req.source_url):
            raise HTTPException(status_code=400, detail="Expected an http:// or https:// URL.")
        try:
            outcome = import_and_audit_to_gdoc(
                req.source_url,
                config=req.config,
                title=req.title,
                dry_run=req.dry_run,
                post_comments=req.post_comments,
            )
        except (SourceFetchError, GoogleDocsError, ProviderError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return {
            "title": outcome["title"],
            "source_type": outcome["source_type"],
            "doc_id": outcome["doc_id"],
            "link": outcome["link"],
            "comment_summary": outcome["comment_summary"],
            "warnings": outcome["warnings"],
            "audit": outcome["result"].model_dump(mode="json"),
        }

    @app.post("/api/annotate-pdf")
    async def annotate_uploaded_pdf(
        file: UploadFile = File(...),
        provider: str = Form(default="gemini"),
        model: str | None = Form(default=None),
        fast_mode: bool = Form(default=True),
        x_api_key: str | None = Header(default=None),
    ) -> Any:
        """Audit an uploaded PDF and return a natively highlighted + commented PDF file."""
        import tempfile
        from fastapi.responses import Response

        from ..pdf_annotate import PdfAnnotateError, audit_and_annotate_pdf

        raw = await file.read()
        fname = file.filename or "manuscript.pdf"
        if raw[:5] != b"%PDF-":
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid PDF.")

        with tempfile.TemporaryDirectory() as tmpdir:
            in_path = Path(tmpdir) / fname
            out_path = Path(tmpdir) / f"{Path(fname).stem}_audited.pdf"
            in_path.write_bytes(raw)
            cfg = AuditConfig(provider=provider, model=model or None, fast_mode=fast_mode)  # type: ignore[arg-type]
            try:
                outcome = audit_and_annotate_pdf(in_path, output_path=out_path, config=cfg, api_key=x_api_key)
            except (PdfAnnotateError, ProviderError) as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            pdf_out = out_path.read_bytes()

        ann = outcome["annotation_summary"]
        return Response(
            content=pdf_out,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{Path(fname).stem}_audited.pdf"',
                "X-Reasoning-Findings": str(ann["total_findings"]),
                "X-Reasoning-Highlights": str(ann["highlighted_count"]),
                "X-Reasoning-Sticky-Notes": str(ann["sticky_note_count"]),
            },
        )

    return app


app = create_app()
