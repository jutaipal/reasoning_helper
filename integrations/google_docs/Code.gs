/**
 * Reasoning Helper — Native Google Docs Sidebar Add-on (Apps Script)
 * Grounded in FAILURE_MODES.md (F01-F41) and REASONING_LAYERS.md.
 *
 * Install: Open a Google Doc -> Extensions -> Apps Script -> paste Code.gs & Sidebar.html.
 */

const DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite";
const GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions";

const LAYER_COLORS = {
  verification: "#fde2e2", // soft coral
  discovery: "#fef3c7",    // soft amber
  structural: "#ede9fe",   // soft lavender
  aggregation: "#ccfbf1",  // soft teal
};

const COMPACT_CATALOG = [
  "F01 [structural/both] UMI / objects vs kinds (type-token confusion)",
  "F02 [verification/FP] Statistics-to-biology leap (enrichment != mechanism)",
  "F03 [structural/both] Conditional representation / seed-imposed structure without matched null",
  "F04 [verification/FP] Ecological fallacy (group trend applied to individuals)",
  "F05 [structural/both] Type I / Type II confusion & pathway coverage",
  "F06 [discovery/FN] Incomplete mental models / omitted alternatives",
  "F07 [discovery/FN] Assumed optimality / premature fundamental trade-off",
  "F08 [verification/FP] Unjustified independence default across correlated/clustered units",
  "F09 [discovery/FN] Non-significance (p > 0.05) treated as evidence of no effect without TOST/power",
  "F10 [structural/both] Irrelevant-context heuristic transfer",
  "F11 [verification/FP] Selection / collider bias",
  "F12 [discovery/FN] Survivorship & publication bias (excluding dropouts/failures)",
  "F13 [verification/FP] Pseudoreplication (nested cells/replicates analyzed as independent N)",
  "F14 [verification/FP] Regression to the mean misattributed to intervention",
  "F15 [verification/FP] Confounding / reverse causation (causal claims from observational design)",
  "F16 [verification/FP] Multiple testing / researcher degrees of freedom without FDR/multiplicity control",
  "F17 [verification/FP] Data leakage, preprocessing before split, test-set tuning, or non-grouped splits",
  "F18 [verification/FP] Base-rate neglect (ignoring prevalence when interpreting sensitivity/specificity)",
  "F19 [structural/both] Simpson's paradox (aggregate trend reverses within strata)",
  "F20 [verification/FP] Metric substitution / Goodhart effects",
  "F21 [discovery/FN] Single-cause fixation / premature explanation",
  "F22 [verification/FP] Overconfidence from model expressivity (fit != mechanism)",
  "F23 [discovery/FN] Conflating absence of evidence and evidence of absence",
  "F24 [discovery/FN] False dichotomies & omitted quadrants (ignoring both/neither/interaction)",
  "F25 [verification/FP] Dependence-blind null / permutation tests",
  "F26 [structural/both] Quantifier reversal (for-all exists != exists for-all)",
  "F27 [verification/FP] Conditional reversal / p-value inversion (P(A|B) != P(B|A))",
  "F28 [structural/both] Noncommutativity of selection/aggregation/nonlinear operations",
  "F29 [structural/both] Invalid composition of locally valid statements",
  "F30 [discovery/FN] Premature closure / belief bias",
  "F31 [verification/FP] Correlated reviewer / model consensus treated as independent proof",
  "F32 [discovery/FN] Premature hypothesis rejection from low-power screens",
  "F33 [discovery/FN] Ambient vs intrinsic dimensionality",
  "F34 [discovery/FN] One-factor-at-a-time (OFAT) dogma rejecting simultaneous/factorial designs",
  "F35 [verification/FP] Rediscovery of analysis-imposed information / double dipping",
  "F36 [structural/both] Context-bound correction / failure of structural transfer",
  "F37 [aggregation/FN] Individual reliability fallacy (noisy single obs can yield precise aggregates)",
  "F38 [aggregation/FN] Assumed completeness requirement before aggregate inference",
  "F39 [aggregation/both] Failure to recognize informational partitions / grouping labels",
  "F40 [aggregation/FP] Confusing random and systematic error",
  "F41 [aggregation/both] Confusing observed dimensionality with generative complexity"
].join("\n");

const STAGE12_SYSTEM = `You are a "Grammarly for Science & Reasoning" auditor grounded in FAILURE_MODES.md (F01-F41).
Audit the ENTIRE Google Doc at once so cross-section contradictions (Abstract/Discussion vs Methods/Results/Tables) are caught.

Rules (calibrated on 100 real papers):
1. Separate Verification (FP / overstated claims) from Discovery (FN / premature dismissal, OFAT dogma, false dichotomies) and Structural/Aggregation issues.
2. Do NOT flag textbook background statements in Introduction (or noun phrases like "leading cause of death"), meta-science papers critiquing cited examples, or limitations the authors already transparently quantified.
3. If the document is carefully qualified (e.g., TOST bounds, mixed-effects models, train-only preprocessing + external validation, explicit causal disclaimers), return an empty findings array.
4. Every finding MUST include an exact contiguous verbatim substring \`flagged_quote\` (no "..." ellipses) from the document, optional \`related_spans\` pointing to contradicting Methods/Results passages, a concrete \`suggested_rewrite\` (or null), and a \`discriminating_test\` (or null).

Return ONLY valid JSON:
{
  "summary": "1-2 sentence summary",
  "findings": [
    {
      "failure_mode_id": "F09",
      "layer": "discovery|verification|structural|aggregation",
      "severity": "critical|major|minor|suggestion",
      "confidence": 0.85,
      "title": "Short card headline",
      "explanation": "Concrete diagnosis citing the document's actual methods/results.",
      "flagged_quote": "EXACT verbatim substring from the document",
      "related_quote": "Optional EXACT verbatim substring from Methods/Results contradicting flagged_quote (or null)",
      "related_note": "Why the remote passage matters (or null)",
      "suggested_rewrite": "Drop-in replacement for flagged_quote (or null)",
      "discriminating_test": "Control, re-analysis, or experiment if wording alone cannot fix it (or null)"
    }
  ]
}`;

const STAGE3_SYSTEM = `You are Stage 3 (Adversarial Precision Filter) of a scientific reasoning checker.
For each candidate finding:
1. Check whether the author ALREADY addressed, qualified, or quantified this limitation elsewhere in the document (Methods, Limitations, TOST, LMM, external validation). If so, DROP it.
2. Drop findings that critique cited examples in a review/tutorial, Introduction background facts, or noun uses of "cause".
3. Ensure every kept \`flagged_quote\` is a clean contiguous verbatim substring (no "..." ellipses).
Return ONLY valid JSON: {"summary": "...", "dropped_count": 0, "kept_findings": [ ... ]}`;

function onOpen() {
  DocumentApp.getUi()
    .createMenu("Reasoning Helper")
    .addItem("Open Checker Sidebar", "showSidebar")
    .addItem("Set Gemini API Key", "promptApiKey")
    .addSeparator()
    .addItem("Clear Reasoning Highlights", "clearHighlights")
    .addToUi();
}

function showSidebar() {
  const html = HtmlService.createHtmlOutputFromFile("Sidebar")
    .setTitle("Reasoning Helper")
    .setWidth(340);
  DocumentApp.getUi().showSidebar(html);
}

function promptApiKey() {
  const ui = DocumentApp.getUi();
  const res = ui.prompt(
    "Set Gemini API Key",
    "Paste your Google AI Studio key (AIza...). Stored privately in your user properties (never inside the doc).",
    ui.ButtonSet.OK_CANCEL
  );
  if (res.getSelectedButton() === ui.Button.OK) {
    const key = res.getResponseText().trim();
    if (key) {
      PropertiesService.getUserProperties().setProperty("RH_GEMINI_API_KEY", key);
      ui.alert("Saved Gemini API key for your Google account.");
    }
  }
}

function getSettings() {
  const props = PropertiesService.getUserProperties();
  return {
    hasApiKey: Boolean(props.getProperty("RH_GEMINI_API_KEY")),
    model: props.getProperty("RH_MODEL") || DEFAULT_GEMINI_MODEL,
    serverUrl: props.getProperty("RH_SERVER_URL") || "",
  };
}

function saveSettings(settings) {
  const props = PropertiesService.getUserProperties();
  if (settings.apiKey && settings.apiKey.trim()) {
    props.setProperty("RH_GEMINI_API_KEY", settings.apiKey.trim());
  }
  if (settings.model && settings.model.trim()) {
    props.setProperty("RH_MODEL", settings.model.trim());
  }
  props.setProperty("RH_SERVER_URL", (settings.serverUrl || "").trim());
  return getSettings();
}

function _callGeminiJson(apiKey, model, systemPrompt, userPrompt, temperature) {
  const payload = {
    model: model,
    temperature: temperature,
    max_tokens: 8192,
    response_format: { type: "json_object" },
    messages: [
      { role: "system", content: systemPrompt + "\n\nRespond ONLY with a single valid RFC-8259 JSON object." },
      { role: "user", content: userPrompt },
    ],
  };
  const resp = UrlFetchApp.fetch(GEMINI_ENDPOINT, {
    method: "post",
    contentType: "application/json",
    headers: { Authorization: "Bearer " + apiKey },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true,
  });
  const code = resp.getResponseCode();
  const body = resp.getContentText();
  if (code < 200 || code >= 300) {
    throw new Error("Gemini API HTTP " + code + ": " + body.slice(0, 350));
  }
  const parsed = JSON.parse(body);
  const content = (parsed.choices && parsed.choices[0] && parsed.choices[0].message && parsed.choices[0].message.content) || "";
  const cleaned = content.trim().replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "");
  const repaired = cleaned.replace(/,\s*([}\]])/g, "$1");
  return JSON.parse(repaired);
}

function runReasoningAudit(options) {
  const doc = DocumentApp.getActiveDocument();
  const text = doc.getBody().getText().trim();
  if (!text) {
    throw new Error("Document is empty.");
  }

  const props = PropertiesService.getUserProperties();
  const serverUrl = ((options && options.serverUrl) || props.getProperty("RH_SERVER_URL") || "").trim();
  const model = ((options && options.model) || props.getProperty("RH_MODEL") || DEFAULT_GEMINI_MODEL).trim();
  const applyHighlights = options ? options.highlight !== false : true;

  let findings = [];
  let summary = "";
  let droppedCount = 0;

  if (serverUrl) {
    // Optional: delegate to a self-hosted Reasoning Checker FastAPI server
    const apiKey = props.getProperty("RH_GEMINI_API_KEY") || "";
    const headers = {};
    if (apiKey) headers["X-API-Key"] = apiKey;
    const resp = UrlFetchApp.fetch(serverUrl.replace(/\/$/, "") + "/api/check", {
      method: "post",
      contentType: "application/json",
      headers: headers,
      payload: JSON.stringify({
        title: doc.getName(),
        text: text,
        config: { provider: apiKey ? "gemini" : "heuristic", model: model, fast_mode: true },
      }),
      muteHttpExceptions: true,
    });
    if (resp.getResponseCode() >= 300) {
      throw new Error("Checker server HTTP " + resp.getResponseCode() + ": " + resp.getContentText().slice(0, 300));
    }
    const data = JSON.parse(resp.getContentText());
    summary = data.summary || "";
    droppedCount = (data.metrics && data.metrics.filtered_false_positives) || 0;
    findings = (data.findings || []).map((f) => ({
      failure_mode_id: f.failure_mode_id,
      layer: f.layer,
      severity: f.severity,
      confidence: f.confidence,
      title: f.title,
      explanation: f.explanation,
      flagged_quote: (f.flagged_span && f.flagged_span.quote) || "",
      related_quote: f.related_spans && f.related_spans[0] ? f.related_spans[0].span.quote : null,
      related_note: f.related_spans && f.related_spans[0] ? f.related_spans[0].note : null,
      suggested_rewrite: f.suggested_rewrite || null,
      discriminating_test: f.discriminating_test || null,
    }));
  } else {
    const apiKey = props.getProperty("RH_GEMINI_API_KEY");
    if (!apiKey) {
      throw new Error("No Gemini API key set. Click 'Settings' in the sidebar or 'Reasoning Helper -> Set Gemini API Key'.");
    }
    // Stage 1+2 combined long-context audit
    const userPrompt =
      "### FAILURE MODES CATALOG (F01-F41)\n" + COMPACT_CATALOG +
      "\n\n### FULL GOOGLE DOC (" + doc.getName() + ")\n" + text;
    const s12 = _callGeminiJson(apiKey, model, STAGE12_SYSTEM, userPrompt, 0.1);
    summary = s12.summary || "";
    findings = Array.isArray(s12.findings) ? s12.findings : [];

    // Stage 3 adversarial precision filter (only when findings > 0)
    if (findings.length > 0) {
      const s3Prompt =
        "### CANDIDATE FINDINGS\n" + JSON.stringify(findings, null, 2) +
        "\n\n### FULL GOOGLE DOC FOR CAVEAT CHECKING\n" + text;
      const s3 = _callGeminiJson(apiKey, model, STAGE3_SYSTEM, s3Prompt, 0.0);
      if (Array.isArray(s3.kept_findings)) {
        droppedCount = Math.max(0, findings.length - s3.kept_findings.length);
        findings = s3.kept_findings;
      }
      if (s3.summary) summary = s3.summary;
    }
  }

  if (applyHighlights) {
    clearHighlights();
    highlightFindings(findings);
  }

  return {
    title: doc.getName(),
    estimatedTokens: Math.ceil(text.length / 3.6),
    summary: summary || (findings.length ? "Flagged " + findings.length + " item(s)." : "No reasoning issues flagged."),
    droppedCount: droppedCount,
    findings: findings,
  };
}

function _escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function _findQuoteRange(body, quote) {
  if (!quote) return null;
  const clean = quote.trim();
  if (!clean) return null;
  // Try exact first line or up to 160 chars (Google Docs findText is per-paragraph)
  const candidates = [clean];
  if (clean.indexOf("\n") !== -1) candidates.push(clean.split("\n")[0].trim());
  if (clean.length > 140) candidates.push(clean.slice(0, 140).trim());
  for (let i = 0; i < candidates.length; i++) {
    const c = candidates[i];
    if (c.length < 8) continue;
    const found = body.findText(_escapeRegex(c));
    if (found) return found;
  }
  return null;
}

function highlightFindings(findings) {
  const body = DocumentApp.getActiveDocument().getBody();
  for (let i = 0; i < findings.length; i++) {
    const f = findings[i];
    const range = _findQuoteRange(body, f.flagged_quote);
    if (!range) continue;
    const elem = range.getElement();
    if (elem.editAsText) {
      const color = LAYER_COLORS[f.layer] || LAYER_COLORS.verification;
      elem.editAsText().setBackgroundColor(range.getStartOffset(), range.getEndOffsetInclusive(), color);
    }
  }
}

function clearHighlights() {
  const body = DocumentApp.getActiveDocument().getBody();
  const palette = Object.keys(LAYER_COLORS).map((k) => LAYER_COLORS[k].toLowerCase());
  const numChildren = body.getNumChildren();
  for (let i = 0; i < numChildren; i++) {
    const child = body.getChild(i);
    if (child.editAsText) {
      const txt = child.editAsText();
      const indices = txt.getTextAttributeIndices();
      const len = txt.getText().length;
      for (let j = 0; j < indices.length; j++) {
        const start = indices[j];
        const end = (j + 1 < indices.length ? indices[j + 1] : len) - 1;
        if (end < start) continue;
        const bg = txt.getBackgroundColor(start);
        if (bg && palette.indexOf(bg.toLowerCase()) !== -1) {
          txt.setBackgroundColor(start, end, null);
        }
      }
    }
  }
  return true;
}

function jumpToQuote(quote) {
  const doc = DocumentApp.getActiveDocument();
  const range = _findQuoteRange(doc.getBody(), quote);
  if (!range) return false;
  const builder = doc.newRange();
  builder.addElement(range.getElement(), range.getStartOffset(), range.getEndOffsetInclusive());
  doc.setSelection(builder.build());
  return true;
}

function applyRewrite(oldQuote, newText) {
  if (!oldQuote || !newText) return false;
  const doc = DocumentApp.getActiveDocument();
  const body = doc.getBody();
  const range = _findQuoteRange(body, oldQuote);
  if (!range) return false;
  const elem = range.getElement();
  if (!elem.editAsText) return false;
  const txt = elem.editAsText();
  const s = range.getStartOffset();
  const e = range.getEndOffsetInclusive();
  txt.deleteText(s, e);
  txt.insertText(s, newText);
  txt.setBackgroundColor(s, s + newText.length - 1, null);
  return true;
}
