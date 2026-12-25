// peek.js <folder with index.html> <out.jpg>: one quick look: phone opening, two screens down, computer
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const root = process.argv[2], out = process.argv[3], T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2' };
const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => {
  const u = `http://127.0.0.1:${s.address().port}/`, b = await chromium.launch(); let i = 0;
  for (const [w, h] of [[390, 844], [1440, 900]]) { const c = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500, deviceScaleFactor: 1 }), p = await c.newPage(); await p.goto(u, { waitUntil: 'load' }); await p.waitForTimeout(1200);
    const H = await p.evaluate(() => document.documentElement.scrollHeight); console.log(w, H);
    for (let y = 0, k = 0; y < H && k < (w < 500 ? 5 : 3); y += h, k++) { await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(250); await p.screenshot({ path: `${out}-${i++}.png` }); } await c.close(); }
  await b.close(); s.close();
});
