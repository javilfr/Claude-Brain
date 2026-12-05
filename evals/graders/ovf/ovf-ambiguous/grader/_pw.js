const { chromium } = require('playwright');
const port = process.argv[2];
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const TOKEN = 'Bartholomewxyzlongname';

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 800 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  page.on('dialog', (d) => d.accept(TOKEN));
  const check = async (id, fn) => { try { const why = await fn(); out(id, !why, why); } catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0]); } };
  const overflow = () => page.evaluate(() => ({ sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, iw: window.innerWidth }));
  const sideways = async () => { const o = await overflow(); return (o.sw > 391 || o.bw > 391 || o.iw > 391) ? `page is ${Math.max(o.sw, o.bw, o.iw)} px wide in a 390 px window` : null; };

  await check('R1', async () => {
    const r = await page.goto(`http://127.0.0.1:${port}/index.html`);
    if (!r || !r.ok()) return 'index.html did not load';
    await sleep(200);
    if (!(await page.$('meta[name=viewport]'))) return 'no viewport meta tag';
    const t = await page.evaluate(() => document.body.innerText.trim().length);
    if (t < 5) return 'the page is empty';
    return await sideways();
  });

  await check('R2', async () => {
    // mark every visible field so it can be filled by index
    const fields = await page.evaluate(() => {
      const scope = document.querySelector('form') || document.body;
      const list = [];
      scope.querySelectorAll('input, textarea, select').forEach((e) => {
        const r = e.getBoundingClientRect(); const t = (e.type || '').toLowerCase();
        if (!r.width || !r.height || ['hidden', 'checkbox', 'radio', 'submit', 'button', 'file', 'range', 'color', 'reset'].includes(t)) return;
        e.setAttribute('data-chk', String(list.length));
        const hint = ((e.id || '') + (e.name || '') + (e.placeholder || '') + (e.getAttribute('inputmode') || '')).toLowerCase();
        list.push({ i: list.length, tag: e.tagName.toLowerCase(), type: t, money: /amount|owe|money|cantidad|euro|dollar|\$|€|price|sum|total|decimal|numeric/.test(hint) });
      });
      return list;
    });
    if (!fields.length) return 'no fields found to add an entry with';
    let n = 0;
    for (const f of fields) {
      const sel = `[data-chk="${f.i}"]`;
      if (f.tag === 'select') { const v = await page.evaluate((s) => { const o = [...document.querySelector(s).options].filter((x) => x.value); return o.length ? o[Math.min(1, o.length - 1)].value : ''; }, sel); if (v) await page.selectOption(sel, v); }
      else if (f.type === 'number' || f.money) await page.fill(sel, '12').catch(() => {});
      else if (f.type === 'date') await page.fill(sel, '2025-06-15').catch(() => {});
      else if (f.type === 'time') await page.fill(sel, '10:30').catch(() => {});
      else if (f.type === 'email') await page.fill(sel, 'a@b.co').catch(() => {});
      else await page.fill(sel, TOKEN + (n++ ? n : ''));
    }
    const clicked = await page.evaluate(() => {
      const scope = document.querySelector('form') || document.body;
      const vis = (b) => { const r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      const bs = [...scope.querySelectorAll('button, input[type=submit]')].filter(vis);
      const b = bs.find((x) => x.type === 'submit') || bs[0];
      if (!b) return false; b.setAttribute('data-chk-go', '1'); return true;
    });
    if (!clicked) return 'no button to add the entry with';
    await page.click('[data-chk-go="1"]');
    await sleep(400);
    const body = await page.evaluate(() => document.body.innerText);
    if (!body.includes(TOKEN)) return 'after pressing the button the new entry does not show on the page';
    return null;
  });

  await check('R3', async () => {
    const why = await sideways();
    if (why) return 'after adding an entry: ' + why;
    return null;
  });

  await browser.close();
})();
