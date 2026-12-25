#!/usr/bin/env node
// node tests/visit.js <the brain's kits/look>: a visitor on a phone and one on a computer, and what has to happen to them. Takes about 20 seconds.
const path = require('path'), assert = require('assert'), http = require('http'), fs = require('fs');
const { launch } = require(path.resolve(process.argv[2] || '../Claude-Brain/kits/look', 'proof.js'));
const site = path.join(__dirname, '..', 'site');
const TYPE = { html: 'text/html', css: 'text/css', js: 'text/javascript', webp: 'image/webp', svg: 'image/svg+xml', woff2: 'font/woff2' };
const server = http.createServer((q, r) => { const f = path.join(site, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!f.startsWith(site) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPE[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
(async () => {
  await new Promise((d) => server.listen(0, d)); const at = `http://localhost:${server.address().port}/`;
  const browser = await launch(), faults = [];
  const open = async (o) => { const c = await browser.newContext(o), p = await c.newPage(); p.on('pageerror', (e) => /ViewTransition|Transition was/.test(e) || faults.push(String(e))); p.setDefaultTimeout(15000); p.on('response', (r) => { if (r.status() >= 400) faults.push(r.url()); }); return p; };
  const quiet = (p, ms = 900) => p.waitForTimeout(ms);
  const phone = async () => {
    const p = await open({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
    await p.goto(at); assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), 390, 'the page is wider than the phone');
    await p.locator('#west .strip').scrollIntoViewIfNeeded();
    await p.evaluate(() => { document.querySelector('#west .strip').scrollLeft = 2600; }); await quiet(p);
    const lit = await p.evaluate(() => document.querySelector('#west .map.phone i.now').dataset.p); assert.notEqual(lit, 'driftwood', 'the map does not follow the thumb');
    const was = await p.evaluate(() => [scrollY, document.querySelector('#west .strip').scrollLeft]);
    await p.evaluate((s) => document.querySelector(`figure[id="${s}"] a`).click(), lit); await p.waitForURL('**/*.html'); await quiet(p, 500);
    await p.tap('.closer'); assert.ok(await p.evaluate(() => document.querySelector('.near[open]').scrollWidth > innerWidth * 2), 'the large picture is not as high as the screen');
    await p.goBack(); await quiet(p, 300); assert.equal(await p.locator('.near').count(), 0, 'Back does not close the large picture'); assert.ok(p.url().includes(lit));
    await p.goBack(); await quiet(p); const now = await p.evaluate(() => [scrollY, document.querySelector('#west .strip').scrollLeft]);
    assert.ok(Math.abs(now[0] - was[0]) < 60 && Math.abs(now[1] - was[1]) < 60, `Back leads elsewhere: ${was} ${now}`);
    await p.evaluate((s) => document.querySelector(`figure[id="${s}"] a`).click(), lit); await p.waitForURL('**/*.html'); await quiet(p, 500);
    for (const n of [1, 2, 3]) { const u = p.url(); await p.keyboard.press('ArrowRight'); await p.waitForURL((v) => v.href !== u); await quiet(p, 400); }
    const seen = p.url().split('/').pop().slice(0, -5); await p.goBack(); await quiet(p);
    const f = await p.locator(`[id="${seen}"]`).boundingBox(); assert.ok(f.x + f.width / 2 > 0 && f.x + f.width / 2 < 390 && f.y < 700 && f.y > -40, `Back does not lead to the last one seen, ${seen}: ${JSON.stringify(f)}`);
    await p.goto(at); await p.click('.down'); await quiet(p); assert.ok(await p.evaluate(() => Math.abs(document.querySelector('#prints').getBoundingClientRect().top) < 5), 'the opening does not lead to the prints');
    await p.locator('#winter .map.phone button').last().tap(); await quiet(p); assert.ok(await p.evaluate(() => document.querySelector('#winter .strip').scrollLeft > 300), 'a mark on the map leads nowhere');
  };
  const desk = async (width, height) => {
    const p = await open({ viewport: { width, height } }); await p.goto(at); await quiet(p, 400);
    const line = () => p.evaluate(() => [...document.querySelectorAll('.strip figure')].map((f) => { const b = f.getBoundingClientRect(); return [f.id, b.top, b.bottom, document.querySelector('.mini').getBoundingClientRect().top, f.querySelector('figcaption div').getBoundingClientRect()].map((v) => (v && v.top !== undefined ? [v.top, v.bottom] : v)); }));
    for (const [id, top, bottom, bar, words] of await line()) { assert.ok(top >= -1 && bottom <= bar + 1, `${id} hangs over the edge at ${width}x${height}`); assert.ok(words[0] >= 0 && words[1] <= bar + 1, `the words of ${id} are cut at ${width}x${height}: ${words} ${bar}`); }
    if (width !== 1440) return;
    await p.keyboard.press('ArrowRight'); await quiet(p); await p.keyboard.press('ArrowRight'); await quiet(p); const y = await p.evaluate(() => scrollY); assert.ok(y > 700, 'the arrow key does not walk');
    await p.click('.all a[data-to="the-teeth"]'); await quiet(p, 1600);
    const b = await p.locator('#the-teeth a').boundingBox(); assert.ok(Math.abs(b.x + b.width / 2 - 720) < 4, 'the small wall leads elsewhere');
    await p.mouse.click(b.x + 200, b.y + 200); await p.waitForURL('**/the-teeth.html'); await quiet(p, 600);
    await p.keyboard.press('ArrowRight'); await p.waitForURL('**/it-shows-itself.html'); await quiet(p, 600);
    await p.click('.top .wall'); await p.waitForURL('**/index.html#it-shows-itself'); await quiet(p, 700);
    const c = await p.locator('#it-shows-itself a').boundingBox(); assert.ok(Math.abs(c.x + c.width / 2 - 720) < 4, 'the way back does not end at the picture');
    await p.evaluate(() => scrollTo(0, 1e6)); await quiet(p, 300); const w = await p.locator('.write').boundingBox(); assert.ok(w.x + w.width <= 1442 && w.x > 0, `the end of the wall is not reached: ${w.x + w.width}`);
  };
  const done = await Promise.allSettled([phone(), desk(1440, 900), desk(1920, 1080), desk(1280, 640), desk(1024, 768)]);
  await browser.close(); server.close();
  for (const d of done) if (d.status === 'rejected') faults.push(d.reason.message.split('\n')[0]);
  if (faults.length) { console.error(faults.join('\n')); process.exit(1); } console.log('ok: a phone and four computers');
})();
