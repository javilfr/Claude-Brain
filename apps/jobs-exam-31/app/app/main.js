// The page: it knows the day, reads the list and shows five views. Every number comes from rules.js, every picture from img/.
import * as R from './rules.js';
import { scene } from './scene.js';
import { leaf, layer, wayBack } from './leaf.js';

const page = document.querySelector('#page');
const get = async (f) => (await fetch(f)).json();
const [data, words, alt] = await Promise.all(['data/jobs.json', 'data/words.json', 'img/alt.json'].map(get));
const list = R.jobs(data, words), one = (id) => list.find((j) => j.id === id);
const wide = matchMedia('(min-width: 900px) and (min-aspect-ratio: 11/10)');
// ?day=2026-12-29&time=07:40 shows another morning: for checking, never linked
const asked = new URLSearchParams(location.search);
const clock = () => { const b = R.bremen(); return { day: asked.get('day') || b.day, time: asked.get('time') || (asked.get('day') ? '07:40' : b.time) }; };

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const el = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const to = (j) => `#/job/${j.id}`;
const pic = (file, says = '', cls = '', eager = false) => `<picture class="${cls}"><source media="(prefers-color-scheme: dark)" srcset="img/${file}-night.avif" type="image/avif"><source media="(prefers-color-scheme: dark)" srcset="img/${file}-night.webp"><source srcset="img/${file}.avif" type="image/avif"><img src="img/${file}.webp" alt="${esc(says)}"${eager ? '' : ' loading="lazy"'} decoding="async"></picture>`;
const bit = (name, says = '') => `<picture class="b"><source media="(prefers-color-scheme: dark)" srcset="img/bits/${name}-night.webp"><img class="bit ${name}" src="img/bits/${name}.webp" alt="${esc(says)}"></picture>`;
const range = (j) => `${R.money(j.from)} to ${R.money(j.to)} euros a year`;
const thousand = (n) => R.money(Math.round(n / 1000) * 1000);
const place = (j) => (j.company.includes(j.city) ? '' : j.city);

// The scale is the same everywhere: 40,000 to 100,000 euros a year.
const LOW = 40000, HIGH = 100000, at = (n) => (100 * (Math.min(HIGH, Math.max(LOW, n)) - LOW)) / (HIGH - LOW);
const scale = (j) => `<span class="scale" role="img" aria-label="${range(j)}, you earn ${R.money(j.now)} now"><i class="rope" style="left:${at(j.from)}%;width:${at(j.to) - at(j.from)}%"></i><i class="peg" style="left:${at(j.now)}%"></i><u style="left:${at(j.now)}%">you now</u></span>`;
const week = (j) => `<span class="week" role="img" aria-label="${j.home ? `${j.home} of 5 days at home` : 'no day at home'}">${[0, 1, 2, 3, 4].map((i) => bit(i < j.home ? 'house' : 'house-dark')).join('')}</span>`;
const WAVE = { yes: 'wave', likely: 'wave', near: 'wave-half', no: 'wave-none' };

/* ---------- today ---------- */
let home;
async function today() {
  const box = document.createElement('div'); box.className = 'home'; page.replaceChildren(box);
  const s = home = await scene(box, 'img/home'); if (!box.isConnected) return;
  const { day, time } = clock(), t = R.today(list, day, time), o = R.order(list, day);
  const link = (href, text, label) => el(`<a href="${href}"${label ? ` aria-label="${esc(label)}"` : ''}>${esc(text)}</a>`);
  const h = el(`<h1 class="unseen">Where next, Nora?</h1>`); box.prepend(h);
  const second = t.three[1];
  s.words('line', t.head);
  const talk = list.find((j) => j.talk && R.stands(j, day) === 'talks' && R.between(day, j.talk.slice(0, 10)) > 0 && R.between(day, j.talk.slice(0, 10)) < 7);
  s.words('then', talk && t.three[0]?.id !== talk.id ? link(to(talk), `Talk with ${talk.city} ${R.between(day, talk.talk.slice(0, 10)) === 1 ? 'tomorrow' : 'on ' + R.weekday(talk.talk.slice(0, 10))} at ${talk.talk.slice(11)}.`) : t.letGo.length ? `Let ${t.letGo[0].city} go. It closes today.` : t.then || (second ? `Then ${second.head[0].toLowerCase()}${second.head.slice(1)}` : 'That is all for today.'));
  for (const i of [1, 2, 3]) {
    const x = t.three[i - 1];
    if (!x) { for (const w of ['t', 's', 'd']) s.words(w + i, null); s.set(`pegs-${i}`, '0'); continue; }
    const n = x.until ? R.between(day, x.until) : null;
    s.words(`t${i}`, link(to(x.job), x.act, `${x.act}. ${x.small}`)); s.words(`s${i}`, x.small);
    s.words(`d${i}`, n === null ? '' : n === 0 ? 'today' : n === 1 ? '1 day' : `${n} days`); s.set(`pegs-${i}`, String(Math.min(7, n ?? 0)));
  }
  const best = o.go[0] || o.ask[0];
  s.words('worth', link('#/worth', 'Worth it')); s.words('why', best ? `${best.city}: ${best.tag || 'ask first'}` : 'Nothing open just now');
  s.words('all', link('#/all', `All ${list.length}`)); s.words('weeks', link('#/weeks', 'Four weeks'));
  // Every goose is one job. Those that fly are the first five worth it.
  const flying = o.go.slice(0, 5), birds = {};
  [1, 2, 3, 4, 5].forEach((i) => { const j = flying[i - 1]; s.set(`fly-${i}`, j ? 'fly' : null); if (j) birds[`fly-${i}`] = j; });
  const ground = [...o.run, ...o.go.slice(5), ...o.ask, ...o.no, ...o.over], names = Array.from({ length: 29 }, (_, i) => `goose-${String(i + 1).padStart(2, '0')}`);
  const first = { up: [], graze: [], asleep: [] }; // a bird keeps the posture it was drawn in as long as that is true
  for (const n of names) (first[s.state(n)] || first.graze).push(n);
  const wants = (j) => (o.run.includes(j) ? 'up' : o.over.includes(j) ? 'asleep' : 'graze'), rest = [];
  for (const j of ground) { const n = first[wants(j)].shift(); if (n) birds[n] = j; else rest.push(j); }
  const free = names.filter((n) => !birds[n]);
  for (const j of rest) { const n = free.shift(); if (n) { birds[n] = j; s.set(n, wants(j)); } }
  for (const n of free) s.set(n, null);
  let sign, shown;
  const name = (n) => {
    if (shown === n) return; shown = n; sign?.(); sign = null; if (!n) return;
    const j = birds[n], [x, y] = s.middle(n), e = el(`<a class="sign" href="${to(j)}">${esc(R.who(j))}<small>${esc(R.line(j, day))}</small></a>`);
    const W = s.view.startsWith('desk') ? 1440 : 390; sign = s.add(e, x, y);
    const half = e.offsetWidth / s.k / 2 + 8, up = 34 + e.offsetHeight / s.k / 2; sign(); // measured, then set where it fits
    sign = s.add(e, Math.max(half, Math.min(W - half, x)), y - up < 40 ? y + up : y - up);
  };
  const areas = await get('img/home/areas.json');
  const inside = (p, x, y) => { let r = false; for (let i = 0, k = p.length - 1; i < p.length; k = i++) if (p[i][1] > y !== p[k][1] > y && x < ((p[k][0] - p[i][0]) * (y - p[i][1])) / (p[k][1] - p[i][1]) + p[i][0]) r = !r; return r; };
  const area = (x, y) => Object.entries(areas[s.view.split('-')[0]] || {}).find(([k, p]) => k !== 'geese' && inside(p, x, y))?.[0];
  const goes = { all: '#/all', channel: '#/worth', meadow: '#/all', weeks: '#/weeks' };
  t.three.forEach((x, i) => { goes[`field-${i + 1}`] = to(x.job); });
  const bird = (x, y) => { let n = '', d = s.view.startsWith('desk') ? 34 : 24; for (const b in birds) { const [a, c] = s.middle(b), e = Math.hypot(a - x, c - y); if (e < d) { d = e; n = b; } } return n; };
  box.addEventListener('click', (e) => {
    if (e.target.closest('a')) return;
    const [x, y] = s.at(e), n = bird(x, y), a = area(x, y);
    if (n && a !== 'weeks') { if (shown === n) location.hash = to(birds[n]); else name(n); return; }
    if (goes[a]) location.hash = goes[a]; else name('');
  });
  box.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; if (e.target.closest('.sign')) return; const [x, y] = s.at(e), n = bird(x, y); if (n) name(n); box.style.cursor = n || goes[area(x, y)] ? 'pointer' : ''; });
  box.addEventListener('view', () => name(''));
}

/* ---------- worth it ---------- */
const head = (file, title) => `<header class="head">${pic(wide.matches ? `${file}-desk` : `${file}-phone`, alt[file] || '', 'headpic', true)}<div><a class="back" href="#/">Today</a><h1>${esc(title)}</h1></div></header>`;
function strip(j, i, day, over) {
  const w = R.wishes(j);
  return `<li class="strip g${(i % 6) + 1}" id="s-${j.id}"><a href="${to(j)}"><h3>${esc(j.city)} <span class="firm">${esc(j.company)}</span></h3><p class="say">${esc(j.say)}</p>${over ? '' : `<span class="facts">${scale(j)}<span class="signs">${week(j)}${bit(WAVE[j.water], w[0].text)}</span></span><em>${thousand(j.from)} to ${thousand(j.to)} euros a year</em>`}<small>${esc(R.line(j, day))}</small></a></li>`;
}
function worth() {
  const { day } = clock(), o = R.order(list, day), n = (x) => ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'][x] || x;
  const parts = [['go', 'Go for these', 'In this order.'], ['ask', 'Ask one question first', 'The answer decides.'], ['run', 'Already on their way', 'Nothing to write unless today says so.'], ['no', 'Let these go', 'With the reason, so that you need not think about it again.'], ['over', 'Over', 'A no, a closed door or a date that has passed.']].filter(([k]) => o[k].length);
  const lead = o.go[0];
  page.innerHTML = `<div class="worth">${head('worth', lead ? `${lead.city} first` : 'Nothing new is open')}
  <div class="land intro"><p>${esc(lead ? lead.why : 'What is out is out. New ones come when you save them.')}</p>
  <nav class="jump" aria-label="Groups">${parts.map(([k, t]) => `<a href="#/worth/${k}" data-to="${k}">${esc({ go: 'Go for', ask: 'Ask first', run: 'On their way', no: 'Let go', over: 'Over' }[k])} <b>${o[k].length}</b></a>`).join(' ')}</nav>
  <p class="key">${bit('peg')}<span>The peg stands at your ${R.money(list[0].now)} euros, the red cord is what they pay in a year. A lit house is a day at home.</span></p></div>
  ${parts.map(([k, t, s]) => `<section id="${k}"><div class="land"><h2>${esc(t)}</h2><p>${esc(s)}</p></div><ol>${o[k].map((j, i) => strip(j, i + parts.findIndex((p) => p[0] === k) * 2, day, k === 'over')).join('')}</ol></section>`).join('')}
  <div class="land">${foot()}</div></div>`;
  page.querySelectorAll('.jump a').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); document.getElementById(a.dataset.to).scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }));
}

/* ---------- all, on the map ---------- */
async function all() {
  const { day } = clock(), o = R.order(list, day), kind = {};
  o.go.concat(o.ask).forEach((j) => (kind[j.id] = 'go')); o.run.forEach((j) => (kind[j.id] = 'out')); o.no.forEach((j) => (kind[j.id] = 'plain')); o.over.forEach((j) => (kind[j.id] = 'over'));
  const lands = [...new Set(list.map((j) => j.land))].map((l) => [l, list.filter((j) => j.land === l).sort((a, b) => a.city.localeCompare(b.city))]).sort((a, b) => b[1].length - a[1].length);
  page.innerHTML = `<div class="all"><div class="map" data-own-touch>${pic(wide.matches ? 'map-desk' : 'map-phone', alt.map || '', 'mappic', true)}<div class="title"><a class="back" href="#/">Today</a><h1>All ${list.length}</h1></div><div class="pins"></div></div>
  <p class="legend"><span>${bit('pin-go')}worth it</span><span>${bit('pin-out')}sent or in talks</span><span>${bit('pin-plain')}let go</span><span>${bit('pin-over')}over</span><span>${bit('pin-home')}Bremen, home</span></p>
  <div class="lands">${lands.map(([l, js]) => `<section><h2>${esc(l[0].toUpperCase() + l.slice(1))}</h2><ul>${js.map((j) => `<li><a href="${to(j)}">${bit(`pin-${kind[j.id]}`)}<span><b>${esc(j.city)}</b> ${esc(j.short || j.company)}<small>${esc(R.line(j, day))}</small></span></a></li>`).join('')}</ul></section>`).join('')}</div>${foot()}</div>`;
  const points = await get('img/map-points.json'), box = page.querySelector('.pins'); if (!box) return;
  const draw = () => {
    const f = wide.matches ? 'desk' : 'phone', [W, H] = f === 'desk' ? [1440, 900] : [390, 844], P = points[f];
    const pins = list.map((j) => ({ j, x: P.pin[j.id][0], y: P.pin[j.id][1], x0: P.at[j.id][0], y0: P.at[j.id][1] })).sort((a, b) => a.y - b.y);
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" aria-hidden="true">${pins.filter((p) => Math.hypot(p.x - p.x0, p.y - p.y0) > 6).map((p) => `<path d="M${p.x0} ${p.y0}L${p.x} ${p.y}"/><circle cx="${p.x0}" cy="${p.y0}" r="2.2"/>`).join('')}</svg><i class="homepin" style="left:${(P.home[0] / W) * 100}%;top:${(P.home[1] / H) * 100}%">${bit('pin-home')}</i>` + pins.map((p) => `<button class="pin ${kind[p.j.id]}" data-id="${p.j.id}" style="left:${(p.x / W) * 100}%;top:${(p.y / H) * 100}%" aria-label="${esc(`${p.j.company}, ${p.j.city}`)}">${bit(`pin-${kind[p.j.id]}`)}</button>`).join('');
  };
  const away = () => box.querySelector('.sign')?.remove();
  // Where birds stand close, a thumb gets all their names, a mouse the one it points at.
  const show = (b, thumb) => {
    const R0 = box.getBoundingClientRect(), mid = (e) => { const q = e.getBoundingClientRect(); return [q.left + q.width / 2 - R0.left, q.top + q.height / 2 - R0.top]; }, [x, y] = mid(b);
    const near = thumb ? [...box.querySelectorAll('.pin')].map((e) => [e, Math.hypot(mid(e)[0] - x, mid(e)[1] - y)]).filter(([, d]) => d < 34).sort((a, c) => a[1] - c[1]).slice(0, 4).map(([e]) => e) : [b];
    away(); const s = el(`<div class="sign" data-id="${b.dataset.id}">${near.map((e) => one(e.dataset.id)).map((j) => `<a href="${to(j)}">${esc(j.city)}: ${esc(j.short || j.company)}${near.length === 1 ? `<small>${esc(j.say)}</small>` : ''}</a>`).join('')}</div>`); box.append(s);
    const half = s.offsetWidth / 2 + 8, h = s.offsetHeight / 2 + 26;
    s.style.left = `${Math.max(half, Math.min(R0.width - half, x))}px`; s.style.top = `${y - 2 * h < 20 - Math.min(0, R0.top) ? y + h : y - h}px`;
  };
  draw();
  box.addEventListener('click', (e) => { const b = e.target.closest('.pin'); if (!b) { if (!e.target.closest('.sign')) away(); } else if (box.querySelector('.sign')?.dataset.id === b.dataset.id) location.hash = to(one(b.dataset.id)); else show(b, true); });
  box.addEventListener('pointerover', (e) => { const b = e.pointerType === 'mouse' && e.target.closest('.pin'); if (b && box.querySelector('.sign')?.dataset.id !== b.dataset.id) show(b); });
  let start = scrollY; const gone = () => { if (!box.isConnected) removeEventListener('scroll', gone); else if (!box.querySelector('.sign')) start = scrollY; else if (Math.abs(scrollY - start) > 60) away(); }; addEventListener('scroll', gone, { passive: true });
}

/* ---------- four weeks ---------- */
const FREE = { '12-24': 'Christmas Eve, offices close at noon', '12-25': 'Christmas Day', '12-26': 'Second day of Christmas', '12-31': 'New Year’s Eve', '01-01': 'New Year’s Day' };
function weeks() {
  const { day } = clock(), rows = [];
  for (let i = 0; i < 29; i++) {
    const d = R.plus(day, i), ev = [];
    for (const j of list) {
      const s = R.stands(j, d);
      if (j.talk?.slice(0, 10) === d && s === 'talks') ev.push([j, `Talk with ${j.city} at ${j.talk.slice(11)}`, 1]);
      if (j.deadline === d && ['open', 'talks'].includes(s) && !j.did && !(s === 'talks' && j.talk)) ev.push([j, s === 'talks' ? `${j.act}, last day` : `${R.who(j)} closes`, j.worth !== 'no']);
      if (s === 'sent' && !j.did && R.askFrom(j) === d) ev.push([j, `${j.act}`, 1]);
    }
    rows.push([d, i, ev.sort((a, b) => b[2] - a[2])]);
  }
  const n = rows.reduce((a, [, , e]) => a + e.filter((x) => x[2]).length, 0), next = rows.find(([, , e]) => e.some((x) => x[2]));
  page.innerHTML = `<div class="weeks">${head('weeks', next ? `${next[1] === 0 ? 'Today' : R.weekday(next[0])} is the next one` : 'Four quiet weeks')}<div class="creek"><p class="lead">${esc(n ? `${n} dates that matter in four weeks. The pale ones you can let pass.` : 'No date is waiting.')}</p><ol>${rows.map(([d, i, ev]) => `<li class="${ev.length ? 'has' : ''}${i === 0 ? ' first' : ''}">${bit(i === 0 ? 'day-peg-today' : ev.some((x) => x[2]) ? 'day-peg-red' : 'day-peg')}<div><h2>${i === 0 ? 'Today, ' : ''}${esc(R.weekday(d))} <span>${esc(R.date(d))}</span></h2>${FREE[d.slice(5)] ? `<p class="free">${FREE[d.slice(5)]}</p>` : ''}${ev.map(([j, t, good]) => `<a class="${good ? '' : 'pale'}" href="${to(j)}">${esc(t)}</a>`).join('')}</div></li>`).join('')}</ol>${foot()}</div></div>`;
}

/* ---------- one job ---------- */
function job(id) {
  const j = one(id); if (!j) { location.replace('#/all'); return; }
  const { day, time } = clock(), o = R.order(list, day), row = [...o.go, ...o.ask, ...o.run, ...o.no, ...o.over], i = row.indexOf(j), prev = row[i - 1], next = row[i + 1];
  const s = R.stands(j, day), t = R.tasks(list, day, time).find((x) => x.id === id), alive = ['open', 'talks', 'sent', 'offer'].includes(s);
  const ad = `https://www.google.com/search?q=${encodeURIComponent(`"${j.company}" ${j.role} ${j.city}`)}`;
  const way = `https://www.google.com/maps/dir/?api=1&origin=Bremen+Hauptbahnhof&destination=${encodeURIComponent(`${j.city} station, ${j.land}`)}&travelmode=transit`;
  const w = R.wishes(j), icon = { Water: bit(WAVE[j.water]), Home: week(j), Pay: scale(j), Language: '', Years: '' };
  const words = j.letter && alive && !(s === 'closed');
  const cal = alive && j.worth !== 'over' && (j.talk ? j.talk.slice(0, 10) >= day : j.deadline >= day) && s !== 'sent';
  page.innerHTML = `<article class="job">${pic(`towns/${id}`, `${j.city} from above, stitched after its real plan, by ${j.by}`, 'town', true)}<div class="cloth">
  <p class="ways"><a class="back" href="${from}">${{ '#/worth': 'Worth it', '#/all': `All ${list.length}`, '#/weeks': 'Four weeks' }[from] || 'Today'}</a>${from === '#/' ? '' : ' <a class="back" href="#/">Today</a>'}</p>
  <h1>${esc(j.company)}</h1><p class="role">${esc(j.role)}<br>${esc(place(j) ? `${j.city}, ${j.land}` : j.land[0].toUpperCase() + j.land.slice(1))}, by ${esc(j.by)}</p>
  <p class="verdict">${esc(j.say)}</p>
  <p class="line">${esc(R.line(j, day))}</p>
  <div class="now">${t ? `<h2>${esc(t.act)}</h2>` : ''}
  ${j.ask && alive ? `<a class="do" href="#asks">${j.talk ? 'Questions to take with you' : 'Four thoughts for the sketch'}</a>` : ''}
  ${words ? `<a class="do" href="#letter">${esc(j.letter.for ? 'The words to send' : 'The letter, begun for you')}</a>` : ''}
  ${s === 'open' ? `<a class="do" href="${esc(/^https:/.test(j.link || '') ? j.link : ad)}" target="_blank" rel="noopener">${j.link ? 'Open the advertisement' : 'Look for the advertisement'}</a>` : ''}
  ${cal ? `<a class="do" href="calendar/${id}.ics">${j.talk ? 'Put the talk in your calendar' : 'Put the last day in your calendar'}</a>` : ''}
  ${alive && j.city !== 'Bremen' && j.worth !== 'no' ? `<a class="do" href="${way}" target="_blank" rel="noopener">The way there by train</a>` : ''}</div>
  <section><h2>${{ go: 'Why it is worth it', ask: 'Why it could be worth it', run: 'Why it is worth waiting for', no: 'Why to let it go', over: 'What to keep from it' }[j.worth === 'run' && j.pay === 'less' ? 'ask' : j.worth]}</h2>${j.worth === 'no' ? `<p>${esc(j.mind)}</p><p>${esc(j.why)}</p>` : `<p>${esc(j.why)}</p><p>${esc(j.mind)}</p>`}${j.turn ? `<p class="turn"><b>What would change that:</b> ${esc(j.turn)}</p>` : ''}</section>
  <section><h2>Held against your wishes</h2><dl class="wishes">${w.map((x) => `<div class="${x.good === true ? 'good' : x.good === false ? 'bad' : 'part'}"><dt>${x.wish}</dt><dd>${icon[x.wish]}<span>${esc(x.text)}</span></dd></div>`).join('')}</dl>
  <p class="pay">${esc(R.theirs(j))}${/^EUR\/year/.test(j.pay_in) ? '' : `, which is ${R.money(j.from)} to ${R.money(j.to)} euros a year`}, before tax. You earn ${R.money(j.now)}.</p></section>
  ${j.ask && alive ? `<section id="asks"><h2>${j.talk ? 'Questions to take with you' : 'For the sketch'}</h2><ul class="asks">${j.ask.map((q) => `<li>${esc(q)}</li>`).join('')}</ul></section>` : ''}
  <section class="paper"><h2>From your list</h2>${j.note ? `<blockquote>${esc(j.note)}</blockquote>` : ''}<p>They ask for: ${esc(j.asks)}.</p><p>Posted ${esc(R.date(j.posted))}, last day ${esc(R.full(j.deadline))}.</p></section>
  ${words ? `<section class="letter" id="letter"><h2>${esc(j.letter.for ? `In ${j.letter.in}, ${j.letter.for}` : `In ${j.letter.in}, to finish in your own words`)}</h2><div lang="${{ Danish: 'da', German: 'de', English: 'en' }[j.letter.in]}">${j.letter.text.split('\n\n').map((p) => `<p>${esc(p).replace(/\n/g, '<br>')}</p>`).join('')}</div><button class="do copy">Copy these words</button></section>` : ''}
  <nav class="next" aria-label="Neighbours">${prev ? `<a href="${to(prev)}"><small>Before</small>${esc(R.who(prev))}</a>` : '<span></span>'}${next ? `<a href="${to(next)}"><small>After</small>${esc(R.who(next))}</a>` : ''}</nav>
  ${foot()}<div class="end"></div></div></article>`;
  placeColour(page.querySelector('.town img'), page.querySelector('.job'));
  page.querySelectorAll('a[href="#letter"], a[href="#asks"]').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); document.getElementById(a.hash.slice(1)).scrollIntoView({ behavior: 'smooth' }); }));
  page.querySelector('.copy')?.addEventListener('click', async (e) => { const b = e.currentTarget; try { await navigator.clipboard.writeText(j.letter.text); b.textContent = 'Copied. Paste it into your mail'; } catch { const r = document.createRange(); r.selectNodeContents(page.querySelector('.letter div')); getSelection().removeAllRanges(); getSelection().addRange(r); b.textContent = 'Marked. Now tap Copy'; } });
  wayBack(page.querySelector('.back'));
  leaf({ page, prev: prev && (() => swap(to(prev))), next: next && (() => swap(to(next))), up: from });
}
const swap = (h) => { history.replaceState(history.state, '', h); show(); };

/* ---------- where it comes from ---------- */
const foot = () => `<footer><a href="#/sources">Where the pictures and numbers come from</a></footer>`;
async function sources() {
  const c = await get('img/credits.json');
  page.innerHTML = `<div class="origin"><a class="back" href="#/">Today</a><h1>Where it comes from</h1>
  <p>The jobs, notes and dates are the ones Nora saved, ${list.length} of them. Pay is worked out in euros for twelve months with the rates in her list: ${Object.entries(data.exchange_to_eur).map(([k, v]) => `1 ${k} is ${v}`).join(', ')}. It is before tax, and tax and rent differ from country to country.</p>
  <p>The order and the reasons are a judgement, made by holding each job against what she wants. The letters are beginnings, to be finished by her.</p>
  <p>The day is always the day in Bremen.</p>
  <h2>Pictures</h2><p>Everything is drawn for this page, as embroidery. The towns follow their real plans.</p><ul>${c.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></div>`;
}

/* ---------- which view ---------- */
const seen = {}; let last = '', from = '#/';
async function show() {
  seen[last] = scrollY; leaf(); home = null;
  const h = location.hash.replace(/^#/, '') || '/', [, view, id] = h.split('/');
  document.body.dataset.view = view || 'today';
  if (['', 'worth', 'all', 'weeks'].includes(view)) from = `#/${view}`; // a job leads back to where she came from
  const j = view === 'job' && one(id);
  document.title = j ? `${j.company}, ${j.city}` : { worth: 'Worth it', all: `All ${list.length}`, weeks: 'Four weeks', sources: 'Where it comes from' }[view] || 'Where next, Nora?';
  await ({ worth, all, weeks, sources, job: () => job(id) }[view] || today)();
  last = h; scrollTo(0, back ? seen[h] || 0 : 0); back = false;
  if (view === 'worth' && id) document.getElementById(id)?.scrollIntoView();
  if (document.body.dataset.view !== 'today') top(page.querySelector('.headpic img, .mappic img, .town img'));
  page.setAttribute('tabindex', '-1'); page.focus({ preventScroll: true });
}
// The cloth under the words takes a breath of the ground this town is stitched on, and the page ends on that ground.
async function placeColour(img, box) {
  await img.decode().catch(() => {}); if (!img.isConnected || !img.naturalWidth) return;
  const c = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d'), W = img.naturalWidth, H = img.naturalHeight; c.drawImage(img, W * .1, H * .9, W * .8, H * .03, 0, 0, 1, 1);
  const [r, g, b] = c.getImageData(0, 0, 1, 1).data, night = matchMedia('(prefers-color-scheme: dark)').matches, mix = (v) => Math.round(night ? v * .16 : 255 - (255 - v) * .22);
  box.style.setProperty('--place', `rgb(${mix(r)} ${mix(g)} ${mix(b)})`); box.style.setProperty('--town', `url("${img.currentSrc}")`);
}
// The strip behind the phone's clock takes the colour the picture begins with.
async function top(img) {
  const h = document.documentElement.style; if (!img) { h.backgroundColor = ''; return; }
  await img.decode().catch(() => {}); if (!img.isConnected || !img.naturalWidth) return;
  const c = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d'); c.drawImage(img, 0, 0, img.naturalWidth, 6, 0, 0, 1, 1);
  const [r, g, b] = c.getImageData(0, 0, 1, 1).data; h.backgroundColor = `rgb(${r} ${g} ${b})`;
}
let back = false;
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
addEventListener('popstate', () => { back = true; });
document.addEventListener('click', (e) => { if (e.target.closest('a[href^="#/"]')) setTimeout(() => { back = false; }); }, true);
addEventListener('hashchange', show);
wide.addEventListener('change', () => { if (document.body.dataset.view !== 'today') show(); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !e.defaultPrevented && !['today', 'job'].includes(document.body.dataset.view)) location.hash = '#/'; });
// A phone that slept over midnight wakes up on the right day.
let shownDay = clock().day; document.addEventListener('visibilitychange', () => { if (!document.hidden && clock().day !== shownDay) { shownDay = clock().day; show(); } });
await show();
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});
