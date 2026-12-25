// flick.js <folder> <out> [json of the flick: {from:[x,y],to:[x,y],ms}]: opens the game on a phone, throws once with a thumb, photographs the flight and what comes after
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const [root, out, spec] = process.argv.slice(2); const F = Object.assign({ from: [195, 700], to: [215, 420], ms: 130 }, spec ? JSON.parse(spec) : {});
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', webmanifest: 'application/manifest+json' };
const base = ['.', 'dist', 'public', 'docs', 'app', 'site', 'www', 'src'].map((d) => path.join(root, d)).find((d) => fs.existsSync(path.join(d, 'index.html')));
fs.mkdirSync(out, { recursive: true });
const server = http.createServer((q, r) => { let f = path.join(base, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
server.listen(0, async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, locale: 'en-US', colorScheme: process.env.DARK ? 'dark' : 'light' }), p = await c.newPage(), errors = []; p.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
  await p.goto(`http://127.0.0.1:${server.address().port}/`); await p.waitForTimeout(2500); const cdp = await c.newCDPSession(p);
  for (const w of (F.tap || [])) { await p.getByText(w, { exact: false }).filter({ visible: true }).first().tap().catch((e) => errors.push('tap ' + w)); await p.waitForTimeout(900); }
  await p.screenshot({ path: path.join(out, 'a-start.png') });
  const flick = async (f) => { const n = Math.max(4, Math.round(f.ms / 12)); await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: f.from[0], y: f.from[1] }] }); if (f.hold) await p.waitForTimeout(f.hold);
    for (let i = 1; i <= n; i += 1) { const k = i / n, bend = (f.curl || 0) * Math.sin(Math.PI * k); await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: f.from[0] + (f.to[0] - f.from[0]) * k + bend, y: f.from[1] + (f.to[1] - f.from[1]) * k }] }); await p.waitForTimeout(8); }
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); };
  const again = F.times || 1;
  for (let t = 0; t < again; t += 1) { await flick(F); if (t < again - 1) { await p.waitForTimeout(F.between || 9000); if (F.next) await p.getByText(F.next, { exact: false }).filter({ visible: true }).first().tap().catch(() => 0); await p.waitForTimeout(700); } }
  for (const [n, ms] of [['b-flight1', 500], ['c-flight2', 900], ['d-flight3', 1500], ['e-end', 3500], ['f-after', 5000]]) { await p.waitForTimeout(ms); await p.screenshot({ path: path.join(out, `${n}.png`) }); }
  console.log(JSON.stringify({ errors, text: (await p.evaluate(() => document.body.innerText)).replace(/\s+/g, ' ').slice(0, 600), buttons: await p.evaluate(() => [...document.querySelectorAll('button,a,[role=button]')].map((e) => (e.innerText || e.getAttribute('aria-label') || '').trim()).filter(Boolean)) }));
  await b.close(); server.close();
});
