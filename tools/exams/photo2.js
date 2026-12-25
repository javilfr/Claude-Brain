// The whole app, not only its first screen: photo2.js <folder of the build> <out folder> <task>
// opening (up to 4 screens), up to 4 other views reached from it, two single things (3 and 2 screens), the dark, the computer (opening and one thing)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const [root, out, task] = process.argv.slice(2);
const ITEMS = { lights: /hercules|jument|k[õo]pu|hatteras|lindau|pegg|penna/i, birds: /kingfisher|swift|hoopoe|nightjar|woodpecker|roller|shoebill|puffin|owl/i, plants: /lemon|bougainvillea|aloe|lavender|geranium|monstera|swiss|passion|strelitzia|bird of paradise|caper/i, pens: /parker|pelikan|lamy|esterbrook|pilot|custom|waterman|twsbi|onoto|ranga|souver/i, shop: /$^/, kitchen: /$^/ };
const OPEN = { pens: ['Pelikan', 'Custom 823'], lights: ['Hercules', 'Hatteras'], birds: ['Puffin', 'Hoopoe'], plants: ['Lemon', 'Bird of paradise'], shop: [], kitchen: [] }[task];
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
  const ctx = async (view, scheme, touch) => { const c = await b.newContext({ viewport: view, deviceScaleFactor: 2, colorScheme: scheme, hasTouch: touch, isMobile: touch, locale: 'en-US' }), p = await c.newPage(); p.on('pageerror', (e) => log.errors.push(String(e).slice(0, 160))); return [c, p]; };
  const go = async (p) => { await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(1000); };
  // a busy machine: every picture in view is loaded and decoded before the photograph
  const still = (p) => p.evaluate(() => Promise.race([Promise.all([...document.images].filter((i) => { const r = i.getBoundingClientRect(); return r.width > 1 && r.bottom > -50 && r.top < innerHeight + 50; }).map((i) => i.decode().catch(() => 0))).then(() => new Promise((d) => requestAnimationFrame(() => requestAnimationFrame(d)))), new Promise((d) => setTimeout(d, 5000))])).catch(() => 0);
  const take = async (p, n) => { await still(p); const s = await p.screenshot(); const h = crypto.createHash('md5').update(s).digest('hex'); fs.writeFileSync(path.join(out, `${n}.png`), s); log.shots.push(n); seen.add(h); };
  const openOne = async (p, w) => { const hit = p.getByText(w, { exact: false }).filter({ visible: true }).first(); await hit.scrollIntoViewIfNeeded({ timeout: 3000 }); await hit.click({ timeout: 3000 }).catch(() => hit.click({ timeout: 3000, force: true })); await p.waitForTimeout(900); };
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
        await still(p); const s = await p.screenshot(), h = crypto.createHash('md5').update(s).digest('hex'); if (seen.has(h)) continue; seen.add(h);
        n += 1; fs.writeFileSync(path.join(out, `more-${n}.png`), s); log.shots.push(`more-${n}`); log.views.push(w);
      } catch (e) { log.errors.push(`view ${w}: ${String(e).split('\n')[0].slice(0, 80)}`); }
    }
    for (const [i, w] of OPEN.entries()) try {
      await go(p); await openOne(p, w); await take(p, `page${i + 1}-1`);
      for (let k = 2; k <= (i ? 2 : 3); k += 1) { const y0 = await p.evaluate(() => scrollY); await p.mouse.move(200, 400); await p.mouse.wheel(0, 720); await p.waitForTimeout(500); if (await p.evaluate(() => scrollY) - y0 < 80 && k > 2) break; await take(p, `page${i + 1}-${k}`); }
    } catch (e) { log.errors.push(`could not open ${w}: ${String(e).split('\n')[0].slice(0, 100)}`); }
    await c.close();
  };
  const dark = async () => { const [c, p] = await ctx({ width: 390, height: 844 }, 'dark', true); await go(p); await take(p, 'dark-1'); if (OPEN[0]) try { await openOne(p, OPEN[0]); await take(p, 'dark-2'); } catch (e) { log.errors.push('dark page'); } await c.close(); };
  const desk = async () => { const [c, p] = await ctx({ width: 1440, height: 900 }, 'light', false); await go(p); await take(p, 'desk-1'); if (OPEN[0]) try { await openOne(p, OPEN[0]); await take(p, 'desk-2'); } catch (e) { log.errors.push('desk page'); } else { await p.mouse.move(700, 500); await p.mouse.wheel(0, 850); await p.waitForTimeout(500); await take(p, 'desk-2'); } await c.close(); };
  await Promise.all([phone(), dark(), desk()]);
  await b.close(); server.close(); console.log(JSON.stringify(log));
});
