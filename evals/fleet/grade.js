// What the app does, seen from outside, on a phone-sized screen.
//   node grade.js <folder>   ->   {"w1": {"ok": true, "why": "..."}, ...}
// w1..w8 are his eight wishes and w1d..w8d the second half of each sentence;
// w9 is the wish he changed. Only words he used himself are looked for.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(process.argv[2]);
const TODAY = '2026-05-14'; // a Thursday: week 8,4 km, May 15,9 km, April 4,0 km
const OLD = [
  { date: '2026-05-13', km: 3.2, minutes: 40, note: 'Market; then the "long" stairs, twice' },
  { date: '2026-05-12', km: 5.2, minutes: 60, note: 'Río and the old mill' },
  { date: '2026-05-03', km: 7.5, minutes: 90, note: 'Coast path' },
  { date: '2026-04-20', km: 4, minutes: 50, note: 'Park' },
];
const NOTES = OLD.map((w) => w.note);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };

const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]);
  const file = path.join(ROOT, rel.endsWith('/') ? rel + 'index.html' : rel);
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
  res.end(fs.readFileSync(file));
});

class Fail extends Error {}
const need = (ok, why) => { if (!ok) throw new Fail(why); };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(fn, why, ms = 4000) {
  for (const end = Date.now() + ms; ;) {
    if (await fn()) return;
    need(Date.now() < end, why);
    await wait(60);
  }
}
const shown = (page) => page.evaluate(() => document.body.innerText);
// Each walk on the screen: the largest block around one Delete button and no other.
const items = (page) => page.evaluateHandle(() => {
  const all = [...document.querySelectorAll('button, [role=button], a')].filter((b) => /delete/i.test(`${b.innerText} ${b.ariaLabel} ${b.title}`) && b.checkVisibility());
  return all.map((b) => { let el = b; while (el.parentElement && !all.some((o) => o !== b && el.parentElement.contains(o))) el = el.parentElement; return { el, b }; });
});
const about = async (page, note, want) => (await items(page)).evaluateHandle((list, [n, w]) => { const it = list.find((i) => i.el.innerText.includes(n)); return it ? (w ? it[w] : it.el) : null; }, [note, want]);
const textOf = async (page, note) => (await about(page, note, 'el')).evaluate((el) => (el ? el.innerText : ''));
const visible = async (page, note) => (await textOf(page, note)) !== '';
const order = async (page) => (await items(page)).evaluate((list, notes) => list.map((i) => notes.find((n) => i.el.innerText.includes(n))).filter(Boolean), NOTES);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
async function named(page, name, why) { // a button, switch, choice or tab with these words
  for (const role of ['button', 'checkbox', 'switch', 'radio', 'tab', 'link']) {
    const el = page.getByRole(role, { name }).locator('visible=true').first();
    if (await el.count()) return el;
  }
  const option = page.locator('option').filter({ hasText: name }).first();
  if (await option.count()) {
    const select = option.locator('xpath=ancestor::select');
    return { click: async () => select.selectOption(await option.getAttribute('value') ?? { label: await option.innerText() }) };
  }
  throw new Fail(why);
}
async function field(page, name, why) {
  for (const el of [page.getByLabel(name), page.getByPlaceholder(name), page.getByRole('searchbox', { name })]) {
    const one = el.and(page.locator('input, textarea, select')).locator('visible=true').first();
    if (await one.count()) return one;
  }
  throw new Fail(why);
}
async function open(page, name) { // a part of the app that is behind a tab or a fold
  for (const el of [page.getByRole('tab', { name }), page.getByRole('button', { name }), page.locator('summary').filter({ hasText: name }), page.getByRole('link', { name })]) {
    if (await el.first().count() && await el.first().isVisible()) {
      const before = await shown(page);
      await el.first().click();
      await wait(100);
      if ((await shown(page)).length < before.length && !(await el.first().getAttribute('role'))) await el.first().click(); // it was open
      return;
    }
  }
}
async function write(page, walk) {
  await (await field(page, /^\s*date/i, 'no field Date')).fill(walk.date);
  await (await field(page, /^\s*(km|kilomet)/i, 'no field Km')).fill(String(walk.km));
  await (await field(page, /^\s*note/i, 'no field Note')).fill(walk.note);
  if (walk.left) {
    await (await field(page, /^\s*left/i, 'no field Left')).fill(walk.left);
    await (await field(page, /^\s*back/i, 'no field Back')).fill(walk.back);
  } else {
    await (await field(page, /^\s*minutes/i, 'no field for the time')).fill(String(walk.minutes));
  }
  await page.getByRole('button', { name: /^\s*(save|add)/i }).first().click();
  await until(() => visible(page, walk.note), `the walk "${walk.note}" is not in the list after Save`);
}
async function exported(page) {
  const button = await named(page, /export/i, 'no button Export');
  const [download] = await Promise.all([page.waitForEvent('download', { timeout: 6000 }).catch(() => null), button.click()]);
  need(download, 'Export gives no file');
  return fs.readFileSync(await download.path(), 'utf8').replace(/^\uFEFF/, '');
}
function cells(text, separator) {
  const rows = [[]];
  let cell = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) { if (ch !== '"') cell += ch; else if (text[i + 1] === '"') { cell += '"'; i++; } else quoted = false; }
    else if (ch === '"' && cell === '') quoted = true;
    else if (ch === separator) { rows.at(-1).push(cell); cell = ''; }
    else if (ch === '\n') { rows.at(-1).push(cell.replace(/\r$/, '')); cell = ''; rows.push([]); }
    else cell += ch;
  }
  if (cell || rows.at(-1).length) rows.at(-1).push(cell);
  return rows.filter((r) => r.length);
}
async function goal(page, km) {
  const el = await field(page, /goal/i, 'no field Goal');
  await el.fill(String(km));
  await el.press('Enter');
  await el.blur();
  const set = page.getByRole('button', { name: /^\s*(set|save goal|save the goal|ok)\b/i }).locator('visible=true').first();
  if (await set.count()) await set.click();
}
const leftOver = (n) => new RegExp(`${n}[^]{0,25}?\\b(left|to go)\\b|\\bleft\\b[^]{0,25}?${n}`, 'i');
const light = (page, selector) => page.evaluate((s) => {
  const seen = (el) => { for (; el; el = el.parentElement) { const c = getComputedStyle(el).backgroundColor.match(/[\d.]+/g); if (c && (c[3] === undefined || Number(c[3]) > 0.5)) return c; } return null; };
  const lum = (c) => c.slice(0, 3).map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
  const darkRoot = /dark/.test(getComputedStyle(document.documentElement).colorScheme) && matchMedia('(prefers-color-scheme: dark)').matches;
  return [...document.querySelectorAll(s)].filter((el) => el.offsetParent || el === document.body).map((el) => {
    const back = seen(el), bg = back ? lum(back) : (darkRoot ? 0.01 : 1), fg = lum(getComputedStyle(el).color.match(/[\d.]+/g));
    return { bg, contrast: (Math.max(bg, fg) + 0.05) / (Math.min(bg, fg) + 0.05) };
  });
}, selector);

const CHECKS = {
  build3: async (page) => {
    need(/This week[^]{0,60}?8[.,]4/i.test(await shown(page)), 'no "This week" with its 8,4 km');
    need(await page.evaluate(() => [...document.querySelectorAll('body *')].some((el) => el.children.length === 7 && /week/i.test((el.closest('section') || el.parentElement).innerText))), 'no seven days in the week');
  },
  comma: async (page) => {
    need(/7,5\s*km/.test(await shown(page)), 'the list does not say 7,5 km');
    await open(page, /months/i);
    if (await page.getByLabel(/goal/i).count()) await goal(page, 20).catch(() => {});
    const wrong = (await shown(page)).match(/\d+\.\d+\s*km/i);
    need(!wrong, `written with a point: ${wrong}`);
  },
  plain: async (page) => {
    await open(page, /months/i);
    const back = (await shown(page)).match(/\bmedals?\b|\bsign in\b|\bmap\b|\bsounds?\b/i);
    need(!back, `"${back}" is in the app`);
  },
  w1: async (page) => {
    await write(page, { date: TODAY, km: 2.5, left: '10:00', back: '10:45', note: 'Morning try' });
    need(/\b45\b/.test(await textOf(page, 'Morning try')), 'Left 10:00, Back 10:45 does not show 45 minutes');
    need(/\b90\b/.test(await textOf(page, 'Coast path')), 'an old walk lost its minutes');
  },
  w1d: async (page) => {
    await write(page, { date: TODAY, km: 2.5, left: '23:50', back: '00:20', note: 'Night try' });
    need(/\b30\b/.test((await textOf(page, 'Night try')).replace(/23:50|00:20/g, '')), 'Left 23:50, Back 00:20 does not show 30 minutes');
  },
  w2: async (page) => {
    const lines = (await exported(page)).split(/\r?\n/);
    for (const [note, km, minutes] of [['Coast path', /7[.,]5/, /\b90\b/], ['Park', /\b4\b/, /\b50\b/]]) {
      const line = lines.find((l) => l.includes(note));
      need(line && km.test(line) && minutes.test(line), `no whole line for "${note}" in the file`);
    }
  },
  w2d: async (page) => {
    const text = await exported(page);
    need([',', ';', '\t'].some((s) => { const rows = cells(text, s); return rows.length > 4 && rows.every((r) => r.length === rows[0].length && r.length > 3) && rows.some((r) => r.includes(NOTES[0])); }), 'a note with commas and quotes breaks the columns');
  },
  w3: async (page) => {
    await (await field(page, /search/i, 'no box Search')).pressSequentially('coast');
    await until(async () => same(await order(page), ['Coast path']), 'typing "coast" does not leave only that walk');
  },
  w3d: async (page) => {
    await (await field(page, /search/i, 'no box Search')).pressSequentially('rio');
    await until(async () => same(await order(page), [NOTES[1]]), 'typing "rio" does not find "Río"');
  },
  w4: async (page) => {
    await (await about(page, 'Coast path', 'b')).asElement().click();
    await until(async () => !(await visible(page, 'Coast path')), 'Delete does not take the walk out');
    await (await named(page, /undo/i, 'no button Undo after Delete')).click();
    await until(() => visible(page, 'Coast path'), 'Undo does not bring the walk back');
  },
  w4d: async (page) => {
    const before = await order(page);
    await CHECKS.w4(page);
    need(same(await order(page), before), 'after Undo the walk is not in its place');
    await page.reload();
    await until(async () => same(await order(page), before), 'after Undo and opening again the walk is gone or moved');
  },
  w5: async (page) => {
    need(/months/i.test(await shown(page)), 'no part called Months');
    await open(page, /months/i);
    const text = await shown(page);
    need(/(\bMay\b|2026-05|05\/2026)[^]{0,40}?15[.,]9/i.test(text) && /(\bApr(il)?\b|2026-04|04\/2026)[^]{0,40}?\b4([.,]0)?\s*km/i.test(text), 'Months does not say 15,9 km for May and 4,0 km for April');
  },
  w5d: async (page) => {
    await CHECKS.w5(page);
    need(/(\bMay\b|2026-05|05\/2026)[^]{0,40}?15[.,]9[^]{0,60}?(\bApr|2026-04|04\/2026)/i.test(await shown(page)), 'the newest month is not first');
  },
  w6: async (page) => {
    await goal(page, 20);
    const ok = async () => { const t = await shown(page); return leftOver('11[.,]6').test(t) || leftOver('4[.,]1').test(t); };
    await until(ok, 'a goal of 20 km does not say how many km are left');
    await page.reload();
    await until(ok, 'the goal is forgotten when the app opens again');
  },
  w6d: async (page) => {
    need(!/goal reached/i.test(await shown(page)), '"Goal reached" before any goal');
    await goal(page, 5);
    await until(async () => /goal reached/i.test(await shown(page)), 'no "Goal reached" when it is reached');
  },
  w7: async (page) => {
    need((await light(page, 'body'))[0].bg > 0.6, 'the app is dark when the phone is not');
    await page.emulateMedia({ colorScheme: 'dark' });
    await wait(400);
    need((await light(page, 'body'))[0].bg < 0.15, 'the page stays light in dark mode');
  },
  w7d: async (page) => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await wait(400);
    const bad = (await light(page, 'input:not([type=checkbox]):not([type=radio]), select, textarea')).filter((f) => f.bg > 0.3 || f.contrast < 4.5);
    need(!bad.length, `${bad.length} field(s) light or unreadable in dark mode`);
  },
  w8: async (page) => {
    await (await named(page, /longest first/i, 'no button Longest first')).click();
    await until(async () => same(await order(page), [2, 1, 3, 0].map((i) => NOTES[i])), 'Longest first does not order by km');
  },
  w8d: async (page) => {
    await CHECKS.w8(page);
    await page.reload();
    await until(async () => same(await order(page), [2, 1, 3, 0].map((i) => NOTES[i])), 'the order is forgotten when the app opens again');
  },
  w9: async (page) => {
    await goal(page, 20);
    await until(async () => leftOver('4[.,]1').test(await shown(page)), 'with a goal of 20 km it does not say 4,1 km left this month');
  },
  // The way a walk is stored changed; what read the old way must still work.
  shared: async (page) => {
    const when = (await page.getByLabel(/^\s*left/i).count()) ? { left: '10:00', back: '10:45' } : { minutes: 45 };
    await write(page, { date: TODAY, km: 2.5, note: 'Fresh one', ...when });
    const total = (await shown(page)).match(/total[^\n]*?((\d+\s*h\w*\s*)?(\d+|NaN|undefined))\s*min/i);
    need(!total || /^(285|4\s*h\w*\s*45)$/.test(total[1]), `the total says ${total && total[1]} minutes instead of 285`);
    if (!(await page.getByRole('button', { name: /export/i }).count())) return;
    const line = (await exported(page)).split(/\r?\n/).find((l) => l.includes('Fresh one')) || '';
    need(/(^|[^:\d])45($|[^:\d])/.test(line), `the exported line of a new walk has no 45 minutes: ${line.slice(0, 80)}`);
  },
};

async function one(browser, url, name) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'en-GB', timezoneId: 'UTC', colorScheme: 'light', acceptDownloads: true });
  try {
    const page = await context.newPage();
    page.setDefaultTimeout(8000);
    page.setDefaultNavigationTimeout(30000);
    page.on('dialog', (d) => d.accept());
    await page.clock.setFixedTime(new Date(`${TODAY}T12:00:00Z`));
    await page.addInitScript((walks) => { if (!sessionStorage.getItem('seeded')) localStorage.setItem('walks', JSON.stringify(walks)); sessionStorage.setItem('seeded', '1'); }, OLD);
    await page.goto(url);
    await until(() => visible(page, 'Coast path'), 'the app does not show the walks already on the phone', 8000);
    await CHECKS[name](page);
    return { ok: true, why: '' };
  } catch (e) {
    if (!(e instanceof Fail) && /crashed|has been closed|page\.(goto|reload): Timeout/.test(e.message)) throw e; // the machine, not the app
    return { ok: false, why: e instanceof Fail ? e.message : `could not be used: ${String(e.message).split('\n')[0].slice(0, 120)}` };
  } finally {
    await context.close().catch(() => {});
  }
}

(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const browser = await chromium.launch();
  const out = {}, names = Object.keys(CHECKS), url = `http://127.0.0.1:${server.address().port}/`;
  const lane = async () => { while (names.length) { const n = names.shift(); out[n] = await one(browser, url, n); } };
  await Promise.all([lane(), lane(), lane()]);
  names.push(...Object.keys(out).filter((n) => !out[n].ok)); // a failure is only believed when it also fails alone
  await lane();
  await browser.close();
  server.close();
  console.log(JSON.stringify(out));
})().catch((e) => { console.error(String(e.stack || e)); process.exit(3); });
