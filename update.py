"""Source-linked fictional repricing; failed fetches never change market prices."""
import datetime
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent

rules=[
('finance',r'bank|insurance|interest rate|credit|lending',r'profit|growth|rally|investment',r'loss|default|failure|crisis|decline'),
('energy',r'oil|crude|natural gas|opec',r'surge|rise|jump|gain|rally|cut production',r'fall|drop|slump|plunge|decline'),
('technology',r'chip|semiconductor|artificial intelligence|quantum|robotic',r'growth|breakthrough|investment|surge|rise|rally|boom',r'ban|shortage|fall|slump|layoff|decline'),
('defense',r'defense|military|aerospace',r'contract|spending increase|investment|expansion|growth',r'cuts|cancel|delay|shortage'),
('biotech',r'biotech|pharmaceutical|drug|clinical trial',r'approval|breakthrough|success|investment',r'failure|rejection|recall|halt'),
('industrial',r'manufacturing|construction|infrastructure|tariff',r'growth|investment|expansion|stimulus',r'contraction|shortage|recession|tariff increase'),
('consumer',r'retail|consumer|restaurant|inflation',r'growth|spending rises|inflation falls',r'weak|slump|inflation rises|decline'),
('media',r'advertising|media|streaming',r'growth|surge|investment',r'cuts|decline|slump')]

def fetch_json(url, opener=urllib.request.urlopen, sleep=time.sleep, attempts=4):
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "MultiverseMarkets/2.0"})
            with opener(request, timeout=45) as response:
                data = json.load(response)
            if not isinstance(data, dict) or not isinstance(data.get("articles"), list):
                raise ValueError("News provider returned no valid articles list")
            return data
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            retryable = not isinstance(error, urllib.error.HTTPError) or error.code in (429, 500, 502, 503, 504)
            if not retryable or attempt == attempts - 1:
                raise
            retry_after = error.headers.get("Retry-After", "") if isinstance(error, urllib.error.HTTPError) else ""
            delay = max(10 * 2 ** attempt, int(retry_after) if retry_after.isdigit() else 0)
            sleep(min(delay, 60))



RSS_FEEDS = [
    "https://www.eia.gov/rss/todayinenergy.xml",
    "https://www.federalreserve.gov/feeds/press_all.xml",
]


def fetch_official_feeds(opener=urllib.request.urlopen):
    articles, sources = [], []
    for url in RSS_FEEDS:
        try:
            with opener(urllib.request.Request(url, headers={"User-Agent": "MultiverseMarkets/2.0"}), timeout=25) as response:
                raw = response.read(3000001)
            if len(raw) > 3000000:
                raise ValueError("Feed too large")
            root = ET.fromstring(raw)
            items = root.findall(".//item")
            if not items:
                raise ValueError("Feed has no items")
            for item in items[:75]:
                title, link = item.findtext("title", ""), item.findtext("link", "")
                if title and link.startswith(("http://", "https://")):
                    articles.append({"title": title, "url": link, "seendate": item.findtext("pubDate")})
            sources.append(url)
        except (urllib.error.URLError, TimeoutError, ValueError, ET.ParseError):
            continue
    if not articles:
        raise ValueError("All official feeds were unavailable")
    return articles, sources


def apply_articles(state, articles, companies, metadata, now):
    # Copy first: partial processing must not mutate the persisted state on failure.
    state = json.loads(json.dumps(state))
    seen = set(state.get("seen", []))
    for article in reversed(articles):
        title, source = article.get("title", ""), article.get("url", "")
        if not isinstance(title, str) or not isinstance(source, str) or not source.startswith(("https://", "http://")):
            continue
        normalized = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
        if not normalized:
            continue
        key = hashlib.sha256(normalized.encode()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        for sector, topic, positive, negative in rules:
            if not re.search(topic, title, re.I):
                continue
            pos, neg = bool(re.search(positive, title, re.I)), bool(re.search(negative, title, re.I))
            if pos == neg:
                continue
            for universe, rows in companies.items():
                if metadata[universe]["currency"] != "USD" or metadata[universe]["mode"] != "provisional":
                    continue
                for company in rows:
                    if company["sector"] != sector:
                        continue
                    ticker = universe + ":" + company["ticker"]
                    jitter = int(hashlib.sha256((key + ticker).encode()).hexdigest()[:4], 16) / 65535
                    change = (.002 + .008 * jitter) * (1 if pos else -1)
                    state.setdefault("prices", {})[ticker] = round(state.get("prices", {}).get(ticker, 100) * (1 + change), 6)
                    state.setdefault("stories", []).append({
                        "universe": universe, "ticker": company["ticker"], "company": company["name"],
                        "headline": company["name"] + (" · modeled sector lift" if pos else " · modeled sector pressure"),
                        "body": "Rule-based fictional repricing following " + sector + " news. This is an assumed scenario effect, not an observed return or measured causal relationship.",
                        "change": change, "source": source, "sourceTitle": title, "time": now,
                        "sourceSeen": article.get("seendate"), "kind": "live-headline-simulation"})
    state["seen"] = sorted(seen)
    state["stories"] = state.get("stories", [])[-500:]
    snapshot = {"time": now}
    for universe, rows in companies.items():
        if metadata[universe]["mode"] != "provisional" or not rows:
            continue
        snapshot[universe] = 10000 * sum(c["cap"] * state.get("prices", {}).get(universe + ":" + c["ticker"], 100) / 100 for c in rows) / sum(c["cap"] for c in rows)
    state["history"] = (state.get("history", []) + [snapshot])[-1000:]
    state["updated"] = now
    return state


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def main():
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    path = ROOT / "market-v3.json"
    state = json.loads(path.read_text()) if path.exists() else {}
    query = "(oil OR semiconductor OR defense OR biotech OR manufacturing OR retail OR advertising OR banking OR insurance) sourcelang:english"
    url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode({"query": query, "mode": "ArtList", "format": "json", "maxrecords": 75, "timespan": "24h", "sort": "DateDesc"})
    try:
        fallback_sources = []
        try:
            articles = fetch_json(url)["articles"]
        except (urllib.error.URLError, TimeoutError, ValueError):
            articles, fallback_sources = fetch_official_feeds()
        updated = apply_articles(state, articles, json.loads((ROOT / "companies.json").read_text()), json.loads((ROOT / "market-metadata.json").read_text()), now)
        write_json(path, updated)
        status = {"status": "degraded" if fallback_sources else "ok", "attempted": now, "lastSuccess": now, "articlesFetched": len(articles), "provider": "Official EIA/Federal Reserve RSS fallback" if fallback_sources else "GDELT DOC 2", "sources": fallback_sources, "message": "GDELT unavailable; narrower official feeds used" if fallback_sources else "News refresh succeeded"}
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        code = error.code if isinstance(error, urllib.error.HTTPError) else None
        message = "News provider rate-limited this request" if code == 429 else "News provider unavailable or returned invalid data"
        write_json(ROOT / "update-status.json", {"status": "error", "attempted": now, "lastSuccess": state.get("updated"), "httpStatus": code, "message": message, "provider": "GDELT DOC 2"})
        print(message + "; previous prices and timestamps retained.")
        return 1
    write_json(ROOT / "update-status.json", status)
    write_json(ROOT / "live-data.json", {"state": updated, "status": status})
    print("News refresh succeeded:", len(articles), "articles fetched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
