// Public, fixed-source reader. Visitors cannot supply data or arbitrary write targets.
// R2 stores one JSON snapshot; no database or user accounts are used.
const FEEDS=['https://www.eia.gov/rss/todayinenergy.xml','https://www.federalreserve.gov/feeds/press_all.xml'];
const RULES=[
['finance',/bank|insurance|interest rate|credit|lending/i,/profit|growth|rally|investment/i,/loss|default|failure|crisis|decline/i],
['energy',/oil|crude|natural gas|opec/i,/surge|rise|jump|gain|rally|cut production/i,/fall|drop|slump|plunge|decline/i],
['technology',/chip|semiconductor|artificial intelligence|quantum|robotic/i,/growth|breakthrough|investment|surge|rise|rally|boom/i,/ban|shortage|fall|slump|layoff|decline/i],
['defense',/defense|military|aerospace/i,/contract|spending increase|investment|expansion|growth/i,/cuts|cancel|delay|shortage/i],
['biotech',/biotech|pharmaceutical|drug|clinical trial/i,/approval|breakthrough|success|investment/i,/failure|rejection|recall|halt/i],
['industrial',/manufacturing|construction|infrastructure|tariff/i,/growth|investment|expansion|stimulus/i,/contraction|shortage|recession|tariff increase/i],
['consumer',/retail|consumer|restaurant|inflation/i,/growth|spending rises|inflation falls/i,/weak|slump|inflation rises|decline/i],
['media',/advertising|media|streaming/i,/growth|surge|investment/i,/cuts|decline|slump/i]];
function decode(value){return value.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g,'$1').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;|&apos;/g,"'").replace(/&#(\d+);/g,(_,n)=>String.fromCodePoint(+n));}
function field(xml,name){return decode((xml.match(new RegExp('<'+name+'(?:\\s[^>]*)?>([\\s\\S]*?)<\\/'+name+'>','i'))||[])[1]||'').trim();}
export function parseFeed(xml){return [...xml.matchAll(/<item(?:\s[^>]*)?>([\s\S]*?)<\/item>/gi)].slice(0,75).map(match=>({title:field(match[1],'title'),url:field(match[1],'link'),seendate:field(match[1],'pubDate')})).filter(a=>a.title&&/^https?:\/\//.test(a.url));}
async function hash(value){const result=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(value));return [...new Uint8Array(result)].map(b=>b.toString(16).padStart(2,'0')).join('');}
export async function applyArticles(original,articles,companies,metadata,now){
const state=structuredClone(original),seen=new Set(state.seen||[]);state.prices||={};state.stories||=[];
for(const article of [...articles].reverse()){
 const normalized=article.title.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();if(!normalized)continue;const key=await hash(normalized);if(seen.has(key))continue;seen.add(key);
 for(const [sector,topic,positive,negative] of RULES){if(!topic.test(article.title))continue;const pos=positive.test(article.title),neg=negative.test(article.title);if(pos===neg)continue;
 for(const [u,rows] of Object.entries(companies)){if(metadata[u].mode!=='provisional'||metadata[u].currency!=='USD')continue;
 for(const c of rows){if(c.sector!==sector)continue;const ticker=u+':'+c.ticker;const jitter=parseInt((await hash(key+ticker)).slice(0,4),16)/65535;const change=(.002+.008*jitter)*(pos?1:-1);state.prices[ticker]=Math.round((state.prices[ticker]??100)*(1+change)*1e6)/1e6;
 state.stories.push({universe:u,ticker:c.ticker,company:c.name,headline:c.name+(pos?' · modeled sector lift':' · modeled sector pressure'),body:'Rule-based fictional repricing from an official public feed. Assumed scenario effect; not an observed return or a measured causal relationship.',change,source:article.url,sourceTitle:article.title,time:now,sourceSeen:article.seendate,kind:'official-feed-simulation'});
 }}}
}
state.seen=[...seen].sort();state.stories=state.stories.slice(-500);const point={time:now};for(const [u,rows] of Object.entries(companies)){if(metadata[u].mode!=='provisional'||metadata[u].currency!=='USD'||!rows.length)continue;point[u]=10000*rows.reduce((sum,c)=>sum+c.cap*(state.prices[u+':'+c.ticker]??100)/100,0)/rows.reduce((sum,c)=>sum+c.cap,0);}state.history=[...(state.history||[]),point].slice(-1000);state.updated=now;return state;
}
export async function collect(fetcher=fetch){const result=await Promise.allSettled(FEEDS.map(async url=>{const r=await fetcher(url,{headers:{'User-Agent':'MultiverseMarkets/2.0'},signal:AbortSignal.timeout(18000)});if(!r.ok)throw Error('Feed unavailable');const text=await r.text();if(text.length>3000000)throw Error('Feed too large');const articles=parseFeed(text);if(!articles.length)throw Error('No feed items');return {url,articles};}));const feeds=result.filter(r=>r.status==='fulfilled').map(r=>r.value);if(!feeds.length)throw Error('Official news feeds unavailable');return {articles:feeds.flatMap(f=>f.articles),sources:feeds.map(f=>f.url)};}
let pending;
export async function liveSnapshot(env,seed,companies,metadata,fetcher=fetch){
 if(!env.BUCKET)return {...seed,status:{...seed.status,status:'error',message:'Persistent news storage is unavailable; showing bundled snapshot'}};
 if(pending)return pending;
 pending=(async()=>{const object=await env.BUCKET.get('live-snapshot-v1.json');const base=object?await object.json():structuredClone(seed);const last=Date.parse(base.status?.attempted||'');
 if(object&&Number.isFinite(last)&&Date.now()-last<3*60*60*1000)return base;
 const now=new Date().toISOString();let next;
 try{const {articles,sources}=await collect(fetcher);const state=await applyArticles(base.state,articles,companies,metadata,now);next={state,status:{status:'degraded',attempted:now,lastSuccess:now,articlesFetched:articles.length,provider:'Official RSS',sources,message:'Official EIA/Federal Reserve feed coverage; broader GDELT search remains rate-limited'}};}
 catch{next={state:base.state,status:{status:'error',attempted:now,lastSuccess:base.state.updated,message:'Official news feeds unavailable; previous prices preserved',provider:'Official RSS'}};}
 const written=await env.BUCKET.put('live-snapshot-v1.json',JSON.stringify(next),{httpMetadata:{contentType:'application/json'},onlyIf:object?{etagMatches:object.etag}:{etagDoesNotMatch:'*'}});
 if(written===null){const winner=await env.BUCKET.get('live-snapshot-v1.json');return winner?winner.json():base;}return next;
 })();try{return await pending;}finally{pending=undefined;}
}
