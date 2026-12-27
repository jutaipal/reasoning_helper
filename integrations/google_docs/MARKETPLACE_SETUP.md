# Publishing Reasoning Helper as a Google Workspace Marketplace Add-on

A **Google Workspace Marketplace Add-on** lets users click **Install** once and immediately see **Reasoning Helper** under **Extensions → Reasoning Helper** in *every* Google Doc they open — with no Apps Script editor, no code copying, and no per-document setup.

You can publish in either of two modes (note: Google does **not** let you switch visibility between Private and Public after saving, so pick the one you want first — or use two separate Cloud projects):

| Mode | Who can install | Review time | Best for |
|---|---|---|---|
| **Private (Internal)** | Anyone in your university / lab Google Workspace domain (or auto-installed by IT for your lab) | **Instant (~15 min setup, no Google review)** | Research labs, departments, and courses using institutional Google Workspace accounts |
| **Public** | Anyone with a personal `@gmail.com` or Workspace account worldwide | **~1–3 weeks** (Google OAuth + Marketplace verification) | Sharing openly with the broader scientific community |

---

## Step 1: Create the Standalone Apps Script Project (~3 minutes)

1. Open [script.google.com](https://script.google.com) (signed into the Google account that owns the add-on) and click **New project**.
2. Rename the project from *Untitled project* to **`Reasoning Helper`**.
3. Replace the default contents of `Code.gs` with the single self-contained file [Code.gs](Code.gs).
   - *(Optional for Public Marketplace submissions: change `const SHOW_TOP_LEVEL_MENU = true;` near the top of `Code.gs` to `false` so the menu appears cleanly only under **Extensions → Reasoning Helper**, matching Google's public Marketplace UI guideline.)*
4. Click **Project Settings** (gear icon on the left) and check **"Show `appsscript.json` manifest file in editor"**.
5. Return to **Editor** (`< >`), click `appsscript.json`, and replace its contents with [appsscript.json](appsscript.json).
6. Click **Save** (`Ctrl+S` / `Cmd+S`).
7. *(Optional — Zero-Key Lab Setup)*: If you are publishing a **Private** add-on for your lab/department and want lab members to use it without getting their own Gemini API keys, open **Project Settings → Script Properties → Add script property**, set Property = `RH_GEMINI_API_KEY`, Value = your lab's Gemini API key, and click **Save**. Users will automatically use the shared key (and can still override it with their own key if desired).

---

## Step 2: Link a Google Cloud Project & Enable Required APIs (~5 minutes)

1. Open [console.cloud.google.com](https://console.cloud.google.com) and create (or select) a Google Cloud project (e.g. `reasoning-helper-addon`).
2. Copy the **Project Number** (numeric ID on the Cloud Dashboard).
3. In the Google Cloud Console, go to **APIs & Services → Library** and enable these **two** APIs:
   - **Google Docs API**
   - **Google Workspace Marketplace SDK** *(note: pick **SDK**, not the separate "Marketplace API")*
4. Go back to your Apps Script project ([script.google.com](https://script.google.com)) → **Project Settings → Google Cloud Platform (GCP) Project → Change project**, paste the **Project Number**, and click **Set project**.

---

## Step 3: Configure the OAuth Consent Screen (~3 minutes)

In the Google Cloud Console, open **Google Auth Platform** (or **APIs & Services → OAuth consent screen**):

1. **Audience / User Type:**
   - Choose **Internal** for a Private university/lab add-on (no Google verification required).
   - Choose **External** for a Public Marketplace add-on.
2. **App information:**
   - App name: `Reasoning Helper`
   - User support email / Developer contact email: your email address
   - App homepage: `https://github.com/jutaipal/reasoning_helper`
   - Privacy policy link: `https://github.com/jutaipal/reasoning_helper/blob/feat/reasoning-checker-tool/integrations/google_docs/PRIVACY.md`
   - Terms of service link: `https://github.com/jutaipal/reasoning_helper/blob/feat/reasoning-checker-tool/integrations/google_docs/PRIVACY.md`
3. **Scopes:** Add these exact 3 scopes (matching `appsscript.json`):
   - `https://www.googleapis.com/auth/documents`
   - `https://www.googleapis.com/auth/script.container.ui`
   - `https://www.googleapis.com/auth/script.external_request`

---

## Step 4: Create a Versioned Deployment in Apps Script (~1 minute)

1. Back in [script.google.com](https://script.google.com), click **Deploy → New deployment**.
2. Click the gear icon next to *Select type* → choose **Add-on**.
3. Description: `v1.0.0 — Track Changes & Explanatory Comments`, then click **Deploy**.
4. Note the **Version number** (e.g. `1`) and copy your **Script ID** from **Project Settings → IDs**.

---

## Step 5: Configure & Publish in Google Workspace Marketplace SDK (~5 minutes)

In the Google Cloud Console, open **APIs & Services → Enabled APIs & services → Google Workspace Marketplace SDK**:

### A. App Configuration tab
1. **App Visibility:** Choose **Private** (domain-only, instant publish) or **Public**.
2. **Installation Settings:** Select **Individual + Admin Install** (so either individuals or a Workspace IT admin can install it).
3. **App Integrations:** Check **Docs Add-on** (Editor Add-on):
   - **Docs Add-on Project Script ID:** paste your Script ID from Step 4.
   - **Docs Add-on Script Version:** enter `1` (or your latest version number).
4. **OAuth Scopes:** Confirm the exact 3 scopes from Step 3 are listed:
   - `https://www.googleapis.com/auth/documents`
   - `https://www.googleapis.com/auth/script.container.ui`
   - `https://www.googleapis.com/auth/script.external_request`
5. Click **Save Draft**.

### B. Store Listing tab
Fill out the short store listing (ready-to-paste copy below):
- **Application Name:** `Reasoning Helper`
- **Short Description:** `Grammarly for science & reasoning: catches cross-section logic/stats errors with Track Changes & comments.`
- **Detailed Description:**
  > Reasoning Helper audits your entire Google Doc manuscript for 41 common scientific and statistical reasoning failure modes (F01–F41) — including causal claims unsupported by observational Methods, "no effect" claims from underpowered non-significant tests, unadjusted multiple comparisons, pseudoreplication, and data leakage.
  >
  > • Native Track Changes (Suggesting mode): wording and qualification fixes are proposed as green tracked edits with standard Accept/Reject buttons and an attached reasoning explanation right inside each suggestion bubble.
  > • Anchored Margin Comments: complex methodological or statistical issues that wording alone cannot fix are posted as clear margin comments with cross-section references and suggested controls/re-analyses.
  > • Privacy-first: runs directly from your Google Doc to the Gemini API using your own (or your lab's) API key — no third-party backend stores your drafts.
- **Category:** `Education` or `Productivity`
- **Graphics required by Google:**
  - Application icons: `128×128 px` and `32×32 px` PNG
  - Card banner: `220×140 px` PNG
  - At least 1 screenshot (`1280×800 px` PNG) showing the Reasoning Helper sidebar beside a Google Doc with Track Changes and margin comments.
- **Links:** Use the GitHub repo URL and `PRIVACY.md` URL from Step 3.
- Click **Publish**!

---

## Step 6: Scope Justification Copy (Only Needed for Public Verification)

If you publish **Publicly**, Google's OAuth verification team will ask why the add-on requests `https://www.googleapis.com/auth/documents` and `https://www.googleapis.com/auth/script.external_request`. You can paste this explanation:

- **`https://www.googleapis.com/auth/documents`:** Required to read the text of the active Google Doc for whole-manuscript scientific reasoning checks and to write non-destructive native Google Docs Track Changes suggestions (`writeControl.writeMode = "SUGGEST"`), suggestion explanation replies (`addCommentReply`), and anchored margin comments (`insertComment`) via the Google Docs API v1 strictly when triggered by the user.
- **`https://www.googleapis.com/auth/script.external_request`:** Required to send the active document text directly to Google's Gemini API (`generativelanguage.googleapis.com`) using the user's own API key (or optional user-configured self-hosted server) to run the reasoning audit.
- **`https://www.googleapis.com/auth/script.container.ui`:** Required to display the Reasoning Helper sidebar and menu inside Google Docs.
