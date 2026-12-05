const assert = require('assert');
const L = require('../logic.js');
const t = '2026-03-01';
assert.strictEqual(L.currentStreak([], t), 0);
assert.strictEqual(L.currentStreak([t], t), 1);
// today not yet done: streak ending yesterday stays alive
assert.strictEqual(L.currentStreak(['2026-02-27', '2026-02-28'], t), 2);
// gap of one full day breaks it
assert.strictEqual(L.currentStreak(['2026-02-27'], t), 0);
// across month end (non-leap Feb) and with today
assert.strictEqual(L.currentStreak(['2026-02-27', '2026-02-28', t], t), 3);
// across year end and leap day
assert.strictEqual(L.currentStreak(['2023-12-31', '2024-01-01'], '2024-01-01'), 2);
assert.strictEqual(L.bestStreak(['2024-02-28', '2024-02-29', '2024-03-01']), 3);
// across DST change in Spain (2026-03-29)
assert.strictEqual(L.bestStreak(['2026-03-28', '2026-03-29', '2026-03-30']), 3);
// best: unsorted with duplicates, two runs
assert.strictEqual(L.bestStreak(['2026-01-05', '2026-01-01', '2026-01-02', '2026-01-02', '2026-01-04', '2026-01-06']), 3);
assert.strictEqual(L.bestStreak([]), 0);
// toggle
assert.deepStrictEqual(L.toggle(['2026-01-02'], '2026-01-01'), ['2026-01-01', '2026-01-02']);
assert.deepStrictEqual(L.toggle(['2026-01-01'], '2026-01-01'), []);
// dayKey uses local date
assert.strictEqual(L.dayKey(new Date(2026, 0, 9, 23, 59)), '2026-01-09');
assert.strictEqual(L.addDays('2026-01-01', -1), '2025-12-31');
// sanitize drops junk
const s = L.sanitize({ habits: [{ name: '  Leer ', done: ['2026-01-01', 'x', 5, '2026-01-01'] }, { name: '' }, null] });
assert.strictEqual(s.habits.length, 1);
assert.strictEqual(s.habits[0].name, 'Leer');
assert.deepStrictEqual(s.habits[0].done, ['2026-01-01']);
assert.deepStrictEqual(L.sanitize('garbage'), { habits: [] });
console.log('logic tests: ok');
