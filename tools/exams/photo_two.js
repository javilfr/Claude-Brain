// photo_two.js <main folder> <out> <n> <#hash>: one more page of an app -> page<n>-1, page<n>-2
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [root, out, n, hash] = process.argv.slice(2);
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', webp: 'image/webp', woff2: 'font/woff2', ttf: 'font/ttf', webmanifest: 'application/manifest+json' };
const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: 'light', locale: 'en-US' }), p = await c.newPage();
  await p.goto(`http://127.0.0.1:${s.address().port}/${hash}`, { waitUntil: 'load' }); await p.waitForTimeout(1200); await p.screenshot({ path: path.join(out, `page${n}-1.png`) });
  await p.evaluate(() => scrollTo(0, innerHeight * .85)); await p.waitForTimeout(700); await p.screenshot({ path: path.join(out, `page${n}-2.png`) });
  await b.close(); s.close();
});
