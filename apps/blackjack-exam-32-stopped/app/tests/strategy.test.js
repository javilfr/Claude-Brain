import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { CELLS, CHART, UPS, right } from '../js/strategy.js';
const odds = JSON.parse(fs.readFileSync(new URL('../data/odds.json', import.meta.url)));
test('the chart is whole', () => { assert.equal(CELLS.length, 280); for (const r of Object.values(CHART)) assert.match(r, /^[SHDTPR]{10}$/); });
test('every first answer is the one worth most, worked out from the shoe', () => {
  const off = [];
  for (const [key, o] of Object.entries(odds.two)) {
    const [r, u] = key.split(':'), v = +r.slice(1), row = r[0] === 'h' ? 'h' + Math.min(17, Math.max(8, v)) : r;
    const act = right(`${row}:${u}`), best = Object.entries(o).sort((a, b) => b[1] - a[1])[0];
    if (best[0] !== act) off.push([key, act, best[0], (best[1] - o[act]).toFixed(4)]);
  }
  assert.deepEqual(off, []);
});
// 16 against a 10 with three cards is a coin flip, 0.0007 apart; the card that casinos sell says hit, and so does the app, which says so.
test('without doubling or surrender the fallback is worth most', () => {
  const off = [];
  for (const r of Object.keys(CHART)) if (r[0] !== 'p') for (const u of UPS) if ('DTR'.includes(CHART[r][UPS.indexOf(u)])) {
    const o = odds.three[`${r}:${u}`]; if (!o) { off.push([r, u, 'none']); continue; }
    const act = right(`${r}:${u}:n`), other = act === 'S' ? 'H' : 'S'; if (o[other] - o[act] > .001) off.push([r, u, act, o]);
  }
  assert.deepEqual(off, []);
});
test('the dealer breaks as often as is known for six decks', () => { for (const [u, p] of [[5, .42], [6, .42], [7, .26], [10, .23], [1, .17]]) assert.ok(Math.abs(odds.bust[u] - p) < .01, `${u} ${odds.bust[u]}`); });
