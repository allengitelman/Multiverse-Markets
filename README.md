# Multiverse Markets

An independent fictional market simulator for Marvel (MCX) and DC (DCX). Both indexes start at 10,000. All capitalizations, prices, reports and listings are hypothetical; no real securities or official affiliation.

## Run locally
Requires Python 3.12; no API keys or dependencies.
```sh
python update.py
python -m http.server 8000
```
Visit http://localhost:8000. The dashboard also works before news is processed.

## Market methodology
Initial cap multiplied by simulated price / 100 gives current cap. Index = 10,000 × current aggregate cap / initial aggregate cap. Constituent weight = current cap / current aggregate cap. Separate continuity-specific hypothetical listings. Not an exhaustive canon catalog.

The hourly GitHub Actions workflow fetches GDELT headlines, classifies directional sector events with keyword rules, deduplicates normalized titles, and writes a fictional report per impacted firm with a real source link. Deterministic event moves range from 0.2–1%. No historical backfill or rebalancing. Heuristic classification may misread headlines or overcount syndicated news; this is not a predictive model. Run the workflow manually to initialize. Live execution has not yet been verified.

## Market eligibility (2026-12-03)
Separate comics and screen continuities; comics use publication cutoff, screen uses story-year cutoff. All Earth constituents are provisional assumed-operating candidates, not verified public listings. Galactic watchlists use modeled GCU, not USD; no exchange rate is assumed. Archived and unresolved candidates are in historical.json and research-queue.json. Earth news affects only provisional USD markets. History reset with schema v3; no backfill. Watchlists are not publishable benchmarks.

### MCX — 11 candidates (USD)
| Company | Synthetic cap (billions) | Indicative weight |
|---|---:|---:|
| Roxxon Energy | 170 | 20.86% |
| Alchemax | 125 | 15.34% |
| Oscorp | 105 | 12.88% |
| Frost International | 70 | 8.59% |
| Cross Technological Enterprises | 55 | 6.75% |
| Worthington Industries | 30 | 3.68% |
| Rand Enterprises | 25 | 3.07% |
| Richmond Enterprises | 20 | 2.45% |
| Fisk Industries | 8 | 0.98% |
| Daily Bugle | 7 | 0.86% |
| Stark Unlimited | 200 | 24.54% |

### DCX — 15 candidates (USD)
| Company | Synthetic cap (billions) | Indicative weight |
|---|---:|---:|
| Wayne Enterprises | 220 | 21.53% |
| LexCorp | 210 | 20.55% |
| Kord Industries | 100 | 9.78% |
| Queen Industries | 95 | 9.30% |
| S.T.A.G.G. Enterprises | 65 | 6.36% |
| Holt Industries | 55 | 5.38% |
| Sunderland Corporation | 48 | 4.70% |
| Dayton Industries | 45 | 4.40% |
| Ferris Aircraft | 40 | 3.91% |
| AmerTek Industries | 35 | 3.42% |
| Rathaway Industries | 30 | 2.94% |
| Ace Chemicals | 26 | 2.54% |
| Steelworks | 25 | 2.45% |
| Galaxy Communications | 20 | 1.96% |
| Daily Planet | 8 | 0.78% |

### MCU — 6 candidates (USD)
| Company | Synthetic cap (billions) | Indicative weight |
|---|---:|---:|
| Stark Industries | 200 | 41.07% |
| Roxxon Energy | 170 | 34.91% |
| Hammer Industries | 75 | 15.40% |
| Rand Enterprises | 25 | 5.13% |
| Bishop Security | 9 | 1.85% |
| Fisk Industries | 8 | 1.64% |

### DCU — 2 candidates (USD)
| Company | Synthetic cap (billions) | Indicative weight |
|---|---:|---:|
| LuthorCorp | 210 | 76.36% |
| Stagg Industries | 65 | 23.64% |

### MGC — 2 candidates (GCU)
| Company | Synthetic cap (billions) | Indicative weight |
|---|---:|---:|
| Interplaneteur Inc. | 120000 | 60.00% |
| Landau, Luckman & Lake | 80000 | 40.00% |

## Hosting
Make the repository public and enable GitHub Pages. For ongoing deployment, configure a Pages workflow; branch publishing may not redeploy on bot commits.

## Research
- https://marvel.fandom.com/wiki/Earth-616
- https://en.wikipedia.org/wiki/List_of_Marvel_Cinematic_Universe_teams_and_organizations
- https://en.wikipedia.org/wiki/List_of_DC_Universe_locations
- https://en.wikipedia.org/wiki/Wayne_Enterprises
- https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/

Contributions welcome, especially company-specific canon references and continuity corrections. MIT license applies to original code only; third-party intellectual property remains with its owners.
