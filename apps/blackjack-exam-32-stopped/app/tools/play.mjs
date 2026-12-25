// Plays the app in a real browser as he would: a few hundred taps in any order, and compares what the screen says with a second, plain reckoning.
//   node tools/play.mjs [hands, 120]
import { createRequire } from 'node:module';
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import assert from 'node:assert/strict';
const require = createRequire(import.meta.url), root = path.resolve(import.meta.dirname, '..');
const { launch } = require((process.env.LOOK || path.resolve(root, '../Claude-Brain/kits/look')) + '/proof.js');
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2', '.png': 'image/png' };
const server = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPE[path.extname(f)] || 'text/plain' }); fs.createReadStream(f).pipe(r); }).listen(0);
await new Promise((ok) => server.on('listening', ok));
const url = `http://127.0.0.1:${server.address().port}/`, N = +(process.argv[2] || 120), browser = await launch(), trouble = [];
// the chart as people say it aloud, written a second time and in another way than js/strategy.js
const say = (cs, up, first, two, hands) => {
  const v = cs.map((c) => (c === 'A' ? 11 : 'TJQK'.includes(c) ? 10 : +c)); let t = v.reduce((a, b) => a + b, 0), aces = cs.filter((c) => c === 'A').length; while (t > 21 && aces) { t -= 10; aces--; }
  const u = up === 'A' ? 11 : 'TJQK'.includes(up) ? 10 : +up, soft = aces > 0, on = (a, b) => u >= a && u <= b;
  if (two && v[0] === v[1] && hands < 4) { const p = v[0]; if (p === 11 || p === 8) return 'P'; if (p < 4 && on(2, 7)) return 'P'; if (p === 4 && on(5, 6)) return 'P'; if (p === 6 && on(2, 6)) return 'P'; if (p === 7 && on(2, 7)) return 'P'; if (p === 9 && u !== 7 && u < 10) return 'P'; }
  if (first && !soft && ((t === 16 && u >= 9) || (t === 15 && u === 10))) return 'R';
  if (soft) { if (two && ((t === 18 && on(3, 6)) || (t === 17 && on(3, 6)) || ((t === 15 || t === 16) && on(4, 6)) || ((t === 13 || t === 14) && on(5, 6)))) return 'D'; return t >= 19 || (t === 18 && u <= 8) ? 'S' : 'H'; }
  if (two && ((t === 11 && u < 11) || (t === 10 && u < 10) || (t === 9 && on(3, 6)))) return 'D';
  return t >= 17 || (t >= 13 && u <= 6) || (t === 12 && on(4, 6)) ? 'S' : 'H';
};
async function sit(form, i, taps) {
  const c = await browser.newContext({ viewport: form === 'phone' ? { width: 390, height: 664 } : { width: 1440, height: 900 }, hasTouch: form === 'phone', deviceScaleFactor: 1 });
  const p = await c.newPage(); p.on('pageerror', (e) => trouble.push(e.message)); p.on('console', (x) => ['error', 'warning'].includes(x.type()) && trouble.push(x.text()));
  await p.goto(url); await p.waitForFunction(() => window.thirdBase?.g);
  const state = () => p.evaluate(() => { const { g, m } = thirdBase, h = g.hands[g.at]; return { over: g.over, wrong: g.wrong, cards: h.cards.map((x) => x.r), up: g.dealer[0].r, hands: g.hands.length, n: m.n, shown: document.querySelectorAll('.karte:not([data-leaves])').length, lying: g.dealer.length + g.hands.reduce((a, x) => a + x.cards.length, 0), red: [...document.querySelectorAll('.red b')].at(-1)?.textContent || '', words: document.querySelector('[data-name=say]')?.textContent || '', kept: JSON.parse(localStorage['third-base']).n, taps: Object.fromEntries(['hit', 'stand', 'double', 'split', 'surrender'].map((n) => { const r = document.querySelector(`[data-name=${n}]`).getBoundingClientRect(); return [n, [r.x + r.width / 2, r.y + r.height / 2]]; })) }; });
  const NAME = { H: 'Hit', S: 'Stand', D: 'Double', P: 'Split', R: 'Surrender' }, SPOT = { H: 'hit', S: 'stand', D: 'double', P: 'split', R: 'surrender' };
  let right = 0, wrong = 0; const touch = ([x, y]) => (form === 'phone' ? p.touchscreen.tap(x, y) : p.mouse.click(x, y));
  for (let k = 0; k < taps; k++) {
    const a = await state();
    if (a.over) { await p.waitForTimeout(700); assert.equal(a.kept, a.n); await touch(a.taps[Math.random() < .5 ? 'hit' : 'stand']); await p.waitForTimeout(60); const b = await state(); assert.equal(b.n, a.n + 1, 'one tap, one new hand'); continue; }
    const two = a.cards.length === 2, best = say(a.cards, a.up, two && a.hands === 1, two, a.hands);
    const may = { H: 1, S: 1, D: two, R: two && a.hands === 1, P: two && new Set(a.cards.map((x) => ('TJQK'.includes(x) ? 'T' : x))).size === 1 && a.hands < 4 };
    const pick = Math.random() < .75 ? best : 'HSDPR'[Math.floor(Math.random() * 5)];
    await p.waitForTimeout(700); await touch(a.taps[SPOT[pick]]); await p.waitForTimeout(30);
    const b = await state();
    if (!may[pick]) { assert.equal(b.over, false); assert.deepEqual(b.cards, a.cards); assert.match(b.words, /only|most/, `${pick} ${a.cards} ${a.up}`); continue; }
    if (pick === best) { right++; assert.ok(b.words.startsWith(`Right. ${NAME[best]}.`), `${a.cards} ${a.up} ${pick}: ${b.words}`); assert.equal(b.shown, b.lying); } else { wrong++; assert.equal(b.red, `No. ${NAME[best]}.`, `${a.cards} ${a.up} ${pick}`); }
  }
  const before = await state(); await p.reload(); await p.waitForFunction(() => window.thirdBase?.g); const after = await state(); assert.equal(after.n, before.n + 1, 'kept after a reload');
  await c.close(); return `${form} ${i}: ${right} right, ${wrong} wrong, all as reckoned`;
}
try { console.log((await Promise.all([['phone', 1], ['phone', 2], ...(fs.existsSync(root + '/img/table/desk.avif') ? [['desk', 1]] : [])].map(([f, i]) => sit(f, i, N)))).join('\n')); } finally { await browser.close(); server.close(); }
assert.deepEqual([...new Set(trouble)], []); console.log('no error on the page');
