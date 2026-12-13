import os, re, html, time
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus
import requests
import feedparser
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="")
UA = "CompanyScopePersonalResearchApp/1.0 (personal research dashboard)"

def clean_text(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()

def parse_date(entry):
    for key in ("published_parsed", "updated_parsed"):
        val = entry.get(key)
        if val:
            try:
                return datetime.fromtimestamp(time.mktime(val), timezone.utc).isoformat()
            except Exception:
                pass
    return entry.get("published") or entry.get("updated") or ""

def google_news(company, days=30):
    query = quote_plus(f'"{company}" when:{days}d')
    url = f"https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"
    feed = feedparser.parse(url)
    out = []
    for e in feed.entries[:60]:
        out.append({
            "title": clean_text(e.get("title", "")),
            "url": e.get("link", ""),
            "source": clean_text(e.get("source", {}).get("title", "Google News")),
            "published": parse_date(e),
            "summary": clean_text(e.get("summary", "")),
            "provider": "Google News"
        })
    return out

def gdelt_news(company, days=30):
    # GDELT DOC API provides global news metadata; max 250 records per request.
    start = (datetime.now(timezone.utc) - timedelta(days=min(max(days, 1), 90))).strftime("%Y%m%d%H%M%S")
    params = {
        "query": f'"{company}"',
        "mode": "ArtList",
        "format": "json",
        "maxrecords": "75",
        "sort": "DateDesc",
        "startdatetime": start
    }
    try:
        r = requests.get("https://api.gdeltproject.org/api/v2/doc/doc", params=params,
                         headers={"User-Agent": UA}, timeout=18)
        r.raise_for_status()
        data = r.json()
        out = []
        for a in data.get("articles", []):
            out.append({
                "title": clean_text(a.get("title", "")),
                "url": a.get("url", ""),
                "source": clean_text(a.get("domain", "GDELT")),
                "published": a.get("seendate", ""),
                "summary": "",
                "provider": "GDELT"
            })
        return out
    except Exception:
        return []

def sentiment(title, summary):
    text = (title + " " + summary).lower()
    positive = ["profit", "growth", "wins", "award", "expansion", "acquisition", "raises", "upgrade",
                "record", "partnership", "investment", "approval", "launch", "surge", "strong"]
    negative = ["loss", "default", "fraud", "lawsuit", "probe", "investigation", "downgrade", "decline",
                "layoff", "recall", "penalty", "fine", "bankruptcy", "resign", "breach", "warning"]
    p = sum(1 for w in positive if w in text)
    n = sum(1 for w in negative if w in text)
    if p > n: return "Potentially positive"
    if n > p: return "Potentially negative"
    return "Neutral / unclear"

@app.get("/")
def index():
    return send_from_directory("static", "index.html")

@app.get("/api/search")
def search():
    company = (request.args.get("company") or "").strip()
    try:
        days = int(request.args.get("days", "30"))
    except ValueError:
        days = 30
    days = min(max(days, 1), 90)
    if len(company) < 2:
        return jsonify({"error": "Enter a company name or ticker with at least 2 characters."}), 400

    results, errors = [], []
    try:
        results.extend(google_news(company, days))
    except Exception as e:
        errors.append("Google News RSS could not be reached.")
    try:
        results.extend(gdelt_news(company, days))
    except Exception:
        errors.append("GDELT could not be reached.")

    seen, unique = set(), []
    for item in results:
        key = re.sub(r"[^a-z0-9]", "", item["title"].lower())
        if not item["title"] or key in seen:
            continue
        seen.add(key)
        item["sentiment"] = sentiment(item["title"], item["summary"])
        unique.append(item)

    unique.sort(key=lambda x: x.get("published", ""), reverse=True)
    return jsonify({
        "company": company,
        "count": len(unique),
        "articles": unique,
        "errors": errors,
        "searched_at": datetime.now(timezone.utc).isoformat(),
        "note": "Coverage depends on public-source availability. Sentiment is a simple keyword indicator, not investment or credit advice."
    })

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
