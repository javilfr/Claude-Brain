import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as R from '../app/rules.js';
const read = (f) => JSON.parse(fs.readFileSync(new URL(f, import.meta.url)));
const data = read('../data/jobs.json'), words = read('../data/words.json'), list = R.jobs(data, words), D = '2026-12-24';
const one = (id) => list.find((j) => j.id === id);
test('every job has its words, its place, and no words are left over', () => {
  assert.equal(new Set(list.map((j) => j.id)).size, data.jobs.length);
  assert.deepEqual(Object.keys(words).sort(), list.map((j) => j.id).sort());
  for (const j of list) { assert.ok(j.at[0] > 47 && j.at[0] < 66 && j.at[1] > -5 && j.at[1] < 16, j.id); assert.ok(j.say && j.why && j.mind, j.id); assert.ok(j.land);
    if (j.worth === 'go') assert.ok(j.tag && j.tag.length + j.city.length < 40, j.id); if (['go', 'ask', 'run'].includes(j.worth)) { assert.ok(j.act.length <= 24 && j.head.length <= 40, j.head); assert.ok(j.letter.text.length > 80); }
    if (j.worth === 'no') assert.ok(j.turn); if (j.state === 'applied') assert.ok(j.sent && j.note.includes(String(+j.sent.slice(8)))); } });
test('pay against a second, plain calculation', () => {
  for (const j of list) { let a = j.pay_from, b = j.pay_to; if (/DKK/.test(j.pay_in)) { a *= .134; b *= .134; } if (/NOK/.test(j.pay_in)) { a *= .085; b *= .085; } if (/SEK/.test(j.pay_in)) { a *= .091; b *= .091; } if (/GBP/.test(j.pay_in)) { a *= 1.15; b *= 1.15; } if (/month/.test(j.pay_in)) { a *= 12; b *= 12; }
    assert.ok(Math.abs(a - j.from) < 1 && Math.abs(b - j.to) < 1, j.id); }
  assert.equal(one('kante-landskab').pay, 'more'); assert.equal(one('broen').pay, 'less'); assert.equal(R.needs(one('polder-office')), '4,350 euros a month'); });
test('24 December', () => { const t = R.today(list, D);
  assert.deepEqual(t.three.map((x) => x.id), ['stadt-luebeck-gruenflaechen', 'studio-weide', 'gruen-hoch-drei']); assert.equal(t.head, 'Send Lübeck the forms.');
  assert.deepEqual(t.letGo.map((j) => j.id), ['groenbedrijf-zuid']); assert.equal(R.stands(one('kante-landskab'), D), 'closed');
  const o = R.order(list, D); assert.deepEqual([o.go.length, o.ask.length, o.run.length, o.no.length, o.over.length], [10, 6, 6, 7, 5]); });
test('the talk in Bergen: before, on the day, after', () => { const f = (d, t) => R.tasks(list, d, t).find((x) => x.id === 'kystnaer');
  assert.equal(f('2026-12-25'), undefined); assert.match(f('2026-12-28').small, /tomorrow at 10:00/); assert.equal(R.today(list, '2026-12-29', '07:40').head, 'Talk to Bergen at 10:00.');
  assert.match(f('2026-12-29', '12:00').act, /Thank/); assert.match(f('2026-12-30').act, /Thank/); assert.equal(f('2027-01-02'), undefined); });
test('every day until March says something, and nothing that is over', () => { for (let i = 0; i < 80; i++) { const d = R.plus(D, i), t = R.today(list, d), o = R.order(list, d);
  assert.equal(Object.values(o).flat().length, 34); assert.ok(t.head.length <= 40); if (!t.three.length) assert.ok(t.then);
  for (const x of [...t.three, ...t.more]) { assert.ok(!x.until || R.between(d, x.until) >= 0); assert.ok(x.small.length <= 42 && x.act.length <= 24, x.small + x.act); }
  for (const j of list) assert.ok(!/undefined|NaN|-\d+ days/.test(R.line(j, d) + JSON.stringify(R.wishes(j)))); } });
test('doing the first thing each day, she gets to every job that is worth it in time', () => { let l = list; const done = {}; for (let i = 0; i < 35; i++) { const d = R.plus(D, i), t = R.today(l, d).three.find((x) => !/^(Talk|Prepare)/.test(x.act)); if (t) { done[t.id] ??= d; l = l.map((j) => (j.id === t.id ? { ...j, did: 'done' } : j)); } }
  for (const j of list.filter((x) => x.worth === 'go')) assert.ok(done[j.id] && done[j.id] <= j.deadline, `${j.id} ${done[j.id]}`); });
test('states told in the chat, in any order, 400 times', () => { const S = ['new', 'applied', 'interview', 'rejected', 'missed', 'offer']; let r = 7; const rnd = (n) => (r = (r * 48271) % 2147483647) % n;
  for (let k = 0; k < 400; k++) { const l = list.map((j) => ({ ...j, sent: j.sent || D, state: S[rnd(6)] })), d = R.plus(D, rnd(60)); assert.equal(Object.values(R.order(l, d)).flat().length, 34);
    for (const x of R.tasks(l, d)) { assert.ok(!['rejected', 'missed'].includes(x.job.state)); assert.ok(x.act && x.head, x.id + x.job.state); } } });
test('Bremen time, wherever the phone is', () => { assert.deepEqual(R.bremen(new Date('2026-12-24T23:30:00Z')), { day: '2026-12-25', time: '00:30' }); });
test('a step he reports as done disappears and is told on the page', () => { const l = list.map((j) => (j.id === 'studio-weide' ? { ...j, did: 'Sketch sent on 26 December' } : j)); assert.ok(!R.tasks(l, '2026-12-26').some((x) => x.id === 'studio-weide')); assert.equal(R.line(l.find((j) => j.id === 'studio-weide'), '2026-12-26'), 'Sketch sent on 26 December'); });
test('the calendar files say what the list says', async () => { const { files } = await import('../tools/calendar.mjs'); for (const [n, t] of files()) assert.equal(fs.readFileSync(new URL(`../calendar/${n}`, import.meta.url), 'utf8'), t, `run node tools/calendar.mjs (${n})`); });
