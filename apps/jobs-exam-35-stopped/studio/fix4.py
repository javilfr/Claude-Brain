p='site/js/views.js'; t=open(p).read()
def r(a,b,c=1):
    global t
    assert t.count(a)==c,(t.count(a),a[:100]); t=t.replace(a,b)
r("export const folder = (r, job) => (job ? `img/job/${job.id}` : r ? `img/${r}` : HOME);","""let drawn = {}; // which jobs have a picture, and the pay and the days at home that were drawn into it
export const know = (d) => { drawn = d; };
const fits = (job) => { const d = drawn[job.id]; return !!d && d.city === job.city && d.from === job.from && d.to === job.to && d.homeDays === job.homeDays; };
export const folder = (r, job) => (job ? `img/job/${fits(job) ? job.id : 'new'}` : r ? `img/${r}` : HOME); // without one of its own, or when a drawn fact has changed: the page any job fits on""")
# home
r("const { jobs, today, R } = w, at = (await spotsOf(HOME))[s.view.split('-')[0]], list = R.tasks(jobs, today)","const { jobs, today, R } = w, time = R.clock(), at = (await spotsOf(HOME))[s.view.split('-')[0]], list = R.tasks(jobs, today, time)")
r("s.words('line', R.line(jobs, today));","s.words('line', R.line(jobs, today, time));")
a=t.index("  const short = (x) =>"); b=t.index("  for (const n of [1, 2, 3])"); t=t[:a]+"  const what = (t) => t.short;\n"+t[b:]
r("${R.line(jobs, today)}`]);","${R.line(jobs, today, time)}`]);")
r("filter((e) => e.kind === 'talk' || e.kind === 'sketch' ||","filter((e) => e.kind === 'talk' ||")
# sheet
a=t.index("export function sheet("); b=t.index("  copy.onclick"); t=t[:a]+'''export function sheet(w, job, draft) {
  const d = document.createElement('dialog'); d.className = 'sheet'; d.setAttribute('aria-labelledby', 'sheet-h');
  const make = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; return e; };
  const h = make('h2', draft.ask ? `Asking ${job.company} how it stands` : `To ${draft.to}`); h.id = 'sheet-h';
  const p = make('p', `A first draft ${LANG[draft.lang]}. Change what does not sound like you.`, 'aside'), text = make('div', draft.text, 'text'); text.lang = draft.lang;
  const row = make('div', '', 'do'), copy = make('button', 'Copy the words'), mail = make('a', 'Open in Mail'), shut = make('button', 'Put it back');
  copy.type = shut.type = 'button';
  mail.href = `mailto:?subject=${encodeURIComponent(draft.subject)}&body=${encodeURIComponent(draft.text)}`;
'''+t[b:]
r("navigator.clipboard.writeText(job.send)","navigator.clipboard.writeText(draft.text)")
# job page
a=t.index("  const { R, jobs, today } = w, st = R.standing(job, today)"); b=t.index("  const link = (text, to, says)")
t=t[:a]+'''  const { R, jobs, today } = w, o = R.page(job, today, R.clock()), st = o.state, order = R.ranked(jobs, today), i = order.indexOf(job), k = (n) => (Math.round(n / 100) * 100).toLocaleString('en-GB'), f = folder('', job), data = await mapOf(f), told = await spotsOf(f);
  const T = { office: job.company, role: job.role, city: job.city, verdict: o.head, state: STATE[st], days: o.days, do: o.do, when: o.when || null,
    pay: `${k(job.from)} to ${k(job.to)}`, unit: 'euros a year', now: `yours now, ${k(job.now)}`, desk: job.work === 'site' ? 'On site, none at home' : job.homeDays ? `${5 - job.homeDays} day${job.homeDays === 4 ? '' : 's'} at a desk there` : 'All 5 days at a desk there', home: job.homeDays ? `${job.homeDays} at home` : null, note: job.note || null,
    'why.head': 'Why', why: o.why, 'watch.head': 'Watch out', watch: o.watch, 'ad.office': job.company, prev: order[i - 1]?.company.split(',')[0] || null, following: order[i + 1]?.company.split(',')[0] || null, all: 'All 34',
    way: told.way || (job.city === 'Bremen' ? 'You are there already' : job.where.train_hours ? `${hours(job.where.train_hours)} by train` : 'Ask the timetable'), water: told.water || job.water || 'on land' };
'''+t[b:]
r("T.all = link('All 34'","T.all = link(`All ${jobs.length}`")
a=t.index("  const step = document.createElement('div'), open ="); b=t.index("  const find = () =>")
t=t[:a]+'''  const step = document.createElement('div'); step.append(o.step);
  o.drafts.forEach((q) => { const b = link(q.open, () => sheet(w, job, q)); b.classList.add('draft'); step.append(b); }); T.step = step;
'''+t[b:]
r("if (has.next) { s.set('next', ['worth', 'talking'].includes(st) && has.next.states.today ? 'today' : 'resting'); s.tap('next', drafts ? open : null); }","if (has.next) { const now_ = has.next.states.today && (st === 'worth' || o.do === 'The call,' || o.do === 'The sketch'); s.set('next', now_ ? 'today' : 'resting'); s.tap('next', o.drafts[0] ? () => sheet(w, job, o.drafts[0]) : null); }")
r("if (drafts) label(s, 'next', kind);","if (o.drafts[0]) label(s, 'next', `${o.do}. ${o.drafts[0].open}`);")
r("[`${job.role}. ${(job.head || '').replace(/\\.$/, '')}.`]","[`${job.role}. ${o.head}`]")
t=t.replace("  if (has.note) s.set('note'","""  if (told.scale) { // the page for a job without a picture of its own: pay and days are laid on as pieces
    const p = told[form(s)], X = (n) => p.scale.x40 + (Math.max(40, Math.min(100, n / 1000)) - 40) * p.scale.per_thousand; s.place('low', X(job.from), p.scale.y); s.place('high', X(job.to), p.scale.y); s.set('week', String(job.homeDays));
  }
  if (has.note) s.set('note'""",1)
r("${e.kind === 'talk'","${e.kind === 'talk'") if False else None
r("s.mine?.forEach((off) => off()); s.mine = [];\n","s.mine?.forEach((off) => off()); s.mine = [];\n")
open(p,'w').write(t)
p='site/js/app.js'; t=open(p).read()
r("const [data, judged, places] = await Promise.all(['data/jobs.json', 'data/judged.json', 'data/places.json'].map(get));","const [data, judged, places, drawn] = await Promise.all(['data/jobs.json', 'data/judged.json', 'data/places.json', 'data/drawn.json'].map(get)); V.know(drawn);")
r("let today = R.bremen(), here = null,","const stamp = () => `${R.bremen()} ${R.tasks(jobs, R.bremen(), R.clock()).map((t) => t.kind + t.job.id + t.short)}`; // what a morning looks like: when it changes, the page draws itself anew\nlet today = R.bremen(), mark = stamp(), here = null,")
r("was.day === today) return;","was.day === mark) return;")
r("here = { r, s, el, day: today };","here = { r, s, el, day: mark };")
r("spot && was.day === today)","spot && was.day === mark)")
r("el.hidden = !!was; document.body.append(el);\n  const job = jobs.find((j) => j.id === r), s = await scene(el, V.folder(r, job));","el.hidden = !!was; document.body.append(el);\n  const job = jobs.find((j) => j.id === r); let s;\n  try { s = await scene(el, V.folder(r, job)); } catch (e) { el.remove(); if (!was) throw e; V.lost(world); history.replaceState(null, '', was.r ? `#/${was.r}` : '#/'); return; }")
r("  const d = R.bremen(); if (d !== today) { today = d; turn(); }\n","  tick();\n")
r("// A page left open wakes up","const tick = () => { const m = stamp(); if (m !== mark) { mark = m; today = R.bremen(); turn(); } };\nsetInterval(tick, 30000); // midnight in Bremen, and the end of a talk\n// A page left open wakes up")
t+='''// So that a tap works in the tram too: what she needs now is fetched once in the quiet after opening, the pictures of this screen's own form
if (navigator.serviceWorker && location.protocol === 'https:' && !navigator.connection?.saveData) setTimeout(async () => {
  try {
    await navigator.serviceWorker.ready; const files = await get('data/files.json'), form = here.s.view, want = ['worth', 'weeks', 'where', ...R.ranked(jobs, today).filter((j) => ['worth', 'talking', 'sent'].includes(R.standing(j, today))).map((j) => V.folder('', j).slice(4))];
    for (const f of files) if (want.some((w) => f.startsWith(`img/${w}/`)) && (/\\.json$/.test(f) ? !/night/.test(f) || /night/.test(form) : f.endsWith('.avif') && f.split('/').pop().startsWith(form) && (/night/.test(form) || !/night/.test(f)))) if (!(await caches.match(f))) await fetch(f);
  } catch { /* another time */ }
}, 6000);
'''
open(p,'w').write(t)
p='site/js/views.js'; t=open(p).read()
t+='''
export function lost(w) { // no net, and this page was never opened before
  const d = document.createElement('dialog'); d.className = 'sheet'; const h = document.createElement('h2'), p = document.createElement('p'), row = document.createElement('div'), b = document.createElement('button');
  h.textContent = 'No connection'; h.tabIndex = -1; p.textContent = 'This page has not been opened on this phone before. It comes as soon as you are online again.'; b.type = 'button'; b.textContent = 'All right'; row.className = 'do'; row.append(b); d.append(h, p, row); document.body.append(d);
  const closed = w.layer(() => { d.close(); d.remove(); }); b.onclick = () => closed(); d.addEventListener('cancel', (e) => { e.preventDefault(); closed(); }); d.showModal(); h.focus();
}
'''
open(p,'w').write(t)
p='tools/build.mjs'; t=open(p).read()
r("const all = fs.readdirSync(site","""// what was drawn into each job's picture; a changed fact sends that job to the page any job fits on until it is drawn again
const drawn = {}; for (const id of fs.readdirSync(path.join(site, 'img/job'))) { const f = path.join(site, 'img/job', id, 'spots.json'); if (id !== 'new' && fs.existsSync(f)) drawn[id] = JSON.parse(fs.readFileSync(f)).drawn; }
fs.writeFileSync(path.join(site, 'data/drawn.json'), JSON.stringify(drawn));
fs.rmSync(path.join(site, 'data/files.json'), { force: true });
const all = fs.readdirSync(site""")
r("const hash =","fs.writeFileSync(path.join(site, 'data/files.json'), JSON.stringify(all.filter((f) => f.startsWith('img/')))); all.push('data/files.json');\nconst hash =")
r(".replace('__CORE__'",".replace('__ALL__', JSON.stringify(all)).replace('__CORE__'")
open(p,'w').write(t)
open('tools/sw.tmpl.js','w').write('''// The net first, for pictures too, so that a change is seen at once; without a net the last copy. One store that outlives a release: only what is gone leaves it.
// Version __V__
const S = 'nora', CORE = __CORE__, ALL = new Set(__ALL__);
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil(caches.open(S).then((c) => Promise.allSettled(CORE.map((f) => c.add(new Request(f, { cache: 'no-cache' })))))); });
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  const c = await caches.open(S), root = new URL('./', location).href;
  for (const q of await c.keys()) { const f = decodeURIComponent(q.url.split('?')[0].slice(root.length)); if (f && !ALL.has(f)) await c.delete(q); }
  await self.clients.claim();
})()));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(S), had = await c.match(e.request, { ignoreSearch: true }), slow = new AbortController(), t = setTimeout(() => slow.abort(), had ? 4000 : 30000);
    try { const r = await fetch(e.request, { signal: slow.signal, cache: 'no-cache' }); if (r.ok) c.put(e.request, r.clone()); return r; }
    catch { return had || (e.request.mode === 'navigate' && (await c.match('./'))) || Response.error(); }
    finally { clearTimeout(t); }
  })());
});
''')
p='tools/join.py'; t=open(p).read()
r("json.dump({n: w[n]['text'] for n in ('way', 'water') if n in w}, open(to + '/spots.json', 'w'), ensure_ascii=False)","j = json.load(open(views + '/make/facts.json')); j = j[k[4:]] if isinstance(j, dict) else next(x for x in j if x['id'] == k[4:])\n        json.dump({**{n: w[n]['text'] for n in ('way', 'water') if n in w}, 'drawn': {n: j[n] for n in ('from', 'to', 'homeDays', 'city')}}, open(to + '/spots.json', 'w'), ensure_ascii=False)")
r("    if k.startswith('job/'):","    if k.startswith('job/') and k != 'job/new':")
open(p,'w').write(t)
import json,glob
F=json.load(open('/tmp/nora/views/make/facts.json')); F=F if isinstance(F,dict) else {x['id']:x for x in F}
for f in glob.glob('site/img/job/*/spots.json'):
    i=f.split('/')[-2]; d=json.load(open(f)); d['drawn']={n:F[i][n] for n in('from','to','homeDays','city')}; json.dump(d,open(f,'w'),ensure_ascii=False)
