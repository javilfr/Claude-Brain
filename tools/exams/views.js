// views.js <folder> <out> <clock ISO> <time zone> '<[{"as":"page1-1","tap":["Saturday 17","São Bento"],"down":0,"dark":false,"wide":false}]>' : opens each view from the start and photographs it
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const [root, out, clock, tz, list] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', webmanifest: 'application/json' };
const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => { const b = await chromium.launch(), off = new Date(clock) - Date.now();
  for (const v of JSON.parse(list)) {
    const c = await b.newContext({ viewport: v.wide ? { width: 1440, height: 900 } : { width: 390, height: 844 }, deviceScaleFactor: v.wide ? 1.5 : 2, colorScheme: v.dark ? 'dark' : 'light', hasTouch: !v.wide, isMobile: !v.wide, locale: 'en-US', timezoneId: tz }), p = await c.newPage();
    p.on('pageerror', (e) => console.log(v.as, 'ERROR', String(e).slice(0, 160)));
    await p.addInitScript((off) => { const R = Date, N = () => R.now() + off; window.Date = class extends R { constructor(...a) { if (a.length) super(...a); else super(N()); } static now() { return N(); } }; }, off);
    await p.goto(`http://127.0.0.1:${s.address().port}/`, { waitUntil: 'load' }); await p.waitForTimeout(1600);
    for (const t of v.tap || []) { const h = /^css:/.test(t) ? p.locator(t.slice(4)).first() : p.getByText(t, { exact: false }).filter({ visible: true }).first();
      const ok = await h.click({ timeout: 3500, force: true }).then(() => 1, (e) => String(e).slice(0, 110)); if (ok !== 1) console.log(v.as, t, ok); await p.waitForTimeout(1500); }
    if (v.down) { await p.mouse.move(v.wide ? 700 : 200, 450); for (let k = 0; k < v.down; k += 300) await p.mouse.wheel(0, Math.min(300, v.down - k)).catch(() => 0); await p.waitForTimeout(900); }
    await p.screenshot({ path: path.join(out, v.as + '.png'), timeout: 60000 }); console.log(v.as, await p.evaluate(() => [Math.round(scrollY), document.documentElement.scrollHeight, document.title]).catch(() => '')); await c.close(); }
  await b.close(); s.close(); });
