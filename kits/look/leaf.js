// What a hand expects and nobody asks for: leafing by a stroke of the thumb and by the arrow keys, Back that closes what lies open,
// and a way back that ends at the line one came from. Copy this file into the app; it needs nothing.
//
//   import { leaf, layer, wayBack } from './leaf.js';
//   leaf({ page: document.querySelector('main'), prev: '#/lot/1', next: '#/lot/3', up: '#/' });
//       on every page that has neighbours; an address or a function of your router. `page` moves with the thumb: the thing, without the bars that stay.
//       One page leafs at a time: the next call takes the place of the last one, and leaf() ends it (in React: call it in useEffect and return what it returns).
//   const closed = layer(() => sheet.remove());
//       when something opens over the page: a photograph, a sheet, a filter. Your own close button calls closed().
//   wayBack(document.querySelector('a.all'));
//       the link to the list.
//
// Leafing replaces the page in the history: after seven leaves one Back still leads to the list. A stroke that starts at the edge of the screen
// belongs to the phone, one on a map, a slider or a row that scrolls sideways to that thing (mark others with data-own-touch).
// The names of both neighbours still stand at the foot of the page: a stroke is found only by those who try it.

const keep = { get: (k) => { try { return sessionStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { sessionStorage.setItem(k, v); } catch { /* a private window */ } } };
const full = (to) => new URL(to, document.baseURI).href;
const plain = (url) => (url || '').replace(/index\.html(?=$|[?#])/, '').replace(/#$/, ''); // "/" and "/index.html" are one page
const here = (url) => url.split('#')[0] === location.href.split('#')[0];
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const shift = (page, d, slow) => { page.style.transition = slow ? 'transform .22s cubic-bezier(.2,.7,.3,1)' : 'none'; page.style.transform = d ? `translateX(${d}px)` : ''; };
const arrive = (page, way) => { if (calm()) return; shift(page, way * innerWidth * 0.3); page.getBoundingClientRect(); shift(page, 0, true); }; // from the side it lay on

function go(to, way) {
  if (typeof to === 'function') return to(way);
  const url = full(to), from = keep.get(`came:${location.href}`);
  if (from) keep.set(`came:${url}`, from); // the list stays what it was, however far one leafs
  if (!here(url)) keep.set('leafed', String(way));
  location.replace(url);
}

const ownTouch = (e, page) => {
  for (let a = e; a && a !== page.parentElement; a = a.parentElement) {
    if (a.matches('input, textarea, select, canvas, iframe, video, audio, [contenteditable], [data-own-touch], .maplibregl-map, .mapboxgl-map, .leaflet-container')) return true;
    if (a !== page && a.scrollWidth > a.clientWidth + 4 && /auto|scroll/.test(getComputedStyle(a).overflowX)) return true;
  }
  return false;
};

let end = null;
export function leaf({ page = document.body, prev, next, up } = {}) {
  if (end) end();
  if (!prev && !next && !up) return () => {};
  let x = 0, y = 0, t = 0, far = 0, whose = '';
  const turn = (way) => {
    const to = way > 0 ? next : prev, stays = typeof to === 'function' || here(full(to));
    go(to, way);
    if (stays) requestAnimationFrame(() => requestAnimationFrame(() => arrive(page, way)));
    else setTimeout(() => shift(page, 0), 1500); // the other page did not come
  };
  const start = (e) => {
    const f = e.touches[0];
    whose = e.touches.length > 1 || (window.visualViewport && visualViewport.scale > 1.02) || f.clientX < 24 || f.clientX > innerWidth - 24 || ownTouch(e.target, page) ? 'theirs' : '';
    [x, y, t, far] = [f.clientX, f.clientY, e.timeStamp, 0];
  };
  const drop = () => { if (far) shift(page, 0, true); far = 0; whose = 'theirs'; };
  const move = (e) => {
    if (whose === 'theirs') return;
    if (e.touches.length > 1) return drop();
    const dx = e.touches[0].clientX - x, dy = e.touches[0].clientY - y;
    if (!whose && Math.hypot(dx, dy) > 9) whose = Math.abs(dx) > Math.abs(dy) * 1.4 ? 'ours' : 'theirs'; // down the page stays the browser's
    if (whose !== 'ours') return;
    far = dx;
    if (!calm()) shift(page, (dx < 0 ? next : prev) ? dx * 0.85 : dx * 0.2); // where nothing follows it gives a little and springs back
  };
  const lift = (e) => {
    if (whose !== 'ours') return;
    const way = far < 0 ? 1 : -1, quick = Math.abs(far) > 36 && Math.abs(far) / Math.max(1, e.timeStamp - t) > 0.35;
    if (!(way > 0 ? next : prev) || (Math.abs(far) < innerWidth * 0.24 && !quick)) return drop();
    whose = 'theirs';
    if (calm()) return turn(way);
    shift(page, -way * innerWidth, true);
    setTimeout(() => turn(way), 140);
  };
  const key = (e) => {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || layers.length) return;
    if (e.target.closest && e.target.closest('input, textarea, select, video, audio, [contenteditable], [role=slider], [role=tab], [role=option], [data-own-touch]')) return;
    const way = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (way && (way > 0 ? next : prev)) { e.preventDefault(); turn(way); } else if (e.key === 'Escape' && up) { e.preventDefault(); back(up); }
  };
  const was = page.style.touchAction, on = { touchstart: start, touchmove: move, touchend: lift, touchcancel: drop };
  page.style.touchAction = 'pan-y pinch-zoom';
  for (const n of Object.keys(on)) page.addEventListener(n, on[n], { passive: true });
  addEventListener('keydown', key);
  if (keep.get('leafed')) { arrive(page, Number(keep.get('leafed'))); keep.set('leafed', ''); }
  const mine = () => {
    for (const n of Object.keys(on)) page.removeEventListener(n, on[n]);
    removeEventListener('keydown', key);
    page.style.touchAction = was;
    if (end === mine) end = null;
  };
  return (end = mine);
}

// What lies open over the page is one step of its own: Back, the stroke from the edge and Escape close it, and the page under it stays where it was.
const layers = [];
export function layer(close) {
  const me = { close };
  layers.push(me);
  history.pushState({ ...history.state, layer: layers.length }, '');
  return () => { if (layers.includes(me)) history.back(); };
}
addEventListener('popstate', () => { const l = layers.pop(); if (l) l.close(); });
addEventListener('pageshow', (e) => { if (e.persisted) while (layers.length) layers.pop().close(); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && layers.length && !e.defaultPrevented) { e.preventDefault(); history.back(); } });

// A link to the list one came from goes back to it instead of opening it anew, so that it stands at the line one had tapped.
function back(to) {
  if (typeof to === 'function') return to(0);
  const url = full(to), it = plain(url), nav = window.navigation, at = nav && nav.currentEntry ? nav.currentEntry.index : -1;
  const was = at > 0 ? nav.entries().slice(0, at).reverse().find((q) => plain(q.url) === it) : null;
  if (was) nav.traverseTo(was.key);
  else if (at < 0 && plain(keep.get(`came:${location.href}`)) === it) history.back(); // a browser that does not tell what lies behind
  else location.href = url;
}
export function wayBack(link) {
  link.addEventListener('click', (e) => { if (!e.defaultPrevented && !e.metaKey && !e.ctrlKey && !e.shiftKey && e.button === 0) { e.preventDefault(); back(link.href); } });
}
const linkOf = (e) => { const a = e.target.closest && e.target.closest('a[href]'); return a && !a.target && a.origin === location.origin && a.href !== location.href ? a : null; };
document.addEventListener('click', (e) => { const a = linkOf(e); if (a) keep.set(`came:${a.href}`, location.href); }, true);
document.addEventListener('click', (e) => { // a link inside what lies open takes its place, or Back would seem to do nothing once
  const a = layers.length && !e.defaultPrevented && !e.metaKey && !e.ctrlKey && !e.shiftKey ? linkOf(e) : null;
  if (a) { e.preventDefault(); location.replace(a.href); }
});
