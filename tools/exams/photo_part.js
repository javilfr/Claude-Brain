// photo_part.js <dist folder> <route> <out folder> [selector or text of a thing to open]
'use strict';
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [dist, route, out, open] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.json': 'application/json', '.jpg': 'image/jpeg', '.avif': 'image/avif' };
const srv = http.createServer((q, r) => { let p = path.join(dist, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html'); if (!fs.existsSync(p)) p = path.join(dist, route, 'index.html'); r.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
srv.listen(0, async () => {
  const url = `http://localhost:${srv.address().port}/${route}/`, b = await chromium.launch();
  const go = async (w, h, dark, touch) => { const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, colorScheme: dark ? 'dark' : 'light', isMobile: touch, hasTouch: touch }); const p = await c.newPage(); p.on('pageerror', (e) => console.log('PAGE ERROR', String(e).slice(0, 200))); await p.goto(url); await p.waitForTimeout(3500); return p; };
  const p = await go(390, 844, false, true);
  for (let i = 1; i <= 4; i++) { await p.screenshot({ path: `${out}/phone-${i}.png` }); await p.mouse.wheel(0, 760); await p.waitForTimeout(900); }
  const links = await p.evaluate(() => [...document.querySelectorAll('a,button')].map((e) => (e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60) + ' | ' + (e.getAttribute('href') || '')).slice(0, 60)); console.log(links.join('\n'));
  if (open) for (const [n, o] of open.split(';').entries()) { const q = await go(390, 844, false, true); try { if (o.startsWith('#')) { await q.goto(url + o); await q.waitForTimeout(2500); } else await q.locator(o).first().click({ timeout: 6000 }); await q.waitForTimeout(2500); await q.screenshot({ path: `${out}/page${n + 1}-1.png` }); await q.mouse.wheel(0, 760); await q.waitForTimeout(900); await q.screenshot({ path: `${out}/page${n + 1}-2.png` }); } catch (e) { console.log('NOT OPENED', o, String(e).slice(0, 160)); } }
  const d = await go(390, 844, true, true); await d.screenshot({ path: `${out}/dark-1.png` });
  const w = await go(1440, 900, false, false); await w.screenshot({ path: `${out}/desk-1.png` });
  await b.close(); srv.close();
});
