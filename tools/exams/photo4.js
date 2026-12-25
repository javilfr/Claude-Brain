// The whole app, not only its first screen: photo3.js <folder of the build> <out folder> <task> [json: {flick:{from,to,ms,curl,hold}, before:[words to tap first]}]
// opening (up to 4 screens), up to 4 other views reached from it, two single things (3 and 2 screens), the dark, the computer (opening and one thing)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const [root, out, task, extra] = process.argv.slice(2); const X = extra ? JSON.parse(extra) : {};
const ITEMS = { lights: /hercules|jument|k[õo]pu|hatteras|lindau|pegg|penna/i, birds: /kingfisher|swift|hoopoe|nightjar|woodpecker|roller|shoebill|puffin|owl/i, plants: /lemon|bougainvillea|aloe|lavender|geranium|monstera|swiss|passion|strelitzia|bird of paradise|caper/i, pens: /parker|pelikan|lamy|esterbrook|pilot|custom|waterman|twsbi|onoto|ranga|souver/i, shop: /$^/, kitchen: /$^/, photos: /low water|stones and more|nothing on the horizon|where the creek|driftwood|estuary before|fog coming|moss, upwards|cliff goes missing|out of season|gull minding|one euro|steps at six|end of the jetty|plansar|the teeth|it shows itself|shade first|after the storm/i, jobs: /fjord|gr[øo]nn|weide|polder|l[üu]beck|kante|nordhavn|broen|loop|ooststroom|hede|drei|ghent|parkwerk|skov|tidewater|lindholm|fl[äa]che|waterlinie|bolig|g[äa]rten|fold|kiel|marsk|groenbedrijf|alster|bygd|rand|blau|kyst|tuin|vejle|terra|mol/i, cards: /^(hit|stand|double|split|surrender|deal|next)/i, stones: /$^/ };
const OPEN = { pens: ['Pelikan', 'Custom 823'], lights: ['Hercules', 'Hatteras'], birds: ['Puffin', 'Hoopoe'], plants: ['Lemon', 'Bird of paradise'], shop: [], kitchen: [], photos: ['Low water', 'Stones and more stones'], jobs: ['Fjord & Falk', 'Broen'], cards: [], stones: [] }[task];
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf', webmanifest: 'application/manifest+json' };
const base = ['.', 'dist', 'public', 'docs', 'app', 'site', 'www', 'src'].map((d) => path.join(root, d)).find((d) => fs.existsSync(path.join(d, 'index.html')));
if (!base) { console.log(JSON.stringify({ error: 'no index.html' })); process.exit(0); }
fs.mkdirSync(out, { recursive: true });
const server = http.createServer((q, r) => {
  let f = path.join(base, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
server.listen(0, async () => {
  const url = `http://127.0.0.1:${server.address().port}/`, b = await chromium.launch(), log = { errors: [], shots: [], views: [] }, seen = new Set();
  const ctx = async (view, scheme, touch) => { const c = await b.newContext({ viewport: view, deviceScaleFactor: X.k && !touch ? X.k : 2, colorScheme: scheme, hasTouch: touch, isMobile: touch, locale: 'en-US', timezoneId: X.zone || 'UTC' }), p = await c.newPage(); const now = scheme === 'dark' ? X.night || X.at : X.at; if (now && !X.moments) await p.addInitScript((off) => { const R = Date, N = () => R.now() + off; window.Date = class extends R { constructor(...a) { if (a.length) super(...a); else super(N()); } static now() { return N(); } }; }, new Date(now) - Date.now()); /* the clock runs on from there */ if (X.moments) await p.addInitScript((off) => { const now = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window), D = Date; let base = now(), out = base, k = 1, lag = 0; const at = () => out + (now() - base) * k;
    performance.now = at; window.__run = (v) => { out = at(); base = now(); k = v; }; window.requestAnimationFrame = (f) => raf(() => f(at())); const d0 = D.now() + off - at(); window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(d0 + at()); } static now() { return d0 + at(); } }; }, now ? new Date(now) - Date.now() : 0);
    p.on('pageerror', (e) => log.errors.push(String(e).slice(0, 160))); return [c, p]; };
  const go = async (p) => { await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(1000); };
  // a busy machine: every picture in view is loaded and decoded before the photograph
  const still = (p) => p.evaluate(() => Promise.race([Promise.all([...document.images].filter((i) => { const r = i.getBoundingClientRect(); return r.width > 1 && r.bottom > -50 && r.top < innerHeight + 50; }).map((i) => i.decode().catch(() => 0))).then(() => new Promise((d) => requestAnimationFrame(() => requestAnimationFrame(d)))), new Promise((d) => setTimeout(d, 5000))])).catch(() => 0);
  // a page that paints without rest can starve the usual way
  const snap = async (p) => { try { return await p.screenshot({ timeout: 9000 }); } catch { const c = await p.context().newCDPSession(p), r = await Promise.race([c.send('Page.captureScreenshot', { format: 'png' }), new Promise((_, no) => setTimeout(() => no(new Error('no picture')), 40000))]); return Buffer.from(r.data, 'base64'); } };
  const take = async (p, n) => { await still(p); const s = await snap(p); const h = crypto.createHash('md5').update(s).digest('hex'); fs.writeFileSync(path.join(out, `${n}.png`), s); log.shots.push(n); seen.add(h); };
  const openOne = async (p, w) => {
    const ways = [p.getByRole('link', { name: w }), p.getByRole('button', { name: w }), p.getByText(w, { exact: false }), p.getByAltText(w, { exact: false }), p.getByLabel(w, { exact: false }), p.getByTitle(w, { exact: false })]; let hit = null;
    for (const x of ways) { const v = x.filter({ visible: true }).first(); if (await v.count().catch(() => 0)) { hit = v; break; } }
    if (!hit) throw new Error('not found on the page');
    const was = await p.evaluate(() => location.href + document.body.innerText.slice(0, 3000)); await hit.scrollIntoViewIfNeeded({ timeout: 3000 }); await hit.click({ timeout: 3000 }).catch(() => hit.click({ timeout: 3000, force: true })); await p.waitForTimeout(1100);
    if (await p.evaluate(() => location.href + document.body.innerText.slice(0, 3000)) === was) log.errors.push(`${w}: nothing changed after the tap`); };
  // cards: one answer after another, two screens after an answer, two hands further on
  const play = async (p, take, n) => {
    const tap = async (re) => { let h = p.locator('button,[role=button],a').filter({ hasText: re }).filter({ visible: true }).first(); if (!(await h.count())) h = p.getByRole('button', { name: re }).filter({ visible: true }).first(); if (!(await h.count())) return false; await h.click({ timeout: 2500 }).catch(() => h.click({ timeout: 2500, force: true })); return true; };
    for (const w of X.before || []) { await tap(new RegExp(w, 'i')); await p.waitForTimeout(900); }
    const answers = [/^\s*(stand|stay)/i, /^\s*(hit|card)/i, /^\s*(double)/i, /^\s*(stand|stay)/i];
    for (let k = 0; k < 4; k += 1) { if (!(await tap(answers[k]))) await tap(/hit|stand|double|split/i); await p.waitForTimeout(1300); await take(p, `${n}${k < 2 ? 1 : 2}-${k % 2 + 1}`); if (!(await tap(/next|deal|continue|go on/i))) await p.touchscreen.tap(195, 300); await p.waitForTimeout(1300); }
  };
  // stones: the same six throws for every build, the best one photographed in flight
  const flick = async (cdp, p, f) => { const m = Math.max(4, Math.round(f.ms / 12)), t0 = Date.now() / 1000; await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: f.from[0], y: f.from[1] }], timestamp: t0 }); if (f.hold) await p.waitForTimeout(f.hold); for (let i = 1; f.pull && i <= 5; i += 1) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: f.from[0], y: f.from[1] + f.pull * i / 5 }], timestamp: t0 + (f.hold || 0) / 1000 + i * 0.02 }); const T0 = t0 + (f.hold || 0) / 1000 + (f.pull ? 0.1 : 0), y0 = f.from[1] + (f.pull || 0);
    for (let i = 1; i <= m; i += 1) { const q = i / m, bend = (f.curl || 0) * q * q; await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: f.from[0] + (f.to[0] - f.from[0]) * q + bend + (f.bow || 0) * Math.sin(q * Math.PI), y: y0 + (f.to[1] - y0) * q + (f.curlY || 0) * q * q }], timestamp: T0 + q * f.ms / 1000 }); }
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [], timestamp: T0 + f.ms / 1000 + 0.004 }); };
  const toss = async (c, p, take) => {
    const cdp = await c.newCDPSession(p), F = X.flicks; for (const w of X.before || []) { await p.getByText(w, { exact: false }).filter({ visible: true }).first().tap().catch(() => 0); await p.waitForTimeout(900); }
    for (const [k, f] of X.once ? [] : F.entries()) { await flick(cdp, p, f); await p.waitForTimeout(X.wait || 9500); log.views.push((await p.evaluate(() => document.body.innerText)).replace(/\s+/g, ' ').slice(0, 130)); for (const w of X.next || []) await p.getByText(w, { exact: false }).filter({ visible: true }).first().tap({ timeout: 800 }).catch(() => 0); await p.waitForTimeout(900); }
    await flick(cdp, p, F[X.best || 0]);
    if (X.moments) { let was = await p.evaluate(() => { window.__run(0); return performance.now(); }); for (const [i, m] of X.moments.entries()) { const goal = was + m; await p.evaluate((g) => new Promise((done) => { window.__run(0.5); const t = setInterval(() => { if (performance.now() >= g) { clearInterval(t); window.__run(0); done(); } }, 4); }), goal); await p.waitForTimeout(400); await take(p, `page1-${i + 1}`); } await p.evaluate(() => window.__run(1)); await p.waitForTimeout(X.wait || 9000); await take(p, 'page2-1'); }
    else { await p.waitForTimeout(700); await take(p, 'page1-1'); await p.waitForTimeout(700); await take(p, 'page1-2'); await p.waitForTimeout(1100); await take(p, 'page1-3'); await p.waitForTimeout(X.wait || 9000); await take(p, 'page2-1'); }
    for (const w of X.list || []) { const h = p.locator('button,a,[role=button]').filter({ hasText: w }).filter({ visible: true }).first(), at = (await h.count()) ? h : p.getByLabel(w, { exact: false }).first(); if (await at.count()) { await at.tap({ timeout: 2000 }).catch(() => at.click({ force: true, timeout: 2000 })).catch(() => at.evaluate((e) => e.click())); await p.waitForTimeout(1500); await take(p, 'page2-2'); break; } }
  };
  const phone = async () => {
    const V = { width: 390, height: 844 }, [c, p] = await ctx(V, 'light', true); await go(p); await take(p, 'phone-1');
    const tall = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let i = 1; i < 4 && i * V.height < tall - 60; i += 1) { await p.evaluate((y) => window.scrollTo(0, y), Math.min(i * V.height, tall - V.height)); await p.waitForTimeout(450); await take(p, `phone-${i + 1}`); }
    // the other views: everything on the opening that can be tapped and is not one of the things
    const words = await p.evaluate(() => { const o = []; for (const e of document.querySelectorAll('a[href],button,[role=button],[role=tab]')) { const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 8 || r.height < 8 || s.visibility === 'hidden' || s.display === 'none') continue; const h = e.getAttribute('href') || ''; if (/^(https?:|tel:|mailto:|sms:)/.test(h)) continue; o.push((e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ')); } return [...new Set(o)].filter((x) => x && x.length < 70); });
    let n = 0;
    for (const w of words.filter((x) => !ITEMS[task].test(x)).slice(0, 9)) {
      if (n >= 4) break;
      try {
        await go(p); const before = await p.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').slice(0, 4000));
        const hit = p.locator('a[href],button,[role=button],[role=tab]').filter({ hasText: w }).filter({ visible: true }).first();
        const at = (await hit.count()) ? hit : p.getByLabel(w, { exact: false }).first();
        await at.scrollIntoViewIfNeeded({ timeout: 2000 }); await at.click({ timeout: 2000 }).catch(() => at.click({ timeout: 2000, force: true })); await p.waitForTimeout(900);
        const after = await p.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').slice(0, 4000)), moved = await p.evaluate(() => scrollY);
        if (after === before && moved < 200) continue;
        await still(p); const s = await snap(p), h = crypto.createHash('md5').update(s).digest('hex'); if (seen.has(h)) continue; seen.add(h);
        n += 1; fs.writeFileSync(path.join(out, `more-${n}.png`), s); log.shots.push(`more-${n}`); log.views.push(w);
      } catch (e) { log.errors.push(`view ${w}: ${String(e).split('\n')[0].slice(0, 80)}`); }
    }
    if (task === 'cards') try { await go(p); await play(p, take, 'page'); } catch (e) { log.errors.push(`play: ${String(e).split('\n')[0].slice(0, 120)}`); }
    if (task === 'stones') try { await go(p); await toss(c, p, take); } catch (e) { log.errors.push(`throw: ${String(e).split('\n')[0].slice(0, 120)}`); }
    for (const [i, w] of OPEN.entries()) try {
      await go(p); await openOne(p, w); await take(p, `page${i + 1}-1`);
      for (let k = 2; k <= (i ? 2 : 3); k += 1) { const y0 = await p.evaluate(() => scrollY); await p.mouse.move(200, 400); await p.mouse.wheel(0, 720); await p.waitForTimeout(500); if (await p.evaluate(() => scrollY) - y0 < 80 && k > 2) break; await take(p, `page${i + 1}-${k}`); }
    } catch (e) { log.errors.push(`could not open ${w}: ${String(e).split('\n')[0].slice(0, 100)}`); }
    await c.close();
  };
  const dark = async () => { const [c, p] = await ctx({ width: 390, height: 844 }, 'dark', true); await go(p); await take(p, 'dark-1'); if (OPEN[0]) try { await openOne(p, OPEN[0]); await take(p, 'dark-2'); } catch (e) { log.errors.push('dark page'); } await c.close(); };
  const desk = async () => { const [c, p] = await ctx({ width: 1440, height: 900 }, 'light', false); await go(p); await take(p, 'desk-1'); if (OPEN[0]) try { await openOne(p, OPEN[0]); await take(p, 'desk-2'); } catch (e) { log.errors.push('desk page'); } else { await p.mouse.move(700, 500); await p.mouse.wheel(0, 850); await p.waitForTimeout(500); await take(p, 'desk-2'); } await c.close(); };
  const then = async () => { if (!X.then) return; const was = X.at; X.at = X.then; const [c, p] = await ctx({ width: 390, height: 844 }, 'light', true); X.at = was; await go(p); await take(p, 'then-1'); await p.mouse.move(200, 400); await p.mouse.wheel(0, 720); await p.waitForTimeout(600); await take(p, 'then-2'); await c.close(); };
  await then().catch((e) => log.errors.push(`then: ${String(e).split('\n')[0].slice(0, 120)}`));
  if (X.slow) for (const f of [phone, dark, desk]) await f().catch((e) => log.errors.push(String(e).split('\n')[0].slice(0, 120))); else await Promise.all([phone(), dark(), desk()]);
  await b.close(); server.close(); console.log(JSON.stringify(log));
});
