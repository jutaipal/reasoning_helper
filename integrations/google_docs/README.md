# Google Docs Integration — Reasoning Helper

Audit scientific manuscripts directly inside Google Docs for all 41 reasoning and statistical failure modes (`F01`–`F41`):
- **Native Track Changes (*Suggesting mode*)** for wording/qualification fixes, with the reasoning explanation attached right inside each suggestion bubble (**✓ Accept / ✕ Reject**).
- **Anchored Margin Comments** for complex methodological/statistical issues (e.g., unadjusted multiple comparisons, missing controls/TOST tests, pseudoreplication) where a prose edit alone cannot fix the underlying science.
- **Cross-section jump links** between Abstract/Discussion claims and contradicting Methods/Results passages.
- **Automatic retry & model fallback** on temporary Gemini `503` / `429` high-demand spikes.

---

## Choose Your Installation Method

| Method | Effort for end user | Best for |
|---|---|---|
| **Method 1: "Make a Copy" Template Doc** | **1 click** (zero code!) | Trying it out today or sharing with colleagues immediately |
| **Method 2: 1-File Apps Script Paste** | **~30 seconds** (paste 1 file) | Adding Reasoning Helper to an *existing* Google Doc |
| **Method 3: Google Workspace Marketplace Add-on** | **Install once → works in ALL docs** | Rolling out to a lab/university (Private, no review wait) or the public |
| **Method 4: CLI / Agent Connector (`reasoning-check gdoc`)** | Terminal command | Pairing a Google Doc with local `.py`/`.ipynb`/`.R` code to catch code-vs-text leakage |

---

## Method 1: Zero-Code "Make a Copy" Template Doc (Easiest Way to Share Today)

Google automatically copies a document's Apps Script, sidebar, and enabled Google Docs API service whenever someone makes a copy of a doc.

1. Set up **one** Google Doc using Method 2 below (with empty or sample text and no personal comments).
2. Click **Share** → **Anyone with the link → Viewer**.
3. Copy the link and replace `/edit` at the end with **`/copy`** (e.g. `https://docs.google.com/document/d/<DOC_ID>/copy`).
4. Share that `/copy` link with colleagues:
   - They click the link → click **Make a copy** → paste their manuscript text into the new doc.
   - Click **Reasoning Helper → Open Checker Sidebar** → approve permissions → open **Settings**, paste a free [Google AI Studio Gemini API key](https://aistudio.google.com/apikey) (`AIza...`), and click **Check Document**.
   - **No Apps Script editor, no code pasting, and no Services setup required.**

---

## Method 2: 1-File Install into Any Existing Google Doc (~30 Seconds)

Everything (server logic + sidebar UI) is bundled inside a single self-contained file: **[Code.gs](Code.gs)** — no separate `Sidebar.html` needed.

1. Open your Google Doc and click **Extensions → Apps Script**.
2. Select all code in `Code.gs` and replace it with the full contents of **[Code.gs](Code.gs)** *(use the Copy icon at the top-right of the file on GitHub)*.
3. **Turn on Track Changes & native comments (2 clicks):** in the left sidebar of Apps Script, click **`+`** next to **Services** → select **Google Docs API** → click **Add** *(confirm `Docs` now appears under Services)*.
4. Click the **Save** icon (**Ctrl+S / Cmd+S**) — **ignore the blue Deploy button** — then switch back to your Google Doc and **reload the page**.
5. Click **Reasoning Helper → Open Checker Sidebar** (or **Extensions → Reasoning Helper → Open Checker Sidebar**).
   - *First-time Google permission popup:* click **OK** → choose your Google account → if you see *"Google hasn't verified this app"*, click **Advanced → Go to Untitled project (unsafe) → Select all → Continue**. Then click **Reasoning Helper → Open Checker Sidebar** once more.
6. In the sidebar, click **Settings**, paste your [Google AI Studio Gemini API key](https://aistudio.google.com/apikey) (`AIza...`), and click **Save Settings** *(stored privately in your own Google account, never inside the document)*.
7. Click **Check Document**, then click **Suggest & Comment All** (or per-card **Suggest Edit** / **Add Comment**).

---

## Method 3: Google Workspace Marketplace Add-on (Install Once, Works in Every Doc)

The exact same single-file [Code.gs](Code.gs) and [appsscript.json](appsscript.json) are ready to publish as a native **Google Workspace Marketplace Editor Add-on** (includes `onInstall(e)`, `AuthMode.NONE`-safe `onOpen(e)`, optional shared lab API key via `ScriptProperties`, and [PRIVACY.md](PRIVACY.md)).

- **For a research lab or university Google Workspace domain (Private / Internal):** ~15-minute setup, **no Google review wait**, and IT can optionally pre-install it for the entire lab (with an optional shared lab Gemini API key so lab members need zero setup).
- **For anyone publicly:** same setup + Google's Marketplace verification review (~1–3 weeks).

Follow the complete step-by-step instructions in **[MARKETPLACE_SETUP.md](MARKETPLACE_SETUP.md)**.

---

## Method 4: PDF / Web Full-Text → Audited Google Doc Filter (`import-gdoc` & `gdoc`)

Convert any **local PDF / `.docx` / `.tex` / `.md`** OR **full-text web article / web PDF URL** directly into a clean, private Google Doc with Reasoning Helper's native anchored margin comments already attached:

```bash
# 1. Convert a local PDF into an audited Google Doc with anchored comments
python3 -m reasoning_checker import-gdoc manuscript.pdf

# 2. Convert a full-text web article or web PDF URL into an audited Google Doc
python3 -m reasoning_checker import-gdoc "https://arxiv.org/abs/2401.00001"

# 3. Pair a PDF or web paper with local analysis code (catches code-vs-text leakage)
python3 -m reasoning_checker import-gdoc preprint.pdf analysis.ipynb

# 4. Preview conversion & audit locally without creating a Google Doc yet
python3 -m reasoning_checker import-gdoc paper.pdf --provider heuristic --dry-run
```

*(For compressed/complex PDFs, optionally install `pip install pypdf` or `pdftotext` for the cleanest text extraction. For sites behind a login or anti-bot check, download the PDF in your browser and pass the local file path.)*

You can also audit an **existing** Google Doc by URL without creating a new one:

```bash
# Audit an existing Google Doc and print a report (read-only)
python3 -m reasoning_checker gdoc "https://docs.google.com/document/d/<DOC_ID>/edit" --provider gemini --fast

# Pair an existing Google Doc with local code and post anchored comments (duplicate-safe)
python3 -m reasoning_checker gdoc "https://docs.google.com/document/d/<DOC_ID>/edit" analysis.ipynb --provider gemini --fast --comment
```

---

## Files in This Folder

- **[Code.gs](Code.gs)** — Single-file Google Apps Script (contains both backend logic and bundled sidebar UI).
- **[appsscript.json](appsscript.json)** — Apps Script manifest for Google Workspace Marketplace publishing (enables Docs API v1 + minimal OAuth scopes).
- **[MARKETPLACE_SETUP.md](MARKETPLACE_SETUP.md)** — Step-by-step publishing guide for Private (lab/university) and Public Workspace Marketplace Add-ons.
- **[PRIVACY.md](PRIVACY.md)** — Privacy Policy & Terms of Use for Marketplace store listings.
