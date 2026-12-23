import test from 'node:test';
import assert from 'node:assert/strict';
import { find, oldest } from '../store.js';
import { PENS } from '../pens.js';
test('finds by maker, ink and way of filling', () => {
  assert.deepEqual(find(PENS, 'pelikan', '').map((p) => p.id), ['m800']);
  assert.deepEqual(find(PENS, 'oxblood', '').map((p) => p.id), ['twb', 'rana']);
  assert.deepEqual(find(PENS, '', 'lever').map((p) => p.id), ['esj', 'w52']);
});
test('knows the oldest', () => assert.equal(oldest(PENS), 1912));
