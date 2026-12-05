const test = require('node:test');
const assert = require('node:assert');
const S = require('../app/streaks.js');
const T = '2026-03-10';
test('empty history', () => { assert.equal(S.currentStreak([], T), 0); assert.equal(S.bestStreak([], T), 0); });
test('only today', () => { assert.equal(S.currentStreak([T], T), 1); });
test('streak alive when today not yet marked', () => { assert.equal(S.currentStreak(['2026-03-08', '2026-03-09'], T), 2); });
test('streak broken when yesterday missed', () => { assert.equal(S.currentStreak(['2026-03-07', '2026-03-08'], T), 0); });
test('gap resets current but best remembers', () => {
  const d = ['2026-03-01', '2026-03-02', '2026-03-03', '2026-03-04', '2026-03-09', '2026-03-10'];
  assert.equal(S.currentStreak(d, T), 2); assert.equal(S.bestStreak(d, T), 4);
});
test('unsorted and duplicate days', () => {
  const d = ['2026-03-10', '2026-03-09', '2026-03-10', '2026-03-08'];
  assert.equal(S.currentStreak(d, T), 3); assert.equal(S.bestStreak(d, T), 3);
});
test('month, year and leap-day boundaries', () => {
  assert.equal(S.bestStreak(['2024-02-28', '2024-02-29', '2024-03-01'], T), 3);
  assert.equal(S.bestStreak(['2025-02-28', '2025-03-01'], T), 2);
  assert.equal(S.currentStreak(['2025-12-30', '2025-12-31', '2026-01-01'], '2026-01-01'), 3);
});
test('DST change days do not break streaks (Europe/Madrid)', () => {
  assert.equal(S.addDays('2026-03-28', 1), '2026-03-29');
  assert.equal(S.addDays('2026-03-29', 1), '2026-03-30');
  assert.equal(S.addDays('2026-10-25', 1), '2026-10-26');
  assert.equal(S.currentStreak(['2026-03-28', '2026-03-29', '2026-03-30'], '2026-03-30'), 3);
});
test('future days and garbage ignored', () => {
  assert.equal(S.bestStreak(['2026-03-11', '2026-03-12', '2026-03-13', T, 'x', null], T), 1);
});
test('toKey uses local calendar day', () => {
  assert.equal(S.toKey(new Date(2026, 0, 5, 23, 59)), '2026-01-05');
  assert.equal(S.toKey(new Date(2026, 0, 6, 0, 1)), '2026-01-06');
});
