import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as G from '../js/game.js';
import { answer, right } from '../js/strategy.js';
import { why, price, RULE, holds, countdown, daysTo } from '../js/words.js';
const odds = JSON.parse(fs.readFileSync(new URL('../data/odds.json', import.meta.url)));
const seeded = (a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const N = G.CELLS.flatMap((k) => { const [r, u] = k.split(':'); return r[0] !== 'p' && 'DTR'.includes(G.CHART[r][G.UPS.indexOf(+u)]) ? [k + ':n'] : []; }).filter((k) => G.opening(k, () => 0));

test('every situation can be dealt and asks for exactly itself', () => {
  for (const key of [...G.CELLS, ...N]) for (let s = 0; s < 12; s++) {
    const m = G.fresh(), rand = seeded(s * 31 + key.length), g = G.deal(m, rand, key);
    if (key.endsWith(':n')) { assert.equal(G.asks(g).act, 'H', key); G.play(g, m, 'H', rand); assert.equal(g.over, false, key); }
    assert.equal(G.asks(g).key, key);
    assert.equal(G.asks(g).act, right(key));
  }
});
test('4000 random hands: rules kept, no card lost, the money right', () => {
  const rand = seeded(7), m = G.fresh();
  let most = 0;
  for (let i = 0; i < 4000; i++) {
    const g = G.deal(m, rand); let guard = 0;
    const before = G.left(m.shoe) + 4;
    while (!g.over) {
      const c = G.can(g), acts = ['H', 'S', ...'DPR'.split('').filter((a) => c[a])];
      const act = rand() < .85 ? G.asks(g).act : acts[Math.floor(rand() * acts.length)];
      G.play(g, m, act, rand); assert.ok(++guard < 40);
    }
    most = Math.max(most, g.hands.length); assert.ok(g.hands.length <= 4);
    const lying = g.dealer.length + g.hands.reduce((a, h) => a + h.cards.length, 0);
    assert.equal(G.left(m.shoe) + lying, before);
    assert.ok(Object.values(m.shoe).every((n) => n >= 0 && n <= 6));
    if (g.wrong) { assert.equal(g.open, false); continue; }
    const plain = (cs) => { let s = 0, a = 0; for (const c of cs) { s += c.r === 'A' ? 11 : 'TJQK'.includes(c.r) ? 10 : +c.r; a += c.r === 'A'; } while (s > 21 && a--) s -= 10; return s; };
    const d = plain(g.dealer);
    let won = 0;
    for (const h of g.hands) { const v = plain(h.cards); if (h.aces) assert.equal(h.cards.length, 2); if (h.bet === 2) assert.equal(h.cards.length, 3);
      won += h.out === 'gave up' ? -.5 : v > 21 ? -h.bet : d > 21 || v > d ? h.bet : v < d ? -h.bet : 0; }
    assert.equal(g.won, won);
    if (g.hands.some((h) => h.out === 'stands')) assert.ok(d >= 17); assert.ok(plain(g.dealer.slice(0, -1)) < 17 || g.dealer.length === 2);
    assert.ok(!(g.dealer.length === 2 && d === 21), 'the dealer had looked');
    assert.ok(G.result(g).length > 5 && G.result(g).length <= 28, G.result(g));
  }
  assert.equal(most, 4);
});
test('what was wrong comes back: after 3 hands, then 8, then 20, and then sits', () => {
  const m = G.fresh(), rand = seeded(3), g = G.deal(m, rand, 'h16:10');
  G.play(g, m, 'S', rand);
  const at = [];
  for (let i = 0; i < 60; i++) { const x = G.deal(m, rand); if (x.key === 'h16:10') { at.push(m.n - 1); assert.equal(G.waiting(m).includes('h16:10'), at.length <= 3); } while (!x.over) G.play(x, m, G.asks(x).act, rand); }
  assert.deepEqual(at.slice(0, 3), [3, 11, 31]);
  assert.ok(G.sits(m, 'h16:10'));
});
test('what goes wrong is dealt far more often than the rest', () => {
  const m = G.fresh(), rand = seeded(11), bad = new Set(['h12:3', 's18:9', 'p9:7']); let b = 0, all = 0;
  for (const k of bad) { const x = G.deal(m, rand, k); G.play(x, m, right(k) === 'H' ? 'S' : 'H', rand); } // each met once, and wrong
  for (let i = 0; i < 600; i++) { const x = G.deal(m, rand); all++; if (bad.has(x.key)) b++; while (!x.over) { const w = G.asks(x); G.play(x, m, bad.has(w.key) ? (w.act === 'H' ? 'S' : 'H') : w.act, rand); } }
  assert.ok(b / all > 0.5, `${b} of ${all}`);
});
test('answered right it all sits in the end', () => {
  const m = G.fresh(), rand = seeded(5); let i = 0;
  while (G.sitting(m) < 280 && i++ < 4000) { const x = G.deal(m, rand); while (!x.over) G.play(x, m, G.asks(x).act, rand); }
  assert.equal(G.sitting(m), 280); console.log('hands until all of it sits, never wrong:', i);
});
test('a reason for every situation, short enough for the phone', () => {
  for (const k of [...G.CELLS, ...N]) { const [r] = k.split(':'), t = why(k, odds); assert.ok(t.length > 30 && t.length <= 122, `${k} ${t.length} ${t}`); assert.doesNotMatch(t, /undefined|NaN|null/); assert.ok(RULE[r]); }
  for (const u of G.UPS) for (const v of [17, 18, 19, 20]) assert.match(why('h17:' + u, odds, v), new RegExp(v));
  for (const v of [5, 6, 7, 8]) assert.match(why('h8:5', odds, v), new RegExp('hard ' + v));
});
test('the rules in words say what the chart says', () => {
  const list = (s) => { const out = new Set(); s = s.replace(/ace/g, '1'); for (const [, a, b] of s.matchAll(/(\d+) to (\d+)/g)) for (let i = +a; i <= +b; i++) out.add(i); for (const [x] of s.replace(/\d+ to \d+/g, '').matchAll(/\d+/g)) out.add(+x); return [...out].sort((a, b) => a - b); };
  for (const [row, text] of Object.entries(RULE)) for (const m of text.replace(/^[^:]*: /, '').matchAll(/(double|split|stand|surrender)(?: against| to| on)? ((?:\d+ to \d+|\d+|ace)(?:(?:, | and )(?:\d+|ace)\b)*)/g)) {
    const code = { double: 'DT', split: 'P', stand: 'S', surrender: 'R' }[m[1]];
    assert.deepEqual(list(m[2]), G.UPS.filter((u, i) => code.includes(G.CHART[row][i])).sort((a, b) => a - b), `${row}: ${text}`);
  }
});
test('the price of the other answer, the countdown, damaged memory', () => {
  const c = (s) => [...s].map((r) => ({ r, s: 'S' }));
  assert.equal(price(c('T6'), 10, { D: true, R: true }, 'S', odds), 'Standing costs 1.00 more on this 25.');
  assert.equal(holds(c('88'), 10), 'A pair of eights against a 10'); assert.equal(holds(c('A7'), 1), 'Soft 18 against an ace');
  assert.equal(daysTo('2027-03-12', new Date(2026, 11, 24, 23, 50)), 78); assert.equal(countdown('2027-03-12', new Date(2027, 2, 12)), 'Tonight at the table.');
  assert.equal(G.read('{broken').n, 0);
  const bad = G.read(JSON.stringify({ v: 1, n: 9, cells: { 'h16:10': null, 'x9:3': { row: 0, owe: 3, due: 0, no: 1, yes: 0 }, 'h12:3': { row: 0, owe: 3, due: 0, no: 1, yes: 0 } }, shoe: { AS: 99 } }));
  assert.deepEqual(Object.keys(bad.cells), ['h12:3']); assert.equal(G.deal(bad, seeded(1)).key, 'h12:3'); assert.equal(G.read(null).n, 0);
});
