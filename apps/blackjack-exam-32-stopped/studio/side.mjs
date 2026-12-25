import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const require = createRequire(import.meta.url), root = process.argv[2], { launch } = require(path.resolve(root, '../Claude-Brain/kits/look/proof.js'));
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0].replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'text/plain' }); fs.createReadStream(f).pipe(r); }).listen(0); await new Promise((o) => srv.on('listening', o));
const b = await launch(), u = `http://127.0.0.1:${srv.address().port}/`, bad = [];
const page = async (w, h) => { const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, hasTouch: true })).newPage(); p.on('pageerror', (e) => bad.push(e.message)); return p; };
const go = async (p, d) => { await p.goto(u + '?deal=' + d); await p.waitForFunction(() => window.thirdBase?.g); await p.waitForTimeout(1200); };
await Promise.all([
  (async () => { const p = await page(844, 390); await go(p, 'h10:2'); await p.keyboard.press('h'); await p.waitForTimeout(700); await p.screenshot({ path: '/tmp/cards/shots/side.png' }); })(),
  (async () => { const p = await page(390, 664); await go(p, 's17:7'); await p.keyboard.press('h'); await p.waitForTimeout(1200); await p.screenshot({ path: '/tmp/cards/shots/now.png' });
    await go(p, 'h12:3'); await p.keyboard.press('s'); await p.waitForTimeout(900); await p.screenshot({ path: '/tmp/cards/shots/w12.png' });
    await p.setViewportSize({ width: 844, height: 390 }); await p.waitForTimeout(1500); if (!(await p.locator('.red').count())) bad.push('red card lost on turning'); await p.setViewportSize({ width: 390, height: 664 }); await p.waitForTimeout(1500);
    await p.keyboard.press(' '); await p.waitForTimeout(1200); const c = await p.locator('[data-name=cuts]').boundingBox(); await p.touchscreen.tap(c.x + 60, Math.max(20, c.y + 60)); await p.waitForTimeout(1800); const t = await p.evaluate(() => [document.body.dataset.view, document.querySelector('[data-name=head]')?.textContent]); if (t[0] !== 'card' || !t[1].startsWith('12 against a 3')) bad.push('shoe leads to ' + t); })(),
  (async () => { const p = await page(768, 1024); await go(p, 'p8:6'); await p.keyboard.press('p'); await p.waitForTimeout(1200); await p.screenshot({ path: '/tmp/cards/shots/pad.png' }); })(),
]);
console.log(bad.length ? bad : 'all as it should be'); await b.close(); srv.close();
