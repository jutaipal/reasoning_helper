# Google Docs Integration

Two ways to audit Google Docs with **Reasoning Helper** (`F01`–`F41`):

## Option 1: Native Google Docs Sidebar Add-on (Zero Python for Collaborators)

Adds a Grammarly-style **Reasoning Helper** menu and sidebar directly inside any Google Doc (highlights flagged passages, jumps to cross-referenced Methods/Results spans, and applies suggested rewrites in 1 click).

### 60-Second Setup
1. Open your Google Doc and click **Extensions → Apps Script**.
2. Replace the contents of `Code.gs` with [Code.gs](Code.gs).
3. Click **`+` → HTML**, name it `Sidebar`, and paste [Sidebar.html](Sidebar.html).
4. Click **Save**, reload your Google Doc, and open **Reasoning Helper → Open Checker Sidebar**.
5. Click **Settings**, paste your Google AI Studio Gemini API key (`AIza...`), and click **Check Document**.
   - Your API key is stored privately in your own Google account (`PropertiesService.getUserProperties()`), never in the document.
   - Optionally point **Self-Hosted Checker URL** at a running `reasoning-check serve` instance instead of calling Gemini directly.

## Option 2: CLI / Agent Connector (`reasoning-check gdoc`)

Uses the `gdocs` CLI to read any Google Doc by URL/ID (optionally paired with local `.py` / `.ipynb` / `.R` analysis files to catch code-vs-text leakage) and post findings back as **native text-anchored Google Docs comments** without overwriting anyone's prose:

```bash
# Audit a Google Doc and print a report (read-only)
python3 -m reasoning_checker gdoc "https://docs.google.com/document/d/<DOC_ID>/edit" --provider gemini --fast

# Pair a Google Doc manuscript with a local analysis notebook and post anchored comments
python3 -m reasoning_checker gdoc "https://docs.google.com/document/d/<DOC_ID>/edit" analysis.ipynb --provider gemini --fast --comment

# Preview comments without modifying the Google Doc
python3 -m reasoning_checker gdoc "<DOC_ID>" --provider gemini --dry-run
```

Re-running `--comment` checks existing open comments and automatically skips duplicates.
