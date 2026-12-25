// The wall. On a phone each series is a strip one pushes along with the thumb; on a computer scrolling walks along one long wall.
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const wide = matchMedia('(min-width:900px) and (min-height:560px)'), calm = matchMedia('(prefers-reduced-motion:reduce)');
const track = $('.track'), rooms = $$('.room'), figures = $$('.strip figure'), marks = $$('.map [data-p]'), here = $('.here'), names = $$('.names a');
const store = { get: (k) => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch { /* a private window */ } } };
const smooth = () => (calm.matches ? 'auto' : 'smooth');
document.body.classList.add('js');

let W = 1, spots = [];
const measure = () => {
  W = $('.room').offsetHeight - (wide.matches ? $('.mini').offsetHeight : 0);
  spots = figures.map((f) => ({ f, x: f.offsetLeft, w: f.offsetWidth }));
  if (wide.matches) { const at = track.getBoundingClientRect().left; spots = figures.map((f) => { const b = f.getBoundingClientRect(); return { f, x: b.left - at, w: b.width }; }); }
};
const light = (room, slug) => { for (const m of marks) if (room.contains(m)) m.classList.toggle('now', m.dataset.p === slug); };
const nearest = (list, x) => list.reduce((a, b) => (Math.abs(b.x + b.w / 2 - x) < Math.abs(a.x + a.w / 2 - x) ? b : a));

// ---------- computer
const walk = () => {
  if (!wide.matches) { track.style.transform = ''; return; }
  const x = Math.min(scrollY, track.scrollWidth - innerWidth), mid = (x + innerWidth / 2) / W;
  track.style.transform = `translate3d(${-x}px,0,0)`;
  here.style.width = `calc(${innerWidth / W}*var(--m))`; here.style.transform = `translateX(calc(${x / W}*var(--m)))`;
  const room = rooms.find((r) => mid < +r.dataset.end) || rooms.at(-1), c = getComputedStyle(room);
  document.body.style.setProperty('--now', c.getPropertyValue('--wall')); document.body.style.setProperty('--nowink', c.getPropertyValue('--ink'));
  names.forEach((n) => n.classList.toggle('now', n.hash === `#${room.id}`));
};
// the walk is moved here step by step, so that the wall and the page never come apart on the way
let walking = 0;
const glide = (to, how) => {
  cancelAnimationFrame(walking); to = Math.max(0, Math.min(to, document.documentElement.scrollHeight - innerHeight));
  if (how === 'auto') return scrollTo(0, to);
  const from = scrollY, far = Math.abs(to - from), ms = Math.min(1100, 380 + far / 12); let start = 0;
  const step = (now) => { start ||= now; const t = Math.min(1, (now - start) / ms), q = t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2; scrollTo(0, from + (to - from) * q); walk(); if (t < 1) walking = requestAnimationFrame(step); };
  walking = requestAnimationFrame(step);
};
for (const ev of ['wheel', 'pointerdown', 'touchstart']) addEventListener(ev, () => cancelAnimationFrame(walking), { passive: true, capture: true });
const goTo = (slug, how = smooth()) => {
  const f = document.getElementById(slug); if (!f) return;
  if (wide.matches) {
    const s = spots.find((q) => q.f === f);
    return glide(s ? s.x + s.w / 2 - innerWidth / 2 : +f.dataset.x * W, how);
  }
  if (f.matches('.room')) return f.scrollIntoView({ behavior: how });
  const strip = f.parentElement;
  strip.scrollTo({ left: f.offsetLeft + f.offsetWidth / 2 - strip.clientWidth / 2 - strip.offsetLeft, behavior: how });
  const b = strip.getBoundingClientRect();
  if (b.top < -40 || b.bottom > innerHeight + 40) scrollBy({ top: b.top - 24, behavior: how });
};
addEventListener('wheel', (ev) => { if (wide.matches && !ev.ctrlKey && Math.abs(ev.deltaX) > Math.abs(ev.deltaY)) { ev.preventDefault(); scrollBy(0, ev.deltaX); } }, { passive: false });
addEventListener('keydown', (ev) => {
  if (!wide.matches || ev.altKey || ev.ctrlKey || ev.metaKey || (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft')) return;
  ev.preventDefault();
  const mid = scrollY + innerWidth / 2, on = spots.map((s) => s.x + s.w / 2);
  const i = ev.key === 'ArrowRight' ? on.findIndex((c) => c > mid + 8) : on.findLastIndex((c) => c < mid - 8);
  if (i >= 0) glide(on[i] - innerWidth / 2, smooth());
  else glide(ev.key === 'ArrowRight' ? 1e7 : 0, smooth());
});
let by = ''; // a link reached with the keyboard comes into view, one that was clicked stays where it is
addEventListener('pointerdown', () => { by = 'hand'; }, true); addEventListener('keydown', () => { by = 'keys'; }, true);
track.addEventListener('focusin', (ev) => {
  if (!wide.matches || by !== 'keys') return;
  const f = ev.target.closest('figure[id]'); if (f) return goTo(f.id, 'auto');
  const b = ev.target.getBoundingClientRect(); if (b.right > innerWidth || b.left < 0) scrollBy(0, b.left - innerWidth / 3);
});

// ---------- the small wall, the names and the marks on the maps lead to a photograph
document.addEventListener('click', (ev) => {
  const to = ev.target.closest('[data-to]'), name = ev.target.closest('.names a'), land = ev.target.closest('.land');
  if (land) { ev.preventDefault(); glide(+land.dataset.x * W - 60, smooth()); return; }
  if (name) { ev.preventDefault(); goTo(name.hash.slice(1)); return; }
  if (to) {
    if (ev.metaKey || ev.ctrlKey) return;
    ev.preventDefault();
    const all = to.dataset.to.split(' '), now = $('.now[data-p]', to), i = now ? all.indexOf(now.dataset.p) : -1;
    goTo(all[(i + 1) % all.length]);
    if (wide.matches) light(to.closest('.room') || document.body, all[(i + 1) % all.length]);
    return;
  }
  const img = $('img', ev.target.closest('.strip figure a') || document.createElement('i'));
  if (img) img.style.viewTransitionName = 'photo'; // the photograph itself goes over to its page
});

// ---------- phone: the mark on the map goes along with the thumb
for (const strip of $$('.strip')) {
  const room = strip.parentElement, mine = $$('figure', strip); let wait = 0;
  const seen = () => { wait = 0; if (wide.matches) return; const x = strip.scrollLeft + strip.clientWidth / 2 + strip.offsetLeft; light(room, nearest(mine.map((f) => ({ f, x: f.offsetLeft, w: f.offsetWidth })), x).f.id); };
  strip.addEventListener('scroll', () => { wait ||= requestAnimationFrame(seen); }, { passive: true });
  seen();
  // the photographs further along are fetched before the thumb gets there
  new IntersectionObserver((es, io) => { if (es.some((q) => q.isIntersecting)) { io.disconnect(); $$('img', wide.matches ? strip : room).forEach((m) => { if (wide.matches || !m.closest('.desk')) m.loading = 'eager'; }); } }, { rootMargin: '100% 0px' }).observe(strip);
}
if (wide.matches) addEventListener('load', () => { const rest = $$('.strip img, .map.desk img, .prints img'); const next = () => { const m = rest.shift(); if (!m) return; m.loading = 'eager'; if (m.complete) next(); else { m.onload = next; m.onerror = next; } }; next(); next(); next(); });

// ---------- where one was
const keep = () => store.set('wall', { y: scrollY / (wide.matches ? W : 1), wide: wide.matches, strips: $$('.strip').map((s) => s.scrollLeft) });
addEventListener('pagehide', keep);
// whoever went on from photograph to photograph comes back to the last one, not to the first
const last = () => {
  const f = document.getElementById(store.get('last')); store.set('last', null); if (!f) return;
  const b = f.getBoundingClientRect(), x = b.left + b.width / 2; if (x < 0 || x > innerWidth || b.bottom < 60 || b.top > innerHeight - 60) goTo(f.id, 'auto');
};
const begin = () => {
  measure();
  const was = store.get('wall'), kind = performance.getEntriesByType('navigation')[0]?.type, slug = decodeURIComponent(location.hash.slice(1));
  history.scrollRestoration = 'manual';
  if (was && !wide.matches && (kind === 'back_forward' || slug)) $$('.strip').forEach((s, i) => { s.scrollLeft = was.strips?.[i] || 0; });
  if (kind === 'back_forward' && was && was.wide === wide.matches) scrollTo(0, was.y * (wide.matches ? W : 1));
  else if (slug) goTo(slug, 'auto');
  walk(); if (kind === 'back_forward') last(); else store.set('last', null); walk();
};
begin();
addEventListener('scroll', () => walk(), { passive: true });
let size = innerWidth, kind = wide.matches;
addEventListener('resize', () => {
  if (innerWidth === size && !wide.matches) return; // only the bars of the browser came or went
  const at = kind && wide.matches ? scrollY / W : null; size = innerWidth; kind = wide.matches; measure(); if (at !== null) scrollTo(0, at * W); walk();
});
addEventListener('hashchange', () => goTo(decodeURIComponent(location.hash.slice(1))));
document.fonts?.ready.then(() => { if (wide.matches) measure(); });

// the photograph one comes back from finds its place on the wall
addEventListener('pagereveal', async (ev) => {
  if (!ev.viewTransition) return;
  const slug = (window.navigation?.activation?.from?.url || '').split('/').pop().replace(/(\.html)?([?#].*)?$/, ''), img = slug && $(`figure[id="${CSS.escape(slug)}"] img`);
  const b = img && img.getBoundingClientRect();
  if (!b || b.bottom < 0 || b.top > innerHeight || b.right < 0 || b.left > innerWidth) return;
  img.style.viewTransitionName = 'photo'; await ev.viewTransition.finished.catch(() => {}); img.style.viewTransitionName = '';
});
addEventListener('pageshow', (ev) => { if (ev.persisted) last(); if (ev.persisted) $$('.strip img').forEach((m) => { m.style.viewTransitionName = ''; }); });
