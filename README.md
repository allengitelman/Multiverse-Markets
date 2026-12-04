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
Initial cap multiplied by simulated price / 100 gives current cap. Index = 10,000 × current aggregate cap / initial aggregate cap. Constituent weight = current cap / current aggregate cap. Composite comics and screen continuities, with hypothetical listings of private companies and labs. Not an exhaustive canon catalog.

The hourly GitHub Actions workflow fetches GDELT headlines, classifies directional sector events with keyword rules, deduplicates normalized titles, and writes a fictional report per impacted firm with a real source link. Deterministic event moves range from 0.2–1%. No historical backfill or rebalancing. Heuristic classification may misread headlines or overcount syndicated news; this is not a predictive model. Run the workflow manually to initialize. Live execution has not yet been verified.

## Initial constituents

### Marvel — 16 constituents

| Company | Simulated cap ($B) | Initial weight |
|---|---:|---:|
| Stark Industries | 200 | 20.51% |
| Roxxon Energy | 170 | 17.44% |
| Alchemax | 125 | 12.82% |
| Oscorp | 105 | 10.77% |
| Hammer Industries | 75 | 7.69% |
| Pym Technologies | 60 | 6.15% |
| Advanced Idea Mechanics | 45 | 4.62% |
| Fujikawa Industries | 40 | 4.10% |
| Trask Industries | 35 | 3.59% |
| Worthington Industries | 30 | 3.08% |
| Rand Enterprises | 25 | 2.56% |
| Cybertek | 20 | 2.05% |
| Life Foundation | 18 | 1.85% |
| Damage Control | 12 | 1.23% |
| Fisk Industries | 8 | 0.82% |
| Daily Bugle | 7 | 0.72% |

### DC — 17 constituents

| Company | Simulated cap ($B) | Initial weight |
|---|---:|---:|
| Wayne Enterprises | 220 | 21.26% |
| LexCorp | 210 | 20.29% |
| Kord Industries | 100 | 9.66% |
| Queen Industries | 95 | 9.18% |
| S.T.A.R. Labs | 80 | 7.73% |
| S.T.A.G.G. Enterprises | 65 | 6.28% |
| Holt Industries | 55 | 5.31% |
| Dayton Industries | 45 | 4.35% |
| Ferris Aircraft | 40 | 3.86% |
| AmerTek Industries | 35 | 3.38% |
| Cadmus | 25 | 2.42% |
| Daggett Industries | 20 | 1.93% |
| Galaxy Communications | 20 | 1.93% |
| Daily Planet | 8 | 0.77% |
| Big Belly Burger | 7 | 0.68% |
| Janus Cosmetics | 5 | 0.48% |
| Zithertech | 5 | 0.48% |

## Hosting
Make the repository public and enable GitHub Pages. For ongoing deployment, configure a Pages workflow; branch publishing may not redeploy on bot commits.

## Research
- https://marvel.fandom.com/wiki/Earth-616
- https://en.wikipedia.org/wiki/List_of_Marvel_Cinematic_Universe_teams_and_organizations
- https://en.wikipedia.org/wiki/List_of_DC_Universe_locations
- https://en.wikipedia.org/wiki/Wayne_Enterprises
- https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/

Contributions welcome, especially company-specific canon references and continuity corrections. MIT license applies to original code only; third-party intellectual property remains with its owners.
