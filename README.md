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

### Marvel — 47 constituents

| Ticker | Company | Sector | Synthetic cap ($B) | Initial weight |
|---|---|---|---:|---:|
| STK | Stark Industries | technology | 200 | 11.07% |
| RXN | Roxxon Energy | energy | 170 | 9.41% |
| ALX | Alchemax | biotech | 125 | 6.92% |
| OSC | Oscorp | biotech | 105 | 5.81% |
| VDM | Von Doom Industries | industrial | 90 | 4.98% |
| PKR | Parker Industries | technology | 85 | 4.70% |
| HMR | Hammer Industries | defense | 75 | 4.15% |
| FRS | Frost International | technology | 70 | 3.87% |
| BYD | Beyond Corporation | technology | 65 | 3.60% |
| ORG | OrgoCorp | biotech | 65 | 3.60% |
| PIM | Pym Technologies | technology | 60 | 3.32% |
| CTE | Cross Technological Enterprises | technology | 55 | 3.04% |
| QNG | Qeng Enterprises | industrial | 45 | 2.49% |
| FJK | Fujikawa Industries | technology | 40 | 2.21% |
| TRS | Trask Industries | defense | 35 | 1.94% |
| HOR | Horizon Labs | technology | 35 | 1.94% |
| BNT | Baintronics | technology | 32 | 1.77% |
| WTH | Worthington Industries | industrial | 30 | 1.66% |
| CGI | Confederated Global Investments | finance | 30 | 1.66% |
| ISO | Isodyne Energy | energy | 28 | 1.55% |
| RND | Rand Enterprises | industrial | 25 | 1.38% |
| OXE | O.X.E. | biotech | 25 | 1.38% |
| BRD | Brand Corporation | biotech | 24 | 1.33% |
| CYB | Cybertek | technology | 20 | 1.11% |
| MCF | Midland Circle Financial | finance | 20 | 1.11% |
| RCH | Richmond Enterprises | industrial | 20 | 1.11% |
| LFE | Life Foundation | biotech | 18 | 1.00% |
| ASR | Asano Robotics | technology | 18 | 1.00% |
| EEC | Edison Electric | energy | 18 | 1.00% |
| EPS | Eastern Pacific Shipping | industrial | 16 | 0.89% |
| CAL | Callisto Aerospace | defense | 15 | 0.83% |
| GTG | GT Agrochemical | industrial | 15 | 0.83% |
| ALF | American Life Assured | finance | 14 | 0.77% |
| DSC | Damage Control | industrial | 12 | 0.66% |
| ANV | Anvil | defense | 12 | 0.66% |
| MTB | Metrobank | finance | 12 | 0.66% |
| MML | Momentum Labs | technology | 10 | 0.55% |
| GMC | Geffen-Meyer Chemicals | industrial | 10 | 0.55% |
| BSP | Bishop Security | defense | 9 | 0.50% |
| ATP | Atreus Plastics | industrial | 9 | 0.50% |
| FST | Fisk Industries | industrial | 8 | 0.44% |
| UAC | Union Allied Construction | industrial | 8 | 0.44% |
| HBT | Heirlum Biotechnologies | biotech | 8 | 0.44% |
| DBL | Daily Bugle | media | 7 | 0.39% |
| GTL | General Techtronics Laboratories | technology | 6 | 0.33% |
| DCL | Declan Research | biotech | 5 | 0.28% |
| NYB | New York Bulletin | media | 3 | 0.17% |

### DC — 52 constituents

| Ticker | Company | Sector | Synthetic cap ($B) | Initial weight |
|---|---|---|---:|---:|
| WYN | Wayne Enterprises | industrial | 220 | 12.11% |
| LEX | LexCorp | technology | 210 | 11.56% |
| KRD | Kord Industries | technology | 100 | 5.50% |
| QEN | Queen Industries | defense | 95 | 5.23% |
| HAL | Halo Corporation | technology | 85 | 4.68% |
| LOR | Maxwell Lord Enterprises | technology | 75 | 4.13% |
| SFT | S.T.A.G.G. Enterprises | industrial | 65 | 3.58% |
| ALV | Alva Technologies | technology | 65 | 3.58% |
| HRC | Holt Industries | technology | 55 | 3.03% |
| VEI | Veidt Enterprises | industrial | 50 | 2.75% |
| SUN | Sunderland Corporation | biotech | 48 | 2.64% |
| DAY | Dayton Industries | technology | 45 | 2.48% |
| GTH | GothCorp | industrial | 45 | 2.48% |
| FER | Ferris Aircraft | defense | 40 | 2.20% |
| SVN | Sivana Industries | technology | 40 | 2.20% |
| AMZ | AmerTek Industries | defense | 35 | 1.93% |
| STR | Starrware Industries | technology | 35 | 1.93% |
| CAL | Cale-Anderson Pharmaceuticals | biotech | 35 | 1.93% |
| RAT | Rathaway Industries | industrial | 30 | 1.65% |
| ACE | Ace Chemicals | industrial | 26 | 1.43% |
| STW | Steelworks | industrial | 25 | 1.38% |
| KNE | Kane Industries | industrial | 25 | 1.38% |
| CAT | CatCo Worldwide Media | media | 24 | 1.32% |
| KEY | Keystone Motors | industrial | 22 | 1.21% |
| DAB | Daggett Industries | biotech | 20 | 1.10% |
| GAL | Galaxy Communications | media | 20 | 1.10% |
| MOT | Mason Oil Imports | energy | 20 | 1.10% |
| SOD | Soder Cola | consumer | 20 | 1.10% |
| DRK | Drake Industries | industrial | 18 | 0.99% |
| RPL | Repli-Tech Industries | technology | 16 | 0.88% |
| UCC | Ultimate Computer Corporation | technology | 16 | 0.88% |
| MET | Metagen Inc. | biotech | 15 | 0.83% |
| UFP | Universal Food Products | consumer | 15 | 0.83% |
| DBS | Dodds-Bessing Steel | industrial | 14 | 0.77% |
| GEN | Genetech | biotech | 12 | 0.66% |
| OCR | Ocran Industries | industrial | 12 | 0.66% |
| BHA | Blackhawk Airways | industrial | 12 | 0.66% |
| ZES | Zesti Cola | consumer | 12 | 0.66% |
| THE | Themyscira Industries | industrial | 12 | 0.66% |
| VHN | Van Horn Industries | industrial | 10 | 0.55% |
| MAX | Max Rager | consumer | 10 | 0.55% |
| MON | Monarch Studios | media | 9 | 0.50% |
| DPL | Daily Planet | media | 8 | 0.44% |
| APX | Apex Broadcasting | media | 8 | 0.44% |
| BBI | Big Belly Burger | consumer | 7 | 0.39% |
| GBS | Gotham Broadcasting Company | media | 7 | 0.39% |
| SND | Sundollar | consumer | 6 | 0.33% |
| JNX | Janus Cosmetics | consumer | 5 | 0.28% |
| ZTH | Zithertech | biotech | 5 | 0.28% |
| SCS | Southern Cross Salvage Corporation | industrial | 5 | 0.28% |
| NST | Newstime Magazine | media | 4 | 0.22% |
| DST | Daily Star | media | 4 | 0.22% |

## Hosting
Make the repository public and enable GitHub Pages. For ongoing deployment, configure a Pages workflow; branch publishing may not redeploy on bot commits.

## Research
- https://marvel.fandom.com/wiki/Earth-616
- https://en.wikipedia.org/wiki/List_of_Marvel_Cinematic_Universe_teams_and_organizations
- https://en.wikipedia.org/wiki/List_of_DC_Universe_locations
- https://en.wikipedia.org/wiki/Wayne_Enterprises
- https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/

Contributions welcome, especially company-specific canon references and continuity corrections. MIT license applies to original code only; third-party intellectual property remains with its owners.
