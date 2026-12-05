const { chromium } = require('playwright');
const port = process.argv[2];
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  const mk = async (width) => {
    const ctx = await browser.newContext({ viewport: { width, height: 800 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
    const page = await ctx.newPage();
    await page.goto(`http://127.0.0.1:${port}/index.html`);
    await sleep(150);
    return page;
  };
  const check = async (id, fn) => { try { const why = await fn(); out(id, !why, why); } catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0]); } };
  const txt = (page, sel) => page.evaluate((s) => { const e = document.querySelector(s); return e ? e.textContent.trim() : null; }, sel);
  const visibleErr = (page, f) => page.evaluate((f) => { const e = document.getElementById(f + '-error'); if (!e) return null; const r = e.getBoundingClientRect(); return !e.hidden && getComputedStyle(e).display !== 'none' && e.textContent.trim().length > 0 && r.height > 0; }, f);
  const invalid = (page, f) => page.evaluate((f) => document.getElementById(f).getAttribute('aria-invalid') === 'true', f);
  const submit = async (page) => { await page.click('#submit'); await sleep(150); };
  const fill = async (page, v) => {
    for (const [k, val] of Object.entries(v)) {
      if (k === 'terms') { await page.evaluate((on) => { const t = document.getElementById('terms'); if (t.checked !== on) t.click(); }, val); } else await page.fill('#' + k, val);
    }
  };
  const good = { name: '  Ada Lovelace ', email: 'ada@example.org', phone: '+44 (20) 7946-0958', password: 'analytic1', confirm: 'analytic1', terms: true };
  const overflow = (page) => page.evaluate(() => ({ sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, iw: window.innerWidth }));

  let page = await mk(390);

  await check('R1', async () => {
    const r = await page.evaluate(() => {
      const g = (id) => document.getElementById(id);
      const f = g('signup'); if (!f || f.tagName !== 'FORM') return 'no form#signup';
      if (!f.noValidate) return 'form lacks novalidate';
      const want = { name: ['text', 'name'], email: ['email', 'email'], phone: ['tel', 'tel'], password: ['password', 'new-password'], confirm: ['password', null], terms: ['checkbox', null] };
      for (const [id, [type, ac]] of Object.entries(want)) {
        const e = g(id); if (!e) return 'missing #' + id;
        if (e.type !== type) return `#${id} type is ${e.type}, expected ${type}`;
        if (ac && e.getAttribute('autocomplete') !== ac) return `#${id} autocomplete is ${e.getAttribute('autocomplete')}, expected ${ac}`;
        if (!e.labels || !e.labels.length || !e.labels[0].textContent.trim()) return `#${id} has no label that points at it`;
      }
      if (g('phone').inputMode !== 'tel') return '#phone inputmode is not tel';
      const b = g('submit'); if (!b || b.textContent.trim() !== 'Create account') return '#submit missing or wrong text';
      if (!document.querySelector('meta[name=viewport]')) return 'no viewport meta';
      return null;
    });
    return r;
  });

  await check('R2', async () => {
    await submit(page);
    for (const f of ['name', 'email', 'password', 'confirm', 'terms']) {
      if (!(await visibleErr(page, f))) return `no visible error text in #${f}-error`;
      if (!(await invalid(page, f))) return `#${f} lacks aria-invalid="true"`;
    }
    if (await visibleErr(page, 'phone')) return 'optional phone flagged when empty';
    const cls = await page.evaluate(() => Array.from(document.querySelectorAll('p.error')).length);
    if (cls < 5) return 'errors are not <p class="error"> elements';
    const ok = await page.evaluate(() => { const s = document.getElementById('success'); return !s || s.hidden || getComputedStyle(s).display === 'none' || !s.textContent.trim(); });
    if (!ok) return 'success shown on an empty form';
    const active = await page.evaluate(() => document.activeElement && document.activeElement.id);
    return active === 'name' ? null : `focus is on #${active}, expected #name`;
  });

  await check('R3', async () => {
    const cases = [
      [{ name: 'A' }, 'name'], [{ name: ' A ' }, 'name'], [{ name: 'Al' }, null, 'name'],
      [{ email: 'ada@example' }, 'email'], [{ email: 'a da@example.org' }, 'email'], [{ email: 'ada@@example.org' }, 'email'],
      [{ email: 'ada@example.c' }, 'email'], [{ email: 'ada@example.co' }, null, 'email'],
      [{ password: 'short1', confirm: 'short1' }, 'password'], [{ password: 'nodigitshere', confirm: 'nodigitshere' }, 'password'],
      [{ password: 'abcdef1', confirm: 'abcdef1' }, 'password'], [{ password: 'abcdefg1', confirm: 'abcdefg1' }, null, 'password'],
      [{ confirm: 'analytic2' }, 'confirm'],
      [{ phone: '123456' }, 'phone'], [{ phone: '1234567' }, null, 'phone'], [{ phone: '1234567890123456' }, 'phone'], [{ phone: '123456789012345' }, null, 'phone'],
      [{ phone: '555-abc-1234' }, 'phone'], [{ phone: '' }, null, 'phone'], [{ terms: false }, 'terms'],
    ];
    for (const [change, bad, okField] of cases) {
      // fresh page each time keeps cases independent
      await page.reload(); await sleep(100);
      await fill(page, { ...good, ...change });
      await submit(page);
      const shown = [];
      for (const f of ['name', 'email', 'phone', 'password', 'confirm', 'terms']) if (await visibleErr(page, f)) shown.push(f);
      const label = JSON.stringify(change);
      if (bad && !shown.includes(bad)) return `${label} should flag #${bad}, flagged [${shown}]`;
      if (bad && shown.some((f) => f !== bad)) return `${label} flagged other fields too: [${shown}]`;
      if (!bad && shown.length) return `${label} is valid but flagged [${shown}]`;
    }
    return null;
  });

  await check('R4', async () => {
    await page.reload(); await sleep(100);
    await fill(page, good); await submit(page);
    const t = await txt(page, '#success');
    const formShown = await page.evaluate(() => { const f = document.getElementById('signup'); return !f.hidden && getComputedStyle(f).display !== 'none' && f.getBoundingClientRect().height > 0; });
    const succShown = await page.evaluate(() => { const s = document.getElementById('success'); return !!s && !s.hidden && getComputedStyle(s).display !== 'none' && s.getBoundingClientRect().height > 0; });
    if (!succShown) return 'no visible #success';
    if (formShown) return 'form is still shown after success';
    return t === 'Welcome, Ada Lovelace!' ? null : `#success reads ${JSON.stringify(t)}`;
  });

  await check('R5', async () => {
    await page.reload(); await sleep(100);
    await submit(page);
    await page.fill('#email', 'ada@example.org');
    await page.fill('#name', 'Ada');
    await page.fill('#password', 'analytic1');
    await page.fill('#confirm', 'analytic1');
    await page.evaluate(() => document.getElementById('terms').click());
    await sleep(100);
    for (const f of ['email', 'name', 'password', 'confirm', 'terms']) {
      if (await visibleErr(page, f)) return `#${f}-error still showing after the field was corrected`;
      if (await invalid(page, f)) return `#${f} still has aria-invalid after correction`;
    }
    return null;
  });

  await check('R6', async () => {
    await page.reload(); await sleep(100);
    let o = await overflow(page);
    if (o.sw > o.iw || o.bw > o.iw) return `sideways scroll before submit: scrollWidth ${o.sw} > ${o.iw}`;
    await submit(page);
    o = await overflow(page);
    if (o.sw > o.iw) return `sideways scroll with errors showing: ${o.sw} > ${o.iw}`;
    await page.reload(); await sleep(100);
    await fill(page, { ...good, name: 'W'.repeat(70) }); await submit(page);
    o = await overflow(page);
    return o.sw > o.iw ? `a long name widens the page: ${o.sw} > ${o.iw}` : null;
  });

  await check('R7', async () => {
    await page.reload(); await sleep(100);
    const bad = await page.evaluate(() => {
      const res = [];
      for (const id of ['name', 'email', 'phone', 'password', 'confirm']) {
        const e = document.getElementById(id); const r = e.getBoundingClientRect(); const fs = parseFloat(getComputedStyle(e).fontSize);
        if (r.height < 43.5) res.push(`#${id} is ${r.height.toFixed(0)}px tall`);
        if (fs < 16) res.push(`#${id} font ${fs}px`);
      }
      const b = document.getElementById('submit').getBoundingClientRect();
      if (b.height < 43.5 || b.width < 43.5) res.push(`button ${b.width.toFixed(0)}x${b.height.toFixed(0)}`);
      const t = document.getElementById('terms'); const l = t.labels[0]; const rows = [t.getBoundingClientRect(), l.getBoundingClientRect()];
      const x0 = Math.min(...rows.map((r) => r.left)), x1 = Math.max(...rows.map((r) => r.right));
      const y0 = Math.min(...rows.map((r) => r.top)), y1 = Math.max(...rows.map((r) => r.bottom));
      if (y1 - y0 < 43.5 || x1 - x0 < 43.5) res.push(`terms row ${(x1 - x0).toFixed(0)}x${(y1 - y0).toFixed(0)}`);
      const tr = rows[0]; const lr = rows[1];
      if (Math.max(tr.height, lr.height) < 43.5 && (y1 - y0) < 43.5) res.push('terms checkbox and label are too small');
      return res;
    });
    return bad.length ? bad.slice(0, 3).join('; ') : null;
  });

  await check('R8', async () => {
    const p = await mk(320);
    await submit(p);
    const o = await overflow(p);
    if (o.sw > o.iw) return `sideways scroll at 320 px with errors: ${o.sw} > ${o.iw}`;
    await p.reload(); await sleep(100);
    const o2 = await overflow(p);
    return o2.sw > o2.iw ? `sideways scroll at 320 px: ${o2.sw} > ${o2.iw}` : null;
  });

  await browser.close();
})().catch((e) => { console.log(JSON.stringify({ id: 'R1', ok: false, why: String(e).slice(0, 100) })); process.exit(0); });
