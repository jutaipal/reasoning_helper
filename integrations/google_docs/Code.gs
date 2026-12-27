/**
 * Reasoning Helper — Single-File Google Docs Add-on (Apps Script)
 * Grounded in FAILURE_MODES.md (F01-F41) and REASONING_LAYERS.md.
 *
 * Works BOTH as:
 *   1. A 1-file personal/template script (paste ONLY this file into Code.gs — no Sidebar.html needed!), AND
 *   2. A Google Workspace Marketplace Editor Add-on (Private lab/university domain or Public Marketplace).
 *
 * Features:
 * - Full-document Gemini reasoning audit with Stage 3 false-positive filtering and 503/429 retry + fallback.
 * - Native Google Docs Track Changes (Suggesting mode via Docs API v1 `writeMode: "SUGGEST"`)
 *   with automatic reasoning explanations attached as replies (`addCommentReply`).
 * - Native text-anchored margin comments (`insertComment`) for complex methodological,
 *   statistical, or experimental issues where a simple prose rewrite is not appropriate.
 *
 * 1-File Setup in Any Google Doc:
 * 1. Open Google Doc -> Extensions -> Apps Script.
 * 2. Replace everything in Code.gs with this file.
 * 3. Click Services (+) on the left -> select "Google Docs API" -> Add.
 * 4. Click Save (Ctrl+S / Cmd+S), reload your Google Doc, open Reasoning Helper -> Open Checker Sidebar.
 */

// Set to false when publishing to the public Google Workspace Marketplace
// (public Editor Add-ons should only appear under Extensions -> Reasoning Helper).
const SHOW_TOP_LEVEL_MENU = true;

const DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite";
const FALLBACK_GEMINI_MODELS = [
  "gemini-3.5-flash-lite",
  "gemini-flash-lite-latest",
  "gemini-3.1-flash-lite",
];
const GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions";
const DOCS_API_BASE = "https://docs.googleapis.com/v1/documents/";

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
2. Do NOT flag textbook background statements in Introduction (or noun phrases like "leading cause of death"), meta-science papers critiquing cited examples, setup/appendix notes, or limitations the authors already transparently quantified.
3. If the document is carefully qualified (e.g., TOST bounds, mixed-effects models, train-only preprocessing + external validation, explicit causal disclaimers), return an empty findings array.
4. Every finding MUST include an exact contiguous verbatim substring \`flagged_quote\` (no "..." ellipses, single paragraph) from the document.
5. Classify \`recommended_action\` carefully:
   - Use "suggest_edit" ONLY when a tracked wording change accurately fixes the text WITHOUT fabricating unperformed analyses (e.g., softening an unsupported causal verb in Abstract/Discussion to observational association, replacing "proves no effect" with "found no statistically significant difference", or qualifying "validated biomarkers" as "preliminary candidate markers"). Provide a clean drop-in \`suggested_rewrite\`.
   - Use "comment" for more complex methodological, statistical, or experimental points where wording alone cannot fix the underlying science—especially in Methods/Results (e.g., unadjusted multiple testing needing FDR re-analysis, data leakage needing a pipeline rerun, pseudoreplication needing a mixed-effects model, or missing equivalence/control tests). NEVER suggest rewriting a Methods sentence to falsely claim an unperformed analysis (like FDR or randomization) was done; instead set \`recommended_action\` to "comment", set \`suggested_rewrite\` to null, and put the concrete guidance in \`explanation\` and \`discriminating_test\`.

Return ONLY valid JSON:
{
  "summary": "1-2 sentence summary",
  "findings": [
    {
      "failure_mode_id": "F15",
      "layer": "discovery|verification|structural|aggregation",
      "severity": "critical|major|minor|suggestion",
      "confidence": 0.90,
      "recommended_action": "suggest_edit|comment",
      "title": "Short card headline",
      "explanation": "Concrete diagnosis citing the document's actual methods/results.",
      "flagged_quote": "EXACT verbatim substring from a single paragraph in the document",
      "related_quote": "Optional EXACT verbatim substring from Methods/Results contradicting flagged_quote (or null)",
      "related_note": "Why the remote passage matters (or null)",
      "suggested_rewrite": "Accurate drop-in replacement for flagged_quote when recommended_action is suggest_edit (otherwise null)",
      "discriminating_test": "Control, statistical re-analysis, or experiment needed if wording alone cannot fix it (or null)"
    }
  ]
}`;

const STAGE3_SYSTEM = `You are Stage 3 (Adversarial Precision Filter) of a scientific reasoning checker.
For each candidate finding:
1. Check whether the author ALREADY addressed, qualified, or quantified this limitation elsewhere in the document (Methods, Limitations, TOST, LMM, external validation). If so, DROP it.
2. Drop findings that critique cited examples in a review/tutorial, Introduction background facts, setup instructions/appendices, or noun uses of "cause".
3. Verify \`recommended_action\`: if a finding's \`suggested_rewrite\` would falsely claim an unperformed experiment or statistical correction (e.g., rewriting Methods to say FDR or randomization was done when it was not), change \`recommended_action\` to "comment" and set \`suggested_rewrite\` to null.
4. Ensure every kept \`flagged_quote\` is a clean contiguous verbatim substring (no "..." ellipses).
Return ONLY valid JSON: {"summary": "...", "dropped_count": 0, "kept_findings": [ ... ]}`;

// ============================================================================
// Menu, Marketplace Add-on Lifecycle, Sidebar & User Settings
// ============================================================================

function onInstall(e) {
  onOpen(e);
}

function onOpen(e) {
  const ui = DocumentApp.getUi();
  // Register under Extensions -> Reasoning Helper (required for Workspace Marketplace Add-ons;
  // strictly uses only UI methods so it succeeds in AuthMode.NONE).
  ui.createAddonMenu()
    .addItem("Open Checker Sidebar", "showSidebar")
    .addItem("Set Gemini API Key", "promptApiKey")
    .addSeparator()
    .addItem("Clear Reasoning Highlights", "clearHighlights")
    .addToUi();

  // Also add a convenient top-level menu in personal/template docs when not running in AuthMode.NONE.
  const isAuthModeNone = Boolean(e && e.authMode && String(e.authMode) === "NONE");
  if (SHOW_TOP_LEVEL_MENU && !isAuthModeNone) {
    ui.createMenu("Reasoning Helper")
      .addItem("Open Checker Sidebar", "showSidebar")
      .addItem("Set Gemini API Key", "promptApiKey")
      .addSeparator()
      .addItem("Clear Reasoning Highlights", "clearHighlights")
      .addToUi();
  }
}

function showSidebar() {
  const html = HtmlService.createHtmlOutput(SIDEBAR_HTML)
    .setTitle("Reasoning Helper")
    .setWidth(360);
  DocumentApp.getUi().showSidebar(html);
}

function _getOrgApiKey() {
  try {
    const sp = PropertiesService.getScriptProperties();
    return (sp.getProperty("RH_GEMINI_API_KEY") || sp.getProperty("GEMINI_API_KEY") || "").trim();
  } catch (e) {
    return "";
  }
}

function _resolveGeminiApiKey() {
  const userKey = (PropertiesService.getUserProperties().getProperty("RH_GEMINI_API_KEY") || "").trim();
  if (userKey) return userKey;
  return _getOrgApiKey();
}

function promptApiKey() {
  const ui = DocumentApp.getUi();
  const res = ui.prompt(
    "Set Gemini API Key",
    "Paste your Google AI Studio key (AIza...). Stored privately in your Google account (never inside the doc).",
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
  const hasUserKey = Boolean((props.getProperty("RH_GEMINI_API_KEY") || "").trim());
  const hasOrgKey = Boolean(_getOrgApiKey());
  return {
    hasApiKey: hasUserKey || hasOrgKey,
    hasUserKey: hasUserKey,
    hasOrgKey: hasOrgKey,
    model: props.getProperty("RH_MODEL") || DEFAULT_GEMINI_MODEL,
    serverUrl: props.getProperty("RH_SERVER_URL") || "",
    autoAnnotate: props.getProperty("RH_AUTO_ANNOTATE") === "true",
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
  props.setProperty("RH_AUTO_ANNOTATE", settings.autoAnnotate ? "true" : "false");
  return getSettings();
}

// ============================================================================
// Gemini Audit Engine (Stages 1+2 + Stage 3 Precision Filter)
// ============================================================================

function _parseRetryDelayMs(errBody, attemptIndex) {
  const m = String(errBody || "").match(/retry in\s+([0-9]+(?:\.[0-9]+)?)s/i);
  if (m) {
    return Math.min(15000, Math.max(1500, Math.ceil(Number(m[1]) * 1000)));
  }
  return Math.min(10000, 2000 * Math.pow(2, attemptIndex));
}

function _sleepMs(ms) {
  if (typeof Utilities !== "undefined" && Utilities && typeof Utilities.sleep === "function") {
    Utilities.sleep(ms);
  }
}

function _parseJsonRelaxed(content) {
  const cleaned = String(content || "")
    .trim()
    .replace(/^```(?:json)?\s*/i, "")
    .replace(/\s*```$/, "");
  const repaired = cleaned.replace(/,\s*([}\]])/g, "$1");
  try {
    return JSON.parse(repaired);
  } catch (e) {
    const first = repaired.indexOf("{");
    const last = repaired.lastIndexOf("}");
    if (first !== -1 && last > first) {
      return JSON.parse(repaired.slice(first, last + 1).replace(/,\s*([}\]])/g, "$1"));
    }
    throw e;
  }
}

function _callGeminiJson(apiKey, model, systemPrompt, userPrompt, temperature) {
  // Try requested model first, then healthy fallbacks if Google returns 503/429/504/404
  const candidateModels = [model];
  for (let i = 0; i < FALLBACK_GEMINI_MODELS.length; i++) {
    if (candidateModels.indexOf(FALLBACK_GEMINI_MODELS[i]) === -1) {
      candidateModels.push(FALLBACK_GEMINI_MODELS[i]);
    }
  }

  let lastError = null;
  for (let mIdx = 0; mIdx < candidateModels.length; mIdx++) {
    const currentModel = candidateModels[mIdx];
    const maxAttempts = mIdx === 0 ? 3 : 2;

    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      const payload = {
        model: currentModel,
        temperature: attempt > 0 ? 0.0 : temperature,
        max_tokens: 8192,
        response_format: { type: "json_object" },
        messages: [
          { role: "system", content: systemPrompt + "\n\nRespond ONLY with a single valid RFC-8259 JSON object." },
          { role: "user", content: userPrompt },
        ],
      };

      let resp;
      try {
        resp = UrlFetchApp.fetch(GEMINI_ENDPOINT, {
          method: "post",
          contentType: "application/json",
          headers: { Authorization: "Bearer " + apiKey },
          payload: JSON.stringify(payload),
          muteHttpExceptions: true,
        });
      } catch (netErr) {
        lastError = new Error("Gemini network error (" + currentModel + "): " + String(netErr.message || netErr));
        if (attempt + 1 < maxAttempts) {
          _sleepMs(_parseRetryDelayMs("", attempt));
          continue;
        }
        break; // try next fallback model
      }

      const code = resp.getResponseCode();
      const body = resp.getContentText();

      if (code >= 200 && code < 300) {
        try {
          const parsed = JSON.parse(body);
          const content =
            (parsed.choices && parsed.choices[0] && parsed.choices[0].message && parsed.choices[0].message.content) || "";
          const data = _parseJsonRelaxed(content);
          return { data: data, modelUsed: currentModel };
        } catch (parseErr) {
          lastError = new Error("Gemini returned malformed JSON (" + currentModel + "): " + String(parseErr.message || parseErr));
          if (attempt + 1 < maxAttempts) {
            _sleepMs(1000);
            continue;
          }
          break;
        }
      }

      lastError = new Error("Gemini API HTTP " + code + " (" + currentModel + "): " + body.slice(0, 300));
      const isTransient = code === 429 || code === 500 || code === 502 || code === 503 || code === 504;
      const isModelMissing = code === 404;

      if (isModelMissing) {
        break; // jump straight to next fallback model
      }
      if (isTransient) {
        if (attempt + 1 < maxAttempts) {
          _sleepMs(_parseRetryDelayMs(body, attempt));
          continue;
        }
        break; // exhausted retries on this model -> try next fallback model
      }
      // Non-retryable client error (e.g., 401/403 bad API key) -> fail immediately
      throw lastError;
    }
  }

  throw lastError || new Error("Gemini API is temporarily overloaded across all models. Please wait 30 seconds and try again.");
}

function _normalizeFinding(f) {
  const rewrite = f && typeof f.suggested_rewrite === "string" && f.suggested_rewrite.trim()
    ? f.suggested_rewrite.trim()
    : null;
  let action = f && f.recommended_action === "comment" ? "comment" : "suggest_edit";
  if (!rewrite) action = "comment";
  return {
    failure_mode_id: (f && f.failure_mode_id) || "F00",
    layer: (f && f.layer) || "verification",
    severity: (f && f.severity) || "major",
    confidence: typeof (f && f.confidence) === "number" ? f.confidence : 0.75,
    recommended_action: action,
    title: (f && f.title) || "Reasoning issue",
    explanation: (f && f.explanation) || "",
    flagged_quote: (f && f.flagged_quote) || "",
    related_quote: (f && f.related_quote) || null,
    related_note: (f && f.related_note) || null,
    suggested_rewrite: rewrite,
    discriminating_test: (f && f.discriminating_test) || null,
  };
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
  const autoAnnotate = options && typeof options.autoAnnotate === "boolean"
    ? options.autoAnnotate
    : props.getProperty("RH_AUTO_ANNOTATE") === "true";

  let findings = [];
  let summary = "";
  let droppedCount = 0;
  let modelUsed = model;

  if (serverUrl) {
    const apiKey = _resolveGeminiApiKey();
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
    modelUsed = data.model || model;
    findings = (data.findings || []).map((f) => _normalizeFinding({
      failure_mode_id: f.failure_mode_id,
      layer: f.layer,
      severity: f.severity,
      confidence: f.confidence,
      recommended_action: f.suggested_rewrite ? "suggest_edit" : "comment",
      title: f.title,
      explanation: f.explanation,
      flagged_quote: (f.flagged_span && f.flagged_span.quote) || "",
      related_quote: f.related_spans && f.related_spans[0] ? f.related_spans[0].span.quote : null,
      related_note: f.related_spans && f.related_spans[0] ? f.related_spans[0].note : null,
      suggested_rewrite: f.suggested_rewrite || null,
      discriminating_test: f.discriminating_test || null,
    }));
  } else {
    const apiKey = _resolveGeminiApiKey();
    if (!apiKey) {
      throw new Error("No Gemini API key set. Click 'Settings' in the sidebar and paste a free Google AI Studio key (AIza...).");
    }
    const userPrompt =
      "### FAILURE MODES CATALOG (F01-F41)\n" + COMPACT_CATALOG +
      "\n\n### FULL GOOGLE DOC (" + doc.getName() + ")\n" + text;
    const s12Res = _callGeminiJson(apiKey, model, STAGE12_SYSTEM, userPrompt, 0.1);
    const s12 = s12Res.data || {};
    modelUsed = s12Res.modelUsed || model;
    summary = s12.summary || "";
    findings = Array.isArray(s12.findings) ? s12.findings : [];

    if (findings.length > 0) {
      const s3Prompt =
        "### CANDIDATE FINDINGS\n" + JSON.stringify(findings, null, 2) +
        "\n\n### FULL GOOGLE DOC FOR CAVEAT CHECKING\n" + text;
      // Use whichever healthy model just succeeded for Stage 3 too
      const s3Res = _callGeminiJson(apiKey, modelUsed, STAGE3_SYSTEM, s3Prompt, 0.0);
      const s3 = s3Res.data || {};
      modelUsed = s3Res.modelUsed || modelUsed;
      if (Array.isArray(s3.kept_findings)) {
        droppedCount = Math.max(0, findings.length - s3.kept_findings.length);
        findings = s3.kept_findings;
      }
      if (s3.summary) summary = s3.summary;
    }
    findings = findings.map(_normalizeFinding);
  }

  let autoReport = null;
  if (autoAnnotate && findings.length > 0) {
    autoReport = applyFindingsToDoc(findings, "smart");
  } else if (applyHighlights) {
    clearHighlights();
    highlightFindings(findings);
  }

  return {
    title: doc.getName(),
    modelUsed: modelUsed,
    estimatedTokens: Math.ceil(text.length / 3.6),
    summary: summary || (findings.length ? "Flagged " + findings.length + " item(s)." : "No reasoning issues flagged."),
    droppedCount: droppedCount,
    findings: findings,
    autoReport: autoReport,
  };
}

// ============================================================================
// Google Docs API v1 — Native Track Changes (SUGGEST) & Anchored Comments
// ============================================================================

function _docsApiRequest(method, path, payload) {
  const opts = {
    method: method,
    headers: { Authorization: "Bearer " + ScriptApp.getOAuthToken() },
    muteHttpExceptions: true,
  };
  if (payload !== undefined && payload !== null) {
    opts.contentType = "application/json";
    opts.payload = JSON.stringify(payload);
  }
  const resp = UrlFetchApp.fetch(DOCS_API_BASE + path, opts);
  const code = resp.getResponseCode();
  const body = resp.getContentText();
  if (code < 200 || code >= 300) {
    if (code === 403 && (body.indexOf("has not been used") !== -1 || body.indexOf("is disabled") !== -1 || body.indexOf("ACCESS_TOKEN_SCOPE_INSUFFICIENT") !== -1)) {
      throw new Error(
        "Google Docs API is not enabled for this script yet. " +
        "Open Extensions -> Apps Script, click the + next to 'Services' on the left, choose 'Google Docs API', click Add, save, and try again."
      );
    }
    throw new Error("Google Docs API HTTP " + code + ": " + body.slice(0, 350));
  }
  return body ? JSON.parse(body) : {};
}

function _getActiveTabId(doc) {
  try {
    if (typeof doc.getActiveTab === "function") {
      const tab = doc.getActiveTab();
      if (tab && typeof tab.getId === "function") return tab.getId();
    }
  } catch (e) {
    // Single-tab docs or older runtimes
  }
  return null;
}

function _findTabBody(tabs, targetTabId) {
  if (!Array.isArray(tabs)) return null;
  for (let i = 0; i < tabs.length; i++) {
    const t = tabs[i];
    const id = t.tabProperties && t.tabProperties.tabId;
    if (!targetTabId || id === targetTabId) {
      if (t.documentTab && t.documentTab.body) {
        return { tabId: id || null, body: t.documentTab.body };
      }
    }
    if (Array.isArray(t.childTabs) && t.childTabs.length > 0) {
      const nested = _findTabBody(t.childTabs, targetTabId);
      if (nested) return nested;
    }
  }
  return null;
}

function _collectSettledBlocks(contentElements, outBlocks) {
  if (!Array.isArray(contentElements)) return;
  for (let i = 0; i < contentElements.length; i++) {
    const elem = contentElements[i];
    if (elem.paragraph && Array.isArray(elem.paragraph.elements)) {
      let settled = "";
      const segments = [];
      for (let j = 0; j < elem.paragraph.elements.length; j++) {
        const pe = elem.paragraph.elements[j];
        if (!pe.textRun || typeof pe.textRun.content !== "string") continue;
        // Skip pending suggested insertions/deletions so we only anchor on settled prose
        if (pe.textRun.suggestedInsertionIds && pe.textRun.suggestedInsertionIds.length > 0) continue;
        if (pe.textRun.suggestedDeletionIds && pe.textRun.suggestedDeletionIds.length > 0) continue;
        const txt = pe.textRun.content;
        const strStart = settled.length;
        settled += txt;
        segments.push({
          docStart: pe.startIndex,
          docEnd: pe.endIndex,
          strStart: strStart,
          strEnd: settled.length,
        });
      }
      if (settled.length > 0) {
        outBlocks.push({
          settled: settled,
          segments: segments,
          paragraphEnd: elem.endIndex || null,
        });
      }
    } else if (elem.table && Array.isArray(elem.table.tableRows)) {
      for (let r = 0; r < elem.table.tableRows.length; r++) {
        const row = elem.table.tableRows[r];
        if (!Array.isArray(row.tableCells)) continue;
        for (let c = 0; c < row.tableCells.length; c++) {
          _collectSettledBlocks(row.tableCells[c].content, outBlocks);
        }
      }
    }
  }
}

function _normalizeTypography1to1(str) {
  // Strictly 1-to-1 UTF-16 code unit replacements so character indices stay exact
  return String(str || "")
    .replace(/[\u2018\u2019\u2032]/g, "'")
    .replace(/[\u201C\u201D\u2033]/g, '"')
    .replace(/[\u2013\u2014\u2212]/g, "-")
    .replace(/[\u00A0\u2009\u202F]/g, " ");
}

function _mapStrSpanToDocRange(block, matchStart, matchEnd) {
  let docStart = null;
  let docEnd = null;
  for (let i = 0; i < block.segments.length; i++) {
    const seg = block.segments[i];
    if (docStart === null && matchStart >= seg.strStart && matchStart < seg.strEnd) {
      docStart = seg.docStart + (matchStart - seg.strStart);
    }
    if (matchEnd > seg.strStart && matchEnd <= seg.strEnd) {
      docEnd = seg.docStart + (matchEnd - seg.strStart);
      break;
    }
  }
  if (docStart === null || docEnd === null || docEnd <= docStart) return null;
  // Never include the paragraph's trailing newline in a delete/replace range
  if (block.settled.endsWith("\n") && block.paragraphEnd && docEnd >= block.paragraphEnd) {
    docEnd = block.paragraphEnd - 1;
  }
  if (docEnd <= docStart) return null;
  return { startIndex: docStart, endIndex: docEnd };
}

function _locateQuoteInBlocks(blocks, quote, allowPrefixFallback) {
  if (!quote) return null;
  const clean = String(quote).trim();
  if (!clean) return null;

  const candidates = [clean];
  if (clean.indexOf("\n") !== -1) {
    candidates.push(clean.split("\n")[0].trim());
  }
  if (allowPrefixFallback && clean.length > 120) {
    candidates.push(clean.slice(0, 120).trim());
  }

  for (let c = 0; c < candidates.length; c++) {
    const cand = candidates[c];
    if (cand.length < 6) continue;
    const isFull = c === 0;
    const normCand = _normalizeTypography1to1(cand);

    // Pass 1: exact UTF-16 match
    for (let b = 0; b < blocks.length; b++) {
      const idx = blocks[b].settled.indexOf(cand);
      if (idx !== -1) {
        const range = _mapStrSpanToDocRange(blocks[b], idx, idx + cand.length);
        if (range) return { startIndex: range.startIndex, endIndex: range.endIndex, exactFull: isFull };
      }
    }
    // Pass 2: 1-to-1 typography-normalized match
    for (let b = 0; b < blocks.length; b++) {
      const normBlock = _normalizeTypography1to1(blocks[b].settled);
      const idx = normBlock.indexOf(normCand);
      if (idx !== -1) {
        const range = _mapStrSpanToDocRange(blocks[b], idx, idx + normCand.length);
        if (range) return { startIndex: range.startIndex, endIndex: range.endIndex, exactFull: isFull };
      }
    }
  }
  return null;
}

function _fetchDocStructure(docId, activeTabId) {
  const url = encodeURIComponent(docId) + "?suggestionsViewMode=SUGGESTIONS_INLINE&includeTabsContent=true";
  const docJson = _docsApiRequest("get", url, null);
  let resolvedTabId = null;
  let bodyObj = null;

  if (Array.isArray(docJson.tabs) && docJson.tabs.length > 0) {
    const found = _findTabBody(docJson.tabs, activeTabId) || _findTabBody(docJson.tabs, null);
    if (found) {
      resolvedTabId = docJson.tabs.length > 1 ? found.tabId : null;
      bodyObj = found.body;
    }
  } else if (docJson.body) {
    bodyObj = docJson.body;
  }

  const blocks = [];
  if (bodyObj && Array.isArray(bodyObj.content)) {
    _collectSettledBlocks(bodyObj.content, blocks);
  }
  return {
    tabId: resolvedTabId,
    blocks: blocks,
  };
}

function _buildRangeObj(startIndex, endIndex, tabId) {
  const r = { startIndex: startIndex, endIndex: endIndex };
  if (tabId) r.tabId = tabId;
  return r;
}

function _buildLocationObj(index, tabId) {
  const loc = { index: index };
  if (tabId) loc.tabId = tabId;
  return loc;
}

function _formatSuggestionReply(finding) {
  const lines = [
    "[Reasoning Helper · " + finding.failure_mode_id + " · " + String(finding.layer || "").toUpperCase() + "] " + finding.title,
    "",
    finding.explanation,
  ];
  if (finding.related_quote) {
    const snippet = String(finding.related_quote).replace(/\s+/g, " ").trim().slice(0, 140);
    lines.push("");
    lines.push("Cross-section reference: " + (finding.related_note || "See related passage") + ' ("' + snippet + '")');
  }
  if (finding.discriminating_test) {
    lines.push("");
    lines.push("Additional check / fix: " + finding.discriminating_test);
  }
  return lines.join("\n").trim();
}

function _formatComplexComment(finding) {
  const lines = [
    "[Reasoning Helper · " + finding.failure_mode_id + " · " + String(finding.layer || "").toUpperCase() + " · " + String(finding.severity || "major").toUpperCase() + "]",
    finding.title,
    "",
    finding.explanation,
  ];
  if (finding.related_quote) {
    const snippet = String(finding.related_quote).replace(/\s+/g, " ").trim().slice(0, 140);
    lines.push("");
    lines.push("Cross-section reference: " + (finding.related_note || "See related passage") + ' ("' + snippet + '")');
  }
  if (finding.suggested_rewrite) {
    lines.push("");
    lines.push("Possible rewording: " + finding.suggested_rewrite);
  }
  if (finding.discriminating_test) {
    lines.push("");
    lines.push("Suggested check / analysis: " + finding.discriminating_test);
  }
  return lines.join("\n").trim();
}

function _filterNonOverlappingDescending(items) {
  // Sort by startIndex descending so bottom-to-top edits never shift earlier indices
  const sorted = items.slice().sort((a, b) => b.startIndex - a.startIndex);
  const kept = [];
  let minAllowedEnd = Infinity;
  for (let i = 0; i < sorted.length; i++) {
    const it = sorted[i];
    if (it.endIndex <= minAllowedEnd) {
      kept.push(it);
      minAllowedEnd = it.startIndex;
    }
  }
  return kept;
}

/**
 * Apply a single finding as a native Track Changes suggestion (+ explanatory reply),
 * falling back to an anchored comment if the full quote cannot be replaced cleanly.
 */
function suggestEditWithExplanation(finding) {
  const normalized = _normalizeFinding(finding);
  const report = applyFindingsToDoc([normalized], "suggest_prefer");
  return report;
}

/**
 * Post a single finding as a native text-anchored Google Docs margin comment.
 */
function addFindingComment(finding) {
  const normalized = _normalizeFinding(finding);
  const report = applyFindingsToDoc([normalized], "comment_only");
  return report;
}

/**
 * Batch-apply findings to the active Google Doc using Docs API v1:
 * - mode === "smart":
 *     recommended_action === "suggest_edit" (with suggested_rewrite) -> native Track Changes (SUGGEST) + addCommentReply
 *     recommended_action === "comment" (complex points / Methods fixes) -> native anchored margin comment (insertComment)
 * - mode === "suggest_prefer":
 *     Uses Track Changes (SUGGEST) + reply whenever suggested_rewrite exists; otherwise anchored comment.
 * - mode === "comment_only":
 *     Posts all findings as native anchored margin comments without proposing text changes.
 */
function applyFindingsToDoc(findings, mode) {
  if (!Array.isArray(findings) || findings.length === 0) {
    return { suggestedCount: 0, replyCount: 0, commentCount: 0, skippedCount: 0, warnings: [] };
  }

  const applyMode = mode || "smart";
  const doc = DocumentApp.getActiveDocument();
  const docId = doc.getId();
  const activeTabId = _getActiveTabId(doc);

  const normalizedList = findings.map(_normalizeFinding);
  const structure = _fetchDocStructure(docId, activeTabId);

  const suggestCandidates = [];
  const commentQueue = [];
  const warnings = [];
  let skippedCount = 0;

  for (let i = 0; i < normalizedList.length; i++) {
    const f = normalizedList[i];
    const wantsSuggest =
      applyMode !== "comment_only" &&
      Boolean(f.suggested_rewrite) &&
      (applyMode === "suggest_prefer" || f.recommended_action === "suggest_edit");

    if (wantsSuggest) {
      const loc = _locateQuoteInBlocks(structure.blocks, f.flagged_quote, false);
      if (loc && loc.exactFull) {
        suggestCandidates.push({
          finding: f,
          startIndex: loc.startIndex,
          endIndex: loc.endIndex,
        });
        continue;
      }
      // If full quote couldn't match cleanly (e.g. already edited/suggested), fall back to comment
      warnings.push(f.failure_mode_id + ": exact span not found for Track Changes; posting as comment instead.");
    }
    commentQueue.push(f);
  }

  // Phase 1: Apply non-overlapping Track Changes suggestions bottom-to-top
  const acceptedSuggests = _filterNonOverlappingDescending(suggestCandidates);
  if (acceptedSuggests.length < suggestCandidates.length) {
    // Move any overlapping suggestion candidates into the comment queue so nothing is lost
    const acceptedSet = new Set(acceptedSuggests);
    for (let i = 0; i < suggestCandidates.length; i++) {
      if (!acceptedSet.has(suggestCandidates[i])) {
        commentQueue.push(suggestCandidates[i].finding);
      }
    }
  }

  let suggestedCount = 0;
  let replyCount = 0;
  let commentCount = 0;

  if (acceptedSuggests.length > 0) {
    const suggestRequests = [];
    for (let i = 0; i < acceptedSuggests.length; i++) {
      const item = acceptedSuggests[i];
      suggestRequests.push({
        deleteContentRange: {
          range: _buildRangeObj(item.startIndex, item.endIndex, structure.tabId),
        },
      });
      suggestRequests.push({
        insertText: {
          location: _buildLocationObj(item.startIndex, structure.tabId),
          text: item.finding.suggested_rewrite,
        },
      });
    }

    const suggestRes = _docsApiRequest("post", encodeURIComponent(docId) + ":batchUpdate", {
      writeControl: { writeMode: "SUGGEST" },
      requests: suggestRequests,
    });
    suggestedCount = acceptedSuggests.length;

    // Phase 2: Attach explanatory reply directly inside each newly created suggestion thread
    const sResponses = suggestRes.suggestionResponses || [];
    const replyRequests = [];
    for (let i = 0; i < acceptedSuggests.length; i++) {
      const item = acceptedSuggests[i];
      const srDel = sResponses[i * 2];
      const srIns = sResponses[i * 2 + 1];
      let sid = null;
      if (srIns && Array.isArray(srIns.createdSuggestionIds) && srIns.createdSuggestionIds.length > 0) {
        sid = srIns.createdSuggestionIds[0];
      } else if (srDel && Array.isArray(srDel.createdSuggestionIds) && srDel.createdSuggestionIds.length > 0) {
        sid = srDel.createdSuggestionIds[0];
      }
      if (sid) {
        replyRequests.push({
          addCommentReply: {
            suggestionId: sid,
            post: { content: _formatSuggestionReply(item.finding) },
          },
        });
      } else {
        // Fallback: attach as standalone comment if suggestionId wasn't returned
        commentQueue.push(item.finding);
      }
    }

    if (replyRequests.length > 0) {
      const replyRes = _docsApiRequest("post", encodeURIComponent(docId) + ":batchUpdate", {
        requests: replyRequests,
      });
      replyCount = replyRequests.length;
      if (replyRes.commentUpdateState && replyRes.commentUpdateState !== "ALL_SAVED" && replyRes.commentUpdateState !== "NO_UPDATES_REQUESTED") {
        warnings.push("Some suggestion replies reported state: " + replyRes.commentUpdateState);
      }
    }
  }

  // Phase 3: Re-fetch fresh post-suggestion indices and anchor margin comments for complex points
  if (commentQueue.length > 0) {
    const fresh = acceptedSuggests.length > 0
      ? _fetchDocStructure(docId, activeTabId)
      : structure;

    const commentRequests = [];
    for (let i = 0; i < commentQueue.length; i++) {
      const f = commentQueue[i];
      const loc = _locateQuoteInBlocks(fresh.blocks, f.flagged_quote, true);
      if (!loc) {
        skippedCount += 1;
        warnings.push(f.failure_mode_id + ": could not locate quote in document to anchor comment.");
        continue;
      }
      commentRequests.push({
        insertComment: {
          content: _formatComplexComment(f),
          range: _buildRangeObj(loc.startIndex, Math.max(loc.startIndex + 1, loc.endIndex), fresh.tabId),
        },
      });
    }

    if (commentRequests.length > 0) {
      try {
        const cRes = _docsApiRequest("post", encodeURIComponent(docId) + ":batchUpdate", {
          requests: commentRequests,
        });
        commentCount = commentRequests.length;
        if (cRes.commentUpdateState && cRes.commentUpdateState !== "ALL_SAVED" && cRes.commentUpdateState !== "NO_UPDATES_REQUESTED") {
          warnings.push("Comment save status: " + cRes.commentUpdateState);
        }
      } catch (batchErr) {
        // Fallback: post individually so one bad range doesn't block other comments
        for (let i = 0; i < commentRequests.length; i++) {
          try {
            _docsApiRequest("post", encodeURIComponent(docId) + ":batchUpdate", {
              requests: [commentRequests[i]],
            });
            commentCount += 1;
          } catch (singleErr) {
            skippedCount += 1;
            warnings.push("Failed to anchor 1 comment: " + String(singleErr.message || singleErr).slice(0, 120));
          }
        }
      }
    }
  }

  // Clear pastel highlights on passages that now have native Track Changes / Comments
  if (suggestedCount > 0 || commentCount > 0) {
    try {
      clearHighlights();
    } catch (e) {
      // Non-fatal
    }
  }

  return {
    suggestedCount: suggestedCount,
    replyCount: replyCount,
    commentCount: commentCount,
    skippedCount: skippedCount,
    warnings: warnings,
  };
}

// ============================================================================
// DocumentApp Helpers (Highlights, Navigation & Direct Rewrite Fallback)
// ============================================================================

function _escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function _findQuoteRange(body, quote) {
  if (!quote) return null;
  const clean = quote.trim();
  if (!clean) return null;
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

// ============================================================================
// Bundled Sidebar UI HTML (Single-File Install — no separate Sidebar.html needed)
// ============================================================================

const SIDEBAR_HTML = [
  "<!DOCTYPE html>",
  "<html>",
  "<head>",
  "  <base target=\"_top\" />",
  "  <style>",
  "    :root {",
  "      --bg: #f7f8fc;",
  "      --surface: #ffffff;",
  "      --border: #dfe4ee;",
  "      --text: #162032;",
  "      --muted: #5b677c;",
  "      --accent: #2563eb;",
  "      --verification: #dc2626;",
  "      --discovery: #d97706;",
  "      --structural: #7c3aed;",
  "      --aggregation: #0d9488;",
  "    }",
  "    * { box-sizing: border-box; }",
  "    body {",
  "      margin: 0;",
  "      padding: 12px;",
  "      font-family: -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif;",
  "      background: var(--bg);",
  "      color: var(--text);",
  "      font-size: 12.5px;",
  "    }",
  "    .top {",
  "      display: flex;",
  "      align-items: center;",
  "      justify-content: space-between;",
  "      margin-bottom: 10px;",
  "    }",
  "    .title { font-weight: 700; font-size: 14px; }",
  "    .sub { font-size: 11px; color: var(--muted); }",
  "    .row { display: flex; gap: 6px; margin-bottom: 8px; flex-wrap: wrap; align-items: center; }",
  "    button {",
  "      border: 1px solid var(--border);",
  "      background: var(--surface);",
  "      color: var(--text);",
  "      border-radius: 7px;",
  "      padding: 6px 10px;",
  "      font-size: 12px;",
  "      font-weight: 600;",
  "      cursor: pointer;",
  "    }",
  "    button:hover { background: #eef2f8; }",
  "    button:disabled { opacity: 0.55; cursor: wait; }",
  "    button.primary {",
  "      background: var(--accent);",
  "      border-color: var(--accent);",
  "      color: #fff;",
  "      flex: 1;",
  "    }",
  "    button.primary:hover { background: #1d4ed8; }",
  "    button.suggest {",
  "      background: #ecfdf5;",
  "      border-color: #86efac;",
  "      color: #166534;",
  "    }",
  "    button.suggest:hover { background: #dcfce7; }",
  "    button.comment {",
  "      background: #eff6ff;",
  "      border-color: #93c5fd;",
  "      color: #1e40af;",
  "    }",
  "    button.comment:hover { background: #dbeafe; }",
  "    button.sm { padding: 4px 8px; font-size: 11px; }",
  "    .settings {",
  "      background: var(--surface);",
  "      border: 1px solid var(--border);",
  "      border-radius: 9px;",
  "      padding: 10px;",
  "      margin-bottom: 10px;",
  "      display: none;",
  "    }",
  "    .settings label { display: block; font-size: 11px; font-weight: 600; margin-top: 6px; color: var(--muted); }",
  "    .settings input[type=\"text\"],",
  "    .settings input[type=\"password\"],",
  "    .settings select {",
  "      width: 100%;",
  "      margin-top: 3px;",
  "      padding: 5px 7px;",
  "      border: 1px solid var(--border);",
  "      border-radius: 6px;",
  "      font-size: 12px;",
  "    }",
  "    .check-row {",
  "      display: flex;",
  "      gap: 6px;",
  "      align-items: flex-start;",
  "      margin-top: 8px;",
  "      font-size: 11.5px;",
  "      color: var(--text);",
  "      cursor: pointer;",
  "    }",
  "    .check-row input { margin-top: 2px; }",
  "    .summary {",
  "      background: var(--surface);",
  "      border: 1px solid var(--border);",
  "      border-radius: 9px;",
  "      padding: 9px 10px;",
  "      margin-bottom: 8px;",
  "      line-height: 1.45;",
  "    }",
  "    .summary.clean { background: #f0fdf4; border-color: #86efac; color: #166534; }",
  "    .notice {",
  "      background: #ecfdf5;",
  "      border: 1px solid #86efac;",
  "      color: #166534;",
  "      border-radius: 8px;",
  "      padding: 7px 9px;",
  "      margin-bottom: 8px;",
  "      font-size: 11.5px;",
  "      line-height: 1.4;",
  "      display: none;",
  "    }",
  "    .error {",
  "      background: #fef2f2;",
  "      border: 1px solid #fecaca;",
  "      color: #991b1b;",
  "      border-radius: 8px;",
  "      padding: 8px 10px;",
  "      margin-bottom: 8px;",
  "      font-size: 11.5px;",
  "      line-height: 1.45;",
  "      display: none;",
  "    }",
  "    .batch-bar {",
  "      display: none;",
  "      gap: 6px;",
  "      margin-bottom: 8px;",
  "    }",
  "    .batch-bar button { flex: 1; font-size: 11.3px; padding: 6px 8px; }",
  "    .card {",
  "      background: var(--surface);",
  "      border: 1px solid var(--border);",
  "      border-left: 4px solid var(--accent);",
  "      border-radius: 9px;",
  "      padding: 10px;",
  "      margin-bottom: 10px;",
  "    }",
  "    .card.verification { border-left-color: var(--verification); }",
  "    .card.discovery { border-left-color: var(--discovery); }",
  "    .card.structural { border-left-color: var(--structural); }",
  "    .card.aggregation { border-left-color: var(--aggregation); }",
  "    .badges { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; margin-bottom: 5px; }",
  "    .badge {",
  "      font-size: 10px;",
  "      font-weight: 700;",
  "      padding: 2px 6px;",
  "      border-radius: 5px;",
  "      text-transform: uppercase;",
  "    }",
  "    .badge.fm { background: #1e293b; color: #fff; }",
  "    .badge.verification { background: #fee2e2; color: #991b1b; }",
  "    .badge.discovery { background: #fef3c7; color: #92400e; }",
  "    .badge.structural { background: #ede9fe; color: #5b21b6; }",
  "    .badge.aggregation { background: #ccfbf1; color: #115e59; }",
  "    .badge.mode-suggest { background: #dcfce7; color: #166534; }",
  "    .badge.mode-comment { background: #dbeafe; color: #1e40af; }",
  "    .card-title { font-weight: 700; font-size: 12.8px; margin-bottom: 5px; }",
  "    .quote {",
  "      font-family: ui-monospace, monospace;",
  "      font-size: 11px;",
  "      background: #f1f4f9;",
  "      padding: 5px 7px;",
  "      border-radius: 6px;",
  "      margin-bottom: 6px;",
  "      cursor: pointer;",
  "      color: #334155;",
  "    }",
  "    .quote:hover { background: #e2e8f0; }",
  "    .rel {",
  "      background: #f0f9ff;",
  "      border: 1px solid #bae6fd;",
  "      border-radius: 6px;",
  "      padding: 6px 7px;",
  "      margin: 6px 0;",
  "      font-size: 11.5px;",
  "    }",
  "    .rel a { color: #0369a1; font-weight: 700; cursor: pointer; text-decoration: underline; }",
  "    .rewrite {",
  "      background: #f0fdf4;",
  "      border: 1px solid #bbf7d0;",
  "      border-radius: 6px;",
  "      padding: 6px 7px;",
  "      margin: 6px 0;",
  "      color: #14532d;",
  "      font-size: 11.8px;",
  "    }",
  "    .test {",
  "      background: #faf5ff;",
  "      border: 1px solid #e9d5ff;",
  "      border-radius: 6px;",
  "      padding: 6px 7px;",
  "      margin: 6px 0;",
  "      color: #581c87;",
  "      font-size: 11.5px;",
  "    }",
  "    .filters { display: flex; gap: 4px; flex-wrap: wrap; margin-bottom: 8px; }",
  "    .chip { border-radius: 999px; font-size: 11px; padding: 3px 8px; }",
  "    .chip.active { background: var(--text); color: #fff; border-color: var(--text); }",
  "  </style>",
  "</head>",
  "<body>",
  "  <div class=\"top\">",
  "    <div>",
  "      <div class=\"title\">Reasoning Helper</div>",
  "      <div class=\"sub\">Track Changes &amp; Comments \u00b7 F01\u2013F41</div>",
  "    </div>",
  "    <button type=\"button\" class=\"sm\" id=\"toggleSettingsBtn\">Settings</button>",
  "  </div>",
  "",
  "  <div class=\"settings\" id=\"settingsBox\">",
  "    <label>Gemini API Key (saved privately for your account)</label>",
  "    <input type=\"password\" id=\"apiKeyInput\" placeholder=\"AIza... (leave blank to keep saved)\" />",
  "    <div class=\"sub\" id=\"keyStatusNote\" style=\"margin-top:3px;\"></div>",
  "    <label>Gemini Model</label>",
  "    <select id=\"modelSelect\">",
  "      <option value=\"gemini-3.5-flash-lite\">gemini-3.5-flash-lite (Fast / Free Tier)</option>",
  "      <option value=\"gemini-flash-lite-latest\">gemini-flash-lite-latest (Auto-routed Fast)</option>",
  "      <option value=\"gemini-3.1-flash-lite\">gemini-3.1-flash-lite (Reliable Backup)</option>",
  "      <option value=\"gemini-3.5-flash\">gemini-3.5-flash (May be busy on Free Tier)</option>",
  "      <option value=\"gemini-3.1-pro-preview\">gemini-3.1-pro-preview (Deepest)</option>",
  "    </select>",
  "    <label>Optional Self-Hosted Checker URL (leave blank to call Gemini directly)</label>",
  "    <input type=\"text\" id=\"serverUrlInput\" placeholder=\"https://your-checker-server (optional)\" />",
  "    <label class=\"check-row\">",
  "      <input type=\"checkbox\" id=\"autoAnnotateChk\" />",
  "      <span>Auto-apply Track Changes &amp; margin comments right after Check Document</span>",
  "    </label>",
  "    <div class=\"row\" style=\"margin-top:8px;margin-bottom:0;\">",
  "      <button type=\"button\" class=\"primary sm\" id=\"saveSettingsBtn\">Save Settings</button>",
  "    </div>",
  "  </div>",
  "",
  "  <div class=\"row\">",
  "    <button type=\"button\" class=\"primary\" id=\"checkBtn\">Check Document</button>",
  "    <button type=\"button\" class=\"sm\" id=\"clearBtn\" title=\"Remove pastel reasoning highlights\">Clear</button>",
  "  </div>",
  "",
  "  <div class=\"error\" id=\"errBox\"></div>",
  "  <div class=\"notice\" id=\"noticeBox\"></div>",
  "  <div id=\"summaryBox\"></div>",
  "",
  "  <div class=\"batch-bar\" id=\"batchBar\">",
  "    <button type=\"button\" class=\"suggest\" id=\"smartApplyAllBtn\" title=\"Insert Track Changes (+ explanation reply) for wording fixes, and margin comments for complex methodological issues\">",
  "      Suggest &amp; Comment All",
  "    </button>",
  "    <button type=\"button\" class=\"comment\" id=\"commentAllBtn\" title=\"Post all findings as anchored margin comments without proposing text changes\">",
  "      Comment All",
  "    </button>",
  "  </div>",
  "",
  "  <div class=\"filters\" id=\"filterBar\" style=\"display:none;\">",
  "    <button type=\"button\" class=\"chip active\" data-layer=\"all\">All</button>",
  "    <button type=\"button\" class=\"chip\" data-layer=\"verification\">Verification</button>",
  "    <button type=\"button\" class=\"chip\" data-layer=\"discovery\">Discovery</button>",
  "    <button type=\"button\" class=\"chip\" data-layer=\"structural\">Structural</button>",
  "  </div>",
  "",
  "  <div id=\"cards\"></div>",
  "",
  "  <script>",
  "    let latestFindings = [];",
  "    let activeLayer = \"all\";",
  "",
  "    const $ = (id) => document.getElementById(id);",
  "    const esc = (s) => String(s || \"\").replace(/&/g, \"&amp;\").replace(/</g, \"&lt;\").replace(/>/g, \"&gt;\").replace(/\"/g, \"&quot;\");",
  "",
  "    function showErr(msg) {",
  "      $(\"errBox\").textContent = msg || \"\";",
  "      $(\"errBox\").style.display = msg ? \"block\" : \"none\";",
  "    }",
  "",
  "    function showNotice(msg) {",
  "      $(\"noticeBox\").textContent = msg || \"\";",
  "      $(\"noticeBox\").style.display = msg ? \"block\" : \"none\";",
  "    }",
  "",
  "    function formatApplyReport(report) {",
  "      if (!report) return \"\";",
  "      const parts = [];",
  "      if (report.suggestedCount) {",
  "        parts.push(report.suggestedCount + \" Track Changes edit(s) with explanation\");",
  "      }",
  "      if (report.commentCount) {",
  "        parts.push(report.commentCount + \" margin comment(s)\");",
  "      }",
  "      if (report.skippedCount) {",
  "        parts.push(report.skippedCount + \" skipped\");",
  "      }",
  "      let msg = parts.length ? \"Added to doc: \" + parts.join(\" \u00b7 \") + \".\" : \"No changes were applied.\";",
  "      if (report.warnings && report.warnings.length) {",
  "        msg += \" (\" + report.warnings[0] + \")\";",
  "      }",
  "      return msg;",
  "    }",
  "",
  "    function renderCards() {",
  "      const visible = latestFindings.filter((f) => activeLayer === \"all\" || f.layer === activeLayer);",
  "      $(\"cards\").innerHTML = visible.map((f, idx) => {",
  "        const isSuggest = f.recommended_action === \"suggest_edit\" && Boolean(f.suggested_rewrite);",
  "        const modeBadge = isSuggest",
  "          ? `<span class=\"badge mode-suggest\">Track Changes</span>`",
  "          : `<span class=\"badge mode-comment\">Comment (Complex)</span>`;",
  "        return `",
  "        <div class=\"card ${esc(f.layer)}\">",
  "          <div class=\"badges\">",
  "            <span class=\"badge fm\">${esc(f.failure_mode_id)}</span>",
  "            <span class=\"badge ${esc(f.layer)}\">${esc(f.layer)}</span>",
  "            ${modeBadge}",
  "            <span class=\"sub\" style=\"margin-left:auto\">${esc(f.severity)} \u00b7 ${Math.round((f.confidence || 0.7) * 100)}%</span>",
  "          </div>",
  "          <div class=\"card-title\">${esc(f.title)}</div>",
  "          ${f.flagged_quote ? `<div class=\"quote\" data-jump=\"${idx}\" title=\"Click to jump to passage in doc\">\u201c${esc(f.flagged_quote.slice(0, 180))}\u201d</div>` : \"\"}",
  "          <div style=\"line-height:1.45;margin-bottom:5px;\">${esc(f.explanation)}</div>",
  "          ${f.related_quote ? `<div class=\"rel\"><b>Cross-section link:</b> ${esc(f.related_note || \"Remote context\")}<br/><a data-jumprel=\"${idx}\">Jump to \u201c${esc(f.related_quote.slice(0, 80))}\u2026\u201d</a></div>` : \"\"}",
  "          ${f.suggested_rewrite ? `<div class=\"rewrite\"><b>Suggested wording (Track Changes):</b><br/>${esc(f.suggested_rewrite)}</div>` : \"\"}",
  "          ${f.discriminating_test ? `<div class=\"test\"><b>Suggested check / analysis:</b> ${esc(f.discriminating_test)}</div>` : \"\"}",
  "          <div class=\"row\" style=\"margin-top:6px;margin-bottom:0;\">",
  "            ${f.flagged_quote ? `<button type=\"button\" class=\"sm\" data-jump=\"${idx}\">Jump</button>` : \"\"}",
  "            ${f.suggested_rewrite && f.flagged_quote ? `<button type=\"button\" class=\"sm suggest\" data-suggest=\"${idx}\" title=\"Insert green Track Changes suggestion + attach reasoning explanation\">Suggest Edit</button>` : \"\"}",
  "            ${f.flagged_quote ? `<button type=\"button\" class=\"sm comment\" data-comment=\"${idx}\" title=\"Add anchored Google Docs margin comment explaining this point\">Add Comment</button>` : \"\"}",
  "          </div>",
  "        </div>",
  "      `;",
  "      }).join(\"\");",
  "",
  "      document.querySelectorAll(\"[data-jump]\").forEach((node) => {",
  "        node.onclick = () => {",
  "          const item = visible[Number(node.dataset.jump)];",
  "          if (item && item.flagged_quote) google.script.run.jumpToQuote(item.flagged_quote);",
  "        };",
  "      });",
  "      document.querySelectorAll(\"[data-jumprel]\").forEach((node) => {",
  "        node.onclick = () => {",
  "          const item = visible[Number(node.dataset.jumprel)];",
  "          if (item && item.related_quote) google.script.run.jumpToQuote(item.related_quote);",
  "        };",
  "      });",
  "      document.querySelectorAll(\"[data-suggest]\").forEach((node) => {",
  "        node.onclick = () => {",
  "          const item = visible[Number(node.dataset.suggest)];",
  "          if (!item) return;",
  "          showErr(\"\");",
  "          showNotice(\"\");",
  "          node.disabled = true;",
  "          node.textContent = \"Suggesting\u2026\";",
  "          google.script.run",
  "            .withSuccessHandler((report) => {",
  "              if (report && report.suggestedCount > 0) {",
  "                node.textContent = \"Suggested \u2713\";",
  "              } else if (report && report.commentCount > 0) {",
  "                node.textContent = \"Commented \u2713\";",
  "              } else {",
  "                node.disabled = false;",
  "                node.textContent = \"Suggest Edit\";",
  "              }",
  "              showNotice(formatApplyReport(report));",
  "            })",
  "            .withFailureHandler((err) => {",
  "              node.disabled = false;",
  "              node.textContent = \"Suggest Edit\";",
  "              showErr(err.message || String(err));",
  "            })",
  "            .suggestEditWithExplanation(item);",
  "        };",
  "      });",
  "      document.querySelectorAll(\"[data-comment]\").forEach((node) => {",
  "        node.onclick = () => {",
  "          const item = visible[Number(node.dataset.comment)];",
  "          if (!item) return;",
  "          showErr(\"\");",
  "          showNotice(\"\");",
  "          node.disabled = true;",
  "          node.textContent = \"Posting\u2026\";",
  "          google.script.run",
  "            .withSuccessHandler((report) => {",
  "              if (report && report.commentCount > 0) {",
  "                node.textContent = \"Commented \u2713\";",
  "              } else {",
  "                node.disabled = false;",
  "                node.textContent = \"Add Comment\";",
  "              }",
  "              showNotice(formatApplyReport(report));",
  "            })",
  "            .withFailureHandler((err) => {",
  "              node.disabled = false;",
  "              node.textContent = \"Add Comment\";",
  "              showErr(err.message || String(err));",
  "            })",
  "            .addFindingComment(item);",
  "        };",
  "      });",
  "    }",
  "",
  "    function runBatchApply(mode, btn) {",
  "      if (!latestFindings.length) return;",
  "      showErr(\"\");",
  "      showNotice(\"\");",
  "      const origText = btn.textContent;",
  "      $(\"smartApplyAllBtn\").disabled = true;",
  "      $(\"commentAllBtn\").disabled = true;",
  "      btn.textContent = mode === \"comment_only\" ? \"Posting comments\u2026\" : \"Applying Track Changes\u2026\";",
  "      google.script.run",
  "        .withSuccessHandler((report) => {",
  "          $(\"smartApplyAllBtn\").disabled = false;",
  "          $(\"commentAllBtn\").disabled = false;",
  "          btn.textContent = origText;",
  "          showNotice(formatApplyReport(report));",
  "        })",
  "        .withFailureHandler((err) => {",
  "          $(\"smartApplyAllBtn\").disabled = false;",
  "          $(\"commentAllBtn\").disabled = false;",
  "          btn.textContent = origText;",
  "          showErr(err.message || String(err));",
  "        })",
  "        .applyFindingsToDoc(latestFindings, mode);",
  "    }",
  "",
  "    $(\"toggleSettingsBtn\").onclick = () => {",
  "      const box = $(\"settingsBox\");",
  "      box.style.display = box.style.display === \"block\" ? \"none\" : \"block\";",
  "    };",
  "",
  "    $(\"saveSettingsBtn\").onclick = () => {",
  "      showErr(\"\");",
  "      showNotice(\"\");",
  "      google.script.run",
  "        .withSuccessHandler(() => {",
  "          $(\"apiKeyInput\").value = \"\";",
  "          $(\"settingsBox\").style.display = \"none\";",
  "          showNotice(\"Settings saved for your Google account.\");",
  "        })",
  "        .withFailureHandler((err) => showErr(err.message || String(err)))",
  "        .saveSettings({",
  "          apiKey: $(\"apiKeyInput\").value,",
  "          model: $(\"modelSelect\").value,",
  "          serverUrl: $(\"serverUrlInput\").value,",
  "          autoAnnotate: $(\"autoAnnotateChk\").checked,",
  "        });",
  "    };",
  "",
  "    $(\"clearBtn\").onclick = () => {",
  "      showErr(\"\");",
  "      showNotice(\"\");",
  "      google.script.run.clearHighlights();",
  "    };",
  "",
  "    $(\"smartApplyAllBtn\").onclick = () => runBatchApply(\"smart\", $(\"smartApplyAllBtn\"));",
  "    $(\"commentAllBtn\").onclick = () => runBatchApply(\"comment_only\", $(\"commentAllBtn\"));",
  "",
  "    document.querySelectorAll(\".chip\").forEach((chip) => {",
  "      chip.onclick = () => {",
  "        document.querySelectorAll(\".chip\").forEach((c) => c.classList.remove(\"active\"));",
  "        chip.classList.add(\"active\");",
  "        activeLayer = chip.dataset.layer;",
  "        renderCards();",
  "      };",
  "    });",
  "",
  "    $(\"checkBtn\").onclick = () => {",
  "      showErr(\"\");",
  "      showNotice(\"\");",
  "      $(\"checkBtn\").disabled = true;",
  "      $(\"checkBtn\").textContent = \"Auditing full doc\u2026\";",
  "      google.script.run",
  "        .withSuccessHandler((res) => {",
  "          $(\"checkBtn\").disabled = false;",
  "          $(\"checkBtn\").textContent = \"Check Document\";",
  "          latestFindings = res.findings || [];",
  "          const n = latestFindings.length;",
  "          const nSug = latestFindings.filter((f) => f.recommended_action === \"suggest_edit\" && f.suggested_rewrite).length;",
  "          const nCom = n - nSug;",
  "          const modelTag = res.modelUsed ? \" \u00b7 \" + esc(res.modelUsed) : \"\";",
  "          $(\"summaryBox\").innerHTML = `",
  "            <div class=\"summary ${n === 0 ? \"clean\" : \"\"}\">",
  "              <b>${n === 0 ? \"Clean Pass\" : n + \" Item(s) Flagged\"}:</b> ${esc(res.summary)}",
  "              <div class=\"sub\" style=\"margin-top:4px;\">~${res.estimatedTokens.toLocaleString()} tokens${modelTag} \u00b7 ${nSug} Track Changes \u00b7 ${nCom} Comment(s) \u00b7 Stage 3 filtered ${res.droppedCount} false alarm(s)</div>",
  "            </div>",
  "          `;",
  "          $(\"batchBar\").style.display = n > 0 ? \"flex\" : \"none\";",
  "          $(\"filterBar\").style.display = n > 0 ? \"flex\" : \"none\";",
  "          if (res.autoReport) {",
  "            showNotice(formatApplyReport(res.autoReport));",
  "          }",
  "          renderCards();",
  "        })",
  "        .withFailureHandler((err) => {",
  "          $(\"checkBtn\").disabled = false;",
  "          $(\"checkBtn\").textContent = \"Check Document\";",
  "          showErr(err.message || String(err));",
  "        })",
  "        .runReasoningAudit({",
  "          model: $(\"modelSelect\").value,",
  "          serverUrl: $(\"serverUrlInput\").value,",
  "          highlight: true,",
  "          autoAnnotate: $(\"autoAnnotateChk\").checked,",
  "        });",
  "    };",
  "",
  "    google.script.run.withSuccessHandler((s) => {",
  "      if (s.model) $(\"modelSelect\").value = s.model;",
  "      if (s.serverUrl) $(\"serverUrlInput\").value = s.serverUrl;",
  "      $(\"autoAnnotateChk\").checked = Boolean(s.autoAnnotate);",
  "      if (s.hasOrgKey && !s.hasUserKey) {",
  "        $(\"keyStatusNote\").textContent = \"Using shared lab/organization API key (paste your own above to override).\";",
  "      } else if (s.hasUserKey) {",
  "        $(\"keyStatusNote\").textContent = \"Personal Gemini API key saved privately in your Google account.\";",
  "      }",
  "      if (!s.hasApiKey && !s.serverUrl) {",
  "        $(\"settingsBox\").style.display = \"block\";",
  "      }",
  "    }).getSettings();",
  "  </script>",
  "</body>",
  "</html>"
].join("\n");
