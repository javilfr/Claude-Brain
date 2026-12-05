const test = require('node:test');
const assert = require('node:assert');
const { currentStreak, bestStreak, addDays } = require('../streaks.js');

const T = '2026-03-10';
const set = (...d) => new Set(d);

test('sin datos', () => {
  assert.strictEqual(currentStreak(set(), T), 0);
  assert.strictEqual(bestStreak(set()), 0);
});

test('racha que incluye hoy', () => {
  assert.strictEqual(currentStreak(set('2026-03-08', '2026-03-09', T), T), 3);
});

test('hoy sin marcar no rompe la racha de ayer', () => {
  assert.strictEqual(currentStreak(set('2026-03-08', '2026-03-09'), T), 2);
});

test('un día saltado rompe la racha', () => {
  assert.strictEqual(currentStreak(set('2026-03-07', '2026-03-08'), T), 0);
});

test('mejor racha con huecos y cambio de mes/año', () => {
  const s = set('2025-12-30', '2025-12-31', '2026-01-01', '2026-01-02', '2026-01-05', '2026-02-27', '2026-02-28', '2026-03-01');
  assert.strictEqual(bestStreak(s), 4);
});

test('addDays atraviesa febrero y cambio de hora', () => {
  assert.strictEqual(addDays('2026-02-28', 1), '2026-03-01');
  assert.strictEqual(addDays('2026-03-29', -1), '2026-03-28');
  assert.strictEqual(addDays('2026-10-25', 1), '2026-10-26');
});
