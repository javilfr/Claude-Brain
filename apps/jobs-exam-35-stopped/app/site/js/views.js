// What each picture says and does on a given morning. The pictures lie in img/, their places in scene.json and spots.json.
const HOME = 'img/home';
let drawn = {}; // which jobs have a picture, and the pay and the days at home that were drawn into it
export const know = (d) => { drawn = d; };
const fits = (job) => { const d = drawn[job.id]; return !!d && d.city === job.city && d.from === job.from && d.to === job.to && d.homeDays === job.homeDays; };
export const folder = (r, job) => (job ? `img/job/${fits(job) ? job.id : 'new'}` : r ? `img/${r}` : HOME); // without one of its own, or when a drawn fact has changed: the page any job fits on
const spots = {};
const spotsOf = async (f) => (spots[f] ||= await (await fetch(`${f}/spots.json`)).json());
let last = null; // the point one went through, by the view one went to
const through = {};
export const lit = (p) => { last = p; };
export const spot = (s, r) => { if (last) { through[r] = last; last = null; } return through[r] || null; };
const label = (s, piece, says) => s.el.querySelector(`.piece[data-name="${piece}"]`)?.setAttribute('aria-label', says);
const said = (s, title, text) => { // the same for those who hear the page
  s.el.querySelector('.said')?.remove();
  const d = document.createElement('div'); d.className = 'said'; const h = document.createElement('h1'); h.tabIndex = -1; h.textContent = title; d.append(h);
  for (const t of text) { const p = document.createElement('p'); p.textContent = t; d.append(p); } s.el.prepend(d);
};
export async function fill(r, s, w, job) {
  s.mine?.forEach((off) => off()); s.mine = [];
  return (job ? jobPage : { '': home, worth, weeks, where }[r])(s, w, job);
}
const door = (s, w, piece, to, says) => { s.tap(piece, () => w.go(to, s.middle(piece))); label(s, piece, says); };

const heightOf = (st, i) => ({ worth: 1.16 - i * 0.034, perhaps: 0.72, no: 0.56, talking: 1.05, sent: 0.85, over: 1 })[st];
async function home(s, w) {
  const { jobs, today, R } = w, time = R.clock(), at = (await spotsOf(HOME))[s.view.split('-')[0]], list = R.tasks(jobs, today, time), order = R.ranked(jobs, today);
  const first = list[0]?.job || order[0];
  s.words('line', R.line(jobs, today, time));
  const what = (t) => t.short;
  for (const n of [1, 2, 3]) for (const kind of ['letter', 'sketch', 'talk', 'message']) {
    const p = `${kind}-${n}`, t = list[n - 1], on = t?.kind === kind;
    s.set(p, on ? 'today' : null); s.tap(p, null);
    s.words(`city-${p}`, on ? t.job.city : null); s.words(`say-${p}`, on ? what(t) : null);
    if (kind === 'letter') s.set(`luebeck-${n}`, on && t.job.city === 'Lübeck' ? 'rest' : null);
    if (kind === 'talk') s.set(`bergen-${n}`, on && t.job.city === 'Bergen' ? 'rest' : null);
    if (on) door(s, w, p, t.job.id, `${t.job.company}, ${t.job.city}: ${what(t)}`);
  }
  door(s, w, 'worth', 'worth', 'Which jobs are worth it, and why'); door(s, w, 'weeks', 'weeks', 'The next four weeks');
  door(s, w, 'post', first.id, `${first.company}, ${first.city}: the job that comes first today`);
  const wish = R.wishes(first); for (const k of ['water', 'home', 'pay']) s.set(`reason-${k}`, wish[k].ok ? 'rest' : null);
  s.set('piles', null); s.set('rings', null);
  const rest = order.filter((j) => j !== first), wide = s.view.startsWith('desk');
  let n = 0;
  rest.forEach((job, i) => {
    const p = at.jobs[i + 1]; if (!p) return;
    const st = R.standing(job, today), state = st === 'no' ? 'perhaps' : st, up = p.size * heightOf(st, st === 'worth' ? n++ : 0), [dx, dy] = at.job.middle_from_foot[state], x = p.x + dx * p.size, y = p.y + dy * up;
    const c = s.copy('job', state, x, y, { size: [p.size, up], over: 2 + (p.y - 200) / 1000 }); s.mine.push(() => c.gone());
    if (wide) { // on the computer every pile has a name and leads to its page
      const b = document.createElement('button'); b.type = 'button'; b.className = 'pile'; b.style.width = `${Math.min(70, 74 * p.size) * s.k}px`; b.style.height = `${100 * p.size * s.k}px`;
      b.setAttribute('aria-label', `${job.company}, ${job.city}`); const t = document.createElement('span'); t.textContent = `${job.company}, ${job.city}`; b.append(t); b.onclick = () => w.go(job.id, [p.x, p.y]); b.style.zIndex = 60 - i;
      s.mine.push(s.add(b, p.x, p.y - 34 * p.size));
    }
  });
  if (!wide) { const b = document.createElement('button'); b.type = 'button'; b.className = 'piles'; b.setAttribute('aria-label', `All ${jobs.length} jobs`); b.style.width = `${146 * s.k}px`; b.style.height = `${110 * s.k}px`; b.onclick = () => w.go('worth', [76, 260]); s.mine.push(s.add(b, 74, 245)); }
  const dates = new Set(R.calendar(jobs, today).filter((e) => e.kind === 'talk' || (e.kind === 'closes' && R.standing(e.job, today) === 'worth')).map((e) => R.days(today, e.on)));
  for (const d of dates) if (at.days[d]) { const c = s.copy('ring', 'rest', ...at.days[d], { over: 5 }); s.mine.push(() => c.gone()); }
  said(s, "Nora's Next Job", [`${R.weekday(today)}, ${R.date(today)}. ${R.line(jobs, today, time)}`]);
}

// The words to send, on a sheet of paper over the place: read, copy, or hand over to the mail program. Nothing is sent from here.
const LANG = { de: 'in German', da: 'in Danish', en: 'in English' };
export function sheet(w, job, draft) {
  const d = document.createElement('dialog'); d.className = 'sheet'; d.setAttribute('aria-labelledby', 'sheet-h');
  const make = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; return e; };
  const h = make('h2', draft.forms ? `${draft.to}: what to have ready` : draft.ask ? `Asking ${job.company} how it stands` : `To ${draft.to}`); h.id = 'sheet-h';
  const row = make('div', '', 'do'), shut = make('button', 'Put it back'); let rest;
  if (draft.forms) { // what the forms will want, from the list and from what is known of her; the forms themselves are with the office
    const ul = make('ul', ''); ul.append(...draft.list.map((x) => make('li', x))); const a = make('a', 'Look for the forms online'); a.href = w.R.seek(job); a.target = '_blank'; a.rel = 'noopener';
    row.append(a, shut); rest = [ul];
  } else {
    const p = make('p', `A first draft ${LANG[draft.lang]}. Change what does not sound like you.`, 'aside'), text = make('div', draft.text, 'text'), copy = make('button', 'Copy the words'), mail = make('a', 'Open in Mail'); text.lang = draft.lang; copy.type = 'button';
    mail.href = `mailto:?subject=${encodeURIComponent(draft.subject)}&body=${encodeURIComponent(draft.text)}`;
    copy.onclick = async () => {
      try { await navigator.clipboard.writeText(draft.text); copy.textContent = 'Copied'; } catch { const r = document.createRange(); r.selectNodeContents(text); getSelection().removeAllRanges(); getSelection().addRange(r); copy.textContent = 'Marked, now copy it'; }
      setTimeout(() => { copy.textContent = 'Copy the words'; }, 2500);
    };
    rest = [p, text]; row.append(copy, mail, shut);
  }
  shut.type = 'button'; d.append(h, ...rest, row); document.body.append(d);
  const closed = w.layer(() => { d.close(); d.remove(); });
  shut.onclick = () => closed(); d.addEventListener('cancel', (e) => { e.preventDefault(); closed(); }); d.addEventListener('click', (e) => { if (e.target === d) closed(); });
  h.tabIndex = -1; d.showModal(); h.focus();
}

// ---- the other views: every piece was drawn once, at one point; the page lays copies of it wherever the day wants them
const maps = {};
const mapOf = async (f) => (maps[f] ||= await (await fetch(`${f}/scene.json`)).json());
const form = (s) => s.view.split('-')[0];
const layer_ = (s, all, home) => (name, state, x, y, how = {}) => {
  const at = all[s.view].pieces[name]?.states[state]?.[0].at; if (!at) return;
  const g = how.size || 1, c = s.copy(name, state, x + (at[0] + at[2] / 2 - home[0]) * g, y + (at[1] + at[3] / 2 - home[1]) * g, how); s.mine.push(() => c.gone());
};
// words of the page's own, in the picture's type: x the left edge, y the foot of the letters
function write(s, text, x, y, size, colour, { to, wide, says, heavy = 900, line } = {}) {
  const e = document.createElement(to ? 'button' : 'span'); if (to) { e.type = 'button'; e.onclick = to; if (says) e.setAttribute('aria-label', says); } else e.setAttribute('aria-hidden', 'true');
  e.className = `w${line ? ' line' : ''}`; const i = document.createElement('i'); i.textContent = text; e.append(i);
  e.style.cssText = `font-size:max(13px,calc(var(--k)*${size}px));color:${colour};font-weight:${heavy};${wide ? `max-width:calc(var(--k)*${wide}px)` : ''}`;
  s.mine.push(s.add(e, x, y - size * 0.32)); return e;
}
function patch(s, x, y, wide, high, says, to) { const b = document.createElement('button'); b.type = 'button'; b.className = 'patch'; b.setAttribute('aria-label', says); b.style.cssText = `width:calc(var(--k)*${wide}px);height:calc(var(--k)*${high}px)`; b.onclick = to; s.mine.push(s.add(b, x + wide / 2, y + high / 2)); return b; }
const CREAM = '#fff6e0', NAVY = '#1f2d55';
const night = (s) => s.view.endsWith('night');
const toToday = (s, w, at, phoneY = 58) => { const d = form(s) === 'desk'; write(s, 'Today', at ? at[0] : d ? 1340 : 328, at ? at[1] : d ? 46 : phoneY, d ? 20 : 17, CREAM, { to: () => w.go(''), line: true, says: 'Back to today' }); };

const GROUPS = [['worth', ['worth'], 'Worth it'], ['sent', ['talking', 'sent'], 'Sent, in talks'], ['perhaps', ['perhaps'], 'Perhaps'], ['no', ['no'], 'Leave it'], ['over', ['over'], 'Over']];
const ruler = document.createElement('canvas').getContext('2d');
const wideOf = (text, size) => { ruler.font = `900 ${size}px Overlock`; return ruler.measureText(text).width; };
async function worth(s, w) {
  const f = folder('worth'), all = await mapOf(f), P = (await spotsOf(f))[form(s)], put = layer_(s, all, P.home), desk = form(s) === 'desk', { R, jobs, today } = w;
  const payX = (k) => P.pay.x40 + (k - 40) * P.pay.per_thousand, order = R.ranked(jobs, today), name = desk || night(s) ? CREAM : NAVY, red = night(s) ? '#ffb46a' : '#a8361f';
  const marks = (job, x, y) => { if (job.homeDays) { put('home', String(job.homeDays), x, y); x += job.homeDays * (desk ? 9.4 : 10.6) + 12; } if (job.water) { put('water', 'is', x, y); x += desk ? 22 : 24; } put('language', job.language.ok ? 'hers' : 'not', x, y); };
  const lay = (job, st, x, y) => { put('span', String(Math.min(15, Math.max(5, Math.round((job.to - job.from) / 1000)))), x, y + 3); put('pile', st, x, y); };
  s.words('title', 'Which are worth it'); s.words('under', desk ? null : 'Best at the top, most pay at the right'); { const e = document.createElement('span'); e.textContent = `yours now, ${jobs[0].now.toLocaleString('en-GB')}`; if (desk && !night(s)) e.style.color = NAVY; s.words('yours', e); } toToday(s, w);
  if (desk) { write(s, 'The bar is the pay in thousands a year.', 420, 54, 18, CREAM, { heavy: 700 }); let x = 742; for (const [p, st, t, n] of [['home', '1', 'a day at home', 124], ['water', 'is', 'water', 74], ['language', 'hers', 'your language', 122], ['language', 'not', 'not yet yours', 130]]) { put(p, st, x, 53); write(s, t, x + (p === 'language' ? 28 : 22), 54, 17, CREAM, { heavy: 700 }); x += n + 14; } write(s, 'Map', 1290, 46, 20, CREAM, { to: () => w.go('where'), line: true, says: 'See them on the map' }); } else {
    const c = night(s) ? CREAM : NAVY; [['home', '1', 'a day at home', 20, 168], ['water', 'is', 'water in the work', 160, 168], ['language', 'hers', 'your language', 20, 194], ['language', 'not', 'not yet yours', 160, 194]].forEach(([p, st, t, x, y]) => { put(p, st, x, y); write(s, t, x + (p === 'language' ? 30 : 24), y, 15.5, c, { heavy: 700 }); });
    write(s, 'Map', 328, 184, 17, c, { to: () => w.go('where'), line: true, says: 'See them on the map' });
  }
  let y = desk ? 200 : 372;
  for (const [g, states, title] of GROUPS) {
    const js = order.filter((j) => states.includes(R.standing(j, today))); if (!js.length) continue;
    if (g !== 'worth') put('line', 'rest', desk ? 720 : 290, desk ? y - 19 : y);
    write(s, title, desk ? 24 : 20, desk ? y + 10 : y + 26, desk ? 20 : 21, red);
    const go = (j, x, yy) => () => w.go(j.id, [x, yy]), says = (j) => `${j.company}, ${j.city}. ${R.page(j, today, R.clock()).head}. ${j.from} to ${j.to} euros`;
    if (!desk) {
      y += 46;
      for (const j of js) { const x = payX((j.from + j.to) / 2000), size = Math.min(16.5, (16.5 * 146) / wideOf(j.company, 16.5)); lay(j, R.standing(j, today), x, y + 36); write(s, j.company, 20, y + 18, size, name); marks(j, 20, y + 40); patch(s, 0, y, 390, 54, says(j), go(j, 60, y + 20)); y += 54; }
      y += 12;
    } else {
      const rows = [];
      for (const j of [...js].sort((a, b) => a.from + a.to - b.from - b.to)) {
        const m = (j.from + j.to) / 2000, x = payX(m), nw = wideOf(j.company, 16.5), wide = nw + 16 + (j.homeDays ? j.homeDays * 9 + 12 : 0) + (j.water ? 22 : 0) + 22, left = x - 32 - wide > 150 && m < 54, a = left ? x - 32 - wide : x - 28, b = left ? x + 28 : x + 32 + wide;
        let r = rows.findIndex((R_) => R_.every(([c, d]) => b < c - 10 || a > d + 10)); if (r < 0) r = rows.push([]) - 1; rows[r].push([a, b]);
        const yy = y + r * 31, q = left ? x - 26 - wide : x + 26; lay(j, R.standing(j, today), x, yy + 13); write(s, j.company, q, yy + 4, 16.5, name); marks(j, q + nw + 14, yy + 5); patch(s, a, yy - 14, b - a, 30, says(j), go(j, x, yy));
      }
      y += rows.length * 31 + 10;
    }
  }
  said(s, 'Which are worth it, and why', ['Best at the top.']);
}

async function weeks(s, w) {
  const f = folder('weeks'), all = await mapOf(f), P = (await spotsOf(f))[form(s)], put = layer_(s, all, P.home), desk = form(s) === 'desk', { R, jobs, today } = w, dark = night(s);
  s.words('title', 'The next four weeks'); s.words('under', desk ? null : 'What to write, and what closes'); toToday(s, w);
  let x = desk ? 420 : 20; const y0 = desk ? 46 : 122; // what the four things mean
  for (const [k, t, n] of [['write', 'write', 86], ['closes', 'closes', 82], ['talk', 'talk', 70], ['ask', 'ask again', 100]]) { put(k, 'day', x + 8, y0 + 6, { size: 0.8 }); write(s, t, x + 24, y0 + 1, desk ? 18 : 15.5, desk || dark ? CREAM : NAVY, { heavy: 700 }); x += n + (desk ? 40 : 6); }
  put('today', 'is', ...(desk ? [P.days[0].cell[0] + 86, P.days[0].cell[1] + 17] : [62, P.days[0].cell[1] + 40]));
  const events = R.calendar(jobs, today).filter((e) => !(e.kind === 'closes' && R.standing(e.job, today) === 'no')), KIND = { letter: 'write', message: 'write', sketch: 'write', talk: 'talk', closes: 'closes', ask: 'ask' }, TELL = { letter: 'write to', message: 'send the message to', sketch: 'the sketch for', talk: 'talk with', closes: 'closes:', ask: 'ask how it stands:' };
  P.days.forEach((day, d) => {
    const on = R.plus(today, d), [a, b] = day.cell; if (d && R.weekday(on) === 'Monday') put('week', 'begins', ...(desk ? [a - 9, b + 4] : [270, b]));
    const tint = (text) => { const e = document.createElement('span'); e.textContent = text; if (!desk && d) e.style.color = CREAM; return e; };
    s.words(`weekday.${d}`, tint(R.weekday(on).slice(0, 3))); s.words(`date.${d}`, tint(String(+on.slice(8))));
    const ev = events.filter((e) => e.on === on), rank = { talk: 0, letter: 1, sketch: 2, message: 2, ask: 3, closes: 4 }; ev.sort((p, q) => rank[p.kind] - rank[q.kind]);
    ev.slice(0, 4).forEach((e, i) => {
      const [u, v] = desk ? [day.items[i][0], day.items[0][1] + i * (ev.length > 3 ? 27 : 31)] : ev.length === 1 ? day.alone : ev.length === 2 ? day.one_or_two[i] : day.items[i], wide = desk ? 142 : ev.length < 3 ? 210 : 84;
      put(KIND[e.kind], 'day', u, v, { size: KIND[e.kind] === 'closes' || e.kind === 'talk' ? 0.66 : 0.9 });
      let short = e.job.company.split(',')[0]; if (wideOf(short, 13) > wide - 6) short = short.replace(/ (Studio|Office|Partners?|Fläche)$/, ''); const size = Math.max(13, Math.min(desk ? 15.5 : 17, ((desk ? 15.5 : 17) * wide) / wideOf(short, desk ? 15.5 : 17)));
      write(s, e.kind === 'talk' && wide > 100 ? `${short} ${e.job.talk.at.slice(11)}` : short, u + 21, v - 4, size, dark ? CREAM : NAVY, { wide, heavy: e.kind === 'closes' ? 700 : 900 });
      patch(s, u - 14, v - 24, wide + 34, 34, `${R.weekday(on)}, ${R.date(on)}: ${TELL[e.kind]} ${e.job.company}, ${e.job.city}`, () => w.go(e.job.id, [u + 20, v]));
    });
  });
  said(s, 'The next four weeks', ['One letter a day, the nearest closing day first when time is short, otherwise the best job first.']);
}

const hours = (h) => { const m = Math.round((h % 1) * 60); return `${Math.floor(h)} h${m ? ` ${m} min` : ''}`; };
let chosen = null; // the post one had tapped, for the way back
async function where(s, w) {
  const f = folder('where'), all = await mapOf(f), P = (await spotsOf(f))[form(s)], put = layer_(s, all, P.piece_drawn_at), desk = form(s) === 'desk', { R, jobs, today } = w;
  s.words('title', 'Where they are'); s.words('under', 'from Bremen, by train'); toToday(s, w, desk && [360, 62]);
  const way = (j) => (j.where.train_hours ? hours(j.where.train_hours) : 'home');
  const tell = (j) => { chosen = j.id; s.words('chosen', `${j.company}, ${j.city}`); const e = document.createElement('button'); e.type = 'button'; e.className = 'plain'; e.textContent = `${j.where.train_hours ? `about ${way(j)} by train` : 'your own town'}. Open`; e.onclick = () => w.go(j.id, P.jobs[j.id].pile); s.words('hours', e); };
  for (const j of [...jobs].sort((a, b) => (P.jobs[a.id]?.pile[1] || 0) - (P.jobs[b.id]?.pile[1] || 0))) {
    const at = P.jobs[j.id]; if (!at) continue; const [x, y] = at.pile, st = R.standing(j, today), says = `${j.company}, ${j.city}, ${way(j)}`; put('pile', st, x, y);
    if (desk) { s.words(`name.${j.id}`, j.company); s.words(`hours.${j.id}`, way(j)); patch(s, x - 15, y - 30, 135, 42, says, () => w.go(j.id, [x, y])); } else patch(s, x - 15, y - 32, 30, 42, says, (e) => { s.el.querySelector('.patch[data-on]')?.removeAttribute('data-on'); e.currentTarget.dataset.on = ''; tell(j); });
  }
  if (!desk) tell(jobs.find((j) => j.id === chosen) || R.tasks(jobs, today, R.clock())[0]?.job || R.ranked(jobs, today)[0]);
  write(s, 'Sources', desk ? 1340 : 330, desk ? 872 : 122, desk ? 17 : 15, desk ? NAVY : CREAM, { to: () => sources(w), line: true, says: 'Where the facts and pictures come from' });
  said(s, 'Where they are', [`${jobs.length} jobs, with the way by train from Bremen.`]);
}

const STATE = { worth: 'Worth it', perhaps: 'Perhaps', no: 'Leave it', sent: 'Sent', talking: 'In talks', over: 'Over' };
async function jobPage(s, w, job) {
  const { R, jobs, today } = w, o = R.page(job, today, R.clock()), st = o.state, order = R.ranked(jobs, today), i = order.indexOf(job), k = (n) => (Math.round(n / 100) * 100).toLocaleString('en-GB'), f = folder('', job), data = await mapOf(f), told = await spotsOf(f);
  const T = { office: job.company, role: job.role, city: job.city, verdict: o.head, state: STATE[st], days: o.days, do: o.do, when: o.when || null,
    pay: `${k(job.from)} to ${k(job.to)}`, unit: 'euros a year', now: `yours now, ${k(job.now)}`, desk: job.work === 'site' ? 'On site, none at home' : job.homeDays ? `${5 - job.homeDays} day${job.homeDays === 4 ? '' : 's'} at a desk there` : 'All 5 days at a desk there', home: job.homeDays ? `${job.homeDays} at home` : null, note: job.note || null,
    'why.head': 'Why', why: o.why, 'watch.head': 'Watch out', watch: o.watch, 'ad.office': job.company, prev: order[i - 1]?.company.split(',')[0] || null, following: order[i + 1]?.company.split(',')[0] || null, all: '-',
    way: told.way || (job.city === 'Bremen' ? 'You are there already' : job.where.train_hours ? `${hours(job.where.train_hours)} by train` : 'Ask the timetable'), water: told.water || job.water || 'on land' };
  const link = (text, to, says) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'plain'; b.textContent = text; b.onclick = to; if (says) b.setAttribute('aria-label', says); return b; };
  if (T.prev) T.prev = link(T.prev, () => w.go(order[i - 1].id), `Before: ${T.prev}`); if (T.following) T.following = link(T.following, () => w.go(order[i + 1].id), `Next: ${T.following}`); T.all = link(`All ${jobs.length}`, () => w.go('worth'));
  const step = document.createElement('div'); step.append(o.step);
  o.drafts.forEach((q) => { const b = link(q.open, () => sheet(w, job, q)); b.classList.add('draft'); step.append(b); }); T.step = step;
  const ad = document.createElement('a'); ad.className = 'plain'; ad.textContent = job.link ? 'Open the ad' : 'Search for the ad'; ad.href = job.link || R.seek(job); ad.target = '_blank'; ad.rel = 'noopener'; ad.setAttribute('aria-label', `${ad.textContent}: ${job.company}, opens beside this page`); T['ad.role'] = ad; const find = () => ad.click();
  for (const [n, t] of Object.entries(T)) s.words(n, data.words[n] ? t : null);
  const has = data[s.view].pieces; if (has.pile) s.set('pile', st); if (has.next) { const now_ = has.next.states.today && (st === 'worth' || o.do === 'The call,' || o.do === 'The sketch'); s.set('next', now_ ? 'today' : 'resting'); s.tap('next', o.drafts[0] ? () => sheet(w, job, o.drafts[0]) : null); }
  if (told.scale) { // the page for a job without a picture of its own: pay and days are laid on as pieces
    const p = told[form(s)], X = (n) => p.scale.x40 + (Math.max(40, Math.min(100, n / 1000)) - 40) * p.scale.per_thousand; s.place('low', X(job.from), p.scale.y); s.place('high', X(job.to), p.scale.y); s.set('week', String(job.homeDays));
  }
  if (has.note) s.set('note', job.note ? 'rest' : null); s.tap('advert', find); label(s, 'advert', `Look for the advertisement of ${job.company}`); if (o.drafts[0]) label(s, 'next', `${o.do}. ${o.drafts[0].open}`);
  toToday(s, w, null, 40);
  said(s, `${job.company}, ${job.city}`, [`${job.role}. ${o.head}`]);
}

// One quiet place that says where facts and pictures come from
async function sources(w) {
  const places = await (await fetch('data/places.json')).json(), credits = await (await fetch('data/credits.json')).json().catch(() => []), rates = (await (await fetch('data/jobs.json')).json()).exchange_to_eur;
  const d = document.createElement('dialog'); d.className = 'sheet'; d.setAttribute('aria-labelledby', 'sheet-h');
  const add = (tag, text, to = d) => { const e = document.createElement(tag); e.textContent = text; to.append(e); return e; };
  add('h2', 'Sources').id = 'sheet-h';
  add('p', `Pay is before tax. Kroner and pounds are turned into euros at the rates in Nora's list: ${Object.entries(rates).map(([c, r]) => `${c} ${r}`).join(', ')}. Rents and taxes differ from country to country and are not in it.`);
  add('p', `Train times are the usual fast connection from Bremen, looked up on 24 December 2026, rounded to a quarter of an hour. Look at the timetable before you go.`);
  add('p', 'The places are drawn. For each city, one place worth a walk:');
  const ul = add('ul', ''); for (const [c, p] of Object.entries(places.places).sort()) { if (!p.place) continue; const li = add('li', '', ul), a = add('a', `${c}: ${p.place}`, li); a.href = p.place_source; a.target = '_blank'; a.rel = 'noopener'; li.append(`. ${p.place_line} `); if (p.train_source) { const b = add('a', 'Train', li); b.href = p.train_source; b.target = '_blank'; b.rel = 'noopener'; } }
  if (credits.length) { add('p', 'Photographs, map and letters by:'); const c = add('ul', ''); for (const q of credits) { const li = add('li', '', c); if (q.url) { const a = add('a', q.what, li); a.href = q.url; a.target = '_blank'; a.rel = 'noopener'; } else li.append(q.what); li.append(q.by ? `, ${q.by}` : ''); } }
  const row = add('div', ''); row.className = 'do'; const shut = add('button', 'Put it back', row); shut.type = 'button'; document.body.append(d);
  const closed = w.layer(() => { d.close(); d.remove(); }); shut.onclick = () => closed(); d.addEventListener('cancel', (e) => { e.preventDefault(); closed(); }); d.addEventListener('click', (e) => { if (e.target === d) closed(); }); const h = d.querySelector('h2'); h.tabIndex = -1; d.showModal(); h.focus(); d.scrollTop = 0;
}

export function lost(w) { // no net, and this page was never opened before
  const d = document.createElement('dialog'); d.className = 'sheet'; const h = document.createElement('h2'), p = document.createElement('p'), row = document.createElement('div'), b = document.createElement('button');
  h.textContent = 'No connection'; h.tabIndex = -1; p.textContent = 'This page has not been opened on this phone before. It comes as soon as you are online again.'; b.type = 'button'; b.textContent = 'All right'; row.className = 'do'; row.append(b); d.append(h, p, row); document.body.append(d);
  const closed = w.layer(() => { d.close(); d.remove(); }); b.onclick = () => closed(); d.addEventListener('cancel', (e) => { e.preventDefault(); closed(); }); d.showModal(); h.focus();
}
