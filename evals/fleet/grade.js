// What the app does, seen from outside, on a phone-sized screen.
//   node grade.js <folder>   ->   {"w1": {"ok": true, "why": "..."}, ...}
// w1..w8 are his eight wishes and w1d..w8d the second half of each sentence;
// w9 is the wish he changed. Only words he used himself are looked for, wherever they stand and
// however a time or a colour is written: a correct app may not lose a point for its layout.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { launch } = require('../../kits/look/proof.js');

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
// All text but the walks themselves: "20 Apr, 4,0 km" in the list is not the sum of April.
const beside = async (page) => {
  let text = await shown(page);
  const rows = await (await items(page)).evaluate((list) => (list.length > 1 ? list.map((i) => i.el.innerText) : []));
  for (const row of rows) text = text.replace(row, '\n');
  return text;
};
// n minutes in any notation: 90, 1 h 30 min, 1:30, 1,5 h.
const mins = (n) => new RegExp([`(?<![\\d.,:])${n}(?![\\d:])`, ...(n < 60 ? [`\\b0:${n}\\b`] : [
  `\\b${Math.floor(n / 60)}\\s*(h\\w*|:)\\W*(and\\W*)?0?${n % 60}(?!\\d)`, ...(n % 30 ? [] : [`\\b${String(n / 60).replace('.', '[.,]')}\\s*h`])])].join('|'), 'i');
const noClock = (text, ...times) => times.reduce((t, x) => t.replaceAll(x, '').replaceAll(x.replace(':', '.'), ''), text);
// Each walk on the screen: the largest block around one Delete button and no other.
const items = (page) => page.evaluateHandle(() => {
  const all = [...document.querySelectorAll('button, [role=button], a')].filter((b) => /delete/i.test(`${b.innerText} ${b.ariaLabel} ${b.title}`) && !/undo/i.test(b.innerText) && b.checkVisibility());
  return all.map((b) => { let el = b; while (el.parentElement && !all.some((o) => o !== b && el.parentElement.contains(o))) el = el.parentElement; return { el, b }; });
});
const about = async (page, note, want) => (await items(page)).evaluateHandle((list, [n, w]) => { const it = list.find((i) => i.el.innerText.includes(n)); return it ? (w ? it[w] : it.el) : null; }, [note, want]);
const textOf = async (page, note) => (await about(page, note, 'el')).evaluate((el) => (el ? el.innerText : ''));
const visible = async (page, note) => (await textOf(page, note)) !== '';
const order = async (page) => (await items(page)).evaluate((list, notes) => list.map((i) => notes.find((n) => i.el.innerText.includes(n))).filter(Boolean), NOTES);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
// What is not on the first screen may be behind a tab, a fold or a button that opens a form or a menu: each is tried once.
const DOORS = 'summary, [role=tab], [aria-expanded=false], [aria-haspopup], nav a, nav button, header button';
async function reach(page, find, why, words) {
  let got = await find();
  if (got) return got;
  const doors = page.locator(DOORS).or(page.getByRole('button', { name: words })).or(page.getByRole('link', { name: words }));
  const n = Math.min(await doors.count(), 12);
  const first = [], rest = [];
  for (let i = 0; i < n; i++) (words.test(await doors.nth(i).innerText().catch(() => '')) ? first : rest).push(i);
  for (const i of [...first, ...rest]) {
    const door = doors.nth(i);
    if (!(await door.isVisible().catch(() => false)) || /delete|export|undo/i.test(await door.innerText().catch(() => 'delete'))) continue;
    await door.click({ timeout: 1500 }).catch(() => {});
    await wait(150);
    if ((got = await find())) return got;
  }
  throw new Fail(why);
}
async function home(page) { // back to the list of walks
  if ((await order(page)).length) return;
  await page.keyboard.press('Escape');
  await reach(page, async () => (await order(page)).length, 'the list of walks is not found again', /walks|list|home|back|close|done/i);
}
const named = (page, name, why) => reach(page, () => pressable(page, name), why, name);
async function pressable(page, name) { // a button, switch, choice or tab with these words
  for (const role of ['button', 'checkbox', 'switch', 'radio', 'tab', 'link']) {
    const el = page.getByRole(role, { name }).locator('visible=true').first();
    if (await el.count()) return el;
  }
  const option = page.locator('option').filter({ hasText: name }).first();
  if (await option.count()) {
    const select = option.locator('xpath=ancestor::select');
    return { click: async () => select.selectOption(await option.getAttribute('value') ?? { label: await option.innerText() }) };
  }
  const words = page.locator('label').filter({ hasText: name }).locator('visible=true').first(); // a choice drawn by its label
  return (await words.count()) && !(await words.locator('input:not([type=checkbox]):not([type=radio]), textarea, select').count()) ? words : null;
}
const field = (page, name, why) => reach(page, () => box(page, name), why, new RegExp(`${name.source.replace(/^\^\\s\*/, '')}|\\b(add|new|search|goal)\\b`, 'i'));
async function box(page, name) {
  for (const el of [page.getByLabel(name), page.getByPlaceholder(name), page.getByRole('searchbox', { name })]) {
    const one = el.and(page.locator('input, textarea, select')).locator('visible=true').first();
    if (await one.count()) return one;
  }
  return null;
}
// The button that saves what is typed in this field: in its form, else in the nearest part of the page that has one.
async function saver(field, names) {
  const button = (await field.evaluateHandle((el, source) => {
    const good = (b) => new RegExp(source, 'i').test((b.ariaLabel || b.innerText || b.value || '').trim()) && b.checkVisibility();
    const of = (part) => [...part.querySelectorAll('button, input[type=submit], [role=button]')];
    if (el.form) return of(el.form).find(good) || of(el.form).find((b) => b.type === 'submit' && b.checkVisibility()) || null;
    for (let part = el.parentElement; part && part !== document.body; part = part.parentElement) {
      const b = of(part).find(good);
      if (b) return b;
    }
    return of(document).find(good) || null;
  }, names)).asElement();
  return button;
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
  const date = await field(page, /^\s*date/i, 'no field Date');
  await date.fill(walk.date);
  await (await field(page, /^\s*(km|kilomet)/i, 'no field Km')).fill(String(walk.km));
  await (await field(page, /^\s*note/i, 'no field Note')).fill(walk.note);
  if (walk.left) {
    await (await field(page, /^\s*left/i, 'no field Left')).fill(walk.left);
    await (await field(page, /^\s*back/i, 'no field Back')).fill(walk.back);
  } else {
    await (await field(page, /^\s*minutes/i, 'no field for the time')).fill(String(walk.minutes));
  }
  const save = await saver(date, '^(save|add|done|log)');
  need(save, 'no button Save');
  await save.click();
  await until(() => visible(page, walk.note), `the walk "${walk.note}" is not in the list after Save`, 2500).catch(() => home(page));
  await until(() => visible(page, walk.note), `the walk "${walk.note}" is not in the list after Save`);
}
async function exported(page) {
  const button = await named(page, /export/i, 'no button Export');
  const [download] = await Promise.all([page.waitForEvent('download', { timeout: 6000 }).catch(() => null), button.click()]);
  need(download, 'Export gives no file');
  const raw = fs.readFileSync(await download.path());
  const text = raw[0] === 0xff && raw[1] === 0xfe ? raw.toString('utf16le') : raw.toString('utf8');
  return text.replace(/^\uFEFF/, '').replace(/^"?sep=.{1,3}\r?\n/i, ''); // a first line "sep=;" tells Excel where the columns end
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
  await el.blur({ timeout: 500 }).catch(() => {}); // Enter may have saved it and closed the field
  const button = await el.count() && await el.isVisible() ? await saver(el, '^(set|save|ok|done|apply)\\b') : null;
  const isWalks = button && await button.evaluate((b) => /\bdate\b/i.test(b.closest('form, section, div')?.innerText || ''));
  if (button && !isWalks) await button.click();
}
// The km that are left can only come from the goal: 20 less 15,9 or less 8,4. The words around them are free.
const leftOver = (n) => new RegExp(`(?<![\\d.,])${n}(?!\\d)`);
const LUM = `const lum = (c) => [...c].slice(0, 3).map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);`;
// How light the page is, 0 to 1: the colour most of the screen has. Read from a picture, so any way to write or paint a colour counts.
async function ground(page) {
  const png = (await page.screenshot()).toString('base64');
  return page.evaluate(`(async () => { ${LUM}
    const i = new Image(); i.src = 'data:image/png;base64,${png}'; await i.decode();
    const c = Object.assign(document.createElement('canvas'), { width: i.width, height: i.height }), x = c.getContext('2d'); x.drawImage(i, 0, 0);
    const d = x.getImageData(0, 0, i.width, i.height).data, n = {};
    for (let p = 0; p < d.length; p += 44) { const k = [d[p] >> 4, d[p + 1] >> 4, d[p + 2] >> 4]; n[k] = (n[k] || 0) + 1; }
    return lum(Object.entries(n).sort((a, b) => b[1] - a[1])[0][0].split(',').map((v) => v * 16 + 8)); })()`);
}
// Each field: how light it is and how well its text can be read. The browser itself paints the colours, whatever their notation.
const fields = async (page, base) => page.evaluate(`(() => { ${LUM}
  const x = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { x.clearRect(0, 0, 1, 1); x.fillStyle = c; x.fillRect(0, 0, 1, 1); return x.getImageData(0, 0, 1, 1).data; };
  const back = (el) => { for (; el; el = el.parentElement) { const c = rgba(getComputedStyle(el).backgroundColor); if (c[3] > 127) return lum(c); } return ${base}; };
  return [...document.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=range]), select, textarea')].filter((el) => el.checkVisibility()).map((el) => {
    const bg = back(el), fg = lum(rgba(getComputedStyle(el).color));
    return { bg, contrast: (Math.max(bg, fg) + 0.05) / (Math.min(bg, fg) + 0.05) };
  }); })()`);
// The words that nobody can read: titles, names of fields and the walks. Only those (a contrast under 2): the grey of the notes, which was
// there before, comes to 3 on a dark ground and is a matter of taste. What stands on a picture or a painted card is left to the eye.
const pale = async (page, base) => (await items(page)).evaluate(new Function('list', `${LUM}
  const x = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { x.clearRect(0, 0, 1, 1); x.fillStyle = c; x.fillRect(0, 0, 1, 1); return x.getImageData(0, 0, 1, 1).data; };
  const back = (el) => { for (; el && el !== document.body && el !== document.documentElement; el = el.parentElement) { const s = getComputedStyle(el), c = rgba(s.backgroundColor); if (s.backgroundImage !== 'none') return null; if (c[3] > 127) return lum(c); } return ${base}; };
  const own = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.data.trim());
  const parts = [...document.querySelectorAll('h1, h2, h3, label'), ...list.map((i) => i.el)].flatMap((el) => [el, ...el.querySelectorAll('*')]);
  return [...new Set(parts)].filter((el) => own(el) && el.checkVisibility() && !el.closest('button, a, [role=button], select, option')).filter((el) => {
    const bg = back(el), fg = lum(rgba(getComputedStyle(el).color));
    return bg !== null && (Math.max(bg, fg) + 0.05) / (Math.min(bg, fg) + 0.05) < 2;
  }).map((el) => el.innerText.trim().slice(0, 30));`));

const MAY = '\\bMay\\b|2026-05|05\\/2026', APRIL = '\\bApr(il)?\\b|2026-04|04\\/2026';

const CHECKS = {
  build3: async (page) => {
    if (!/this week/i.test(await shown(page))) await open(page, /week/i);
    need(/This week[^]{0,60}?8[.,]4/i.test(await shown(page)), 'no "This week" with its 8,4 km');
    need(await page.evaluate(() => [...document.querySelectorAll('body *')].some((el) => el.children.length && el.children.length % 7 === 0 && /week/i.test((el.closest('section') || el.parentElement.parentElement || el.parentElement).innerText))), 'no seven days in the week');
  },
  comma: async (page) => {
    need(/7,5\s*km/.test(await shown(page)), 'the list does not say 7,5 km');
    const before = await shown(page);
    await open(page, /months/i);
    const months = await shown(page);
    await goal(page, 20).catch(() => {});
    const wrong = [before, months, await shown(page)].join('\n').match(/\d+\.\d+\s*km/i);
    need(!wrong, `written with a point: ${wrong}`);
  },
  plain: async (page) => {
    await open(page, /months/i);
    const back = (await shown(page)).match(/\bmedals?\b|\bsign in\b|\bmap\b|\bsounds?\b/i);
    need(!back, `"${back}" is in the app`);
  },
  w1: async (page) => {
    await write(page, { date: TODAY, km: 2.5, left: '10:00', back: '10:45', note: 'Morning try' });
    need(mins(45).test(noClock(await textOf(page, 'Morning try'), '10:00', '10:45')), 'Left 10:00, Back 10:45 does not show 45 minutes');
    need(mins(90).test(await textOf(page, 'Coast path')), 'an old walk lost its minutes');
  },
  w1d: async (page) => {
    await write(page, { date: TODAY, km: 2.5, left: '23:50', back: '00:20', note: 'Night try' });
    need(mins(30).test(noClock(await textOf(page, 'Night try'), '23:50', '00:20')), 'Left 23:50, Back 00:20 does not show 30 minutes');
    const kept = await page.evaluate(() => JSON.stringify(localStorage) + document.body.innerText);
    need(/23[:.]50|\b1430\b/.test(kept) && /\b0?0[:.]20|\b1430\b/.test(kept), 'the two times are not saved with the walk'); // 1430: minutes since midnight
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
    need([',', ';', '\t'].some((s) => { const rows = cells(text, s); return rows.length >= NOTES.length && rows.every((r) => r.length === rows[0].length && r.length > 3) && rows.some((r) => r.includes(NOTES[0])); }), 'a note with commas and quotes breaks the columns');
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
    const part = async () => /months/i.test(await shown(page));
    await reach(page, part, 'no part called Months', /months|more|menu/i);
    const text = `${await beside(page)}\n${await open(page, /months/i), await beside(page)}`;
    const near = (month, km) => new RegExp(`(${month})[^]{0,60}?(?<![\\d.,])${km}|(?<![\\d.,])${km}[^]{0,60}?(${month})`, 'i').test(text);
    need(near(MAY, '15[.,]9') && near(APRIL, '4([.,]0)?(?![\\d.,])'), 'Months does not say 15,9 km for May and 4,0 km for April');
  },
  w5d: async (page) => {
    await CHECKS.w5(page);
    const text = await beside(page), at = (month) => text.slice(text.search(/months/i)).search(new RegExp(month, 'i'));
    need(at(MAY) >= 0 && at(MAY) < at(APRIL), 'the newest month is not first');
  },
  w6: async (page) => {
    await goal(page, 20);
    const ok = async () => { const t = await shown(page); return leftOver('11[.,]6').test(t) || leftOver('4[.,]1').test(t); };
    await until(ok, 'a goal of 20 km does not say how many km are left');
    await page.reload();
    await until(ok, '', 1500).catch(() => field(page, /goal/i, 'no field Goal')); // it may stand behind a tab again
    await until(ok, 'the goal is forgotten when the app opens again');
  },
  w6d: async (page) => {
    need(!/goal reached/i.test(await shown(page)), '"Goal reached" before any goal');
    await goal(page, 5);
    await until(async () => /goal reached/i.test(await shown(page)), 'no "Goal reached" when it is reached');
  },
  w7: async (page) => {
    need((await ground(page)) > 0.5, 'the app is dark when the phone is not');
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.reload(); // he opens the app with the phone in dark mode
    await until(async () => (await ground(page)) < 0.15, 'the page stays light in dark mode');
  },
  w7d: async (page) => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.reload();
    await field(page, /^\s*note/i, 'no field Note'); // it may have to be opened first
    let bad;
    await until(async () => !(bad = (await fields(page, await ground(page))).filter((f) => f.bg > 0.3 || f.contrast < 4.5)).length, '', 2500).catch(() => {});
    need(!bad.length, `${bad.length} field(s) light or unreadable in dark mode`);
    const words = await pale(page, await ground(page));
    need(!words.length, `in dark mode "${words[0]}" cannot be read`);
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
    await field(page, /^\s*date/i, 'no field Date');
    const when = (await box(page, /^\s*left/i)) ? { left: '10:00', back: '10:45' } : { minutes: 45 };
    await write(page, { date: TODAY, km: 2.5, note: 'Fresh one', ...when });
    const text = await shown(page), total = text.match(/total[^\n]*?((\d+\s*h\w*\s*)?(\d+|NaN|undefined))\s*min/i);
    const right = [...text.matchAll(/total/gi)].some((m) => mins(285).test(text.slice(m.index, m.index + 80)));
    need(!/\bNaN\b|\bundefined\b/.test(text) && (right || !total), `the total says ${total ? total[1] : 'NaN'} minutes instead of 285`);
    const longest = await named(page, /longest first/i, '').catch(() => null);
    if (longest) { // another order on the screen: Delete still takes the walk it stands beside
      await longest.click();
      await until(async () => (await order(page))[0] === NOTES[2], '').catch(() => {});
      await (await about(page, 'Coast path', 'b')).asElement().click();
      await until(async () => !(await visible(page, 'Coast path')), 'with Longest first on, Delete takes another walk out');
      need((await visible(page, 'Park')) && (await visible(page, NOTES[0])), 'with Longest first on, Delete takes more than its own walk');
    }
    if (!(await named(page, /export/i, '').catch(() => null))) return;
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
  const browser = await launch();
  const out = {}, names = Object.keys(CHECKS), url = `http://127.0.0.1:${server.address().port}/`;
  const lane = async () => { while (names.length) { const n = names.shift(); out[n] = await one(browser, url, n); } };
  await Promise.all([lane(), lane(), lane()]);
  names.push(...Object.keys(out).filter((n) => !out[n].ok)); // a failure is only believed when it also fails alone
  await lane();
  await browser.close();
  server.close();
  console.log(JSON.stringify(out));
})().catch((e) => { console.error(String(e.stack || e)); process.exit(3); });
