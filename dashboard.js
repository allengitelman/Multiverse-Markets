'use strict';
const $ = selector => document.querySelector(selector);
const make = (tag, text, cls) => { const node = document.createElement(tag); if (text !== undefined) node.textContent = text; if (cls) node.className = cls; return node; };
const number = value => Number(value).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const percent = value => (value >= 0 ? '+' : '') + number(value) + '%';
let companies, metadata, live = {}, replay = null, health = null;
let universe = 'MCX', mode = 'historical', range = 'ALL', selected = null;
const eligible = u => metadata[u].mode === 'provisional' && metadata[u].currency === 'USD';
const price = (u, c) => mode === 'historical' ? replay?.history.at(-1)?.prices?.[u + ':' + c.ticker] ?? 100 : live.prices?.[u + ':' + c.ticker] ?? 100;
const value = u => (companies[u] || []).reduce((sum, c) => sum + c.cap * price(u, c) / 100, 0) / (companies[u] || []).reduce((sum, c) => sum + c.cap, 0) * 10000;
async function json(path, required = true) { const response = await fetch(path, {cache: 'no-cache'}); if (!response.ok) { if (!required) return null; throw Error(path + ' is unavailable'); } return response.json(); }
function link(text, url) { const node = make('a', text); if (/^https?:\/\//.test(url || '')) { node.href = url; node.target = '_blank'; node.rel = 'noopener noreferrer'; } return node; }
function pickUniverse(u) { universe = u; selected = null; $('#sector').value = ''; $('#search').value = ''; render(); }
function points() {
  const history = mode === 'historical' ? replay?.history || [] : live.history || [];
  return history.map(row => ({time: row.time, value: selected ? row.prices?.[universe + ':' + selected.ticker] : row[universe]})).filter(row => Number.isFinite(row.value));
}
function renderChart() {
  const svg = $('#chart'); svg.replaceChildren(); $('#chart-readout').textContent = '';
  let data = points();
  const months = { '1M': 1, '6M': 6, '1Y': 12 }[range];
  if (months && data.length) { const cutoff = new Date(data.at(-1).time); cutoff.setUTCMonth(cutoff.getUTCMonth() - months); data = data.filter(p => new Date(p.time) >= cutoff); }
  if (!eligible(universe) || data.length < 2) {
    const text = document.createElementNS('http://www.w3.org/2000/svg', 'text'); text.setAttribute('x', 450); text.setAttribute('y', 145); text.setAttribute('text-anchor', 'middle'); text.setAttribute('fill', '#69736d'); text.setAttribute('font-size', 15); text.textContent = !eligible(universe) ? 'Watchlist · no modeled price series' : selected && mode === 'live' ? 'Company-level live history is not recorded' : 'Not enough observations for this range'; svg.append(text); svg.setAttribute('aria-label', text.textContent); $('#chart-dates').textContent = ''; return;
  }
  const lo = Math.min(...data.map(p => p.value)), hi = Math.max(...data.map(p => p.value));
  const start = new Date(data[0].time).getTime(), end = new Date(data.at(-1).time).getTime();
  const xy = data.map(p => [10 + (new Date(p.time).getTime() - start) / (end - start || 1) * 880, 245 - (p.value - lo) / (hi - lo || 1) * 210]);
  const color = data.at(-1).value >= data[0].value ? '#128447' : '#c44235';
  const ns = 'http://www.w3.org/2000/svg';
  const area = document.createElementNS(ns, 'path'); area.setAttribute('d', 'M ' + xy[0][0] + ' 270 L ' + xy.map(p => p.join(' ')).join(' L ') + ' L ' + xy.at(-1)[0] + ' 270 Z'); area.setAttribute('fill', color); area.setAttribute('fill-opacity', '.035'); svg.append(area);
  const path = document.createElementNS(ns, 'path'); path.setAttribute('d', 'M ' + xy.map(p => p.join(' ')).join(' L ')); path.setAttribute('fill', 'none'); path.setAttribute('stroke', color); path.setAttribute('stroke-width', 2.7); path.setAttribute('stroke-linejoin', 'round'); path.setAttribute('vector-effect', 'non-scaling-stroke'); svg.append(path);
  const baseline = document.createElementNS(ns, 'line'); baseline.setAttribute('x1', 10); baseline.setAttribute('x2', 890); baseline.setAttribute('y1', xy[0][1]); baseline.setAttribute('y2', xy[0][1]); baseline.setAttribute('stroke', '#a1ada0'); baseline.setAttribute('stroke-dasharray', '2 5'); baseline.setAttribute('stroke-opacity', '.5'); svg.prepend(baseline);
  svg.setAttribute('aria-label', `${selected ? selected.name : universe} simulated history: ${data[0].time.slice(0,10)}, ${number(data[0].value)}, to ${data.at(-1).time.slice(0,10)}, ${number(data.at(-1).value)}. ${data.length} observations.`);
  $('#chart-dates').textContent = data[0].time.slice(0,10) + ' — ' + data.at(-1).time.slice(0,10);
  svg.onpointermove = event => { const box = svg.getBoundingClientRect(); const fraction = Math.max(0, Math.min(1, (event.clientX - box.left) / box.width)); const time = start + fraction * (end - start); const point = data.reduce((a,b) => Math.abs(new Date(a.time) - time) < Math.abs(new Date(b.time) - time) ? a : b); $('#chart-readout').textContent = point.time.slice(0,10) + ' · ' + number(point.value) + (selected ? ' modeled USD' : ' pts'); };
  svg.onpointerleave = () => { $('#chart-readout').textContent = ''; };
}
function renderRows() {
  const filter = $('#sector'), old = filter.value;
  filter.replaceChildren(new Option('All sectors', ''));
  [...new Set(companies[universe].map(c => c.sector))].sort().forEach(s => filter.add(new Option(s[0].toUpperCase() + s.slice(1), s)));
  filter.value = [...filter.options].some(o => o.value === old) ? old : '';
  const q = $('#search').value.toLowerCase(); const total = companies[universe].reduce((sum,c) => sum + c.cap * price(universe,c) / 100, 0);
  const rows = companies[universe].filter(c => (!filter.value || c.sector === filter.value) && [c.name,c.ticker,c.sector].join(' ').toLowerCase().includes(q)).sort((a,b) => b.cap * price(universe,b) - a.cap * price(universe,a));
  $('#rows').replaceChildren(); $('#count').textContent = rows.length + ' of ' + companies[universe].length + ' companies'; $('#empty').hidden = !!rows.length;
  rows.forEach(c => { const tr = make('tr'), td = make('td'), button = make('button', undefined, 'company-button'); const label = make('span'); label.append(make('strong',c.ticker),make('small',c.name)); button.append(make('span',c.ticker.slice(0,2),'ticker-icon'),label); button.onclick = () => { selected = c; render(); $('#title').scrollIntoView({block:'center', behavior:'instant'}); }; button.setAttribute('aria-label', 'View ' + c.name); td.append(button); tr.append(td,make('td',c.sector)); const p = price(universe,c); tr.append(make('td',eligible(universe) ? '$' + number(p) : 'Watchlist'),make('td',eligible(universe) ? percent(p - 100) : '—',eligible(universe) ? p >= 100 ? 'up' : 'down' : 'muted'),make('td',number(c.cap * p / 100 / total * 100) + '%')); $('#rows').append(tr); });
}
function renderNews() {
  const target = $('#news'); target.replaceChildren();
  const entries = mode === 'historical' ? [...(replay?.events || [])].reverse() : [...(live.stories || [])].filter(n => n.universe === universe && (!selected || n.ticker === selected.ticker)).reverse().slice(0,12);
  $('#event-count').textContent = mode === 'historical' ? entries.length + ' curated events' : entries.length + ' recent reports';
  entries.forEach(event => { const article = make('article',undefined,'news-card'); const date = (event.date || event.time || '').slice(0,10); const dateBox = make('div',date.slice(0,7),'event-date'); const body = make('div'); body.append(make('span',mode === 'historical' ? 'REAL EVENT · MODELED EFFECT' : 'FICTIONAL REPORT','event-tag'),make('h3',event.title || event.headline));
    const detail = mode === 'historical' ? Object.entries(event.scenarioMoves).map(([sector,move]) => sector + ' ' + percent(move*100)).join(' · ') + '. ' + event.note : event.body;
    body.append(make('p',detail),link(mode === 'historical' ? 'Read source · ' + event.publisher : 'Source · ' + event.sourceTitle,event.source)); article.append(dateBox,body); target.append(article); });
  if (!entries.length) target.append(make('p','No processed reports for this view. Previous prices are preserved when a provider is unavailable.','caption'));
}
function render() {
  document.querySelectorAll('#tabs button').forEach(b => b.classList.toggle('selected',b.dataset.u === universe));
  const m = metadata[universe], current = selected ? price(universe,selected) : value(universe), change = selected ? current - 100 : (current/10000-1)*100;
  $('#market-label').textContent = universe + ' / ' + m.name + ' / ' + (eligible(universe) ? 'SIMULATED USD' : 'WATCHLIST · ' + m.currency);
  $('#title').textContent = selected ? selected.name : m.name + ' index';
  $('#value').textContent = !eligible(universe) ? 'Watchlist' : selected ? '$' + number(current) : number(current);
  $('#movement').textContent = !eligible(universe) ? 'Research catalog · not an eligible price index' : percent(change) + (mode === 'historical' ? ' · modeled since Jan 1999' : ' · since live model launch');
  $('#movement').className = 'movement ' + (!eligible(universe) ? 'muted' : change >= 0 ? 'up' : 'down'); $('#overview').hidden = !selected;
  document.querySelectorAll('[data-mode]').forEach(b => { b.classList.toggle('selected',b.dataset.mode === mode); b.setAttribute('aria-pressed',b.dataset.mode === mode); });
  document.querySelectorAll('[data-range]').forEach(b => { b.classList.toggle('selected',b.dataset.range === range); b.setAttribute('aria-pressed',b.dataset.range === range); });
  $('#universes').replaceChildren();
  Object.keys(companies).filter(u => metadata[u]).forEach(u => { const b = make('button',undefined,'universe-row' + (u === universe ? ' selected' : '')); const label = make('span'); label.append(make('strong',u),make('small',metadata[u].name)); const quote = make('span',eligible(u) ? number(value(u)) : metadata[u].currency,'universe-quote'); quote.append(make('span',eligible(u) ? percent((value(u)/10000-1)*100) : 'Watchlist',eligible(u) && value(u) < 10000 ? 'down' : 'up')); b.append(label,quote); b.onclick = () => pickUniverse(u); $('#universes').append(b); });
  const status = $('#status'); status.className = 'data-status' + (health?.status === 'error' || health?.status === 'degraded' ? ' error' : '');
  const last = health?.lastSuccess || live.updated;
  status.textContent = (health?.status === 'error' ? 'News refresh failed: ' + health.message + '. ' : health?.status === 'degraded' ? 'Limited coverage: official RSS feeds; broad news search is not used in this hosted view. ' : health?.status === 'ok' ? 'News refresh succeeded. ' : 'News provider status has not been verified. ') + (last ? 'Last successful refresh: ' + last.slice(0,16).replace('T',' ') + ' UTC. ' : 'No successful live refresh recorded. ') + (mode === 'historical' && replay ? 'Replay data through ' + replay.through + '.' : 'News checks run every three hours.');
  $('#coverage').textContent = replay ? 'Historical coverage: ' + replay.start + ' to ' + replay.through + ', ' + replay.steps.length + ' monthly steps; retrieved ' + replay.download.retrieved.slice(0,10) + '. FRED source snapshots include EIA, Federal Reserve and Census data. Seven curated events are not an exhaustive news archive.' : 'Historical data is unavailable.';
  renderChart(); renderRows(); renderNews();
}
(async () => {
  const [catalog,definitions,liveData,history] = await Promise.all([json('companies.json'),json('market-metadata.json'),json('live-data.json',false),json('historical-replay.json',false)]);
  companies=catalog; metadata=definitions; live=liveData?.state||{};health=liveData?.status||null;replay=history;
  live ||= {}; if (!replay) mode = 'live';
  Object.keys(companies).filter(u => metadata[u]).forEach(u => { const b = make('button',u); b.dataset.u = u; b.onclick = () => pickUniverse(u); $('#tabs').append(b); });
  document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => { if (b.dataset.mode === 'historical' && !replay) { $('#status').textContent = 'Historical replay data is unavailable.'; return; } mode = b.dataset.mode; range = 'ALL'; render(); });
  document.querySelectorAll('[data-range]').forEach(b => b.onclick = () => { range = b.dataset.range; render(); });
  $('#overview').onclick = () => { selected = null; render(); }; $('#search').oninput = renderRows; $('#sector').onchange = renderRows;
  render();
})().catch(error => { $('#status').className = 'data-status error'; $('#status').textContent = 'Could not load the dashboard: ' + error.message; $('#movement').textContent = 'Data unavailable. Reload to retry.'; });
