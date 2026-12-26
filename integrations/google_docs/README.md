# Google Docs Integration

Two ways to audit Google Docs with **Reasoning Helper** (`F01`–`F41`):

## Option 1: Native Google Docs Sidebar Add-on (Track Changes + Explanatory Comments)

Adds a **Reasoning Helper** menu and sidebar directly inside any Google Doc:
- **Native Track Changes (*Suggesting mode*)** via Google Docs API v1 (`writeControl.writeMode = "SUGGEST"`): proposes wording fixes as green tracked edits with standard **✓ Accept / ✕ Reject** buttons — never silently overwriting prose — and attaches the reasoning explanation (`addCommentReply`) right inside the suggestion bubble.
- **Anchored Margin Comments (`insertComment`)** for more complex scientific, statistical, or experimental issues (e.g., unadjusted multiple testing, missing controls/equivalence tests, data leakage) where a prose edit alone cannot fix the underlying analysis.
- **Cross-section navigation:** jump directly between flagged Abstract/Discussion sentences and contradicting Methods/Results passages.

### 60-Second Setup
1. Open your Google Doc and click **Extensions → Apps Script**.
2. Replace the contents of `Code.gs` with [Code.gs](Code.gs).
3. Click **`+` → HTML**, name it `Sidebar`, and paste [Sidebar.html](Sidebar.html).
4. **Enable Track Changes & native comments (2 clicks):** in the Apps Script left panel, click **`+`** next to **Services**, select **Google Docs API**, and click **Add** *(or paste [appsscript.json](appsscript.json) after enabling the manifest in Project Settings)*.
5. Click **Save** (`Ctrl+S` / `Cmd+S`) — ignore the blue **Deploy** button — reload your Google Doc, and click **Reasoning Helper → Open Checker Sidebar**.
6. Click **Settings**, paste your Google AI Studio Gemini API key (`AIza...`), and click **Check Document**.
   - Click **Suggest & Comment All** (or per-card **Suggest Edit** / **Add Comment**) to insert native Track Changes edits + explanatory margin comments.
   - Your API key is stored privately in your own Google account (`PropertiesService.getUserProperties()`), never inside the document.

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
