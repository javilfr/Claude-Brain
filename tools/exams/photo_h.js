// photo_h.js <main folder> <out> <hash,hash,…>: an app that is pulled sideways: phone-1..3 along the way, page1-1, page1-2, page2-1, page2-2 of two of its pages, dark, computer
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [root, out, pages] = [process.argv[2], process.argv[3], process.argv[4].split(',')];
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', webmanifest: 'application/manifest+json' };
fs.mkdirSync(out, { recursive: true });
const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
s.listen(0, async () => {
  const b = await chromium.launch(), url = `http://127.0.0.1:${s.address().port}/`;
  const go = async (view, scheme, touch, act) => { const c = await b.newContext({ viewport: view, deviceScaleFactor: 2, colorScheme: scheme, isMobile: touch, hasTouch: touch, locale: 'en-US' }), p = await c.newPage(); await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(1200); await act(p, (n) => p.screenshot({ path: path.join(out, n + '.png') })); await c.close(); };
  const wide = (p) => p.evaluate(() => { const e = [document.scrollingElement, ...document.querySelectorAll('*')].filter((x) => x.scrollWidth > x.clientWidth + 200 && /auto|scroll/.test(getComputedStyle(x).overflowX) || x === document.scrollingElement && x.scrollWidth > innerWidth + 200)[0]; if (!e) return 0; window.__e = e; return e.scrollWidth; });
  await go({ width: 390, height: 844 }, 'light', true, async (p, shot) => { await shot('phone-1'); const w = await wide(p); console.log('width', w); for (const [i, f] of [[2, .33], [3, .68]]) { await p.evaluate((f) => { __e.scrollLeft = f * __e.scrollWidth; }, f); await p.waitForTimeout(700); await shot('phone-' + i); }
    for (const [i, h] of pages.entries()) { await p.evaluate((h) => { location.hash = h; }, h); await p.waitForTimeout(1200); await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(300); await shot(`page${i + 1}-1`); const e = await p.evaluate(() => { const c = [document.scrollingElement, ...document.querySelectorAll('*')].filter((x) => x.scrollHeight > x.clientHeight + 200 && x.clientHeight > 500 && (x === document.scrollingElement || /auto|scroll/.test(getComputedStyle(x).overflowY)) && x.getClientRects().length)[0]; if (!c) return 0; c.scrollTop = 844; return c.scrollHeight; }); await p.waitForTimeout(500); console.log(h, 'height', e); await shot(`page${i + 1}-2`); } });
  await go({ width: 390, height: 844 }, 'dark', true, async (p, shot) => { await shot('dark-1'); });
  await go({ width: 1440, height: 900 }, 'light', false, async (p, shot) => { await shot('desk-1'); });
  await b.close(); s.close();
});
