"""Unit tests for the Google Docs connector and comment posting logic."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from reasoning_checker.engine import check_text
from reasoning_checker.gdocs import (
    extract_doc_id,
    format_finding_comment,
    post_findings_as_comments,
    read_google_doc,
)


def test_extract_doc_id_from_urls_and_raw_ids() -> None:
    url = "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz/edit?tab=t.0"
    assert extract_doc_id(url) == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
    assert extract_doc_id("1AbCdEfGhIjKlMnOpQrStUvWxYz") == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
    with pytest.raises(ValueError):
        extract_doc_id("not-a-valid-doc")


def test_read_google_doc_with_paired_code(tmp_path: Path) -> None:
    code_file = tmp_path / "train.py"
    code_file.write_text("X = StandardScaler().fit_transform(X)\ntrain_test_split(X, y)\n", encoding="utf-8")

    def fake_run(args: list[str], timeout_s: int = 60) -> str:
        if args[:2] == ["readonly", "info"]:
            return json.dumps({"title": "Lab Draft"})
        if args[:2] == ["readonly", "read"]:
            return "# Results\nOur classifier achieved 0.95 AUROC."
        raise AssertionError(f"Unexpected gdocs call: {args}")

    with patch("reasoning_checker.gdocs._run_gdocs", side_effect=fake_run):
        doc_id, bundle = read_google_doc(
            "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz/edit",
            extra_files=[code_file],
        )

    assert doc_id == "1AbCdEfGhIjKlMnOpQrStUvWxYz"
    assert bundle.document_kind == "code_and_text"
    assert "Lab Draft (Google Doc)" in bundle.text
    assert "StandardScaler().fit_transform(X)" in bundle.text


def test_post_findings_as_comments_is_idempotent() -> None:
    doc_text = (
        "# Study\n## Methods\nWe ran an observational cohort study of 200 adults.\n"
        "## Discussion\nOur cohort proves that exposure X causes outcome Y.\n"
    )
    result = check_text(doc_text)
    assert len(result.findings) == 1
    comment_body = format_finding_comment(result.findings[0])
    assert "[Reasoning Helper · F15" in comment_body

    posted_calls: list[list[str]] = []
    existing_comments: list[dict] = []

    def fake_run(args: list[str], timeout_s: int = 60) -> str:
        if args[:2] == ["readonly", "list-comments"]:
            return json.dumps(existing_comments)
        if args[:2] == ["mutate", "add-comment"]:
            posted_calls.append(args)
            existing_comments.append({"content": args[3], "resolved": False})
            return "{}"
        raise AssertionError(f"Unexpected call: {args}")

    with patch("reasoning_checker.gdocs._run_gdocs", side_effect=fake_run):
        s1 = post_findings_as_comments("1AbCdEfGhIjKlMnOpQrStUvWxYz", result)
        s2 = post_findings_as_comments("1AbCdEfGhIjKlMnOpQrStUvWxYz", result)

    assert s1["posted_count"] == 1
    assert s1["skipped_duplicates"] == 0
    assert "--quote" in posted_calls[0]
    assert s2["posted_count"] == 0
    assert s2["skipped_duplicates"] == 1


def test_apps_script_suggest_mode_and_complex_comments() -> None:
    """Verify single-file Code.gs Track Changes + complex comments + embedded SIDEBAR_HTML via Node.js."""
    import re
    import shutil
    import subprocess

    repo_root = Path(__file__).resolve().parents[1]
    gdocs_dir = repo_root / "integrations" / "google_docs"
    code_path = gdocs_dir / "Code.gs"
    assert code_path.exists()
    assert not (gdocs_dir / "Sidebar.html").exists(), "Sidebar.html should stay bundled inside single-file Code.gs"
    assert (gdocs_dir / "MARKETPLACE_SETUP.md").exists()
    assert (gdocs_dir / "PRIVACY.md").exists()
    manifest = json.loads((gdocs_dir / "appsscript.json").read_text(encoding="utf-8"))

    assert manifest["dependencies"]["enabledAdvancedServices"][0]["serviceId"] == "docs"
    assert "https://www.googleapis.com/auth/documents" in manifest["oauthScopes"]

    if not shutil.which("node"):
        pytest.skip("node not installed")

    # 1. Verify bundled SIDEBAR_HTML syntax, Marketplace onInstall/onOpen AuthMode.NONE, and dual key resolution
    lifecycle_harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

const menuCalls = [];
const makeMenu = (kind) => {
  const m = {
    addItem: () => m,
    addSeparator: () => m,
    addToUi: () => { menuCalls.push(kind); },
  };
  return m;
};

const userStore = {};
const scriptStore = { RH_GEMINI_API_KEY: "org-shared-key" };

const sandbox = {
  console,
  DocumentApp: {
    getUi: () => ({
      createAddonMenu: () => makeMenu("addon"),
      createMenu: () => makeMenu("top"),
      showSidebar: () => {},
    }),
  },
  HtmlService: {
    createHtmlOutput: (html) => ({
      html,
      setTitle: function () { return this; },
      setWidth: function () { return this; },
    }),
  },
  PropertiesService: {
    getUserProperties: () => ({
      getProperty: (k) => userStore[k] || null,
      setProperty: (k, v) => { userStore[k] = v; },
    }),
    getScriptProperties: () => ({
      getProperty: (k) => scriptStore[k] || null,
    }),
  },
};

vm.runInNewContext(code, sandbox);

// AuthMode.NONE (published Marketplace Add-on): must ONLY register addon menu, never top menu
sandbox.onOpen({ authMode: "NONE" });
const noneCalls = menuCalls.slice();
menuCalls.length = 0;

// onInstall in AuthMode.FULL: registers both addon + top menu when SHOW_TOP_LEVEL_MENU=true
sandbox.onInstall({ authMode: "FULL" });
const fullCalls = menuCalls.slice();

// Dual API key resolution: falls back to org key, then prefers personal key when set
const orgKey = sandbox._resolveGeminiApiKey();
const s1 = sandbox.getSettings();
sandbox.saveSettings({ apiKey: "user-personal-key", model: "gemini-3.5-flash-lite", serverUrl: "", autoAnnotate: false });
const personalKey = sandbox._resolveGeminiApiKey();
const s2 = sandbox.getSettings();

const sidebarHtml = vm.runInNewContext("SIDEBAR_HTML", sandbox);
const m = sidebarHtml.match(/<script>([\s\S]*?)<\/script>/);
if (!m) throw new Error("Missing <script> in bundled SIDEBAR_HTML");
new Function(m[1]); // syntax-checks inline sidebar JS

console.log(JSON.stringify({ noneCalls, fullCalls, orgKey, personalKey, s1, s2, htmlLen: sidebarHtml.length }));
"""
    proc_life = subprocess.run(
        ["node", "-e", lifecycle_harness, str(code_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_life.returncode == 0, f"Code.gs single-file/Marketplace check failed: {proc_life.stderr}"
    life = json.loads(proc_life.stdout)
    assert life["noneCalls"] == ["addon"]
    assert life["fullCalls"] == ["addon", "top"]
    assert life["orgKey"] == "org-shared-key"
    assert life["s1"]["hasApiKey"] is True and life["s1"]["hasOrgKey"] is True and life["s1"]["hasUserKey"] is False
    assert life["personalKey"] == "user-personal-key"
    assert life["s2"]["hasUserKey"] is True
    assert life["htmlLen"] > 5000

    # 2. Execute Code.gs against a mocked Google Docs API v1 server in Node
    harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

const apiCalls = [];
const mockDocJson = {
  tabs: [{
    tabProperties: { tabId: "t.0" },
    documentTab: {
      body: {
        content: [
          {
            startIndex: 1,
            endIndex: 62,
            paragraph: {
              elements: [
                { startIndex: 1, endIndex: 25, textRun: { content: "Irregular sleep directly " } },
                { startIndex: 25, endIndex: 62, textRun: { content: "causes insulin resistance in adults.\n" } },
              ]
            }
          },
          {
            startIndex: 62,
            endIndex: 120,
            paragraph: {
              elements: [
                { startIndex: 62, endIndex: 120, textRun: { content: "We ran 85 unadjusted Student\u2019s t-tests with no FDR check.\n" } },
              ]
            }
          }
        ]
      }
    }
  }]
};

const sandbox = {
  console,
  ScriptApp: { getOAuthToken: () => "mock-token" },
  DocumentApp: {
    getActiveDocument: () => ({
      getId: () => "DOC123",
      getBody: () => ({ getNumChildren: () => 0 }),
    }),
  },
  UrlFetchApp: {
    fetch: (url, opts) => {
      const parsed = opts.payload ? JSON.parse(opts.payload) : null;
      apiCalls.push({ method: opts.method, url, payload: parsed });
      if (opts.method === "get") {
        return { getResponseCode: () => 200, getContentText: () => JSON.stringify(mockDocJson) };
      }
      if (parsed && parsed.writeControl && parsed.writeControl.writeMode === "SUGGEST") {
        return {
          getResponseCode: () => 200,
          getContentText: () => JSON.stringify({
            suggestionResponses: [
              { createdSuggestionIds: ["sug_f15"] },
              { createdSuggestionIds: ["sug_f15"] },
            ],
            commentUpdateState: "ALL_SAVED",
          }),
        };
      }
      return {
        getResponseCode: () => 200,
        getContentText: () => JSON.stringify({ commentUpdateState: "ALL_SAVED" }),
      };
    },
  },
};

vm.runInNewContext(code, sandbox);

const findings = [
  {
    failure_mode_id: "F15",
    layer: "verification",
    severity: "critical",
    confidence: 0.98,
    recommended_action: "suggest_edit",
    title: "Causal claim from observational design",
    explanation: "Methods describe a cross-sectional study with no intervention.",
    flagged_quote: "Irregular sleep directly causes insulin resistance in adults.",
    related_quote: "cross-sectional observational study",
    related_note: "Study is observational",
    suggested_rewrite: "Irregular sleep is associated with higher insulin resistance in adults.",
    discriminating_test: "Test in a randomized intervention trial.",
  },
  {
    failure_mode_id: "F16",
    layer: "verification",
    severity: "major",
    confidence: 0.93,
    recommended_action: "comment",
    title: "Unadjusted multiple testing across 85 metabolites",
    explanation: "85 unadjusted t-tests at p < 0.05 expect ~4.25 false positives by chance.",
    flagged_quote: "We ran 85 unadjusted Student's t-tests with no FDR check.",
    suggested_rewrite: null,
    discriminating_test: "Apply Benjamini-Hochberg FDR correction across all 85 tests.",
  },
];

const report = sandbox.applyFindingsToDoc(findings, "smart");
console.log(JSON.stringify({ report, apiCalls }));
"""
    proc = subprocess.run(
        ["node", "-e", harness, str(gdocs_dir / "Code.gs")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Code.gs execution failed: {proc.stderr}"
    out = json.loads(proc.stdout)
    report = out["report"]
    calls = out["apiCalls"]

    assert report["suggestedCount"] == 1
    assert report["replyCount"] == 1
    assert report["commentCount"] == 1
    assert report["skippedCount"] == 0

    # Verify exact batchUpdate sequence: GET -> SUGGEST -> addCommentReply -> fresh GET -> insertComment
    assert [c["method"] for c in calls] == ["get", "post", "post", "get", "post"]

    suggest_payload = calls[1]["payload"]
    assert suggest_payload["writeControl"] == {"writeMode": "SUGGEST"}
    assert suggest_payload["requests"][0]["deleteContentRange"]["range"] == {"startIndex": 1, "endIndex": 61}
    assert suggest_payload["requests"][1]["insertText"] == {
        "location": {"index": 1},
        "text": "Irregular sleep is associated with higher insulin resistance in adults.",
    }

    reply_payload = calls[2]["payload"]
    assert reply_payload["requests"][0]["addCommentReply"]["suggestionId"] == "sug_f15"
    assert "[Reasoning Helper · F15" in reply_payload["requests"][0]["addCommentReply"]["post"]["content"]

    comment_payload = calls[4]["payload"]
    ic = comment_payload["requests"][0]["insertComment"]
    # Curly apostrophe in doc matched straight apostrophe in quote with exact 1-to-1 UTF-16 range!
    assert ic["range"] == {"startIndex": 62, "endIndex": 119}
    assert "[Reasoning Helper · F16" in ic["content"]
    assert "Benjamini-Hochberg FDR" in ic["content"]


def test_apps_script_503_retry_and_fallback() -> None:
    """Verify Code.gs retries HTTP 503 demand spikes and falls back to the next healthy Gemini model."""
    import shutil
    import subprocess

    if not shutil.which("node"):
        pytest.skip("node not installed")

    repo_root = Path(__file__).resolve().parents[1]
    code_path = repo_root / "integrations" / "google_docs" / "Code.gs"

    harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

const triedModels = [];
const sleeps = [];
const sandbox = {
  console,
  Utilities: { sleep: (ms) => sleeps.push(ms) },
  UrlFetchApp: {
    fetch: (_url, opts) => {
      const payload = JSON.parse(opts.payload);
      triedModels.push(payload.model);
      if (payload.model === "gemini-3.5-flash") {
        return {
          getResponseCode: () => 503,
          getContentText: () => JSON.stringify([{ error: { code: 503, message: "high demand", status: "UNAVAILABLE" } }]),
        };
      }
      return {
        getResponseCode: () => 200,
        getContentText: () => JSON.stringify({
          choices: [{ message: { content: JSON.stringify({ summary: "ok", findings: [] }) } }],
        }),
      };
    },
  },
};

vm.runInNewContext(code, sandbox);
const res = sandbox._callGeminiJson("key", "gemini-3.5-flash", "sys", "user", 0.1);
console.log(JSON.stringify({ res, triedModels, sleeps }));
"""
    proc = subprocess.run(
        ["node", "-e", harness, str(code_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Code.gs fallback test failed: {proc.stderr}"
    out = json.loads(proc.stdout)
    assert out["res"]["modelUsed"] == "gemini-3.5-flash-lite"
    assert out["res"]["data"] == {"summary": "ok", "findings": []}
    assert out["triedModels"] == [
        "gemini-3.5-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
    ]
    assert len(out["sleeps"]) == 2


