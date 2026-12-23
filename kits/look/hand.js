#!/usr/bin/env node
/* eslint-disable */
// A hand and a pair of eyes for somebody who tries an app without knowing how it is made: real touches, and a picture after each of them.
//
//   node hand.js open <url | folder with an index.html> [--computer] [--dark] [--at 2026-10-17T16:00] [--zone America/New_York] [--as name]
//   node hand.js do "tap Taian" "scroll down" "back" … [--as name]        up to six moves; one picture shows the screen after each
//   node hand.js close [--as name]                                        (it closes by itself after ten minutes without a move)
//
// Moves: wish "what I want" (starts the count of touches again) · tap <words on it> · tap 50% 80% · scroll down | up | end | top · swipe left | right | up | down [from 50% 60%]
//   · drag 20% 40% to 80% 40% · back · type <text> · key ArrowRight · hover <words on it> · turn (the phone on its side) · wait 2 · look
// A finger reaches only what is on the screen: what is further down is scrolled to first. Two people at once: each its own --as.
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');
const { spawn } = require('child_process');
const { launch, serve, base } = require('./proof.js');

const first = (e) => String((e && e.message) || e).split('\n')[0];
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));

function options(argv) {
  const o = { words: [], as: 'hand', computer: false, dark: false, at: '', zone: '' };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--computer' || a === '--dark') o[a.slice(2)] = true;
    else if (a === '--as' || a === '--at' || a === '--zone') o[a.slice(2)] = argv[(i += 1)] || '';
    else if (a.startsWith('--')) throw new Error(`unknown option ${a} (have --computer, --dark, --at, --zone, --as)`);
    else o.words.push(a);
  }
  if (!/^[\w-]{1,40}$/.test(o.as)) throw new Error('--as takes a short name of letters and digits');
  return { ...o, dir: path.join(os.tmpdir(), `hand-${o.as}`) };
}

// What a person can put a finger on: the words, or the picture that carries them, on the screen and not covered.
function onScreen(words) {
  const plain = (t) => t.replace(/\s+/g, ' ').trim().toLowerCase(), want = plain(words), out = [];
  const names = (e) => [e.getAttribute('aria-label'), e.getAttribute('alt'), e.getAttribute('title'), e.getAttribute('placeholder'), e.value && /^(INPUT|BUTTON)$/.test(e.tagName) ? e.value : '', e.innerText, e.innerText ? '' : e.textContent].filter(Boolean).map(plain);
  for (const e of document.querySelectorAll('body *')) {
    if (/^(SCRIPT|STYLE|DEFS|TITLE)$/i.test(e.tagName)) continue;
    const said = names(e), exact = said.includes(want), part = exact || said.some((t) => t.length < 400 && t.includes(want));
    if (!part) continue;
    const r = e.getBoundingClientRect(), c = getComputedStyle(e);
    if (r.width < 2 || r.height < 2 || c.visibility === 'hidden' || c.display === 'none') continue;
    let x = r.left + r.width / 2, y = r.top + r.height / 2;
    if (e.innerText && r.width * r.height > 20000) { // a large card: the finger goes to the words themselves
      const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
      for (let n; (n = w.nextNode()); ) {
        if (!plain(n.data).includes(want.split(' ')[0])) continue;
        const a = document.createRange();
        a.selectNodeContents(n);
        const q = a.getBoundingClientRect();
        if (q.width) { x = q.left + q.width / 2; y = q.top + q.height / 2; break; }
      }
    }
    const inside = x >= 0 && y >= 0 && x < innerWidth && y < innerHeight, hit = inside ? document.elementFromPoint(x, y) : null;
    out.push({ x, y, exact, size: r.width * r.height, on: inside, free: !!hit && (e.contains(hit) || hit.contains(e)), below: y >= innerHeight, above: y < 0, left: x < 0, right: x >= innerWidth });
  }
  const best = (l) => l.sort((a, b) => b.exact - a.exact || a.size - b.size)[0];
  return best(out.filter((q) => q.on && q.free)) || best(out.filter((q) => q.on)) || best(out) || null;
}

const state = () => {
  const e = document.scrollingElement, own = e.scrollHeight > innerHeight + 40 ? e : [...document.querySelectorAll('body *')].filter((x) => x.scrollHeight > x.clientHeight + 40 && x.clientHeight > innerHeight * 0.5 && /auto|scroll/.test(getComputedStyle(x).overflowY))[0] || e;
  return { at: Math.round((own.scrollTop / innerHeight) * 10) / 10, of: Math.round((own.scrollHeight / innerHeight) * 10) / 10, title: document.title, words: (document.body.innerText || '').length };
};

// "19:40" is what the clock on the wall shows in that zone.
function moment(at, zone) {
  const sure = /(Z|[+-]\d\d:?\d\d)$/.test(at), d = new Date(sure ? at : `${at}Z`);
  if (Number.isNaN(Number(d))) throw new Error(`--at takes a moment like 2026-10-17T19:40, not "${at}"`);
  return sure || !zone ? d : new Date(2 * d - new Date(`${d.toLocaleString('en-US', { timeZone: zone })} UTC`));
}

async function stay(o) { // the browser that stays open between two moves
  const [, target] = o.words, root = /^https?:/.test(target) ? '' : path.resolve(target);
  let start = target, site = null;
  if (root) {
    if (!fs.existsSync(path.join(root, 'index.html'))) throw new Error(`no index.html in ${root}: give the folder that is published, or an address`);
    const under = base(root);
    site = await serve(root, under);
    start = `http://127.0.0.1:${site.address().port}${under}/`;
  }
  const phone = !o.computer, view = phone ? { width: 390, height: 844 } : { width: 1440, height: 900 };
  const browser = await launch([], { ignoreDefaultArgs: ['--disable-back-forward-cache'] });
  const c = await browser.newContext({ viewport: view, deviceScaleFactor: phone ? 1.5 : 1, hasTouch: phone, isMobile: phone, colorScheme: o.dark ? 'dark' : 'light', ...(o.zone ? { timezoneId: o.zone } : {}), serviceWorkers: 'block' });
  const page = await c.newPage();
  if (o.at) await page.clock.install({ time: moment(o.at, o.zone) }); // and it runs on from there
  page.on('dialog', (d) => { note = `it asked: "${d.message()}", answered with OK`; d.accept().catch(() => 0); });
  let note = '', touches = 0, seen = 0, wish = '', shots = 0;
  const log = [], cdp = await c.newCDPSession(page);
  const size = () => page.viewportSize();
  const point = (a, b) => { const v = size(), n = (t, all) => (/%$/.test(t) ? (parseFloat(t) / 100) * all : parseFloat(t)); return [Math.min(v.width - 2, Math.max(1, n(a, v.width))), Math.min(v.height - 2, Math.max(1, n(b, v.height)))]; };
  const finger = async ([x0, y0], [x1, y1], slow) => {
    touches += 1;
    if (!phone) { await page.mouse.move(x0, y0); await page.mouse.down(); await page.mouse.move(x1, y1, { steps: 14 }); await page.mouse.up(); return; }
    const at = (x, y) => [{ x, y }], n = slow ? 24 : 9;
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: at(x0, y0) });
    for (let i = 1; i <= n; i += 1) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: at(x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * i) / n) }); await wait(14); }
    if (slow) await wait(120);
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  };
  const find = async (words) => {
    const q = await page.evaluate(onScreen, words);
    if (!q) throw new Error(`nothing on this page says "${words}"`);
    if (!q.on) throw new Error(`"${words}" is not on the screen: it lies further ${q.below ? 'down' : q.above ? 'up' : q.right ? 'to the right' : 'to the left'}`);
    return q;
  };
  const moves = {
    look: async () => 0,
    wish: async (a) => { if (wish) log.push(`${wish}: ${touches} touches`); wish = a.join(' '); touches = 0; },
    tap: async (a) => {
      let x, y;
      if (a.length === 2 && a.every((t) => /^\d+(\.\d+)?%?$/.test(t))) [x, y] = point(a[0], a[1]);
      else ({ x, y } = await find(a.join(' ')));
      touches += 1;
      if (phone) await page.touchscreen.tap(x, y); else await page.mouse.click(x, y);
      return [x, y];
    },
    hover: async (a) => { const q = a.length === 2 && a.every((t) => /^\d/.test(t)) ? (([x, y]) => ({ x, y }))(point(a[0], a[1])) : await find(a.join(' ')); await page.mouse.move(q.x, q.y, { steps: 5 }); return [q.x, q.y]; },
    scroll: async ([way = 'down']) => {
      const v = size(), x = v.width * 0.5;
      if (way === 'end' || way === 'top') { await page.evaluate((end) => { const e = [document.scrollingElement, ...document.querySelectorAll('body *')].filter((q) => q.scrollHeight > q.clientHeight + 40 && (q === document.scrollingElement || (q.clientHeight > innerHeight * 0.5 && /auto|scroll/.test(getComputedStyle(q).overflowY)))); for (const q of e) q.scrollTop = end ? q.scrollHeight : 0; }, way === 'end'); touches += 3; return 0; }
      if (!phone) { await page.mouse.move(x, v.height / 2); await page.mouse.wheel(0, (way === 'up' ? -1 : 1) * v.height * 0.75); return 0; }
      await finger([x, v.height * (way === 'up' ? 0.25 : 0.8)], [x, v.height * (way === 'up' ? 0.8 : 0.25)], true); // slowly, as one reads: no fling
      return 0;
    },
    swipe: async ([way = 'left', , a, b]) => {
      const v = size(), [x, y] = a && b ? point(a, b) : [v.width * (way === 'left' ? 0.8 : way === 'right' ? 0.25 : 0.5), v.height * (way === 'up' ? 0.7 : way === 'down' ? 0.35 : 0.5)];
      await finger([x, y], [Math.max(3, Math.min(v.width - 3, x + (way === 'left' ? -0.62 : way === 'right' ? 0.62 : 0) * v.width)), Math.max(3, Math.min(v.height - 3, y + (way === 'up' ? -0.45 : way === 'down' ? 0.45 : 0) * v.height))]);
      return [x, y];
    },
    drag: async (a) => { const n = a.filter((t) => /^\d/.test(t)); if (n.length !== 4) throw new Error('drag 20% 40% to 80% 40%'); const p = point(n[0], n[1]); await finger(p, point(n[2], n[3]), true); return p; },
    back: async () => { touches += 1; const was = page.url(); const r = await page.goBack({ timeout: 5000 }).catch(() => null); if (!r && page.url() === was) note = 'Back does nothing or leaves the app: this was the first page'; if (page.url() === 'about:blank') { note = 'Back leaves the app'; await page.goto(start); } },
    type: async (a) => { await page.keyboard.type(a.join(' '), { delay: 20 }); },
    key: async ([k]) => { await page.keyboard.press(k); touches += phone ? 0 : 1; },
    turn: async () => { const v = size(); await page.setViewportSize({ width: v.height, height: v.width }); },
    wait: async ([n = '1']) => { await wait(Math.min(20, Number(n) || 1) * 1000); },
    open: async ([to = '']) => { await page.goto(new URL(to, start).href); },
  };
  await page.goto(start, { waitUntil: 'load', timeout: 30000 });
  await wait(700);
  const same = (a, b) => a.length === b.length && a.equals(b);
  const act = async (list) => {
    const said = [], tiles = [];
    for (const m of list.slice(0, 6)) {
      const [verb, ...rest] = m.trim().split(/\s+/), go = moves[verb.toLowerCase()];
      if (!go) { said.push(`${m}: no such move (have ${Object.keys(moves).join(', ')})`); break; }
      const before = await page.screenshot(), was = { url: page.url(), ...(await page.evaluate(state).catch(() => ({}))) };
      note = '';
      let at = null, t = Date.now(), quick = null;
      try {
        at = await go(rest.map((x) => x.replace(/^["“”]|["“”]$/g, '')));
        t = Date.now();
        for (let n = 0; n < 12 && quick === null; n += 1) { // when does anything show?
          await wait(80);
          if (page.url() !== was.url || !same(await page.screenshot(), before)) quick = Date.now() - t;
        }
        await page.waitForLoadState('load', { timeout: 8000 }).catch(() => 0);
        await wait(700);
      } catch (e) { note = first(e); }
      const png = await page.screenshot(), now = { url: page.url(), ...(await page.evaluate(state).catch(() => ({}))) };
      shots += 1;
      const what = note || (/^(look|wish|wait|type)$/i.test(verb) ? 'as it stands' : same(png, before) ? 'nothing changed on the screen' : `${now.url !== was.url ? 'another page' : now.words !== was.words ? 'something changed' : 'moved'}${quick > 900 ? `, after ${(quick / 1000).toFixed(1)} s` : ''}`);
      said.push(`${shots}. ${m}: ${what}; ${now.of > 1.05 ? `${now.at} of ${now.of} screens down` : 'one screen, all of it'}${now.title && now.title !== was.title ? `; "${now.title}"` : ''}`);
      tiles.push({ png, n: shots, m, at: at && !note ? at : null });
      if (note && !/^it asked/.test(note)) break;
    }
    if (!tiles.length) return said.join('\n');
    const v = size(), wide = v.width > v.height, scale = tiles.length === 1 ? 1 : wide ? 0.72 : 1, k = phone ? 1.25 : 1, sheet = await c.browser().newPage({ deviceScaleFactor: k });
    const e = (t) => t.replace(/[&<>"]/g, (q) => `&#${q.charCodeAt(0)};`);
    await sheet.setContent(`<body style="margin:0;display:inline-grid;grid-template-columns:repeat(${wide ? Math.min(2, tiles.length) : tiles.length},auto);gap:6px;padding:6px;background:#777;font:600 15px sans-serif;color:#fff">${tiles.map((q) => `<div><div style="padding:0 0 4px;max-width:${v.width * scale}px;white-space:nowrap;overflow:hidden">${q.n}. ${e(q.m)}</div><div style="position:relative;width:${v.width * scale}px;height:${v.height * scale}px"><img style="width:100%;height:100%;display:block" src="data:image/png;base64,${q.png.toString('base64')}">${q.at ? `<i style="position:absolute;left:${q.at[0] * scale - 17}px;top:${q.at[1] * scale - 17}px;width:30px;height:30px;border:2px solid #f0f;border-radius:50%;opacity:.55"></i>` : ''}</div></div>`).join('')}`);
    const file = path.join(o.dir, `${String((seen += 1)).padStart(3, '0')}.png`);
    await (await sheet.$('body')).screenshot({ path: file });
    await sheet.close();
    return `${said.join('\n')}\n${wish ? `(${touches} touches for: ${wish})\n` : ''}look at ${file}`;
  };
  let last = Date.now(), busy = Promise.resolve();
  const end = async () => { await browser.close().catch(() => 0); if (site) site.close(); fs.rmSync(path.join(o.dir, 'open.json'), { force: true }); process.exit(0); };
  const control = http.createServer((req, res) => {
    let body = '';
    req.on('data', (d) => { body += d; });
    req.on('end', () => {
      last = Date.now();
      const { list, close } = JSON.parse(body || '{}');
      if (close) { fs.rmSync(path.join(o.dir, 'open.json'), { force: true }); if (wish) log.push(`${wish}: ${touches} touches`); res.end(log.length ? `closed; touches for each wish:\n  ${log.join('\n  ')}` : 'closed'); setTimeout(end, 100); return; }
      busy = busy.then(() => act(list)).then((t) => res.end(t), (e) => res.end(`did not work: ${first(e)}`));
    });
  });
  await new Promise((ok) => control.listen(0, '127.0.0.1', ok));
  fs.writeFileSync(path.join(o.dir, 'open.json'), JSON.stringify({ port: control.address().port, pid: process.pid }));
  setInterval(() => { if (Date.now() - last > 600000) end(); }, 20000);
}

function ask(o, body) {
  const file = path.join(o.dir, 'open.json');
  if (!fs.existsSync(file)) throw new Error('nothing is open: node hand.js open <url or folder> first');
  const { port } = JSON.parse(fs.readFileSync(file, 'utf8'));
  return new Promise((ok, no) => {
    const q = http.request({ host: '127.0.0.1', port, method: 'POST' }, (r) => { let t = ''; r.on('data', (d) => { t += d; }); r.on('end', () => ok(t)); });
    q.on('error', () => { fs.rmSync(file, { force: true }); no(new Error('it is no longer open: node hand.js open … again')); });
    q.end(JSON.stringify(body));
  });
}

async function main() {
  const o = options(process.argv.slice(2)), [verb, ...rest] = o.words;
  if (verb === '--stay' || verb === 'stay') return stay({ ...o, words: ['open', rest[0]] });
  if (verb === 'open') {
    if (!rest[0]) throw new Error('what is to be opened? Give the folder that is published, or an address');
    await Promise.resolve().then(() => ask(o, { close: true })).catch(() => 0); // what was still open under this name
    fs.rmSync(o.dir, { recursive: true, force: true });
    fs.mkdirSync(o.dir, { recursive: true });
    const log = fs.openSync(path.join(o.dir, 'log.txt'), 'w');
    const child = spawn(process.execPath, [__filename, 'stay', rest[0], '--as', o.as, ...(o.computer ? ['--computer'] : []), ...(o.dark ? ['--dark'] : []), ...(o.at ? ['--at', o.at] : []), ...(o.zone ? ['--zone', o.zone] : [])], { detached: true, stdio: ['ignore', log, log] });
    child.unref();
    for (let i = 0; i < 300 && !fs.existsSync(path.join(o.dir, 'open.json')); i += 1) {
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(o.dir, 'log.txt'), 'utf8').trim().replace(/^hand\.js: /, '') || 'it did not open');
      await wait(200);
    }
    console.log(await ask(o, { list: ['look'] }));
  } else if (verb === 'do') console.log(await ask(o, { list: rest }));
  else if (verb === 'close') console.log(await ask(o, { close: true }));
  else throw new Error('node hand.js open <url or folder> | do "tap …" "scroll down" … | close');
}

main().catch((e) => { console.error(`hand.js: ${first(e)}`); process.exit(1); });
