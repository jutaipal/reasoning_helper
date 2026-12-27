# Privacy Policy & Terms of Use — Reasoning Helper (Google Docs Add-on)

*Last updated: December 2026*

## 1. Summary

**Reasoning Helper** is an open-source Google Docs Editor Add-on that helps authors spot scientific and statistical reasoning errors (catalogued in [FAILURE_MODES.md](../../FAILURE_MODES.md)) and propose fixes as native Google Docs Track Changes suggestions and margin comments.

- **No developer server stores your manuscripts.** By default, the add-on sends the active document text directly from Google Apps Script to the Google Gemini API using your own (or your institution's) API key.
- **No tracking, ads, or data resale.** The add-on collects no analytics, advertising identifiers, or personal profiles.

## 2. What Data the Add-on Accesses

When you explicitly click **Check Document**, **Suggest Edit**, **Add Comment**, **Suggest & Comment All**, or **Comment All**, the add-on accesses:

1. **Active Google Document content (`https://www.googleapis.com/auth/documents`):**
   - Reads the text of the active Google Doc so the reasoning checker can detect cross-section inconsistencies (e.g., Abstract/Discussion claims vs. Methods/Results).
   - Writes native Google Docs Track Changes suggestions (`writeMode: "SUGGEST"`), suggestion replies (`addCommentReply`), anchored margin comments (`insertComment`), or temporary pastel highlights strictly in response to your button clicks.
   - The add-on never reads or modifies other documents in your Google Drive.
2. **External API request (`https://www.googleapis.com/auth/script.external_request`):**
   - Sends the active document text directly to `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions` (Google's Gemini API) — or to a self-hosted `reasoning-check serve` URL if you explicitly configure one in **Settings**.
   - **Important note on Gemini API tiers:** If you use a free-tier Google AI Studio API key, Google's Gemini API terms may allow Google to use prompts to improve its models. For confidential or unpublished manuscripts, use a **paid Gemini API tier** (where Google does not train on API inputs) or a **self-hosted checker server**.
3. **User Settings (`PropertiesService.getUserProperties()`):**
   - Stores your Gemini API key, preferred model name, optional self-hosted URL, and auto-annotate toggle privately inside Google's per-user Apps Script property store. These settings are never written into the Google Doc and are not visible to co-authors.

## 3. Data Retention & Deletion

- The add-on developer does not operate a database or retain copies of your documents or API keys.
- You can clear your saved API key or uninstall the add-on at any time via Google Workspace Marketplace or your Google Account security settings (**Third-party apps & services**).

## 4. Google API Services User Data Policy

Reasoning Helper's use and transfer of information received from Google APIs adheres to the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy), including the Limited Use requirements.

## 5. Terms of Use & Scientific Disclaimer

- Reasoning Helper is a research and writing aid provided **"as is"** under the repository's open-source license, without warranty of any kind.
- Automated reasoning checks can produce both false positives and false negatives. Authors remain solely responsible for verifying all scientific claims, statistical analyses, and edits before submission or publication.

## 6. Contact

For questions, bug reports, or privacy requests, please open an issue at [github.com/jutaipal/reasoning_helper/issues](https://github.com/jutaipal/reasoning_helper/issues).
