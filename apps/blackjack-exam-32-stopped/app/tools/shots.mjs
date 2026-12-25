// Photographs named moments of the table: node tools/shots.mjs <out folder> [phone|desk]
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
const require = createRequire(import.meta.url);
const LOOK = process.env.LOOK || path.resolve(import.meta.dirname, '../../Claude-Brain/kits/look');
const { launch } = require(LOOK + '/proof.js');
const root = path.resolve(import.meta.dirname, '..'), out = process.argv[2] || '/tmp/cards/shots', form = process.argv[3] || 'phone';
fs.mkdirSync(out, { recursive: true });
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2', '.png': 'image/png' };
const server = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPE[path.extname(f)] || 'text/plain' }); fs.createReadStream(f).pipe(r); }).listen(0);
await new Promise((ok) => server.on('listening', ok));
const at = `http://127.0.0.1:${server.address().port}/`;
const browser = await launch();
const size = form === 'desk' ? { width: 1440, height: 900 } : { width: 390, height: +(process.argv[4] || 760) };
const trouble = [];
const moments = {
  ask: ['h16:10', []], wrong: ['h16:10', ['s']], right: ['h16:10', ['r']], hit: ['h12:2', ['h']], double: ['h11:6', ['d']], split: ['p8:6', ['p']], splits: ['p2:5', ['p', '*', '*', '*']], soft: ['s18:9', ['h', '*']], many: ['h8:7', ['*', '*', '*', '*']], court: ['p10:1', ['s']],
};
const memo = await (async () => { const { fresh, CELLS } = await import('../js/game.js'); const m = fresh(); m.n = 240; m.run = 7; m.told = true; CELLS.forEach((k, i) => { if (i % 3 === 0) m.cells[k] = { row: 3, owe: 0, due: 0, no: 0, yes: 3 }; }); ['h12:3', 's18:9', 'p9:7', 'h16:10'].forEach((k) => { m.cells[k] = { row: 0, owe: 3, due: 9999, no: 2, yes: 1 }; }); return JSON.stringify(m); })();
const fresh_ = new Set(['ask', 'many']);
const VIEWS = process.argv[6]?.split(',') || [];
await Promise.all(VIEWS.map(async (v) => {
  const page = await (await browser.newContext({ viewport: size, deviceScaleFactor: 2, hasTouch: form !== 'desk' })).newPage(); const act = (x, y) => (form === 'desk' ? page.mouse.click(x, y) : page.touchscreen.tap(x, y));
  page.on('pageerror', (e) => trouble.push(v + ': ' + e.message)); page.on('console', (c) => ['error', 'warning'].includes(c.type()) && trouble.push(v + ': ' + c.text()));
  await page.addInitScript((t) => { localStorage['third-base'] ??= t; }, memo); await page.goto(at); await page.waitForFunction(() => window.thirdBase?.g); await page.waitForTimeout(600);
  const c = await page.locator('[data-name=chart]').boundingBox(); await act(c.x + c.width / 2, c.y + Math.min(c.height / 2, 60)); await page.waitForTimeout(1800);
  for (const n of ['ten', 'signals'].slice(0, ['card', 'ten', 'signals'].indexOf(v))) { await page.locator(`.place:visible .words a[href="#${n}"]`).click(); await page.waitForTimeout(1500); }
  await page.screenshot({ path: `${out}/${v}.png`, fullPage: v === 'signals' });
  if (v === 'card') { await page.locator('.deal').click(); await page.waitForTimeout(1500); const s = await page.evaluate(() => [document.body.dataset.view, thirdBase.g.key, location.hash]); if (s[0] !== 'table' || s[2]) trouble.push('deal me: ' + s); else console.log('dealt from the card:', s[1]); }
  else { await page.goBack(); await page.waitForTimeout(1200); const s = await page.evaluate(() => document.body.dataset.view); if (s !== 'table') trouble.push('Back leads to ' + s); }
}));
const only = process.argv[5]?.split(',');
await Promise.all(Object.entries(moments).filter(([n]) => !only || only.includes(n)).map(async ([name, [deal, keys]]) => {
  const page = await (await browser.newContext({ viewport: size, deviceScaleFactor: 2, hasTouch: form !== 'desk' })).newPage();
  page.on('pageerror', (e) => trouble.push(name + ': ' + e.message)); page.on('console', (c) => ['error', 'warning'].includes(c.type()) && trouble.push(name + ': ' + c.text()));
  if (!fresh_.has(name)) await page.addInitScript((t) => { localStorage['third-base'] ??= t; }, memo);
  await page.goto(at + '?deal=' + deal); await page.waitForFunction(() => window.thirdBase?.g); await page.waitForTimeout(1500);
  for (const k of keys) { const key = k === '*' ? await page.evaluate(() => { const { g, G } = thirdBase; return g.over ? '' : { H: 'h', S: 's', D: 'd', P: 'p', R: 'r' }[G.asks(g).act]; }) : k; if (key) await page.keyboard.press(key); await page.waitForTimeout(700); }
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}/${name}.png` });
}));
await browser.close(); server.close();
console.log(trouble.length ? [...new Set(trouble)].join('\n') : 'no errors');
