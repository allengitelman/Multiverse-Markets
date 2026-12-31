# Multiverse Markets

An independent fictional Marvel/DC market simulator. All company prices, capitalizations and listings are hypothetical. No real securities or official affiliation.

## Dashboard

[Open the live dashboard](https://multiverse-markets.allengitelman.chatgpt.site/).

The dashboard uses an original, clean finance-app layout: a large chart, universe navigation, range controls, company details, search, sector filters, and source-linked news. It includes two separate views:

- **Since 1999:** a retrospective simulation using real monthly economic observations and seven curated events. January 1999 captures the final dot-com run-up before the 2000 peak and subsequent crash; the replay also spans the financial crisis, COVID and later years.
- **Latest headlines:** a separate ongoing keyword-driven simulation. Its starting prices and record are independent of the historical replay.

Run `python3 -m http.server 8000`, then open http://localhost:8000. No dependencies or API keys are required.

## Historical inputs and limits

`python3 backfill.py` downloads public FRED observations, preserving source URLs, retrieval time and response hash. It stores trimmed source CSVs in `data/history/` and writes `historical-replay.json`. Use `--download /path/to/source.zip` to replay an existing FRED download.

Inputs: EIA WTI spot prices (`DCOILWTICO`), Federal Reserve industrial production (`INDPRO`) and federal funds rate (`FEDFUNDS`), and Census retail/food sales (`RSAFS`). Daily oil observations are averaged by month. Only complete calendar months with all four inputs are modeled; missing observations are not interpolated.

The initial backfill covers **335 monthly steps from January 1999 through November 2026**, plus a 10,000-point starting snapshot. All seven event sources and authored shock assumptions are in `historical-events.json`.

This is a retrospective illustration, **not observed stock history, a causal estimate, or a point-in-time predictive backtest**. It applies today's company composition and revised data backward. Current companies are not asserted to have existed throughout the period. Economic and event assumptions can double-count the same event. Unmapped sectors stay flat except for curated shocks. Seven events are not an exhaustive historical news archive.

Model assumptions: oil month-over-month change is clipped to ±50% and multiplied by .12; industrial production change is clipped to ±20% and multiplied by .3 (half for technology); retail change is clipped to ±30% and multiplied by .2 (half for media); the negative monthly rate change, clipped to ±2 percentage points, is multiplied by .01 for finance. Curated event shocks are added; each final monthly sector move is clipped to ±20%. These coefficients are authored scenario choices, not fitted relationships.

This product uses data from FRED® but is not endorsed or certified by the Federal Reserve Bank of St. Louis. Sources include U.S. EIA, Federal Reserve and Census series.

## Ongoing news collection

`python3 update.py` fetches headlines from the [GDELT Project](https://www.gdeltproject.org/) with bounded retries and backoff for rate limits or temporary errors. When GDELT is unavailable it transparently tries official EIA and Federal Reserve RSS feeds, with narrower coverage shown in status. If all sources fail, market prices and the last-success timestamp remain unchanged; an error is recorded. Title hashes prevent a repeated headline from repricing twice. Headline rules are heuristic; they may misclassify events or count syndicated variants separately.

GitHub Actions checks every three hours and preserves status even on failure. The hosted Worker uses official RSS feeds, R2 file storage and conditional writes to retain its own ongoing snapshot. Public reads can refresh fixed sources at most once per three hours; visitors cannot submit articles, price changes or storage paths. Hosted and GitHub snapshots may differ after publication. R2 is object storage; this project uses no database.

The 1999 replay is a versioned backfill snapshot, separate from ongoing news updates. Re-run the backfill and republish to incorporate newly released economic observations.

News metadata comes from GDELT and official EIA/Federal Reserve RSS feeds; linked headlines remain attributable to the original publishers. The MIT license applies to this project's own software and documentation, not third-party data or marks.

## Markets

Separate comics and screen continuities. Earth provisional USD markets may be simulated; galactic and sparse-evidence catalogs remain watchlists. GCU is a fictional modeling unit with no USD exchange rate. `historical.json`, `research-queue.json` and `market-metadata.json` record eligibility and unresolved candidates. Synthetic caps and listings are not verified public listings or publishable benchmarks.

## Checks

```sh
python3 -m unittest discover -s tests
node --test tests/hosted-live.test.mjs
node --check dashboard.js
```

`node build-hosted.mjs /absolute/output/path <site-id>` packages the sanitized dashboard for Sites. Site publishing packages the dashboard separately from the development repository. The public website serves only the dashboard and its intended source-linked simulation data.
