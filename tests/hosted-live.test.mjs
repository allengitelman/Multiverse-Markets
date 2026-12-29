import test from 'node:test';
import assert from 'node:assert/strict';
import {parseFeed,applyArticles,liveSnapshot} from '../hosted-live.mjs';
const companies={MCX:[{ticker:'OIL',sector:'energy',cap:100,name:'Energy',business:'oil'}],GAL:[{ticker:'GAS',sector:'energy',cap:100,name:'Space',business:'fuel'}]};
const metadata={MCX:{mode:'provisional',currency:'USD'},GAL:{mode:'watchlist',currency:'GCU'}};
const seed={state:{prices:{},seen:[],stories:[],history:[],updated:'2026-01-01'},status:{attempted:'2026-01-01'}};
const xml='<rss><channel><item><title><![CDATA[Oil prices rise &amp; demand grows]]></title><link>https://www.eia.gov/report</link></item></channel></rss>';
function bucket(){let stored=null;return {get:async()=>stored?{etag:'one',json:async()=>structuredClone(stored)}:null,put:async(key,body)=>{stored=JSON.parse(body);return {etag:'one'};}};}
test('RSS preserves source links and decodes titles',()=>{assert.equal(parseFeed(xml)[0].title,'Oil prices rise & demand grows');assert.equal(parseFeed(xml)[0].url,'https://www.eia.gov/report');});
test('Hosted repricing is idempotent and excludes galactic watchlists',async()=>{const a=parseFeed(xml);const first=await applyArticles(seed.state,a,companies,metadata,'2026-12-29');const second=await applyArticles(first,a,companies,metadata,'2026-12-30');assert.equal(first.stories.length,1);assert.equal(second.stories.length,1);assert.deepEqual(first.prices,second.prices);assert.equal(first.prices['GAL:GAS'],undefined);assert.deepEqual(seed.state.prices,{});});
test('Hosted snapshot persists and throttles repeated public reads',async()=>{const env={BUCKET:bucket()};let calls=0;const fetcher=async()=>{calls++;return new Response(xml);};const first=await liveSnapshot(env,seed,companies,metadata,fetcher);assert.equal(first.status.status,'degraded');assert.equal(calls,2);const second=await liveSnapshot(env,seed,companies,metadata,fetcher);assert.equal(calls,2);assert.deepEqual(second,first);});
test('Feed outage preserves prices and records an error',async()=>{const env={BUCKET:bucket()};const result=await liveSnapshot(env,seed,companies,metadata,async()=>{throw Error('offline');});assert.deepEqual(result.state,seed.state);assert.equal(result.status.status,'error');});
