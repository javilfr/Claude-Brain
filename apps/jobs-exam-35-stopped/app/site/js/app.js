import { scene, travel } from './scene.js';
import { leaf, layer } from './leaf.js';
import * as R from './rules.js';
import * as V from './views.js';

const get = async (f) => (await fetch(f, { cache: 'no-cache' })).json();
const [data, judged, places, drawn] = await Promise.all(['data/jobs.json', 'data/judged.json', 'data/places.json', 'data/drawn.json'].map(get)); V.know(drawn);
await Promise.all(['700 20px Overlock', '900 20px Overlock', '400 20px "Delicious Handrawn"'].map((f) => document.fonts.load(f, 'Aäøč'))).catch(() => {});
const jobs = R.read(data, judged, places);
const stamp = () => `${R.bremen()} ${R.tasks(jobs, R.bremen(), R.clock()).map((t) => t.kind + t.job.id + t.short)}`; // what a morning looks like: when it changes, the page draws itself anew
let today = R.bremen(), mark = stamp(), here = null, busy = Promise.resolve();
const scrolled = {}; // where one stood in a view, so that the way back ends there

const go = (to, from) => { if (from) V.lit(from); location.hash = to ? `#/${to}` : '#/'; };
const world = { jobs, get today() { return today; }, go, R, layer };
const route = () => { const r = decodeURIComponent(location.hash.replace(/^#\/?/, '')); return ['worth', 'weeks', 'where'].includes(r) || jobs.some((j) => j.id === r) ? r : ''; };
const depth = (r) => (r === '' ? 0 : ['worth', 'weeks', 'where'].includes(r) ? 1 : 2);

async function show(first) {
  const r = route(), was = here; if (was && was.r === r && was.day === mark) return;
  if (was) { scrolled[was.r] = scrollY; }
  const el = document.createElement('main'); el.className = `view ${depth(r) === 2 ? 'job' : r || 'home'}`; el.hidden = !!was; document.body.append(el);
  const job = jobs.find((j) => j.id === r); let s;
  try { s = await scene(el, V.folder(r, job)); } catch (e) { el.remove(); if (!was) throw e; V.lost(world); history.replaceState(null, '', was.r ? `#/${was.r}` : '#/'); return; }
  await V.fill(r, s, world, job); el.dataset.filled = r;
  el.addEventListener('view', () => V.fill(r, s, world, job));
  here = { r, s, el, day: mark };
  document.title = job ? `${job.company}, ${job.city}` : { '': "Nora's Next Job", worth: 'Which are worth it', weeks: 'Four weeks', where: 'Where they are' }[r];
  if (was) {
    const back = depth(r) < depth(was.r), same = depth(r) === depth(was.r) && depth(r) === 2, spot = V.spot(back ? s : was.s, back ? was.r : r);
    el.hidden = false; if (back) scrollTo(0, scrolled[r] || 0); else scrollTo(0, 0);
    if (!same && spot && was.day === mark) { el.hidden = true; if (back) await travel(was.s, s, ...spot, true); else await travel(was.s, s, ...spot); }
    was.el.remove(); el.hidden = false; scrollTo(0, back ? scrolled[r] || 0 : 0);
    dispatchEvent(new Event('resize'));
  }
  if (job) { const all = R.ranked(jobs, today), i = all.indexOf(job); leaf({ page: el, prev: all[i - 1] && `#/${all[i - 1].id}`, next: all[i + 1] && `#/${all[i + 1].id}`, up: '#/worth' }); } else leaf(r ? { page: el, up: '#/' } : {});
  if (!first) { const h = el.querySelector('h1'); h?.focus({ preventScroll: true }); }
}
const turn = () => { busy = busy.then(() => show()).catch((e) => { console.error(e); }); };
addEventListener('hashchange', turn);
history.scrollRestoration = 'manual';
await show(true);
document.documentElement.dataset.ready = '';
const tick = () => { const m = stamp(); if (m !== mark) { mark = m; today = R.bremen(); turn(); } };
setInterval(tick, 30000); // midnight in Bremen, and the end of a talk
// A page left open wakes up on the right day and takes what is new
addEventListener('visibilitychange', async () => {
  if (document.hidden) return;
  tick();
  try { const fresh = JSON.stringify(await get('data/jobs.json')) + JSON.stringify(await get('data/judged.json')); if (fresh !== JSON.stringify(data) + JSON.stringify(judged)) location.reload(); } catch { /* without a net it stays as it is */ }
});
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});
// So that a tap works in the tram too: what she needs now is fetched once in the quiet after opening, the pictures of this screen's own form
if (navigator.serviceWorker && location.protocol === 'https:' && !navigator.connection?.saveData) setTimeout(async () => {
  try {
    await navigator.serviceWorker.ready; const files = await get('data/files.json'), form = here.s.view, want = ['worth', 'weeks', 'where', ...R.ranked(jobs, today).filter((j) => ['worth', 'talking', 'sent'].includes(R.standing(j, today))).map((j) => V.folder('', j).slice(4))];
    for (const f of files) if (want.some((w) => f.startsWith(`img/${w}/`)) && (/\.json$/.test(f) ? !/night/.test(f) || /night/.test(form) : f.endsWith('.avif') && f.split('/').pop().startsWith(form) && (/night/.test(form) || !/night/.test(f)))) if (!(await caches.match(f))) await fetch(f);
  } catch { /* another time */ }
}, 6000);
