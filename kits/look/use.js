#!/usr/bin/env node
/* eslint-disable */
// Uses an app the way he does, one thumb on a phone and then a keyboard, and says where it is in his way. proof.js looks, this one taps.
//
//   node use.js <url | folder with an index.html> [--pages 40] [--json file]
//
// People with real wishes used twelve parts of a real archive, and the same things stood in their way in nearly all of them. A machine can try
// these: it follows the links, opens one page of each kind as he would, from the middle of the page before it, and names
//   back   Back, or the link that says so, that does not lead to the line he came from; an open view that Back or Escape does not close
//   leaf   pages that follow one another and do not turn by a swipe, by the arrow keys, or by any link
//   home   pages without a way to the opening, long ones that end in nothing, and how many touches away the farthest are
//   hold   a map or a drawing that takes the finger although it only wanted to go down the page
//   near   pins and other drawn things to touch that lie closer together than a thumb is wide, where the first touch does not show the names of both
//   wait   touches that show nothing for long, and touches that do nothing
// Only what was seen happening is named. What one drags, throws or plays, and whether an answer stands where he looks first, is left to a person.
const fs = require('fs');
const path = require('path');
const { launch, serve, base } = require('./proof.js');

const PHONE = { width: 390, height: 844 };
const DESK = { width: 1440, height: 900 };
const first = (e) => String((e && e.message) || e).split('\n')[0];
const s = (ms) => `${(ms / 1000).toFixed(1)} s`;
const some = (list, n = 3) => list.slice(0, n).join(', ') + (list.length > n ? ` and ${list.length - n} more` : '');
const NAMES = { back: 'Back', leaf: 'Leafing', home: 'The way about', hold: 'Holds the finger', near: 'Too close for a thumb', wait: 'A touch without an answer' };

function options(argv) {
  const o = { pages: 40, json: '', target: '' };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--pages') o.pages = Number(argv[(i += 1)]) || 40;
    else if (a === '--json') o.json = argv[(i += 1)] || '';
    else if (a.startsWith('--')) throw new Error(`unknown option ${a} (have --pages, --json)`);
    else o.target = a;
  }
  if (!o.target) throw new Error('what is to be used? Give the folder that is published, or an address');
  return o;
}

// Runs inside the page: what a thumb could hit now, and what he sees.
function inApp() {
  const U = (window.__use = {});
  const LEAVES = /\b(log ?out|sign ?out|delete|remove|reset|send|submit|pay|buy|order|unsubscribe|print|share|download|export|salir|borrar|eliminar|enviar|pagar|comprar|imprimir|compartir|descargar)\b/i;
  const ALL = 'a[href], area[href], svg a, button, summary, [role=button], [role=link], [role=tab], [onclick]';
  const shown = (e) => {
    const r = e.getBoundingClientRect(), c = getComputedStyle(e);
    return r.width > 7 && r.height > 7 && c.visibility !== 'hidden' && c.display !== 'none' && Number(c.opacity) > 0.05 && r.right > 0 && r.left < innerWidth;
  };
  const text = (e) => (e.getAttribute('aria-label') || e.innerText || e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60);
  const bare = (e) => `${e.tagName}.${typeof e.className === 'string' ? e.className.replace(/\S*\d\S*/g, '').trim() : ''}`;
  const kindOf = (e) => {
    let k = e.getAttribute('href') || e.getAttribute('xlink:href') ? 'link' : 'button';
    for (let a = e, n = 0; a && a !== document.body && n < 4; a = a.parentElement, n += 1) k += `>${bare(a)}`;
    return k;
  };
  const stays = (e) => {
    for (let a = e; a && a !== document.body; a = a.parentElement) if (/fixed|sticky/.test(getComputedStyle(a).position)) return true;
    return false;
  };
  const target = (e) => {
    const href = e.getAttribute('href') || e.getAttribute('xlink:href') || '';
    if (!href) return '';
    const u = new URL(href, document.baseURI);
    if (!/^https?:$/.test(u.protocol) || u.host !== location.host || e.target === '_blank' || e.hasAttribute('download') || (/\.\w{2,5}$/.test(u.pathname) && !/\.html?$/i.test(u.pathname))) return null;
    if (u.hash && u.pathname === location.pathname && u.search === location.search && !u.hash.startsWith('#/') && document.getElementById(decodeURIComponent(u.hash.slice(1)))) return null; // a jump inside this page
    return u.href.replace(/#$/, '');
  };
  const all = () => [...new Set(document.querySelectorAll(ALL))].filter(shown);
  U.doors = () => all().map((e) => {
    const to = target(e);
    if (to === null || (!to && (LEAVES.test(text(e)) || e.disabled || e.closest('form')))) return null;
    const r = e.getBoundingClientRect();
    return { text: text(e), kind: kindOf(e), y: Math.round(r.top + U.at()), stays: stays(e), to };
  }).filter(Boolean);
  U.find = (d) => all().find((e) => (d.to ? target(e) === d.to : kindOf(e) === d.kind) && text(e) === d.text) || (d.to && all().find((e) => target(e) === d.to));
  U.bring = (d) => {
    const e = U.find(d);
    if (e && !stays(e)) e.scrollIntoView({ block: 'center', behavior: 'instant' });
    return !!e;
  };
  U.where = (d) => {
    const e = U.find(d);
    if (!e) return null;
    const r = e.getBoundingClientRect();
    // a link round a picture or over two lines: the first point of it that a finger would hit
    for (const [a, b] of [[0.5, 0.5], [0.3, 0.3], [0.7, 0.7], [0.15, 0.5], [0.5, 0.2]]) {
      const x = r.left + r.width * a, y = r.top + r.height * b, hit = x >= 0 && y >= 0 && x < innerWidth && y < innerHeight ? document.elementFromPoint(x, y) : null;
      if (hit && (e.contains(hit) || hit.contains(e))) return { x, y, in: true, free: true };
    }
    return { x: r.left + r.width / 2, y: r.top + r.height / 2, in: r.bottom > 0 && r.top < innerHeight, free: false };
  };
  // the words he sees now: two moments with the same words look the same
  U.seen = () => {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), out = [];
    for (let n; (n = w.nextNode()) && out.length < 400; ) {
      const t = n.data.replace(/\s+/g, ' ').trim();
      if (!t || !n.parentElement || !shown(n.parentElement)) continue;
      const a = document.createRange();
      a.selectNodeContents(n);
      const r = a.getBoundingClientRect();
      if (r.width < 1 || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
      const top = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
      if (top && !(top.contains(n.parentElement) || n.parentElement.contains(top))) continue;
      out.push(t);
    }
    return out;
  };
  U.closers = () => all().filter((e) => /\b(back|close|done|return|cancel|zur[uü]ck|schlie(ß|ss)en|volver|cerrar|atr[aá]s|listo)\b|^[×✕✖xX←‹]$/i.test(text(e)) && U.where({ text: text(e), kind: kindOf(e), to: target(e) || '' }).free).map(text);
  U.built = () => [...new Set([...document.querySelectorAll('body *')].filter(shown).slice(0, 3000).map(bare))];
  U.scroller = () => {
    const whole = document.scrollingElement;
    if (whole.scrollHeight > innerHeight + 40) return whole;
    return [...document.querySelectorAll('body *')].filter((e) => e.scrollHeight > e.clientHeight + 40 && e.clientHeight > innerHeight * 0.5 && /auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a, b) => b.clientHeight * b.clientWidth - a.clientHeight * a.clientWidth)[0] || whole;
  };
  U.tall = () => U.scroller().scrollHeight;
  U.at = () => Math.round(U.scroller().scrollTop);
  U.down = () => { const e = U.scroller(); e.scrollTop = e.scrollHeight; };
  // the largest thing in view that may keep the finger for itself: a map, a canvas, a box one drags
  U.holders = () => {
    let best = null;
    for (const e of document.querySelectorAll('canvas, iframe, svg, div, section, figure')) {
      const r = e.getBoundingClientRect();
      if (r.width < innerWidth * 0.6 || r.height < innerHeight * 0.28 || r.bottom < innerHeight * 0.45 || r.top > innerHeight * 0.75 || !shown(e)) continue;
      const c = getComputedStyle(e);
      if (!/^(IFRAME|CANVAS)$/.test(e.tagName) && !/none|pan-x|pinch-zoom/.test(c.touchAction) && !/leaflet|maplibre|mapbox/i.test(bare(e))) continue;
      const q = { y: Math.max(0, r.top), h: Math.min(innerHeight, r.bottom) - Math.max(0, r.top), what: (e.getAttribute('aria-label') || e.closest('[aria-label]')?.getAttribute('aria-label') || (/map|leaflet/i.test(bare(e)) ? 'the map' : 'the drawing')).slice(0, 50) };
      if (!best || q.h > best.h) best = q;
    }
    return best;
  };
  // drawn things to touch whose middles lie closer together than a thumb is wide; lines of a text one below the other are no such case
  U.near = () => {
    const l = all().filter((e) => e.closest('svg') || /absolute|fixed/.test(getComputedStyle(e).position)).map((e) => { const r = e.getBoundingClientRect(); return { e, r, t: text(e) || 'a picture', to: target(e) || kindOf(e) + text(e) }; }).filter((q) => Math.min(q.r.width, q.r.height) < 80);
    const out = [];
    l.forEach((a, i) => l.slice(i + 1).forEach((b) => {
      const far = Math.hypot(a.r.left + a.r.width / 2 - b.r.left - b.r.width / 2, a.r.top + a.r.height / 2 - b.r.top - b.r.height / 2);
      if (far < 26 && a.to !== b.to && !a.e.contains(b.e) && !b.e.contains(a.e)) out.push({ say: `“${a.t.slice(0, 30)}” and “${b.t.slice(0, 30)}”`, a: { text: text(a.e), kind: kindOf(a.e), to: target(a.e) || '' }, b: { text: text(b.e) } });
    }));
    return out;
  };
  // before a touch the things to touch are marked; after it: do new ones, each as large as a thumb needs, carry the names of both?
  U.mark = () => all().forEach((e) => { e.__had = true; });
  U.chosen = (a, b) => {
    const l = all().filter((e) => !e.__had && Math.min(e.getBoundingClientRect().height, e.getBoundingClientRect().width) >= 36).map((e) => text(e).toLowerCase());
    const words = (t) => (t.toLowerCase().match(/[\p{L}\d]{3,}/gu) || []).slice(0, 2), has = (i, t) => l.findIndex((x, n) => n !== i && (!words(t).length || words(t).some((w) => x.includes(w))));
    const i = has(-1, a.text);
    return i >= 0 && has(i, b.text) >= 0;
  };
  U.toY = (y) => { U.scroller().scrollTop = y; };
  // when something first moves after a touch; a new page tells it by its own first paint
  U.listen = () => {
    window.__answer = null;
    addEventListener('click', () => {
      const t = Date.now();
      try { sessionStorage.setItem('__useTouch', String(t)); } catch { /* no storage */ }
      const said = () => { if (window.__answer === null) requestAnimationFrame(() => { if (window.__answer === null) window.__answer = Date.now() - t; }); };
      new MutationObserver(said).observe(document, { subtree: true, childList: true, attributes: true, characterData: true });
      addEventListener('scroll', said, { capture: true, once: true });
    }, { capture: true, once: true });
  };
  U.answer = () => {
    if (window.__answer !== undefined) return window.__answer;
    const p = performance.getEntriesByType('paint').find((e) => e.name === 'first-contentful-paint');
    let t = 0;
    try { t = Number(sessionStorage.getItem('__useTouch')); } catch { /* no storage */ }
    return p && t ? Math.round(performance.timeOrigin + p.startTime - t) : null;
  };
}

const like = (a, b) => {
  const A = new Set(a), B = new Set(b);
  let both = 0;
  for (const x of A) if (B.has(x)) both += 1;
  return A.size + B.size ? (2 * both) / (A.size + B.size) : 1;
};
// Addresses of one family: /jobs/bygd.html and /jobs/broen.html, #/lot/1 and #/lot/2.
const family = (u) => { const { pathname, hash } = new URL(u); return hash.startsWith('#/') ? pathname + hash.replace(/[^/]*$/, '*') : pathname.replace(/\/index\.html$/, '/').replace(/[^/]+\/?$/, '*'); };

async function use(target, o = {}) {
  let server = null, start = target;
  const root = /^https?:/.test(target) ? '' : path.resolve(target), limit = o.pages || 40;
  if (root) {
    if (!fs.existsSync(path.join(root, 'index.html'))) throw new Error(`no index.html in ${root}: give the folder that is published`);
    const under = base(root);
    server = await serve(root, under);
    start = `http://127.0.0.1:${server.address().port}${under}/`;
  }
  const browser = await launch([], { ignoreDefaultArgs: ['--disable-back-forward-cache'] }); // a phone keeps the page he left as it was
  const found = { back: [], leaf: [], home: [], hold: [], near: [], wait: [] }, notes = [], trouble = new Set();
  // one line for one cause, with the places it was seen at
  const say = (kind, what, at = '') => { const f = found[kind].find((q) => q.what === what) || (found[kind].push({ what, at: [] }), found[kind].at(-1)); if (at && !f.at.includes(at)) f.at.push(at); };
  const page = async (view, touch) => {
    const c = await browser.newContext({ viewport: view, deviceScaleFactor: 1, hasTouch: touch, isMobile: touch, locale: 'en-US', serviceWorkers: 'block', reducedMotion: 'reduce' });
    await c.addInitScript(inApp);
    const p = await c.newPage();
    p.on('pageerror', (e) => trouble.add(first(e)));
    return p;
  };
  const settle = async (p) => {
    await p.waitForLoadState('load', { timeout: 8000 }).catch(() => 0);
    await p.evaluate(() => new Promise((done) => {
      let t = setTimeout(done, 250);
      setTimeout(done, 2500);
      new MutationObserver(() => { clearTimeout(t); t = setTimeout(done, 250); }).observe(document, { subtree: true, childList: true, attributes: true });
    })).catch(() => 0);
  };
  const open = async (p, url) => {
    if (p.url() !== url && p.url().split('#')[0] === url.split('#')[0]) await p.goto('about:blank');
    await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 });
    await settle(p);
  };
  const name = (u) => decodeURIComponent(u.replace(start, '')).replace(/index\.html$/, '') || 'the opening';
  const same = (a, b) => a.replace(/index\.html|#$/g, '') === b.replace(/index\.html|#$/g, '');
  const now = (p) => p.evaluate(() => ({ seen: window.__use.seen(), at: window.__use.at(), long: history.length, closers: window.__use.closers(), answer: window.__use.answer() })).catch(() => null);
  const inView = (p, d, free) => p.evaluate((x) => window.__use.where(x), d).then((w) => !!w && w.in && (w.free || !free)).catch(() => false);
  // where he stands after a way back, in screens from where he had been
  const off = (a, b) => Math.round((Math.abs(a - b) / PHONE.height) * 10) / 10;
  try {
    // 1. the pages by their links, from the opening on; of a large family three are opened, the rest is known by its links
    const p = await page(PHONE, true), pages = new Map(), known = new Map([[start, 0]]), row = [start], met = {};
    while (row.length && pages.size < limit) {
      const url = row.shift(), f = family(url);
      if ((met[f] = (met[f] || 0) + 1) > 3 && known.size > 12) continue;
      await open(p, url).catch((e) => notes.push(`${name(url)} did not open: ${first(e)}`));
      const got = await p.evaluate(() => ({ doors: window.__use.doors(), built: window.__use.built(), tall: window.__use.tall(), near: window.__use.near() })).catch(() => null);
      if (!got) continue;
      pages.set(url, { ...got, url });
      for (const d of got.doors) if (d.to && ![...known.keys()].some((k) => same(k, d.to))) { known.set(d.to, known.get(url) + 1); row.push(d.to); }
    }
    const touches = {};
    for (const n of known.values()) touches[n] = (touches[n] || 0) + 1;
    if (root && !row.length) {
      const files = [], walk = (dir) => { for (const f of fs.readdirSync(dir, { withFileTypes: true })) if (f.name[0] !== '.' && f.name !== 'node_modules') { if (f.isDirectory()) walk(path.join(dir, f.name)); else if (/\.html$/.test(f.name)) files.push(path.relative(root, path.join(dir, f.name))); } };
      walk(root);
      const got = new Set([...known.keys()].map((u) => decodeURIComponent(new URL(u).pathname).replace(new URL(start).pathname, '').replace(/^\//, '').replace(/(^|\/)$/, '$1index.html')));
      const lost = files.filter((f) => !got.has(f) && !got.has(f.replace(/\.html$/, '')) && !got.has(f.replace(/\/index\.html$/, '')) && !/(^|\/)(404|offline)\.html$/.test(f));
      if (lost.length) for (const f of lost) say('home', 'nothing leads there', f);
    }
    // Three pages or more with one address but for its last part, and built alike, follow one another: the rooms of a house, #/map beside #/list, do not.
    const kin = {}, alike = {};
    for (const u of known.keys()) (kin[family(u)] ||= []).push(u);
    const looked = {};
    for (const x of pages.values()) (looked[family(x.url)] ||= []).push(x);
    for (const [f, l] of Object.entries(looked)) alike[f] = l.length > 1 && l.slice(1).every((y) => like(l[0].built, y.built) > 0.7);
    const kinOf = (u) => (kin[family(u)] || []).filter((x) => x !== start);
    const row2 = (u) => kinOf(u).length > 2 && !same(u, start) && alike[family(u)];

    // 2. what every page needs: a way home, an end that leads on, a finger that is free
    for (const list of Object.values(looked)) {
      const x = [...list].sort((a, b) => b.tall - a.tall)[0];
      if (!same(x.url, start) && list.every((y) => !y.doors.some((d) => d.to && (same(d.to, start) || same(d.to, start.replace(/\/$/, '')))))) say('home', 'no link leads to the opening', name(x.url));
      if (row2(x.url) && list.every((y) => !y.doors.some((d) => d.to && !same(d.to, y.url) && kinOf(y.url).some((k) => same(k, d.to))))) say('leaf', 'no link leads to the next one: he goes back and down the list again for each', `${name(x.url)} (${kinOf(x.url).length} of them)`);
      for (const y of list) if (y.near.length) {
        const [{ say: both, a, b }] = y.near;
        await open(p, y.url);
        const w = (await p.evaluate((d) => window.__use.bring(d), a)) && (await p.evaluate((d) => window.__use.where(d), a));
        if (w && w.in) {
          await p.evaluate(() => window.__use.mark());
          await p.touchscreen.tap(w.x, w.y);
          await settle(p);
          if (same(p.url(), y.url) && (await p.evaluate(([c, d]) => window.__use.chosen(c, d), [a, b]).catch(() => false))) continue;
        }
        say('near', 'the first touch has to show the names there, or they stand further apart', `${both}${y.near.length > 1 ? ` and ${y.near.length - 1} more pairs` : ''} on ${name(y.url)}`);
      }
      if (x.tall > PHONE.height * 1.3) {
        await open(p, x.url);
        if (x.tall > PHONE.height * 2.5) {
          await p.evaluate(() => window.__use.down());
          await p.waitForTimeout(400);
          if (!(await p.evaluate(() => window.__use.doors().some((d) => { const w = window.__use.where(d); return w && w.in && w.free; })))) say('home', 'a long page ends in nothing, no way on and none back', `${name(x.url)} (${(x.tall / PHONE.height).toFixed(1)} screens)`);
        }
        await p.evaluate(() => window.__use.toY(0));
        for (let n = 0, tried = 0; n < 14 && tried < 3 && x.tall > PHONE.height * 1.3; n += 1) { // down the page, and a finger on every map or canvas it meets
          const h = await p.evaluate(() => window.__use.holders()), a = await p.evaluate(() => window.__use.at());
          if (h && x.tall - PHONE.height - a > 200) {
            tried += 1;
            const y0 = Math.min(PHONE.height - 80, Math.max(360, h.y + h.h * 0.7));
            await swipe(p, [195, y0], [195, y0 - 330]);
            if (Math.abs((await p.evaluate(() => window.__use.at())) - a) < 40) { say('hold', 'a finger that starts on it moves that and not the page', `${h.what} on ${name(x.url)}`); break; }
          }
          await p.evaluate((y) => window.__use.toY(y), a + PHONE.height * 0.7);
          await p.waitForTimeout(250);
          if ((await p.evaluate(() => window.__use.at())) <= a) break;
        }
      }
    }
    await p.context().close();

    // 3. one door of each kind, from where it stands on the page: there, Back, there again, back by the page's own link, on by a swipe
    const t = await page(PHONE, true), cdp = await t.context().newCDPSession(t), tried = new Set(), slow = [], turned = new Set();
    await cdp.send('Performance.enable', { timeDomain: 'threadTicks' });
    // what this page made the processor do so far, in ms: other work on this machine does not count
    const busy = async () => (((await cdp.send('Performance.getMetrics')).metrics.find((m) => m.name === 'TaskDuration') || {}).value || 0) * 1000;
    const tap = async (d) => {
      if (!(await t.evaluate((x) => window.__use.bring(x), d))) return null;
      await t.waitForTimeout(200);
      const w = await t.evaluate((x) => window.__use.where(x), d);
      if (!w || !w.in || !w.free) return null;
      const before = { ...(await now(t)), url: t.url(), work: await busy() };
      await t.evaluate(() => window.__use.listen());
      await t.touchscreen.tap(w.x, w.y);
      await t.waitForTimeout(100);
      await settle(t);
      const after = await now(t);
      const work = await busy();
      return after && { before, after, moved: !same(t.url(), before.url), change: 1 - like(before.seen, after.seen), work: work < before.work ? work : work - before.work };
    };
    for (const x of pages.values()) {
      const groups = new Map();
      for (const d of x.doors) if (!d.to || (!same(d.to, x.url) && !same(d.to, start))) { const g = d.to ? `to ${family(d.to)} from ${family(x.url)}` : `${d.kind} on ${family(x.url)}`; groups.set(g, [...(groups.get(g) || []), d]); }
      for (const [g, list] of groups) {
        if (tried.has(g) || tried.size > 40) continue;
        tried.add(g);
        const free = list.filter((d) => !d.stays), d = [...(free.length ? free : list)].sort((a, b) => a.y - b.y)[Math.floor(((free.length || list.length) - 1) * 0.7)];
        const what = `“${d.text || 'a picture'}” on ${name(x.url)}`;
        try {
          await open(t, x.url);
          const r = await tap(d);
          if (!r) continue;
          if (r.after.answer !== null && (r.moved || r.change > 0.05)) slow.push({ what, ms: Math.min(r.after.answer, r.work) });
          if (!r.moved && r.change < 0.02 && r.after.answer === null && r.after.at === r.before.at) { say('wait', 'a touch does nothing', what); continue; }
          const view = !r.moved && r.change > 0.5 && r.after.closers.some((q) => !r.before.closers.includes(q)) && !(await inView(t, d, true));
          if (!r.moved && !view) continue;
          const there = t.url();
          await t.goBack({ timeout: 6000 }).catch(() => 0);
          await settle(t);
          await t.waitForTimeout(300);
          if (!same(t.url(), r.before.url)) { if (view) say('back', 'what opens over the page is not closed by Back: the swipe from the edge leaves the page', what); else say('back', 'Back leads past the page he came from', `${what}, to ${name(t.url())}`); continue; }
          const at = (await now(t) || { at: 0 }).at;
          if (!d.stays && !(await inView(t, d))) say('back', 'Back does not lead to the line he had tapped', `${what}, ${off(at, r.before.at) || 'some'} screens away`);
          if (!r.moved || d.stays) continue;
          // the page's own way back
          if (!(await tap(d))) continue;
          const own = (await t.evaluate(() => window.__use.doors())).find((q) => q.to && same(q.to, r.before.url));
          if (own && family(there) !== family(x.url) && r.before.at > PHONE.height * 0.6) {
            const q = await tap(own);
            if (q && same(t.url(), r.before.url) && !(await inView(t, d))) say('back', 'the link back does not lead to the line he had come from, though Back itself does', `“${own.text}” on ${name(there)}, ${off(q.after.at, r.before.at)} screens away`);
          }
          // on to the next one by a swipe
          if (row2(there) && !turned.has(family(there))) {
            turned.add(family(there));
            await open(t, there);
            const a = await now(t);
            await swipe(t, [330, 430], [60, 425]);
            await settle(t);
            const b = await now(t);
            if (a && b && same(t.url(), there) && like(a.seen, b.seen) > 0.95) say('leaf', 'a swipe to the side does nothing, though they follow one another', `${name(there)} (${kinOf(there).length} of them)`);
          }
        } catch (e) { notes.push(`${what}: ${first(e)}`); }
      }
    }
    // how long he waits for the first words, and for the first sign after a touch
    await t.goto('about:blank').catch(() => 0);
    const was = await busy();
    await open(t, start);
    const work = await busy(), paint = await t.evaluate(() => (performance.getEntriesByType('paint').find((e) => e.name === 'first-contentful-paint') || {}).startTime || 0).catch(() => 0);
    const words = Math.min(paint, work < was ? work : work - was);
    if (words > 900) say('wait', `the first words of the opening take ${s(words)} of work on this machine, more on an older phone`);
    for (const q of slow.sort((a, b) => b.ms - a.ms).filter((y) => y.ms > 400).slice(0, 3)) say('wait', 'nothing shows for long after a touch', `${q.what}, ${s(q.ms)}`);
    await t.context().close();

    // 4. the computer: arrow keys through what follows one another, Escape out of what lies open
    const k = await page(DESK, false);
    for (const f of turned) {
      const there = kinOf([...known.keys()].find((u) => family(u) === f))[1];
      await open(k, there);
      const a = await now(k);
      await k.keyboard.press('ArrowRight');
      await settle(k);
      const b = await now(k);
      if (a && b && same(k.url(), there) && like(a.seen, b.seen) > 0.95) say('leaf', 'the arrow keys do nothing at the computer', name(there));
    }
    const buttons = new Set();
    for (const x of pages.values()) {
      const list = x.doors.filter((d) => !d.to && !buttons.has(d.kind));
      if (!list.length || buttons.size > 10) continue;
      for (const d of list.slice(0, 3)) {
        if (buttons.has(d.kind)) continue;
        buttons.add(d.kind);
        await open(k, x.url).catch(() => 0);
        const a = await now(k);
        const w = (await k.evaluate((q) => window.__use.bring(q), d).catch(() => 0)) && (await k.evaluate((q) => window.__use.where(q), d));
        if (!a || !w || !w.free) continue;
        await k.mouse.click(w.x, w.y);
        await settle(k);
        const b = await now(k);
        if (!b || !same(k.url(), x.url) || !b.closers.some((q) => !a.closers.includes(q)) || like(a.seen, b.seen) > 0.6) continue;
        await k.keyboard.press('Escape');
        await settle(k);
        const e = await now(k);
        if (e && like(b.seen, e.seen) > 0.9) say('back', 'Escape does not close what opens at the computer', `“${d.text || 'a picture'}” on ${name(x.url)}`);
      }
    }
    await k.context().close();
    if (trouble.size) notes.push(`errors while it was used: ${some([...trouble])}`);
    return { start, known: known.size, opened: pages.size, families: Object.entries(kin).map(([f, l]) => `${l.length} ${f}`), touches, found, notes, words: Math.round(words) };
  } finally {
    await browser.close();
    if (server) server.close();
  }
}

// One finger, as slowly as a person draws it.
async function swipe(p, from, to) {
  const cdp = await p.context().newCDPSession(p), n = 10;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: from[0], y: from[1] }] });
  for (let i = 1; i <= n; i += 1) {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: from[0] + ((to[0] - from[0]) * i) / n, y: from[1] + ((to[1] - from[1]) * i) / n }] });
    await p.waitForTimeout(16);
  }
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await cdp.detach().catch(() => 0);
  await p.waitForTimeout(500);
}

module.exports = { use };

if (require.main === module) {
  (async () => {
    const o = options(process.argv.slice(2)), r = await use(o.target, o);
    console.log(`USED like a person: ${r.known} pages known, ${r.opened} opened; touches from the opening: ${Object.entries(r.touches).map(([n, k]) => `${n}: ${k}`).join(', ')}.`);
    let n = 0;
    for (const [k, list] of Object.entries(r.found)) for (const x of list) { console.log(`  ${NAMES[k]}: ${x.what}${x.at.length ? `: ${some(x.at, 5)}` : ''}.`); n += 1; }
    for (const x of r.notes) console.log(`  (${x})`);
    console.log(n ? `${n} things in the way. Repair the cause, where all pages of a kind get it; what is meant so, say it in one line.` : '  Nothing in the way.');
    if (o.json) fs.writeFileSync(o.json, JSON.stringify(r, null, 1));
  })().catch((e) => { console.error(`use.js: ${first(e)}`); process.exit(1); });
}
