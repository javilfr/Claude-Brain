// photo_rest.js <build> <out>: screens 4 to 6 of a one-page site, under the names of the pages of single things
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [root, out] = process.argv.slice(2), base = ['.', 'dist', 'public', 'docs', 'app', 'site', 'www', 'src'].map((d) => path.join(root, d)).find((d) => fs.existsSync(path.join(d, 'index.html')));
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf' };
const s = http.createServer((q, r) => { let f = path.join(base, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'en-US' }), p = await c.newPage();
  await p.goto(`http://127.0.0.1:${s.address().port}/`, { waitUntil: 'load' }); await p.waitForTimeout(1200);
  const tall = await p.evaluate(() => document.documentElement.scrollHeight), n = ['page1-1', 'page1-2', 'page2-1']; let k = 0;
  for (let i = 3; i < 6 && i * 844 < tall; i += 1) { await p.evaluate((y) => scrollTo(0, y), i * 844); await p.waitForTimeout(600); await p.screenshot({ path: path.join(out, `${n[k]}.png`) }); k += 1; }
  console.log(root.split('/').slice(-2)[0], tall, k); await b.close(); s.close();
});
