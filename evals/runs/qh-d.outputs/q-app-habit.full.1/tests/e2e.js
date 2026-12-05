// Phone-size browser check: layout, add, mark, streaks, persistence, offline reload.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '../app');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((q, r) => {
  let f = decodeURIComponent(q.url.split('?')[0]); if (f.endsWith('/')) f += 'index.html';
  const p = path.join(root, path.normalize(f));
  if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r);
});
const ok = (c, m) => { if (!c) throw new Error('FAIL: ' + m); console.log('ok -', m); };
(async () => {
  await new Promise(r => server.listen(0, r));
  const url = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = []; page.on('pageerror', e => errors.push(e.message));
  page.on('dialog', d => d.accept());
  await page.goto(url);
  ok(await page.isVisible('#empty'), 'empty state shown on first open');
  ok((await page.innerText('body')).trim().length > 20, 'page is not blank');

  for (const n of ['Leer 20 min', 'Correr']) { await page.fill('#habit-name', n); await page.click('button[type=submit]'); }
  ok(await page.locator('.habit').count() === 2, 'two habits added');
  await page.fill('#habit-name', 'leer 20 MIN'); await page.click('button[type=submit]');
  ok(await page.locator('.habit').count() === 2, 'duplicate name rejected');

  const h = page.locator('.habit').first();
  ok((await h.locator('.cur').innerText()) === '0 días', 'current streak starts at 0');
  await h.locator('.check').tap();
  ok((await h.locator('.check').getAttribute('aria-pressed')) === 'true', 'today marked done');
  ok((await h.locator('.cur').innerText()) === '1 día', 'current streak 1 after marking today');
  // Mark the two previous days in the week strip -> streak 3.
  const days = h.locator('.day');
  await days.nth(5).tap(); await days.nth(4).tap();
  ok((await h.locator('.cur').innerText()) === '3 días', 'current streak 3 with past days');
  ok((await h.locator('.best').innerText()) === '3 días', 'best streak 3');
  // Unmark yesterday -> current 1, best stays 1 (runs: 1 and 1).
  await days.nth(5).tap();
  ok((await h.locator('.cur').innerText()) === '1 día', 'unmarking yesterday breaks current streak');
  ok((await h.locator('.best').innerText()) === '1 día', 'best recomputed after unmark');
  await days.nth(5).tap();
  ok((await page.locator('.habit').nth(1).locator('.cur').innerText()) === '0 días', 'other habit independent');

  const sw = await page.evaluate(() => document.documentElement.scrollWidth);
  ok(sw <= 390, 'no sideways scroll at 390px (scrollWidth ' + sw + ')');
  fs.mkdirSync(path.join(__dirname, '../docs/evidence'), { recursive: true });
  await page.screenshot({ path: path.join(__dirname, '../docs/evidence/phone-390.png'), fullPage: true });

  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.reload();
  ok((await page.locator('.habit').first().locator('.cur').innerText()) === '3 días', 'data persists after reload');

  await ctx.setOffline(true);
  server.close();
  await page.reload();
  ok(await page.locator('.habit').count() === 2, 'app loads and shows data offline with server down');
  await page.locator('.habit').nth(1).locator('.check').tap();
  ok((await page.locator('.habit').nth(1).locator('.cur').innerText()) === '1 día', 'marking works offline');

  await page.locator('.habit').nth(1).locator('.del').tap();
  ok(await page.locator('.habit').count() === 1, 'habit deleted after confirm');
  ok(errors.length === 0, 'no page errors ' + errors.join('; '));
  await browser.close();
  console.log('E2E PASSED');
})().catch(e => { console.error(e); process.exit(1); });
