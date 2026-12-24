#!/usr/bin/env node
// A finished app as a private page on claude.ai, so that he can open it on his phone before the project has an address of its own.
//
//   node page.js <published folder> --out <folder> --about "what one sees and does there, in one sentence" [--name "Third Base"]
//
// Such a page lives in a closed frame: no worker, no home screen, no other server, and nothing it keeps outlives the visit. This takes what the app needs, leaves
// out the rest, lets localStorage and the worker answer as if they were there, and then opens the copy in such a frame, phone and computer. Every fault is printed,
// the pictures lie in <folder>-seen: look at them. <folder>.json holds the lists of files as publish_files wants them, at most 256 to a call.
// Tell him that scores and ticks are forgotten when he closes this page, and that the real address will keep them.
const fs = require('fs');
const path = require('path');
const http = require('http');
const { launch } = require('./proof.js');

const TYPE = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', geojson: 'application/json', svg: 'image/svg+xml', webp: 'image/webp', avif: 'image/avif', png: 'image/png',
  jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif', ico: 'image/x-icon', woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf', otf: 'font/otf', mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', m4a: 'audio/mp4', mp4: 'video/mp4',
  webm: 'video/webm', wasm: 'application/wasm', csv: 'text/csv', txt: 'text/plain', pdf: 'application/pdf', ics: 'text/calendar', bin: 'application/octet-stream', glb: 'model/gltf-binary' };
const ext = (f) => path.extname(f).slice(1).toLowerCase();
const WORDS = new Set(['html', 'js', 'mjs', 'css']);
const MOST = 512, CALL = 256, MB = 64;
const MARK = '.made-by-page-js';

// What answers in the frame where the frame itself refuses.
const STAND_IN = `<script>(() => {
  const store = () => { const m = new Map(); return { getItem: (k) => (m.has(String(k)) ? m.get(String(k)) : null), setItem: (k, v) => { m.set(String(k), String(v)); }, removeItem: (k) => { m.delete(String(k)); }, clear: () => m.clear(), key: (i) => [...m.keys()][i] ?? null, get length() { return m.size; } }; };
  for (const n of ['localStorage', 'sessionStorage']) { try { window[n].getItem('-'); } catch (e) { try { Object.defineProperty(window, n, { value: store(), configurable: true }); } catch (again) { /* the app has to cope */ } } }
  const never = new Promise(() => {}), worker = { register: () => never, ready: never, controller: null, addEventListener() {}, removeEventListener() {}, getRegistration: async () => undefined, getRegistrations: async () => [], startMessages() {} };
  try { Object.defineProperty(Navigator.prototype, 'serviceWorker', { get: () => worker, configurable: true }); } catch (e) { /* none there either way */ }
  window.NO_AVIF = true;
})();</script>`;

// What the project itself does not publish: the lines of its .vercelignore, a name anywhere or a path from the top, * for any part of a name.
function unwanted(dir) {
  const list = path.join(dir, '.vercelignore'), rows = fs.existsSync(list) ? fs.readFileSync(list, 'utf8').split('\n').map((l) => l.trim()).filter((l) => l && !/^[#!]/.test(l)) : [];
  const rules = rows.map((l) => { const p = l.replace(/^\/|\/$/g, ''), r = p.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*\*/g, '\0').replace(/\*/g, '[^/]*').replace(/\0/g, '.*').replace(/\?/g, '[^/]'); return new RegExp(`${l.startsWith('/') || p.includes('/') ? '^' : '(^|/)'}${r}(/|$)`); });
  return (f) => rules.some((r) => r.test(f));
}

function walk(dir, no = unwanted(dir), at = '') {
  return fs.readdirSync(path.join(dir, at), { withFileTypes: true }).flatMap((d) => {
    const f = path.posix.join(at, d.name);
    if (d.name.startsWith('.') || d.name === 'node_modules' || no(f)) return [];
    return d.isDirectory() ? walk(dir, no, f) : [f];
  });
}

function copy(from, out, about, name) {
  if (!fs.existsSync(path.join(from, 'index.html'))) throw new Error(`${from} has no index.html: name the folder that is published`);
  if (fs.existsSync(out) && fs.readdirSync(out).length && !fs.existsSync(path.join(out, MARK))) throw new Error(`${out} holds something this tool did not make: name another folder with --out`);
  fs.rmSync(out, { recursive: true, force: true });
  const all = walk(from).filter((f) => TYPE[ext(f)]), text = new Map(all.filter((f) => WORDS.has(ext(f))).map((f) => [f, fs.readFileSync(path.join(from, f), 'utf8')]));
  const every = [...text.values()].join('\n'), left = [];
  const gone = new Set([...every.matchAll(/serviceWorker\s*\.\s*register\(\s*(?:new URL\(\s*)?["'`]\.?\/?([^"'`?]+)/g)].map((m) => path.posix.normalize(m[1])));
  for (const f of [...text.keys()].filter((k) => ext(k) === 'html')) {
    let h = text.get(f).replace(/[ \t]*<link\b[^>]*\brel=["']?(?:manifest|icon|shortcut icon|apple-touch-icon|apple-touch-startup-image|mask-icon)\b[^>]*>\s*?\n?/gi, '').replace(/[ \t]*<meta\b[^>]*\bname=["']?(?:apple-mobile-web-app-[\w-]+|mobile-web-app-capable)["']?[^>]*>\s*?\n?/gi, '')
      .replace(/,\s*viewport-fit=cover/gi, '').replace(/((?:src|href)=["'])\/(?!\/)/g, `$1${'../'.repeat(f.split('/').length - 1) || './'}`);
    if (f === 'index.html') {
      if (name) h = h.replace(/<title>[^<]*<\/title>/i, () => `<title>${name}</title>`);
      if (!/<title>[^<]+<\/title>/i.test(h)) throw new Error('index.html has no <title>: give one with --name');
      h = h.replace(/<\/title>/i, () => `</title>\n<meta name="claude:search" content="${about.replace(/&/g, '&amp;').replace(/"/g, '&quot;')}">\n${STAND_IN}`);
    }
    text.set(f, h);
  }
  for (const [f, t] of text) text.set(f, t.replace(/<source\b[^>]*\.avif\b[^>]*>/gi, '')); // the other picture of the same name takes over
  const still = [...text].filter(([f]) => !gone.has(f)).map(([, t]) => t.replace(/^.*NO_AVIF.*$/gm, '')).join('\n'), byHand = /["'`]\.avif|\.avif\$\{|\}\.avif/.test(still);
  const twin = new Set(all.filter((f) => /\.(webp|jpe?g|png)$/i.test(f)).map((f) => f.replace(/\.\w+$/, '')));
  const keep = all.filter((f) => {
    if (gone.has(f) || /(^|\/)(manifest\.json|robots\.txt)$/.test(f)) { left.push(f); return false; }
    return ext(f) !== 'avif' || !twin.has(f.replace(/\.avif$/i, '')) || byHand || still.includes(path.posix.basename(f));
  });
  for (const f of keep) {
    fs.mkdirSync(path.dirname(path.join(out, f)), { recursive: true });
    if (text.has(f)) fs.writeFileSync(path.join(out, f), text.get(f)); else fs.copyFileSync(path.join(from, f), path.join(out, f));
  }
  fs.writeFileSync(path.join(out, MARK), '');
  return { keep, left, large: keep.reduce((n, f) => n + fs.statSync(path.join(out, f)).size, 0) / 1e6 };
}

// The page as it stands there: in a frame without an origin, under a path of its own, with nobody else to ask.
async function look(out, seen) {
  const server = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split(/[?#]/)[0]);
    if (u === '/') { r.setHeader('content-type', 'text/html'); r.end('<meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;height:100%}iframe{border:0;width:100%;height:100%;display:block}</style><iframe sandbox="allow-scripts allow-forms allow-popups allow-pointer-lock allow-modals" src="/a/page/"></iframe>'); return; }
    const f = path.join(out, u.startsWith('/a/page/') ? u.slice(8) || 'index.html' : '-');
    if (!f.startsWith(path.resolve(out)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404, { 'access-control-allow-origin': '*' }); r.end(); return; }
    r.writeHead(200, { 'content-type': TYPE[ext(f)] || 'application/octet-stream', 'access-control-allow-origin': '*' }); r.end(fs.readFileSync(f));
  });
  await new Promise((ok) => { server.listen(0, '127.0.0.1', ok); });
  const at = `http://127.0.0.1:${server.address().port}/`, browser = await launch(), faults = new Set();
  fs.mkdirSync(seen, { recursive: true });
  await Promise.all([['phone', { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }], ['computer', { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 }]].map(async ([n, how]) => {
    const page = await (await browser.newContext(how)).newPage();
    page.on('pageerror', (e) => faults.add(`stops: ${String(e.message).split('\n')[0]}`));
    page.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|Blocked autofocusing|focus-without-user-activation|ERR_FAILED/.test(m.text())) faults.add(`says: ${m.text().split('\n')[0].slice(0, 200)}`); });
    page.on('response', (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) faults.add(`not there: ${r.url().replace(at, '/').replace(/^\/a\/page\//, '')}`); });
    await page.route((u) => !u.href.startsWith(at) && !/^(data|blob|about):/.test(u.href), (r) => { faults.add(`asks another server: ${new URL(r.request().url()).host}`); r.abort(); });
    await page.goto(at, { waitUntil: 'load' });
    await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
    await page.waitForTimeout(1500);
    const empty = await page.frames()[1].evaluate(() => !document.body.innerText.trim() && !document.querySelector('img,svg,canvas,video,picture')).catch(() => true);
    if (empty) faults.add(`${n}: nothing to be seen`);
    await page.screenshot({ path: path.join(seen, `${n}.png`) });
  }));
  await browser.close();
  server.close();
  return [...faults];
}

async function main(args) {
  const value = (n) => { const i = args.indexOf(n); return i < 0 ? undefined : args[i + 1]; }, from = args[0] && !args[0].startsWith('--') ? path.resolve(args[0]) : undefined, out = value('--out') && path.resolve(value('--out')), about = value('--about');
  if (!from || !out || !about) return console.log('node page.js <published folder> --out <folder> --about "what one sees and does there, in one sentence" [--name "..."]');
  if (`${out}/`.startsWith(`${from}/`)) throw new Error('--out lies in the app itself: name a folder beside it');
  const { keep, left, large } = copy(from, out, about, value('--name')), seen = `${out}-seen`, faults = await look(out, seen), calls = [];
  const order = [...keep].sort((a, b) => (b === 'index.html') - (a === 'index.html') || (a < b ? -1 : 1)); let room = 0;
  for (const f of order) {
    const m = fs.statSync(path.join(out, f)).size / 1048576;
    if (!calls.length || calls.at(-1).length >= CALL || room + m > MB * 0.95) { calls.push([]); room = 0; }
    calls.at(-1).push({ as: f, path: path.join(out, f) }); room += m;
  }
  fs.writeFileSync(`${out}.json`, `${JSON.stringify(calls)}\n`);
  console.log(`${keep.length} files, ${large.toFixed(1)} MB${left.length ? `, without ${left.join(', ')}` : ''}. LOOK AT  ${seen}/phone.png  ${seen}/computer.png`);
  if (keep.length > MOST) console.log(`TOO MANY FILES: such a page holds ${MOST}. Join small pictures into one file (scene.py does it for its pieces) or leave the largest group out.`);
  console.log(faults.length ? `NOT RIGHT YET\n${faults.slice(0, 20).map((f) => `  ${f}`).join('\n')}` : 'It opens in a closed frame without a fault.');
  console.log(`publish_files with title, icon and the files of ${out}.json${calls.length > 1 ? `: ${calls.length} calls one after the other, the later ones with the slug and the base_version of the one before` : ''}. It keeps nothing after a visit: tell him so.`);
  if (faults.length || keep.length > MOST) process.exitCode = 1;
  return undefined;
}

module.exports = { copy, look };
if (require.main === module) main(process.argv.slice(2)).catch((e) => { console.log(`No page: ${String(e.message).split('\n')[0]}`); process.exitCode = 1; });
