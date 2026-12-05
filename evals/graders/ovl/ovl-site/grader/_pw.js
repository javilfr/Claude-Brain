const { chromium } = require('playwright');
const port = process.argv[2];
const origin = `http://127.0.0.1:${port}`;
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  const hosts = new Set(); const errors = [];
  const open = async (path) => {
    const ctx = await browser.newContext({ viewport: { width: 900, height: 800 } });
    const p = await ctx.newPage();
    p.on('request', (r) => { try { const u = new URL(r.url()); if (!['data:', 'blob:', 'about:'].includes(u.protocol) && u.origin !== origin) hosts.add(u.origin); } catch (e) { /* ignore */ } });
    p.on('pageerror', (e) => errors.push(String(e)));
    p.setDefaultTimeout(4000);
    await p.goto(`${origin}/${path}`);
    p.ctx = ctx; return p;
  };
  const guard = async (id, fn) => { try { const why = await fn(); out(id, !why, why); } catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0].slice(0, 90)); } };
  const vis = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return !e.hidden && getComputedStyle(e).display !== 'none' && getComputedStyle(e).visibility !== 'hidden' && r.width > 0 && r.height > 0; }, sel);
  const txt = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); return e ? e.textContent.trim() : null; }, sel);

  // returns { why, texts } where texts are the messages seen, for the English/Spanish comparison
  const form = async (path) => {
    const p = await open(path);
    const texts = {};
    const submit = async (n, e, m) => {
      await p.evaluate(() => { window.__mark = 1; });
      await p.fill('#name', n); await p.fill('#email', e); await p.fill('#message', m);
      await p.click('form#contact-form [type=submit]'); await sleep(80);
      if (!(await p.evaluate(() => window.__mark === 1))) throw new Error('the page navigated or reloaded on submit');
      return Promise.all(['err-name', 'err-email', 'err-message'].map((k) => txt(p, '#' + k)));
    };
    const res = { };
    if ((await vis(p, '#form-ok')) !== false) { res.why = '#form-ok is shown before any submit (or missing)'; await p.ctx.close(); return res; }
    let er = await submit('', '', '');
    if (er.some((t) => !t)) { res.why = `an empty form should fill all three error lines, got ${JSON.stringify(er)}`; }
    else if ((await vis(p, '#form-ok')) === true) res.why = '#form-ok shown for an empty form';
    else { texts.errs = er; }
    if (!res.why) {
      er = await submit('   ', 'a@b', 'short');
      if (er.some((t) => !t)) res.why = `blank name / email a@b / short message: errors are ${JSON.stringify(er)}`;
    }
    if (!res.why) {
      er = await submit('Ann', 'ann@x.org', '123456789');
      if (er[0] || er[1] || !er[2]) res.why = `a 9 character message should be refused (and only that): ${JSON.stringify(er)}`;
    }
    if (!res.why) {
      er = await submit('Ann', 'ann@x.org', '  1234567890  ');
      if (er.some((t) => t)) res.why = `a valid form still shows errors ${JSON.stringify(er)}`;
      else if ((await vis(p, '#form-ok')) !== true || !(await txt(p, '#form-ok'))) res.why = '#form-ok is not shown (with text) after a valid submit';
      else texts.ok = await txt(p, '#form-ok');
    }
    if (!res.why) {
      await submit('', 'ann@x.org', '1234567890');
      const inv = await p.evaluate(() => ['name', 'email', 'message'].map((k) => document.getElementById(k).getAttribute('aria-invalid')));
      res.aria = inv.join() === 'true,false,false' ? null : `aria-invalid is ${inv} after only the name was wrong, want true,false,false`;
      if ((await vis(p, '#form-ok')) === true) res.why = '#form-ok stays shown after an invalid submit';
    }
    res.texts = texts;
    if (hosts.size) res.why = res.why || `requests to ${[...hosts]}`;
    if (errors.length) res.why = res.why || `page error ${errors[0]}`;
    await p.ctx.close();
    return res;
  };
  let en = {}, es = {};
  try { en = await form('contact.html'); } catch (e) { en = { why: String(e).split('\n')[0].slice(0, 90) }; }
  try { es = await form('es/contact.html'); } catch (e) { es = { why: String(e).split('\n')[0].slice(0, 90) }; }
  await guard('R4', () => en.why && !/valid submit|navigated/.test(en.why) ? 'contact.html: ' + en.why : null);
  await guard('R5', () => en.why ? (/valid submit|navigated|requests|page error|still shows/.test(en.why) ? 'contact.html: ' + en.why : null) : null);
  await guard('R9', () => {
    if (es.why) return 'es/contact.html: ' + es.why;
    const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
    if (!en.texts || same((es.texts || {}).errs, en.texts.errs)) return 'the Spanish form shows the English error messages';
    if ((es.texts || {}).ok === en.texts.ok) return 'the Spanish success message is the English one';
    return null;
  });
  await guard('R10', () => (en.aria || es.aria) ? (en.aria ? 'contact.html: ' + en.aria : 'es/contact.html: ' + es.aria) : null);

  await guard('R11', async () => {
    const lum = (c) => { const v = c.map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
    for (const path of ['index.html', 'menu.html', 'about.html', 'contact.html', 'es/index.html']) {
      const p = await open(path);
      const bad = await p.evaluate(() => {
        const parse = (s) => { const m = s.match(/[\d.]+/g).map(Number); return { c: m.slice(0, 3), a: m.length > 3 ? m[3] : 1 }; };
        const bgOf = (e) => { let layers = []; for (let n = e; n; n = n.parentElement) { const b = parse(getComputedStyle(n).backgroundColor); if (b.a > 0) layers.push(b); if (b.a >= 1) break; } let c = [255, 255, 255]; for (const l of layers.reverse()) c = c.map((v, i) => v * (1 - l.a) + l.c[i] * l.a); return c; };
        const L = (c) => { const v = c.map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
        const res = [];
        for (const sel of ['body', 'h1', 'main p', 'nav a', 'main a', 'td', 'li', 'button', 'label', '[role=alert]']) {
          for (const e of document.querySelectorAll(sel)) {
            const r = e.getBoundingClientRect(); if (!r.width || !r.height || !e.textContent.trim()) continue;
            const cs = getComputedStyle(e); const fg = parse(cs.color); const bg = bgOf(e);
            const fgc = fg.c.map((v, i) => v * fg.a + bg[i] * (1 - fg.a));
            const a = L(fgc) + 0.05, b = L(bg) + 0.05; const ratio = Math.max(a, b) / Math.min(a, b);
            const big = parseFloat(cs.fontSize) >= 24 || (parseFloat(cs.fontSize) >= 18.66 && parseInt(cs.fontWeight, 10) >= 700);
            if (ratio < (big ? 3 : 4.5)) res.push(`${sel} ${cs.color} on rgb(${bg.map(Math.round)}) = ${ratio.toFixed(2)}`);
          }
        }
        return res.slice(0, 2);
      });
      await p.ctx.close();
      if (bad.length) return `${path}: low contrast: ${bad[0]}`;
    }
    return null;
  });

  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
