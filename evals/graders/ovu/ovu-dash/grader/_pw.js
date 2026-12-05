const { chromium } = require('playwright');
const fs = require('fs');
const [port, expFile, pre] = process.argv.slice(2);
const exp = JSON.parse(fs.readFileSync(expFile, 'utf8'));
const out = (id, ok, why) => console.log(JSON.stringify({ id: pre + id, ok, why: ok ? '' : String(why || '') }));

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = [], external = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.route('**/*', (route) => {
    const u = new URL(route.request().url());
    if (u.pathname === '/favicon.ico' && u.host === `127.0.0.1:${port}`) return route.fulfill({ status: 204, body: '' });
    if (u.host !== `127.0.0.1:${port}`) { external.push(u.href); return route.abort(); }
    return route.continue();
  });
  const check = async (id, fn) => { try { const why = await fn(); out(id, !why, why); } catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0]); } };
  await page.goto(`http://127.0.0.1:${port}/index.html`);
  let loaded = true;
  try { await page.waitForFunction(() => { const e = document.getElementById('total-revenue'); return e && /\d/.test(e.textContent); }, null, { timeout: 6000 }); } catch (e) { loaded = false; }
  await page.waitForTimeout(400);
  const txt = (sel) => page.evaluate((s) => { const e = document.querySelector(s); return e ? e.textContent.trim() : null; }, sel);

  await check('1', async () => {
    const meta = await page.evaluate(() => { const m = document.querySelector('meta[name="viewport"]'); return m ? m.getAttribute('content') : null; });
    if (!meta || !/width\s*=\s*device-width/.test(meta)) return 'no viewport meta with width=device-width';
    if (external.length) return 'external request: ' + external[0];
    if (errors.length) return 'console error: ' + errors[0].slice(0, 80);
    return loaded ? null : 'the page never showed a total revenue';
  });
  await check('2', async () => { const t = await txt('#total-revenue'); return t === exp.revenue ? null : `#total-revenue is ${JSON.stringify(t)}, expected ${exp.revenue}`; });
  await check('3', async () => { const t = await txt('#total-units'); return t === exp.units ? null : `#total-units is ${JSON.stringify(t)}, expected ${exp.units}`; });
  await check('4', async () => {
    const rows = await page.evaluate(() => {
      const t = document.querySelector('table#by-region'); if (!t) return null;
      return Array.from(t.querySelectorAll('tr')).filter((r) => r.querySelector('td')).map((r) => ({ cells: Array.from(r.children).map((c) => c.textContent.trim()), inBody: !!r.closest('tbody'), th: !!r.querySelector('th') }));
    });
    if (!rows) return 'no table#by-region';
    const want = exp.regions;
    if (rows.length !== want.length) return `${rows.length} region rows, expected ${want.length}`;
    for (let i = 0; i < want.length; i++) {
      const c = rows[i].cells;
      if (c.length !== 2 || c[0] !== want[i][0] || c[1] !== want[i][1]) return `row ${i + 1} is ${JSON.stringify(c)}, expected ${JSON.stringify(want[i])}`;
    }
    const hasTh = await page.evaluate(() => !!document.querySelector('table#by-region th'));
    return hasTh ? null : 'the header cells are not <th>';
  });
  await check('5', async () => {
    const info = await page.evaluate(() => {
      const e = document.getElementById('region-chart'); if (!e) return null;
      const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
      const o = { tag: e.tagName.toLowerCase(), w: r.width, h: r.height, vis: cs.display !== 'none' && cs.visibility !== 'hidden' && !e.hidden, rects: e.querySelectorAll('rect').length, colors: 0 };
      if (o.tag === 'canvas' && e.width && e.height) {
        const d = e.getContext('2d').getImageData(0, 0, e.width, e.height).data; const s = new Set();
        for (let i = 0; i < d.length; i += 4) s.add((d[i] << 24) | (d[i + 1] << 16) | (d[i + 2] << 8) | d[i + 3]);
        o.colors = s.size;
      }
      return o;
    }).catch(() => null);
    if (!info) return 'no #region-chart';
    if (info.tag !== 'svg' && info.tag !== 'canvas') return `#region-chart is a <${info.tag}>`;
    if (!info.vis || info.w < 20 || info.h < 20) return `chart not visible or too small (${info.w}x${info.h})`;
    if (info.w > 390.5) return `chart is ${info.w}px wide`;
    if (info.tag === 'svg' && info.rects < exp.regions.length) return `${info.rects} <rect> for ${exp.regions.length} regions`;
    if (info.tag === 'canvas' && info.colors < 2) return 'canvas is blank';
    return null;
  });
  await check('6', async () => {
    const m = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, iw: window.innerWidth }));
    if (m.iw !== 390) return `layout viewport is ${m.iw}px, not 390 (viewport meta?)`;
    return m.sw <= 390 && m.bw <= 390 ? null : `scrollWidth ${m.sw} (body ${m.bw}) exceeds 390`;
  });
  await check('7', async () => {
    const rows = await page.evaluate(() => {
      const t = document.querySelector('table#all-sales'); if (!t) return null;
      return Array.from(t.querySelectorAll('tbody tr')).map((r) => Array.from(r.children).map((c) => c.textContent.trim()));
    });
    if (!rows) return 'no table#all-sales';
    if (rows.length !== exp.rows.length) return `${rows.length} rows, expected ${exp.rows.length}`;
    for (let i = 0; i < rows.length; i++) {
      const w = exp.rows[i], c = rows[i];
      for (const f of [w[0], w[1], w[2], w[3]]) if (!c.includes(f)) return `row ${i + 1} lacks cell ${JSON.stringify(f)} (has ${JSON.stringify(c).slice(0, 80)})`;
      if (!c.some((x) => x === w[4] || x === '$' + w[4] || Number(x.replace(/[$,]/g, '')) === Number(w[4]))) return `row ${i + 1} lacks unit price ${w[4]}`;
    }
    const injected = await page.evaluate(() => document.querySelectorAll('outer, co').length);
    if (injected) return 'region/product text was injected as HTML elements';
    // the wide table must scroll inside its own container
    const wrap = await page.evaluate(() => {
      const t = document.querySelector('table#all-sales'); let p = t.parentElement;
      while (p && p !== document.body && p !== document.documentElement) {
        const cs = getComputedStyle(p);
        if (/(auto|scroll)/.test(cs.overflowX) && p.clientWidth <= 390) return true;
        p = p.parentElement;
      }
      return t.getBoundingClientRect().width <= 390;
    });
    return wrap ? null : 'table#all-sales is wider than the screen and not in its own scrolling container';
  });
  await browser.close();
})().catch((e) => { console.log(JSON.stringify({ id: pre + '1', ok: false, why: String(e).slice(0, 100) })); process.exit(0); });
