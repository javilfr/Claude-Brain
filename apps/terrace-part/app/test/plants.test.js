import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as P from '../plants.js';
import * as W from '../words.js';

const list = JSON.parse(readFileSync(new URL('../../../data/plants.json', import.meta.url)));
// A frozen copy of the list of 24 December 2026, so that these tests stay true when he waters one.
const then = JSON.parse(readFileSync(new URL('./list-2026-12-24.json', import.meta.url)));
const by = (l, name) => l.find((p) => p.name === name);
const names = (l) => l.map((p) => p.name);
const T = P.day('2026-12-24');
// a second, plain calculation: walk the calendar day by day with Date itself
const walk = (iso, n) => { const d = new Date(`${iso}T12:00:00Z`); for (let i = 0; i < n; i++) d.setUTCDate(d.getUTCDate() + 1); return d.toISOString().slice(0, 10); };

test('the day each of them is due', () => {
  const want = { 'Bird of paradise': '2026-12-27', 'Swiss cheese plant': '2026-12-24', Bougainvillea: '2026-12-23', 'Lemon tree': '2026-12-23', Lavender: '2026-12-29', 'Passion flower': '2026-12-25', Aloe: '2026-12-22', Geranium: '2026-12-25', 'Caper bush': null };
  for (const p of then) assert.equal(P.due(p) === null ? null : P.iso(P.due(p)), want[p.name], p.name);
});

test('24 December: four are thirsty, the aloe first', () => {
  assert.deepEqual(names(P.thirsty(then, T)), ['Aloe', 'Lemon tree', 'Bougainvillea', 'Swiss cheese plant']);
  assert.equal(P.state(by(then, 'Aloe'), T).late, 2);
  assert.deepEqual(W.line(then, T), ['Four want water.', 'The aloe first, it has waited two days.']);
});

test('every plant on every day of a year, against a second calculation', () => {
  for (const l of [then, list]) for (const p of l) {
    const dry = p.water_every_days > 0 && p.watered ? walk(p.watered, p.water_every_days) : null;
    for (let i = 0; i <= 366; i++) {
      const d = walk('2026-12-24', i), s = P.state(p, P.day(d));
      assert.equal(P.iso(P.day(d)), d);
      assert.equal(s.thirsty, dry !== null && d >= dry, `${p.name} on ${d}`);
    }
  }
});

test('in a year, with nothing written down since: all eight, the caper never, and the line says the list is old', () => {
  const t = P.day('2027-12-24');
  assert.equal(P.thirsty(then, t).length, 8);
  assert.ok(!names(P.thirsty(then, t)).includes('Caper bush'));
  assert.deepEqual(W.line(then, t), ['Eight want water, by the list.', 'The last watering in it is from 21 December 2026.']);
});

test('the next three weeks: the first day is the due day or today, then each at its own rhythm', () => {
  const dates = (n) => P.ahead(by(then, n), T).map(P.iso);
  assert.deepEqual(dates('Geranium'), ['2026-12-25', '2026-12-29', '2027-01-02', '2027-01-06', '2027-01-10']);
  assert.deepEqual(dates('Aloe'), ['2026-12-24']);
  assert.deepEqual(dates('Lemon tree'), ['2026-12-24', '2026-12-29', '2027-01-03', '2027-01-08', '2027-01-13']);
  assert.deepEqual(dates('Lavender'), ['2026-12-29', '2027-01-12']);
  assert.deepEqual(dates('Caper bush'), []);
  const cal = P.calendar(then, T);
  assert.equal(cal.length, 21);
  assert.equal(P.iso(cal[20].day), '2027-01-13');
  assert.equal(cal.reduce((n, d) => n + d.plants.length, 0), then.reduce((n, p) => n + P.ahead(p, T).length, 0));
  assert.deepEqual(names(cal[1].plants), ['Passion flower', 'Geranium']);
});

test('a leap day and the change of the clocks move nothing', () => {
  assert.equal(P.iso(P.due({ water_every_days: 5, watered: '2028-02-26' })), '2028-03-02');
  assert.equal(P.due({ water_every_days: 7, watered: '2027-03-25' }) - P.day('2027-03-25'), 7);
  assert.equal(P.today(new Date(2027, 2, 28, 0, 5)), P.day('2027-03-28'));
  assert.equal(P.today(new Date(2027, 2, 28, 23, 55)), P.day('2027-03-28'));
});

test('watering one takes it off today', () => {
  const l = then.map((p) => (p.name === 'Aloe' ? { ...p, watered: '2026-12-24' } : p));
  assert.deepEqual(names(P.thirsty(l, T)), ['Lemon tree', 'Bougainvillea', 'Swiss cheese plant']);
  assert.equal(P.iso(P.due(by(l, 'Aloe'))), '2027-01-14');
});

test('the line on other days', () => {
  const all = then.map((p) => (p.watered ? { ...p, watered: '2026-12-24' } : p));
  assert.deepEqual(W.line(all, T), ['Nobody is thirsty.', 'The geranium on Monday.']);
  assert.deepEqual(W.line(all, T + 3), ['Nobody is thirsty.', 'The geranium tomorrow.']);
  assert.deepEqual(W.line(all, T + 4), ['The geranium wants water.', 'Then the lemon tree tomorrow.']);
  assert.deepEqual(W.line(all, T + 5), ['Two want water.', 'The geranium first, it has waited one day.']);
  assert.deepEqual(W.line([by(then, 'Caper bush')], T), ['Nobody is thirsty.', '']);
});

test('one forgotten plant does not make the whole list old', () => {
  const l = then.map((p) => (p.name === 'Lavender' ? { ...p, watered: '2026-11-20' } : p));
  assert.deepEqual(W.line(l, T), ['Five want water.', 'The lavender first, it has waited twenty days.']);
});

test('no page says something that nobody knows', () => {
  for (const l of [then, list]) for (const p of l) for (const t of [T, T + 9, T + 366]) {
    const all = [...W.water(p, t), W.since(p, t), W.place(p), W.says(p, t), W.after(p, t), W.how(p)].join(' ');
    assert.doesNotMatch(all, /undefined|null|NaN|Invalid/);
  }
  assert.deepEqual(W.water(by(then, 'Caper bush'), T), ['Never watered', '']);
  assert.deepEqual(W.water(by(then, 'Lemon tree'), T), ['Water today', 'It has waited one day. Every five days, last on 18 December.']);
  assert.equal(W.since(by(then, 'Aloe'), T), 'Fourteen years here, since 10 February 2012: from my first flat.');
  assert.equal(W.since(by(then, 'Passion flower'), T), 'Five years here, since 20 June 2021: seed, from one fruit.');
  assert.equal(W.place(by(then, 'Passion flower')), 'It climbs the drainpipe. 2.80 m tall.');
});

test('every plant of the list has an address of its own', () => {
  assert.equal(new Set(list.map((p) => P.slug(p.name))).size, list.length);
});
