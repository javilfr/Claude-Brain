// photo_kitchen.js <main folder> <out>: the kitchen tool as opened, with one answer on it, in the dark, on a computer
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [root, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const T = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', webp: 'image/webp', woff2: 'font/woff2', webmanifest: 'application/manifest+json' };
const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => {
  const b = await chromium.launch(), url = `http://127.0.0.1:${s.address().port}/`;
  for (const [n, view, scheme, touch] of [['phone-1', { width: 390, height: 844 }, 'light', true], ['dark-1', { width: 390, height: 844 }, 'dark', true], ['desk-1', { width: 1440, height: 900 }, 'light', false]]) {
    const c = await b.newContext({ viewport: view, deviceScaleFactor: 2, colorScheme: scheme, isMobile: touch, hasTouch: touch, locale: 'en-US' }), p = await c.newPage(); p.on('pageerror', (e) => console.log('ERROR', String(e).slice(0, 200))); await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(1200); await p.screenshot({ path: path.join(out, n + '.png') });
    if (n === 'phone-1') console.log((await p.evaluate(() => [...document.querySelectorAll('button')].map((x) => (x.getAttribute('aria-label') || x.textContent).trim().slice(0, 24)))).join(' | '), await p.evaluate(() => [document.documentElement.scrollHeight, document.documentElement.scrollWidth]));
    await c.close();
  }
  await b.close(); s.close();
});
