"""Retrospective fictional replay from sourced macro observations and curated events.

Not an observed price history or a point-in-time backtest: current company composition
and revised data are applied retrospectively. No causal coefficients are estimated.
"""
import argparse
import calendar
import csv
import datetime as dt
import hashlib
import io
import json
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SERIES = {
    'DCOILWTICO': {'name': 'WTI spot price', 'source': 'https://fred.stlouisfed.org/series/DCOILWTICO', 'origin': 'U.S. Energy Information Administration', 'units': 'USD per barrel'},
    'INDPRO': {'name': 'Industrial production', 'source': 'https://fred.stlouisfed.org/series/INDPRO', 'origin': 'Board of Governors of the Federal Reserve System', 'units': 'index'},
    'RSAFS': {'name': 'Retail and food services sales', 'source': 'https://fred.stlouisfed.org/series/RSAFS', 'origin': 'U.S. Census Bureau', 'units': 'millions USD'},
    'FEDFUNDS': {'name': 'Effective federal funds rate', 'source': 'https://fred.stlouisfed.org/series/FEDFUNDS', 'origin': 'Board of Governors of the Federal Reserve System', 'units': 'percent'},
}
URL = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO,INDPRO,RSAFS,FEDFUNDS&cosd=1998-12-01'


def parse_download(raw):
    chunks = []
    if raw.startswith(b'PK'):
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            chunks = [archive.read(n).decode('utf-8-sig') for n in archive.namelist() if n.endswith('.csv')]
    else:
        chunks = [raw.decode('utf-8-sig')]
    result = {name: {} for name in SERIES}
    for chunk in chunks:
        for row in csv.DictReader(io.StringIO(chunk)):
            date = row.get('observation_date', row.get('DATE', ''))
            if not date or date < '1998-12-01':
                continue
            dt.date.fromisoformat(date)
            for series in SERIES:
                value = row.get(series, '')
                if value not in ('', '.', None):
                    value = float(value)
                    if not __import__('math').isfinite(value):
                        raise ValueError('Non-finite observation')
                    result[series][date] = value
    if any(not values for values in result.values()):
        raise ValueError('A required source series is absent; no backfill written')
    return result


def monthly(observations):
    output = {}
    for series, records in observations.items():
        groups = defaultdict(list)
        for date, value in records.items():
            groups[date[:7]].append(value)
        output[series] = {month: sum(values) / len(values) for month, values in groups.items()}
    return output


def clip(value, bound):
    return max(-bound, min(bound, value))


def replay(observations, companies, metadata, events, today, start="1999-01-01"):
    values = monthly(observations)
    # Only complete calendar months with every input are modeled. No interpolation.
    months = sorted(set.intersection(*(set(v) for v in values.values())))
    months = [m for m in months if start[:7] <= m < today[:7]]
    if not months or months[0] != start[:7]:
        raise ValueError('Source coverage does not reach requested start')
    prices = {u + ':' + c['ticker']: 100.0 for u, rows in companies.items() for c in rows if metadata[u]['mode'] == 'provisional' and metadata[u]['currency'] == 'USD'}
    def snapshot(date):
        row = {'time': date, 'prices': {k: round(v, 6) for k, v in prices.items()}}
        for u, rows in companies.items():
            if not rows or metadata[u]['mode'] != 'provisional' or metadata[u]['currency'] != 'USD':
                continue
            row[u] = round(10000 * sum(c['cap'] * prices[u + ':' + c['ticker']] / 100 for c in rows) / sum(c['cap'] for c in rows), 6)
        return row
    history = [snapshot(start)]
    steps = []
    previous = (dt.date.fromisoformat(start) - dt.timedelta(days=1)).isoformat()[:7]
    for month in months:
        expected = (dt.date.fromisoformat(previous + '-01') + dt.timedelta(days=32)).strftime('%Y-%m')
        if month != expected:
            raise ValueError('Missing calendar month; refusing to interpolate history')
        if any(previous not in values[s] for s in SERIES):
            raise ValueError('Missing previous month; refusing to bridge source gap')
        # These bounded scenario sensitivities are authored assumptions, not fitted effects.
        oil = clip((values['DCOILWTICO'][month] - values['DCOILWTICO'][previous]) / max(abs(values['DCOILWTICO'][previous]), 1), .5) * .12
        production = clip(values['INDPRO'][month] / values['INDPRO'][previous] - 1, .2) * .3
        retail = clip(values['RSAFS'][month] / values['RSAFS'][previous] - 1, .3) * .2
        rates = -clip(values['FEDFUNDS'][month] - values['FEDFUNDS'][previous], 2) * .01
        moves = {'energy': oil, 'industrial': production, 'technology': production * .5, 'consumer': retail, 'media': retail * .5, 'finance': rates}
        included = [e for e in events if e['date'][:7] == month]
        for event in included:
            for sector, move in event['scenarioMoves'].items():
                moves[sector] = moves.get(sector, 0) + move
        for u, rows in companies.items():
            for company in rows:
                key = u + ':' + company['ticker']
                if key in prices:
                    prices[key] *= 1 + clip(moves.get(company['sector'], 0), .2)
        year, number = map(int, month.split('-'))
        date = f'{month}-{calendar.monthrange(year, number)[1]:02d}'
        history.append(snapshot(date))
        steps.append({'month': month, 'inputs': {s: values[s][month] for s in SERIES}, 'scenarioSectorReturns': moves, 'eventIds': [e['id'] for e in included]})
        previous = month
    return {'schema': 1, 'kind': 'retrospective-fictional-replay', 'start': start, 'through': history[-1]['time'], 'history': history, 'steps': steps, 'events': [e for e in events if e['date'] <= history[-1]['time']], 'sources': SERIES, 'method': 'Current catalog replayed retrospectively using revised monthly macro observations plus curated event assumptions. No observed company returns, causal estimates or point-in-time predictive backtest. Unmapped sectors stay flat except curated shocks; overlapping macro and event effects can double-count the same real event.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', type=Path, help='Use an already fetched CSV or ZIP instead of the network')
    args = parser.parse_args()
    if args.download:
        raw = args.download.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read()
    observations = parse_download(raw)
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    result = replay(observations, json.loads((ROOT / 'companies.json').read_text()), json.loads((ROOT / 'market-metadata.json').read_text()), json.loads((ROOT / 'historical-events.json').read_text()), now[:10])
    result['download'] = {'url': URL, 'retrieved': now, 'sha256': hashlib.sha256(raw).hexdigest(), 'latestObservationBySeries': {s: max(v) for s, v in observations.items()}}
    directory = ROOT / 'data/history'
    directory.mkdir(parents=True, exist_ok=True)
    for series, records in observations.items():
        with (directory / (series + '.csv')).open('w', newline='') as file:
            writer = csv.writer(file); writer.writerow(['date', 'value'])
            writer.writerows(sorted(records.items()))
    from update import write_json
    write_json(ROOT / 'historical-replay.json', result)
    print('Built', len(result['steps']), 'sourced monthly steps through', result['through'], 'with', len(result['events']), 'curated events.')


if __name__ == '__main__':
    main()
