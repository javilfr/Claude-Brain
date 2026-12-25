// photo_pages.js <main folder> <out> <path> <path>: pages of an app that have files of their own -> page1-1, page1-2, page2-1, page2-2
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [root, out, ...pages] = process.argv.slice(2);
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', webmanifest: 'application/manifest+json' };
const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: 'light', locale: 'en-US' });
  for (const [i, u] of pages.entries()) { const p = await c.newPage(); p.on('pageerror', (e) => console.log('ERROR', String(e).slice(0, 160))); await p.goto(`http://127.0.0.1:${s.address().port}/${u}`, { waitUntil: 'load' }); await p.waitForTimeout(1200); await p.screenshot({ path: path.join(out, `page${i + 1}-1.png`) }); const h = await p.evaluate(() => document.documentElement.scrollHeight); await p.evaluate(() => scrollTo(0, 844)); await p.waitForTimeout(500); await p.screenshot({ path: path.join(out, `page${i + 1}-2.png`) }); console.log(u, 'height', h); await p.close(); }
  await b.close(); s.close();
});
