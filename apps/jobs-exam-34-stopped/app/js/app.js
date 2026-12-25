import * as r from './rules.js';
import { scene, travel } from './scene.js';
import { leaf, wayBack } from './leaf.js';

const $ = (q, e = document) => e.querySelector(q), home = $('#home'), all = $('#all'), page = $('#job');
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const asked = new URLSearchParams(location.search); // ?day=2026-12-29&hour=9 shows another morning, for trying
const calm = matchMedia('(prefers-reduced-motion: reduce)'), dark = matchMedia('(prefers-color-scheme: dark)');
const clock = () => { const t = r.local(); return { date: asked.get('day') || t.date, hour: Number(asked.get('hour') || t.hour) }; };
const night = () => { const { date, hour } = clock(), [up, down] = r.sun(date); return hour < up || hour > down || dark.matches; };
const file = async (f) => (await fetch(`data/${f}.json`, { cache: 'no-cache' })).json();
const town = (j) => ({ Malmö: 'malmoe', Lübeck: 'luebeck' })[j.city] || j.city.toLowerCase();
const GROUPS = [['talks', 'Talking to you'], ['worth', 'Worth it'], ['sent', 'Sent, waiting'], ['perhaps', 'Perhaps'], ['leave', 'Better left'], ['over', 'Over']];

let jobs = [], who, rates, spots, things, ground = {}, stamp = '';
async function load() {
  const [data, words, places] = await Promise.all([file('jobs'), file('words'), file('places')]);
  const now = JSON.stringify([data, words, places]);
  if (now === stamp) return false;
  stamp = now; who = data.who; rates = data.exchange_to_eur; jobs = r.join(data, words, places);
  return true;
}
const group = (j) => r.groupOf(j, j.words, clock().date);
const label = (step) => (step.talk ? `talk ${r.when(step.talk, clock().date)}` : step.at ? `today at ${step.at.replace(/:00$/, '')}` : r.by(step.last, clock().date));

// ---------- the beach: what to do today
let H, finds = [], said;
const SLOTS = ['first', 'second', 'third'];
let ring = {}, went = false; // where each ring lies; whether this touch has done its work already
async function showHome() {
  if (!H) {
    H = await scene($('.picture', home), 'img/home', { night });
    H.el.addEventListener('view', () => { if (now === 'home') showHome(); });
    H.el.addEventListener('click', (e) => { // the field of small trees is all 34 too
      const [x, y] = H.at(e), desk = H.view.startsWith('desk');
      if (e.target.closest('.piece, .added') || e.defaultPrevented || went) return void (went = false);
      const s = SLOTS.find((q) => H.state(q) && Math.hypot(x - ring[q][0], y - ring[q][1]) < ring[q][2] * (desk ? 1.3 : 1)); // the whole ring is the job, its middle too
      if (s) open(r.todays(jobs, clock().date, clock().hour)[SLOTS.indexOf(s)].job, H.middle(s)); else if (desk ? x > 780 && y < 440 : y > 130 && y < 400) go('#/all');
    });
  }
  const { date, hour } = clock(), today = r.todays(jobs, date, hour);
  home.className = night() ? 'after-dark' : '';
  H.words('line', r.lineOf(today, date));
  SLOTS.forEach((s, i) => {
    const w = `${s}-day`, d = H.view.startsWith('desk') ? 'desk' : 'phone', [wx, wy, ww] = H.place_of(w)[d]; ring[s] = [wx + ww / 2, wy - (i ? 12 : 10), i ? 62 : 118];
    const it = today[i];
    H.set(s, it ? 'there' : null);
    const t = it ? it.job.words.town : null, long = i === 0 && t && t.length > 8;
    H.words(`${s}-town`, long ? null : t); if (i === 0) H.words('first-town-long', long ? t : null); H.words(`${s}-day`, it ? label(it.step) : null);
    H.tap(s, it ? () => open(it.job, H.middle(s)) : null);
    if (it) name(s, `${it.job.words.town}, ${label(it.step)}: ${it.step.do}`);
  });
  const it = today[0], w = it && r.wishes(it.job, it.job.words, rates);
  for (const [piece, wish] of [['water', 'water'], ['home', 'home'], ['money', 'money'], ['ticket', 'train']]) H.set(piece, w && w[wish] === 'yes' ? 'yes' : null);
  const d = it && r.homeDays(it.job), says = { water: 'Water is the work itself.', home: d === 1 ? 'One day a week at home.' : `${r.count(d || 0)} days a week at home.`, money: w && r.payWords(it.job, rates)?.against, ticket: `${w && it.job.words.town} has a station.` };
  finds.forEach((f) => f()); finds = [];
  for (const piece of Object.keys(says)) { // the finds in the crown are the reasons: a touch says which
    H.tap(piece, H.state(piece) ? () => { H.words('line', says[piece]); clearTimeout(said); said = setTimeout(() => H.words('line', r.lineOf(today, date)), 4200); } : null);
    if (H.state(piece)) name(piece, says[piece]);
  }
  const next = H.view.startsWith('desk') ? r.ahead(jobs, date, hour, 4) : [];
  if (next.length) { const e = document.createElement('div'); e.className = 'ahead'; e.innerHTML = `<h2>After that</h2><ul class="labels">${next.map((q) => `<li><a href="#/job/${q.job.id}"><b>${q.from === date ? (q.step.last ? `Now, ${r.by(q.step.last, date)}` : 'Now') : r.day(q.from)}</b> ${esc(q.step.do)}</a></li>`).join('')}</ul>`; finds.push(H.add(e, 1240, 575)); }
  H.set('sheet', it ? kind(it) : null); H.words('task', it ? it.step.do : null);
  H.tap('sheet', it ? () => open(it.job, H.middle('sheet')) : null);
  if (it) name('sheet', it.step.do);
  H.tap('all', () => go('#/all')); name('all', 'All 34 jobs, and which are worth it');
  H.tap('gull', flies); name('gull', 'a gull');
  $('nav', home).innerHTML = `<p>${esc(r.lineOf(today, date))}</p><ol>${today.map((x) => `<li><a href="#/job/${x.job.id}">${esc(x.job.company)}, ${esc(x.job.words.town)}, ${label(x.step)}: ${esc(x.step.do)}</a></li>`).join('')}</ol><a href="#/all">All 34 jobs</a>`;
}
const name = (piece, says) => $(`.piece[data-name="${piece}"]`, H.el)?.setAttribute('aria-label', says);
const kind = ({ job, step }) => step.at || (job.state === 'interview' && /[Tt]alk/.test(step.do)) ? 'talk' : /sketch|schoolyard/.test(step.do) ? 'sketch' : /forms/.test(step.do) ? 'form' : 'letter';
let up = false;
async function flies() { // it goes once round over the water and comes back to its place
  if (up || calm.matches) return; up = true;
  const [x, y] = H.middle('gull'), t0 = performance.now(), wide = H.view.startsWith('desk') ? 330 : 150;
  const turn = (t) => { const p = Math.min(1, (t - t0) / 3600), a = p * p * (3 - 2 * p) * Math.PI * 2; H.place('gull', x - wide * (1 - Math.cos(a)) / 2 * 1.1, y - Math.sin(a) * wide * .55, { turn: -a * 180 / Math.PI, size: 1 + .25 * Math.sin(a / 2), over: 60 }); if (p < 1) requestAnimationFrame(turn); else { H.place('gull'); up = false; } };
  requestAnimationFrame(turn);
}

// ---------- all 34 round the sea
let A, put = [], chosen = null;
async function showAll() {
  const { date } = clock(), list = r.ranked(jobs, rates, date), n = (g) => list.filter((j) => group(j) === g).length;
  const row = (j) => `<li><a href="#/job/${j.id}" data-id="${j.id}"><img src="img/small/${group(j)}${night() ? '-night' : ''}.webp" alt="" width="60" height="60"><span><b>${esc(j.company)}</b> ${j.company.includes(j.words.town) ? '' : `<i>${esc(j.words.town)}</i>`}<em>${esc(j.words.said)}</em><small>${brief(j)}</small></span></a></li>`;
  if (!A) {
    all.innerHTML = '<div class="picture"></div><div class="list"></div>';
    spots ||= await (await fetch('img/all/spots.json')).json();
    A = await scene($('.picture', all), 'img/all', { night });
    A.el.addEventListener('view', () => crowns());
    A.el.addEventListener('click', touched);
    A.el.addEventListener('wheel', (e) => { if (A.view.startsWith('desk')) $('.list', all).scrollBy(0, e.deltaY); }, { passive: true });
  }
  all.className = night() ? 'night' : '';
  const worth = n('worth') ? `${r.count(n('worth'))} ${n('worth') === 1 ? 'is' : 'are'} worth it` : `All ${jobs.length} so far`;
  A.words('title', worth);
  $('.list', all).innerHTML = `<h1 class="said">${worth}</h1><nav aria-label="Groups">${GROUPS.filter(([g]) => n(g)).map(([g, t]) => `<a href="#${g}" data-go="${g}"><img src="img/small/${g}${night() ? '-night' : ''}.webp" alt="" width="44" height="44"><u>${t}</u></a>`).join('')}</nav><p>${lead(list, n)}</p><a class="back" href="#/">Back to today</a>${after()}`
    + GROUPS.filter(([g]) => n(g)).map(([g, t]) => `<section id="g-${g}"><h2>${t} <span>${n(g)}</span></h2><ul>${list.filter((j) => group(j) === g).map(row).join('')}</ul></section>`).join('') + '<p class="credit">Drawn after map data © OpenStreetMap contributors, OpenMapTiles and Mapzen terrain tiles.</p>';
  $('.list nav', all).onclick = (e) => { const a = e.target.closest('[data-go]'); if (a) { e.preventDefault(); $(`#g-${a.dataset.go}`).scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); } };
  wayBack($('.back', all));
  crowns();
}
const after = () => { const { date, hour } = clock(), a = r.ahead(jobs, date, hour, 4); return a.length ? `<section class="then"><h2>After today</h2><ul>${a.map((q) => `<li><a href="#/job/${q.job.id}"><b>${q.from === date ? (q.step.last ? `Now, ${r.by(q.step.last, date)}` : 'Now') : r.day(q.from)}</b> ${esc(q.step.do)}</a></li>`).join('')}</ul></section>` : ''; };
const brief = (j) => { const p = r.pay(j, rates), h = r.homeDays(j), g = group(j); return `${p ? `${r.euro(p.from)} to ${r.euro(p.to)} euros` : 'No pay named'}, ${j.work === 'site' ? 'on site' : h ? `${h} day${h > 1 ? 's' : ''} at home` : 'in the office'}${g === 'over' || !j.deadline ? '' : `, until ${r.day(j.deadline)}`}`; };
const lead = (list, n) => {
  const top = list.filter((j) => group(j) === 'worth' && r.met(r.wishes(j, j.words, rates)) === 4).map((j) => `${j.company} in ${j.words.town}`);
  return `${top.length ? `${top.join(' and ')} ${top.length > 1 ? 'come' : 'comes'} first: all four of your wishes. ` : ''}${n('talks') ? `${r.count(n('talks'))} ${n('talks') > 1 ? 'are' : 'is'} already talking to you.` : ''}`;
};
function crowns() {
  put.forEach((p) => p.gone()); put = []; chosen = null;  A.set('chosen', null); A.words('who', null); A.words('line', 'Touch one to see who it is.');
  const at = spots[A.view.split('-')[0]];
  const desk = A.view.startsWith('desk');
  const taken = desk ? [[280, 240, 500, 420]] : [[54, 440, 214, 585]], rings = jobs.filter((j) => at[j.id]).map((j) => at[j.id]), free = (q) => q[0] > 6 && q[2] < (desk ? 1090 : 386) && !taken.some((t) => q[0] < t[2] + 3 && q[2] > t[0] - 3 && q[1] < t[3] + 2 && q[3] > t[1] - 2) && !rings.some(([x, y]) => x > q[0] - 17 && x < q[2] + 17 && y > q[1] - 17 && y < q[3] + 17);
  const first = (j) => ['talks', 'worth', 'sent', 'perhaps'].indexOf(group(j)), named = new Set();
  for (const j of jobs.filter((q) => at[q.id] && first(q) >= 0 && (desk || first(q) < 2)).sort((a, b) => first(a) - first(b))) {
    if (named.has(j.city)) continue;
    const [x, y, side] = at[j.id], e = document.createElement('p'); e.textContent = j.words.town; e.className = 'name'; const off = A.add(e, x, y), W = e.offsetWidth / A.k, T = e.offsetHeight / A.k; // whose name can stand beside it, does
    const box = { l: [x - 23 - W, y - T / 2, x - 23, y + T / 2], r: [x + 23, y - T / 2, x + 23 + W, y + T / 2], t: [x - W / 2, y - 21 - T, x + W / 2, y - 21], b: [x - W / 2, y + 21, x + W / 2, y + 21 + T] };
    const to = [side, 'l', 'r', 't', 'b'].find((q) => free(box[q]) && sea(box[q]).even); if (!to) { off(); continue; }
    e.classList.add(to); if (sea(box[to]).dark) e.classList.add('sea'); taken.push(box[to]); named.add(j.city); put.push({ gone: off });
  }
  for (const j of jobs) if (at[j.id]) put.push(A.copy('crown', group(j), at[j.id][0], at[j.id][1], { over: 5 }));
}
let small;
function sea([a, b, c, d]) { // is the picture dark there: then the name is light
  const i = $('.world>picture:not(.wing)>img', all), v = A.view;
  if (small?.v !== v) { const t = Object.assign(document.createElement('canvas'), { width: 200, height: 200 }).getContext('2d', { willReadFrequently: true }); if (!i?.complete) return { dark: false, even: true }; t.drawImage(i, 0, 0, 200, 200); small = { t, v }; }
  const [W, H] = v.startsWith('desk') ? [1440, 900] : [390, 844], q = small.t.getImageData((a / W) * 200, (b / H) * 200, Math.max(1, ((c - a) / W) * 200), Math.max(1, ((d - b) / H) * 200)).data;
  let sum = 0; for (let n = 0; n < q.length; n += 4) sum += q[n] * .3 + q[n + 1] * .59 + q[n + 2] * .11;
  const mean = sum / (q.length / 4); let off = 0; for (let n = 0; n < q.length; n += 4) off += (q[n] * .3 + q[n + 1] * .59 + q[n + 2] * .11 - mean) ** 2;
  return { dark: mean < 138, even: Math.sqrt(off / (q.length / 4)) < 24 };
}
function touched(e) {
  if (e.target.closest('a')) return;
  const at = spots[A.view.split('-')[0]], [x, y] = A.at(e);
  const [d, j] = jobs.filter((q) => at[q.id]).map((q) => [Math.hypot(at[q.id][0] - x, at[q.id][1] - y), q]).sort((a, b) => a[0] - b[0])[0];
  if (d > 34) return;
  if (chosen === j) return open(j, at[j.id], A);
  chosen = j;
  A.set('chosen', 'on'); A.place('chosen', ...at[j.id], { over: 4 });
  const a = document.createElement('a'); a.href = `#/job/${j.id}`; a.innerHTML = `<b>${esc(j.company)}${j.company.includes(j.words.town) ? '' : `, ${esc(j.words.town)}`}</b><br>${esc(j.words.said)}`;
  A.words('who', a); A.words('line', 'Touch it once more to open it.');
  const li = $(`.list a[data-id="${j.id}"]`, all); if (innerWidth > innerHeight * 1.1) li?.scrollIntoView({ block: 'center', behavior: calm.matches ? 'auto' : 'smooth' });
  all.querySelectorAll('.list a.lit').forEach((q) => q.classList.remove('lit')); li?.classList.add('lit');
}

// ---------- one job
const WISH = { water: { yes: 'Water is the work', town: 'Water in the town, not in the ad', no: 'No water in the ad', ask: 'The ad does not say water' }, home: { yes: 'A day at home', no: 'No day at home' }, money: { yes: 'More than now', part: 'More only further up', no: 'Less than now', ask: 'No pay named' }, train: { yes: 'A station in the town', ask: 'Look for the station' } };
function pay(j) {
  const p = r.pay(j, rates), w = r.payWords(j, rates); if (!p) return '<section class="pay"><h2>The ad names no pay</h2><p>Make it your first question.</p></section>';
  const a = things.pay.x40000, b = things.pay.x100000, wide = things.pay.size[0], x = (v) => ((a + (v - 40000) / 60000 * (b - a)) / wide) * 100;
  return `<section class="pay"><h2>${w.sum}</h2><div class="rule" role="img" aria-label="On a rule from 40,000 to 100,000 euros it reaches from ${r.euro(p.from)} to ${r.euro(p.to)}; you earn 52,000 now."><i class="reach" style="left:${x(p.from)}%;width:calc(${x(p.to) - x(p.from)}% + 12px)"></i><i class="now" style="left:${x(r.NOW)}%"></i>${[50, 60, 70, 80, 90].map((n) => `<b style="left:${x(n * 1000)}%">${n}</b>`).join('')}<span style="left:${x(r.NOW)}%">52,000 now</span></div><p><b>${w.against}</b> ${w.from}</p></section>`;
}
function showJob(id) {
  const j = jobs.find((q) => q.id === id); if (!j) return go('#/all', true);
  const { date, hour } = clock(), w = j.words, g = group(j), s = r.stepOf(j, w, date, hour), l = !s && r.later(j, w, date), n = night(), T = `img/town/${town(j)}`, wish = r.wishes(j, w, rates), W = r.week(j), text = (s && s.text) || (w.text && !(w.text.until < date) ? w.text : null);
  const h = r.homeDays(j), rest = j.work === 'site' ? 'Four days on site, one at the desk' : h ? `${r.count(h)} day${h > 1 ? 's' : ''} at home, ${r.count(5 - h).toLowerCase()} in the office` : 'All five days in the office';
  const order = r.ranked(jobs, rates, date), i = order.indexOf(j), prev = order[i - 1], next = order[i + 1];
  const left = r.days(date, j.deadline), T_ = r.talk(j, w, date, hour), closes = !j.deadline || left < 0 ? '' : ` ${g === 'talks' || g === 'sent' ? 'The ad' : 'It'} closes ${left === 0 ? 'today' : left === 1 ? 'tomorrow' : `on ${left < 7 ? `${r.weekday(j.deadline)}, ` : ''}${r.day(j.deadline)}, in ${left} days`}.`, stands = { talks: T_ ? `<b>You talk ${r.days(date, T_.by) ? `on ${r.weekday(T_.by)}, ${r.day(T_.by)},` : 'today'} at ${T_.at}, by video.</b>` : j.state === 'offer' ? 'They have made you an offer.' : `You are talking to them.${closes}`, sent: `Your letter is with them.${closes}`, over: { new: `It closed on ${j.deadline && r.day(j.deadline)}.`, rejected: 'They said no.', missed: 'The closing date has gone by.' }[j.state] }[g] ?? closes;
  const night_ = n ? '-night' : '', img = (f, t, c = '') => `<img src="img/things/${f}${night_}.webp" alt="${t}" class="${c}">`;
  const strip_ = (i) => (ground[town(j)] && !n ? `<img class="strip" src="img/strips/${ground[town(j)]}-${i}${night_}.webp" alt="" loading="lazy" width="390" height="${i === 1 ? 48 : 84}">` : '');
  const whyW = w.why ? `<section><h2>Why</h2><p>${esc(w.why)}</p></section>` : '', butW = w.but ? `<section><h2>What speaks against it</h2><p>${esc(w.but)}</p></section>` : '';
  page.className = n ? 'night' : '';
  page.style.setProperty('--foot', `url(../${T}/foot-phone${night_}.webp)`); page.style.setProperty('--foot-desk', `url(../${T}/foot-desk${night_}.webp)`);
  page.innerHTML = `<picture class="place"><source media="(min-aspect-ratio: 11/10)" srcset="${T}/desk${night_}.webp"><img src="${T}/phone${night_}.webp" alt="${esc(j.city)} and its water from above" fetchpriority="high"></picture>
<p class="town" aria-hidden="true">${esc(w.town)}</p><a class="back" href="#/">Back to today</a><a class="back every" href="#/all">All 34</a>
<article>
<header><h1>${esc(j.company)}</h1><p>${esc(j.role)}. ${stands}</p></header>
<p class="say">${esc(w.said)}</p>
${s ? `<section class="step"><h2>${esc(s.do)}</h2><p>${esc(s.how)}</p></section>` : l ? `<section class="step"><h2>From ${r.day(l.from)}: ${esc(l.do[0].toLowerCase() + l.do.slice(1))}</h2><p>${esc(l.how)}</p></section>` : ''}
${text && g !== 'over' ? `<section class="paper"><h2>${esc(text.what)}</h2><p lang="${text.lang}">${esc(text.body).replace(/\n/g, '<br>')}</p><button type="button" class="copy">Copy these lines</button><small>A draft. Change what is not you.</small></section>` : ''}
${g === 'leave' ? butW + strip_(1) + whyW : strip_(1) + whyW + butW}
${pay(j)}
<section class="week"><h2>${rest}</h2><div role="img" aria-label="${rest}">${W.map((d) => img(`${d}-day`, '')).join('')}</div></section>
<section class="wishes"><h2>${r.met(wish) === 4 ? 'All four of your wishes' : `${r.count(r.met(wish))} of your four wishes`}</h2><ul>${Object.entries(wish).map(([k, v]) => `<li>${k === 'home' ? img('home-day', '', v === 'no' ? 'missing' : '') : img(`${k}-${['town', 'ask'].includes(v) ? 'part' : v}`, '')}<span>${k === 'home' && h > 1 ? `${r.count(h)} days at home` : WISH[k][v]}</span></li>`).join('')}</ul></section>
${strip_(2)}
<section class="asks"><h2>What they ask, what you have</h2><dl>${r.asks(j, who).map((a) => `<div class="${a.ok}">${img(`plant-${a.ok}`, '')}<dt>${esc(a.what[0].toUpperCase() + a.what.slice(1))}</dt><dd>${esc(a.has)}</dd></div>`).join('')}</dl></section>
${j.note ? `<section class="note"><h2>You wrote</h2><p>${esc(j.note)}</p></section>` : ''}
${j.place?.fact ? `<section class="fact"><h2>${['leave', 'over'].includes(g) ? `About ${esc(w.town)}` : 'When you go there'}</h2><p>${j.city === 'Bremen' ? '' : `${esc(w.town)} lies ${r.far(jobs.find((q) => q.city === 'Bremen').place, j.place)} kilometres from Bremen as the gull flies. `}${esc(j.place.fact)} <a href="${esc(j.place.source)}" target="_blank" rel="noreferrer">Read about it</a></p></section>` : ''}
<section class="ad"><p>Your list holds no link to the ad. <a href="${esc(r.search(j))}" target="_blank" rel="noreferrer">Search for it</a></p></section>
<p class="credit">The town from above is drawn after map data © OpenStreetMap contributors.</p>
<nav class="ways" aria-label="Ways back"><a class="home-again" href="#/">Back to today</a><a class="home-again" href="#/all">All 34</a></nav>
<nav class="near" aria-label="Other jobs">${prev ? `<a rel="prev" href="#/job/${prev.id}"><small>Before it</small>${esc(prev.company)}</a>` : '<span></span>'}${next ? `<a rel="next" href="#/job/${next.id}"><small>After it</small>${esc(next.company)}</a>` : ''}</nav>
</article>`;
  page.dataset.id = id;
  $('.place img', page).onerror = (e) => { e.target.previousElementSibling?.remove(); };
  document.title = `${j.company}, ${w.town}`;
  page.querySelectorAll('.back, .home-again').forEach(wayBack);
  $('.copy', page)?.addEventListener('click', async (e) => {
    const b = e.currentTarget; let ok = true;
    try { await navigator.clipboard.writeText(text.body); } catch { const q = document.createRange(); q.selectNodeContents($('.paper p', page)); getSelection().removeAllRanges(); getSelection().addRange(q); ok = document.execCommand('copy'); }
    b.textContent = ok ? 'Copied' : 'Marked, now copy'; setTimeout(() => { b.textContent = 'Copy these lines'; }, 2500);
  });
  leaf({ page: $('article', page), prev: prev && `#/job/${prev.id}`, next: next && `#/job/${next.id}`, up: '#/' });
  for (const q of [prev, next]) if (q) new Image().src = `img/town/${town(q)}/${innerWidth > innerHeight * 1.1 ? 'desk' : 'phone'}${night_}.webp`;
}

function strip(img) { // the strip behind the phone's clock has the colour of the picture's upper edge
  const c = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d');
  try { c.drawImage(img, 0, 0, img.naturalWidth, 40, 0, 0, 1, 1); document.documentElement.style.backgroundColor = `rgb(${[...c.getImageData(0, 0, 1, 1).data].slice(0, 3)})`; } catch { /* not there */ }
}

// ---------- from one to the other
const views = { home, all, job: page };
let now = '', through = null, busy = false;
const go = (to, instead) => { instead ? location.replace(to) : (location.hash = to); };
const open = (j, [x, y], s = H) => { went = s === H; setTimeout(() => { went = false; }); through = s.on(x, y); go(`#/job/${j.id}`); };
history.scrollRestoration = 'manual'; // how far down a page stood is kept with its step in the history
let still; addEventListener('scroll', () => { clearTimeout(still); if (now && !busy) still = setTimeout(() => { if (!busy) history.replaceState({ ...history.state, y: scrollY }, ''); }, 90); }, { passive: true });
const stood = () => history.state?.y || 0;
async function show() {
  const [, v = '', id] = location.hash.split('/'), to = v === 'job' ? 'job' : v === 'all' ? 'all' : 'home', was = now;
  busy = true;
  const el = views[to], from = was && was !== to ? views[was] : null;
  el.hidden = false; if (from) Object.assign(el.style, { position: 'absolute', inset: '0 0 auto', opacity: 0 });
  if (to === 'home') { await showHome(); document.title = "Nora's search"; leaf({}); }
  if (to === 'all') { await showAll(); document.title = 'All 34'; leaf({ page: $('.list', all), up: '#/' }); }
  if (to === 'job') { if (!things) [things, ground] = await Promise.all(['things/things', 'strips/kinds'].map(async (f) => (await fetch(`img/${f}.json`)).json())); showJob(id); const i = $('.place img', page); await i?.decode().catch(() => {}); if (i) strip(i); }
  if (from) {
    const [px, py] = through || [innerWidth / 2, innerHeight / 2], back = to === 'home', o = { duration: calm.matches ? 1 : 420, easing: 'cubic-bezier(.45,0,.2,1)' };
    const y0 = scrollY; from.style.cssText = `position:fixed;inset:${-y0}px 0 auto;`; el.style.cssText = ''; scrollTo(0, stood());
    from.style.transformOrigin = `${px}px ${py + y0}px`; el.style.transformOrigin = `${px}px ${py + scrollY}px`;
    from.style.zIndex = back ? 2 : 0; el.style.zIndex = back ? 0 : 2; el.style.position = 'relative';
    await Promise.all([from.animate(back ? [{ scale: 1, opacity: 1 }, { scale: .4, opacity: 0 }] : [{ scale: 1 }, { scale: 1.8 }], o).finished, el.animate(back ? [{ scale: 1.5 }, { scale: 1 }] : [{ scale: .4, opacity: 0 }, { scale: 1, opacity: 1 }], o).finished]);
    from.style.cssText = el.style.cssText = ''; from.hidden = true; if (!back) through = through && [px, py];
  } else scrollTo(0, stood());
  if (to === 'home') { through = null; H.stir(); }
  if (to !== 'job') { const i = $('.world>picture>img', el); if (i?.complete) strip(i); }
  now = to; busy = false; dispatchEvent(new Event('resize'));
  if (was) { const t = to === 'home' ? $('h1', home) : $('h1', el); t?.setAttribute('tabindex', '-1'); t?.focus({ preventScroll: true }); }
}
let queue = Promise.resolve();
const later = () => (queue = queue.then(show).catch((e) => { busy = false; console.error(e); fail(); }));
const fail = () => { if (!now) document.body.insertAdjacentHTML('beforeend', '<p class="fail">The beach did not load. <button type="button" onclick="location.reload()">Try once more</button></p>'); };
addEventListener('hashchange', () => { busy = true; clearTimeout(still); later(); });
let seen = '';
const mark = () => `${clock().date} ${Math.floor(clock().hour)} ${night()}`;
async function fresh() { if (document.hidden) return; const n = await load().catch(() => false), m = mark(); if (n || m !== seen) { seen = m; const y = scrollY; await later(); scrollTo(0, y); } }
document.addEventListener('visibilitychange', fresh); setInterval(() => { if (mark() !== seen) fresh(); }, 60000);
load().then(() => { seen = mark(); return later(); }, (e) => { console.error(e); fail(); });
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js');
