// The whole app, not only its first screen: node photo.js <folder of the app> <folder for the pictures> ['<json>']
// phone-1..4: the opening and further down; more-1..4: other views reached from it; page1-1..3 and page2-1..2: two single things
// (or a game being played); dark-1..2: the phone in the dark; desk-1..2: a computer; then-1..2: how it opens at another moment.
// The json is the "photo" part of a request in requests.json; README.md says what each word in it does.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { launch, serve, base } = require('../../kits/look/proof.js');
const PHONE = { width: 390, height: 844 }, DESK = { width: 1440, height: 900 };
const TAPS = 'a[href],button,[role=button],[role=tab]';
const line = (e) => String((e && e.message) || e).split('\n')[0].slice(0, 120);

// Runs inside the page before its own code. Without `stoppable` the clock only starts at another moment and runs on. With it the
// clock can be stopped and slowed (window.__run), so that a throw is photographed at the same moments of the game on every machine.
function clock({ off, stoppable }) {
  const Real = Date, real = performance.now.bind(performance), frame = window.requestAnimationFrame.bind(window);
  let now = () => Real.now() + off;
  if (stoppable) {
    let from = real(), shown = from, speed = 1;
    const at = () => shown + (real() - from) * speed, start = Real.now() + off - at();
    performance.now = at;
    window.__run = (v) => { shown = at(); from = real(); speed = v; };
    window.requestAnimationFrame = (f) => frame(() => f(at()));
    now = () => start + at();
  }
  window.Date = class extends Real { constructor(...a) { if (a.length) super(...a); else super(Math.floor(now())); } static now() { return Math.floor(now()); } };  // whole milliseconds, as a real clock gives them
}

async function photograph(root, out, X) {
  const at = ['.', 'dist', 'public', 'docs', 'app', 'site', 'www', 'src'].map((d) => path.join(root, d)).find((d) => fs.existsSync(path.join(d, 'index.html')));
  if (!at) throw new Error(`no index.html in ${root}`);
  fs.mkdirSync(out, { recursive: true });
  for (const f of fs.readdirSync(out)) if (f.endsWith('.png')) fs.unlinkSync(path.join(out, f)); // an old picture would pass for one of this app
  const server = await serve(at, base(at)), url = `http://127.0.0.1:${server.address().port}${base(at)}/`, browser = await launch();
  const log = { shots: [], views: [], throws: [], errors: [] }, seen = new Set(), pause = X.pause || 1000, things = X.things ? new RegExp(X.things, 'i') : null;

  const open = async (view, scheme, moment) => {
    const phone = view === PHONE, stoppable = Boolean(phone && X.throw && X.throw.moments);
    const c = await browser.newContext({ viewport: view, deviceScaleFactor: phone ? 2 : X.desk_scale || 2, colorScheme: scheme, hasTouch: phone, isMobile: phone, locale: 'en-US', timezoneId: X.zone || 'UTC' });
    const p = await c.newPage();
    p.on('pageerror', (e) => log.errors.push(line(e)));
    if (moment || stoppable) await p.addInitScript(clock, { off: moment ? new Date(moment) - Date.now() : 0, stoppable });
    await start(p);
    return [c, p];
  };
  const start = async (p) => { await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(pause); };
  // On a busy machine every picture in view is loaded and decoded first.
  const still = (p) => p.evaluate(() => Promise.race([
    Promise.all([...document.images].filter((i) => { const r = i.getBoundingClientRect(); return r.width > 1 && r.bottom > -50 && r.top < innerHeight + 50; }).map((i) => i.decode().catch(() => 0)))
      .then(() => new Promise((d) => requestAnimationFrame(() => requestAnimationFrame(d)))),
    new Promise((d) => setTimeout(d, 5000))])).catch(() => 0);
  const snap = async (p) => {
    try { return await p.screenshot({ timeout: 9000 }); } catch { // a page that paints without rest starves the usual way
      const c = await p.context().newCDPSession(p);
      const r = await Promise.race([c.send('Page.captureScreenshot', { format: 'png' }), new Promise((_, no) => setTimeout(() => no(new Error('no picture')), 40000))]);
      return Buffer.from(r.data, 'base64');
    }
  };
  const take = async (p, name, onlyNew) => {
    await still(p);
    const s = await snap(p), h = crypto.createHash('md5').update(s).digest('hex');
    if (onlyNew && seen.has(h)) return false;
    seen.add(h); fs.writeFileSync(path.join(out, `${name}.png`), s); log.shots.push(name);
    return true;
  };
  const words = (p, n = 4000) => p.evaluate((k) => document.body.innerText.replace(/\s+/g, ' ').slice(0, k), n);
  const press = (h, ms = 2500) => h.click({ timeout: ms }).catch(() => h.click({ timeout: ms, force: true }));
  // By the word on it, or by the word it is read out with: a field over a drawing carries no text of its own.
  const button = async (p, re) => {
    for (const x of [p.locator('button,[role=button],a').filter({ hasText: re }), p.getByRole('button', { name: re }), p.getByRole('link', { name: re })]) {
      const h = x.filter({ visible: true }).first();
      if (await h.count()) { await press(h); return true; }
    }
    return false;
  };
  const down = async (p, by) => { const y = await p.evaluate(() => scrollY); await p.mouse.move(200, 400); await p.mouse.wheel(0, by); await p.waitForTimeout(pause / 2); return (await p.evaluate(() => scrollY)) - y; };

  // One single thing, opened by its name whatever carries it: a link, a button, plain words, a picture.
  const thing = async (p, w) => {
    let hit;
    for (const x of [p.getByRole('link', { name: w }), p.getByRole('button', { name: w }), p.getByText(w), p.getByAltText(w), p.getByLabel(w), p.getByTitle(w)]) {
      const v = x.filter({ visible: true }).first();
      if (await v.count().catch(() => 0)) { hit = v; break; }
    }
    if (!hit) throw new Error('not found on the page');
    const now = () => p.evaluate(() => location.href + document.body.innerText.slice(0, 3000)), was = await now();
    await hit.scrollIntoViewIfNeeded({ timeout: 3000 }); await press(hit, 3000); await p.waitForTimeout(pause);
    if ((await now()) === was) log.errors.push(`${w}: nothing changed after the tap`);
  };

  // Everything on the opening that can be tapped and is not one of the things.
  const views = async (p) => {
    const all = await p.evaluate((q) => {
      const o = [];
      for (const e of document.querySelectorAll(q)) {
        const r = e.getBoundingClientRect(), s = getComputedStyle(e);
        if (r.width < 8 || r.height < 8 || s.visibility === 'hidden' || /^(https?:|tel:|mailto:|sms:)/.test(e.getAttribute('href') || '')) continue;
        o.push((e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' '));
      }
      return [...new Set(o)].filter((x) => x && x.length < 70);
    }, TAPS);
    let n = 0;
    for (const w of all.filter((x) => !things || !things.test(x)).slice(0, 9)) {
      if (n >= 4) break;
      try {
        await start(p);
        const was = await words(p), hit = p.locator(TAPS).filter({ hasText: w }).filter({ visible: true }).first(), h = (await hit.count()) ? hit : p.getByLabel(w).first();
        await h.scrollIntoViewIfNeeded({ timeout: 2000 }); await press(h, 2000); await p.waitForTimeout(pause);
        if ((await words(p)) === was && (await p.evaluate(() => scrollY)) < 200) continue;
        if (await take(p, `more-${n + 1}`, true)) { n += 1; log.views.push(w); }
      } catch (e) { log.errors.push(`view ${w}: ${line(e)}`); }
    }
  };

  // A game of questions: one answer after another, two pictures in the first two rounds and two further on.
  const play = async (p, g) => {
    for (const w of X.before || []) { await button(p, new RegExp(w, 'i')); await p.waitForTimeout(pause); }
    for (const [k, a] of g.answers.entries()) {
      if (!(await button(p, new RegExp(a, 'i')))) await button(p, new RegExp(g.otherwise, 'i'));
      await p.waitForTimeout(pause * 1.3); await take(p, `page${k < 2 ? 1 : 2}-${(k % 2) + 1}`);
      if (!(await button(p, new RegExp(g.next, 'i')))) await p.touchscreen.tap(195, 300);
      await p.waitForTimeout(pause * 1.3);
    }
  };

  // A game of one stroke of the thumb. Every way of throwing is tried once; the best one is thrown again and photographed in flight.
  const stroke = async (cdp, p, f) => {
    const steps = Math.max(4, Math.round(f.ms / 12)), t0 = Date.now() / 1000, hold = (f.hold || 0) / 1000;
    const touch = (type, x, y, t) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }], timestamp: t });
    await touch('touchStart', f.from[0], f.from[1], t0); if (hold) await p.waitForTimeout(f.hold);
    for (let i = 1; i <= steps; i += 1) { const q = i / steps; await touch('touchMove', f.from[0] + (f.to[0] - f.from[0]) * q + (f.curl || 0) * q * q, f.from[1] + (f.to[1] - f.from[1]) * q + (f.curlY || 0) * q * q, t0 + hold + (q * f.ms) / 1000); }
    await touch('touchEnd', 0, 0, t0 + hold + f.ms / 1000 + 0.004);
  };
  const toss = async (c, p, g) => {
    const cdp = await c.newCDPSession(p), rest = g.wait || 9000, count = (s) => +((/(\d+)\s*(?:skip|jump|hop|bounce)/i.exec(s) || /^\D{0,12}(\d+)/.exec(s) || [])[1] || 0);
    for (const w of X.before || []) { await button(p, new RegExp(w, 'i')); await p.waitForTimeout(pause); }
    for (const f of g.ways) { await stroke(cdp, p, f); await p.waitForTimeout(rest); log.throws.push(await words(p, 130)); }
    const n = log.throws.map(count), best = g.best ?? n.indexOf(Math.max(...n));
    log.best = best; await stroke(cdp, p, g.ways[best]);
    if (g.moments) {
      const was = await p.evaluate(() => { window.__run(0); return performance.now(); });
      for (const [i, m] of g.moments.entries()) {
        await p.evaluate((goal) => new Promise((done) => { window.__run(0.5); const t = setInterval(() => { if (performance.now() >= goal) { clearInterval(t); window.__run(0); done(); } }, 4); }), was + m);
        await p.waitForTimeout(400); await take(p, `page1-${i + 1}`);
      }
      await p.evaluate(() => window.__run(1));
    } else for (const [i, ms] of [700, 700, 1100].entries()) { await p.waitForTimeout(ms); await take(p, `page1-${i + 1}`); }
    await p.waitForTimeout(rest); await take(p, 'page2-1');
    for (const w of g.list || []) {
      const h = p.locator('button,a,[role=button]').filter({ hasText: w }).filter({ visible: true }).first(), l = (await h.count()) ? h : p.getByLabel(w).first();
      if (!(await l.count())) continue;
      await press(l, 2000).catch(() => l.evaluate((e) => e.click())); await p.waitForTimeout(pause * 1.5); await take(p, 'page2-2'); break;
    }
  };

  const phone = async () => {
    const [c, p] = await open(PHONE, 'light', X.at), tall = await p.evaluate(() => document.documentElement.scrollHeight);
    await take(p, 'phone-1');
    for (let i = 1; i < 4 && i * PHONE.height < tall - 60; i += 1) { await p.evaluate((y) => window.scrollTo(0, y), Math.min(i * PHONE.height, tall - PHONE.height)); await p.waitForTimeout(pause / 2); await take(p, `phone-${i + 1}`); }
    await views(p);
    if (X.play) try { await start(p); await play(p, X.play); } catch (e) { log.errors.push(`play: ${line(e)}`); }
    if (X.throw) try { await start(p); await toss(c, p, X.throw); } catch (e) { log.errors.push(`throw: ${line(e)}`); }
    for (const [i, w] of (X.open || []).slice(0, 2).entries()) try {
      await start(p); await thing(p, w); await take(p, `page${i + 1}-1`);
      for (let k = 2; k <= (i ? 2 : 3); k += 1) { if ((await down(p, 720)) < 80 && k > 2) break; await take(p, `page${i + 1}-${k}`); }
    } catch (e) { log.errors.push(`could not open ${w}: ${line(e)}`); }
    await c.close();
  };
  const pair = async (name, view, scheme, moment, low) => {
    const [c, p] = await open(view, scheme, moment);
    await take(p, `${name}-1`);
    const w = (X.open || [])[0];
    if (w && name !== 'then') try { await thing(p, w); await take(p, `${name}-2`); } catch (e) { log.errors.push(`${name}, ${w}: ${line(e)}`); }
    else if (low) { await down(p, low); await take(p, `${name}-2`); }
    await c.close();
  };
  for (const [name, f] of [['phone', phone], ['dark', () => pair('dark', PHONE, 'dark', X.night || X.at)], ['desk', () => pair('desk', DESK, 'light', X.at, 850)], ['then', async () => { if (X.then) await pair('then', PHONE, 'light', X.then, 720); }]])
    await f().catch((e) => log.errors.push(`${name}: ${line(e)}`));
  await browser.close(); server.close();
  fs.writeFileSync(path.join(out, 'log.json'), JSON.stringify(log, null, 1));
  return log;
}

const [root, out, extra] = process.argv.slice(2);
if (!out) { console.error('usage: node photo.js <folder of the app> <folder for the pictures> [\'{"open": ["Name of one thing"]}\']'); process.exit(2); }
photograph(path.resolve(root), path.resolve(out), extra ? JSON.parse(extra) : {}).then((log) => { console.log(JSON.stringify(log)); process.exit(0); }, (e) => { console.error(`photo.js: ${line(e)}`); process.exit(1); });
