# CompanyScope MVP

A personal company-news dashboard for Indian and global company searches.

## Included in this MVP
- Company name/ticker search
- Google News RSS + GDELT public news metadata
- Date window: 7, 30 or 90 days
- Basic duplicate removal
- Original publisher links
- Simple keyword sentiment indicator (not AI)
- Responsive PWA installable on Android

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Deploy free on Render
1. Create a GitHub account and a new repository.
2. Upload the contents of this folder to the repository.
3. Sign in to Render and choose **New + → Blueprint**.
4. Connect your GitHub repository. Render reads `render.yaml`.
5. Deploy the service and wait for the build to finish.
6. Open the generated `https://....onrender.com` URL.

Render free-tier availability, limits and sleep policies can change. A free web service may sleep when inactive and take time to wake.

## Install on Android
1. Open the deployed HTTPS URL in Chrome on Android.
2. Open Chrome's three-dot menu.
3. Tap **Install app** or **Add to Home screen**.
4. CompanyScope will appear as an app icon.

This is an installable web app (PWA), not a native APK and does not require Play Store publishing.

## Important limitations
- No provider can guarantee every article from every publisher for free.
- Google News and GDELT availability, indexing and rate limits are outside this app's control.
- This MVP displays source headlines/snippets and links; it does not bypass paywalls or reproduce full copyrighted articles.
- Sentiment is a simple keyword heuristic, not AI and not investment/credit advice.
- No login or multi-user security is included. Treat the deployed URL as an unlisted personal tool; do not put confidential information into it. Add authentication before sharing or storing sensitive research.
- The free hosting/database/API policies may change.

## Next upgrades
- Official NSE/BSE corporate announcements and company investor-relations feeds
- SEC EDGAR filings by ticker/CIK
- Watchlist and saved articles
- Export to CSV/Excel
- AI summaries and credit-risk impact assessment using an optional model/API
- Password protection
