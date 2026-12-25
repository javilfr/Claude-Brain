import test from 'node:test';
import assert from 'node:assert/strict';
import { read, keep, MOST } from '../best.js';
let k = 0; const fresh = () => import(`../best.js?${k += 1}`); // a page that has just been opened
import { say, count } from '../say.js';
const box = (text) => { let v = text ?? null; return { getItem: () => v, setItem: (_, x) => { v = x; } }; };
const thrown = (n, m) => ({ skips: Array.from({ length: n }, (_, i) => ({ s: ((i + 1) * m) / (n + 1) })), metres: m, end: { why: 'slow' }, angle: 2, speed: 18, spin: 9 });
test('the best eight stay, more skips first, then further', () => {
  const b = box(); assert.equal(keep(thrown(5, 12), 'stone-1', 1, b), 0); assert.equal(keep(thrown(9, 20), 'stone-2', 2, b), 0); assert.equal(keep(thrown(5, 14), 'stone-1', 3, b), 1);
  for (let i = 0; i < 9; i += 1) keep(thrown(10 + i, 30), 'stone-3', 10 + i, b);
  assert.equal(read(b).length, MOST); assert.equal(read(b)[0].n, 18); assert.equal(keep(thrown(3, 9), 'stone-1', 99, b), -1);
});
test('a throw that went straight in is not kept', () => assert.equal(keep(thrown(0, 5), 'stone-1', 1, box()), -1));
test('what somebody else wrote into the store does no harm', async () => { const { read } = await fresh(); for (const t of ['{', '[]', '{"a":1}', '[{"n":"x"}]', '[{"n":2,"m":3,"at":[1],"stone":"stone-1"}]', '[{"n":1,"m":3,"at":[1],"stone":"../x"}]']) assert.deepEqual(read(box(t)), []); });
test('without a store they last as long as the page', async () => { const { read, keep } = await fresh(), no = { getItem() { throw new Error(); }, setItem() { throw new Error(); } }; assert.equal(keep(thrown(4, 9), 'stone-1', 1, no), 0); assert.equal(read(no)[0].n, 4); });
test('what is said names the one thing that held it back', () => {
  assert.match(say({ skips: [], end: { why: 'steep' } }, -1).join(' '), /Too steep/); assert.match(say({ ...thrown(6, 20), angle: 14 }, 2).join(' '), /Six skips, 20 metres.*Flatter/); assert.match(say({ ...thrown(6, 20), speed: 9 }, 2).join(' '), /Faster/);
  assert.match(say({ ...thrown(6, 20), end: { why: 'tipped' } }, 2).join(' '), /spin/); assert.match(say(thrown(9, 30), 0).join(' '), /best so far/); assert.equal(count(1), 'One skip'); assert.equal(count(23), '23 skips');
});
