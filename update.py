"""Keyless market-news simulation. All outputs are fictional."""
import json, math, re, hashlib, datetime, urllib.request, urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
companies=json.loads((ROOT/'companies.json').read_text())
path=ROOT/'market-v3.json'
metadata=json.loads((ROOT/'market-metadata.json').read_text())
now=datetime.datetime.now(datetime.timezone.utc)
state=json.loads(path.read_text()) if path.exists() else {'prices':{},'seen':[],'stories':[],'history':[]}
rules=[
('finance',r'bank|insurance|interest rate|credit|lending',r'profit|growth|rally|investment',r'loss|default|failure|crisis|decline'),
('energy',r'oil|crude|natural gas|opec',r'surge|rise|jump|gain|rally|cut production',r'fall|drop|slump|plunge|decline'),
('technology',r'chip|semiconductor|artificial intelligence|quantum|robotic',r'growth|breakthrough|investment|surge|rise|rally|boom',r'ban|shortage|fall|slump|layoff|decline'),
('defense',r'defense|military|aerospace',r'contract|spending increase|investment|expansion|growth',r'cuts|cancel|delay|shortage'),
('biotech',r'biotech|pharmaceutical|drug|clinical trial',r'approval|breakthrough|success|investment',r'failure|rejection|recall|halt'),
('industrial',r'manufacturing|construction|infrastructure|tariff',r'growth|investment|expansion|stimulus',r'contraction|shortage|recession|tariff increase'),
('consumer',r'retail|consumer|restaurant|inflation',r'growth|spending rises|inflation falls',r'weak|slump|inflation rises|decline'),
('media',r'advertising|media|streaming',r'growth|surge|investment',r'cuts|decline|slump')]
query='(oil OR semiconductor OR defense OR biotech OR manufacturing OR retail OR advertising OR banking OR insurance) sourcelang:english'
url='https://api.gdeltproject.org/api/v2/doc/doc?'+urllib.parse.urlencode({'query':query,'mode':'ArtList','format':'json','maxrecords':75,'timespan':'24h','sort':'DateDesc'})
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MultiverseMarkets/1.0'}),timeout=60) as response:
    articles=json.load(response).get('articles',[])
seen=set(state['seen'])
for article in reversed(articles):
    title=article.get('title','')
    source=article.get('url','')
    if not source.startswith(('https://','http://')): continue
    key=hashlib.sha256(re.sub(r'[^a-z0-9]+',' ',title.lower()).strip().encode()).hexdigest()
    if key in seen: continue
    seen.add(key)
    for sector,topic,positive,negative in rules:
        if not re.search(topic,title,re.I): continue
        pos=bool(re.search(positive,title,re.I)); neg=bool(re.search(negative,title,re.I))
        if pos==neg: continue
        for universe,rows in companies.items():
            if metadata[universe]['currency']!='USD' or metadata[universe]['mode']!='provisional': continue
            for c in rows:
                if c['sector']!=sector: continue
                ticker=universe+':'+c['ticker']
                jitter=int(hashlib.sha256((key+ticker).encode()).hexdigest()[:4],16)/65535
                change=(.002+.008*jitter)*(1 if pos else -1)
                old=state['prices'].get(ticker,100)
                state['prices'][ticker]=round(old*(1+change),6)
                state['stories'].append({'universe':universe,'ticker':c['ticker'],'company':c['name'],'headline':c['name']+(' gains on sector optimism' if pos else ' slips on sector pressure'),'body':'In this fictional market scenario, investors reassess '+c['business']+' exposure following real-world '+sector+' news. The simulated repricing is a model estimate, not a canonical event.','change':change,'source':source,'sourceTitle':title,'time':now.isoformat()})
state['seen']=sorted(seen)
state['stories']=state['stories'][-500:]
snapshot={'time':now.isoformat()}
for u,rows in companies.items():
    if metadata[u]['mode']!='provisional': continue
    snapshot[u]=10000*sum(c['cap']*state['prices'].get(u+':'+c['ticker'],100)/100 for c in rows)/sum(c['cap'] for c in rows)
state['history'].append(snapshot)
state['history']=state['history'][-1000:]
state['updated']=now.isoformat()
path.write_text(json.dumps(state,indent=2))
