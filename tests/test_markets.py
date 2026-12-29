import copy
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch
import backfill
import update

CATALOG = {'MCX': [{'ticker':'OIL','sector':'energy','cap':100,'name':'Test Energy','business':'oil'}], 'GAL': [{'ticker':'OIL','sector':'energy','cap':100,'name':'Galactic Energy','business':'fuel'}]}
META = {'MCX': {'mode':'provisional','currency':'USD'}, 'GAL': {'mode':'watchlist','currency':'GCU'}}

class NewsTests(unittest.TestCase):
    def test_rate_limit_retries_then_succeeds(self):
        error = urllib.error.HTTPError('https://provider',429,'limited',{'Retry-After':'15'},None)
        with patch('urllib.request.urlopen',side_effect=[error,io.BytesIO(b'{"articles": []}')]) as opener:
            waits=[]
            self.assertEqual(update.fetch_json('https://provider',opener,waits.append),{'articles':[]})
            self.assertEqual(waits,[15]); self.assertEqual(opener.call_count,2)

    def test_official_feed_fallback_parses_sources(self):
        payload = b'<rss><channel><item><title>Oil prices rise</title><link>https://www.eia.gov/news</link><pubDate>today</pubDate></item></channel></rss>'
        articles, sources = update.fetch_official_feeds(lambda *a,**k:io.BytesIO(payload))
        self.assertEqual(len(articles),2)
        self.assertEqual(len(sources),2)
        self.assertTrue(all(a['url'].startswith('https://') for a in articles))

    def test_non_retryable_denial_is_not_repeated(self):
        error=urllib.error.HTTPError('https://provider',403,'denied',{},None)
        with patch('urllib.request.urlopen',side_effect=error) as opener:
            with self.assertRaises(urllib.error.HTTPError): update.fetch_json('https://provider',opener,lambda _:None)
            self.assertEqual(opener.call_count,1)

    def test_deduplication_and_watchlist_exclusion(self):
        original={'prices':{},'seen':[],'stories':[],'history':[]}
        article={'title':'Oil prices surge on supply pressure','url':'https://example.com/event'}
        result=update.apply_articles(original,[article,article],CATALOG,META,'2026-12-29')
        self.assertEqual(original['prices'],{})
        self.assertEqual(len(result['stories']),1)
        self.assertNotIn('GAL:OIL',result['prices'])
        repeated=update.apply_articles(result,[article],CATALOG,META,'2026-12-30')
        self.assertEqual(repeated['prices'],result['prices'])
        self.assertEqual(len(repeated['stories']),1)

    def test_failed_fetch_preserves_market_file_and_records_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); market=root/'market-v3.json'; market.write_text('{"updated":"old","prices":{"X":101}}')
            before=market.read_bytes()
            with patch.object(update,'ROOT',root),patch.object(update,'fetch_json',side_effect=urllib.error.HTTPError('https://provider',429,'limited',{},None)),patch.object(update,'fetch_official_feeds',side_effect=ValueError('feeds unavailable')):
                self.assertEqual(update.main(),1)
            self.assertEqual(market.read_bytes(),before)
            status=json.loads((root/'update-status.json').read_text())
            self.assertEqual(status['status'],'error');self.assertEqual(status['lastSuccess'],'old')

class ReplayTests(unittest.TestCase):
    def observations(self):
        return {series:{'2019-12-01':100,'2020-01-01':110,'2020-02-01':120} for series in backfill.SERIES}

    def test_replay_is_repeatable_and_does_not_touch_watchlists(self):
        observations=self.observations();original=copy.deepcopy(observations)
        event={'id':'test-event','date':'2020-01-10','scenarioMoves':{'energy':-.03}}
        first=backfill.replay(observations,CATALOG,META,[event],'2020-02-15',start='2020-01-01')
        self.assertEqual(first,backfill.replay(observations,CATALOG,META,[event],'2020-02-15',start='2020-01-01'))
        self.assertEqual(observations,original)
        self.assertEqual(first['through'],'2020-01-31')
        self.assertEqual(first['steps'][0]['eventIds'],['test-event'])
        self.assertNotIn('GAL:OIL',first['history'][-1]['prices'])
        self.assertAlmostEqual(first['history'][-1]['prices']['MCX:OIL'],98.2)

    def test_missing_baseline_refuses_to_fabricate_history(self):
        observations=self.observations()
        del observations['INDPRO']['2019-12-01']
        with self.assertRaises(ValueError):backfill.replay(observations,CATALOG,META,[],'2020-02-15',start='2020-01-01')

    def test_parser_rejects_missing_series(self):
        with self.assertRaises(ValueError):backfill.parse_download(b'observation_date,DCOILWTICO\n2020-01-01,50\n')

    def test_download_coverage_and_chronology(self):
        root=Path(__file__).resolve().parents[1]
        replay=json.loads((root/'historical-replay.json').read_text())
        times=[p['time'] for p in replay['history']]
        self.assertEqual(times,sorted(set(times)))
        self.assertEqual(times[0],'1999-01-01')
        self.assertEqual(len(replay['steps']),335)
        self.assertTrue(all(p['MCX']>0 for p in replay['history']))
        self.assertEqual(len(replay['events']),7)
        self.assertTrue(all(e['source'].startswith('https://') for e in replay['events']))

if __name__=='__main__': unittest.main()
