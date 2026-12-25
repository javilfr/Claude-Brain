import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as r from '../js/rules.js';
// The numbers and days are held against a frozen copy of 24 December, so that a change from the chat never turns them red; the last test reads the living files.
const read = (f) => JSON.parse(fs.readFileSync(new URL(f, import.meta.url))), data = read('./fixture/jobs.json'), words = read('./fixture/words.json');
const all = r.join(data, words), get = (id) => all.find((j) => j.id === id), rates = data.exchange_to_eur;
test('34 jobs, each with words of its own', () => { assert.equal(all.length, 34); assert.equal(new Set(all.map((j) => j.id)).size, 34); for (const j of all) { assert.ok(words[j.id], j.id); for (const k of ['say', 'why', 'but', 'town']) assert.ok(words[j.id][k], j.id + k); assert.ok(words[j.id].say.length <= 62, j.id + ' say ' + words[j.id].say.length); } assert.equal(Object.keys(words).length, 34); });
test('pay in euros a year, against a second calculation', () => {
  assert.deepEqual([r.pay(get('marsk'), rates).from, r.pay(get('marsk'), rates).to], [73968, 85224]);
  assert.deepEqual([r.pay(get('kystnaer'), rates).from, r.pay(get('kystnaer'), rates).to], [56100, 62900]);
  assert.equal(r.pay(get('broen'), rates).more, 'no'); assert.equal(r.pay(get('kante-landskab'), rates).more, 'yes'); assert.equal(r.pay(get('stadt-luebeck'), rates).more, 'yes');
  for (const j of all) { const p = r.pay(j, rates), c = { EUR: 1, ...rates }[j.pay_in.slice(0, 3)] * (j.pay_in.includes('month') ? 12 : 1); assert.ok(Math.abs(p.to - j.pay_to * c) < 1); }
});
test('groups on 24 and 25 December', () => { for (const [d, want] of [['2026-12-24', { talks: 2, sent: 4, worth: 10, perhaps: 6, leave: 7, over: 5 }], ['2026-12-25', { talks: 2, sent: 4, worth: 10, perhaps: 6, leave: 6, over: 6 }]]) { const n = {}; for (const j of all) { const g = r.groupOf(j, j.words, d); n[g] = (n[g] || 0) + 1; } assert.deepEqual(n, want); } });
test('today', () => {
  const t = (d, h) => r.todays(all, d, h).map((x) => x.job.id);
  assert.deepEqual(t('2026-12-25', 8), ['stadt-luebeck', 'studio-weide', 'gruen-hoch-drei']);
  assert.equal(t('2026-12-29', 8)[0], 'kystnaer'); assert.equal(r.todays(all, '2026-12-29', 8)[0].step.at, '10:00');
  assert.match(r.todays(all, '2026-12-29', 12).find((x) => x.job.id === 'kystnaer').step.do, /Thank/);
  assert.equal(r.lineOf(r.todays(all, '2026-12-25'), '2026-12-25'), 'Lübeck first. It closes on Sunday.');
  assert.equal(r.lineOf(r.todays(all, '2026-12-27'), '2026-12-27'), 'Lübeck first. It closes today.');
});
test('every day until March, every hour: at most three, none after its last day, every worth job comes up in time, no line too long', () => {
  const seen = {};
  for (let d = '2026-12-24'; d < '2027-03-01'; d = r.plus(d, 1)) for (const h of [7, 12, 20]) {
    const l = r.todays(all, d, h); assert.ok(l.length <= 3);
    for (const x of l) { seen[x.job.id] = seen[x.job.id] || d; if (x.job.state === 'new') { assert.ok(d <= x.job.deadline); assert.notEqual(x.group, 'leave'); } }
    const end = l.findIndex((x) => x.step.last === d && !x.step.at && x.group === 'worth'); assert.ok((end < 1 || l.slice(0, end).every((x) => x.step.at || x.step.last === d)), d);
    for (const j of all) if (j.words.group === 'worth' && j.state === 'new' && j.deadline === d) assert.ok(l.some((x) => x.job === j), 'closes today and is not shown ' + j.id);
    const s = r.lineOf(l, d); assert.ok(s.length <= 50, s); assert.ok(!/\{|undefined/.test(s), s);
  }
  for (const j of all) if (j.words.group === 'worth' && j.state === 'new') assert.ok(seen[j.id] && r.days(seen[j.id], j.deadline) >= 1, j.id + ' ' + seen[j.id]);
});
test('a change from the chat: sent jobs leave today and are asked about later', () => {
  const b = all.map((j) => (j.id === 'stadt-luebeck' ? { ...j, state: 'applied' } : j));
  assert.ok(!r.todays(b, '2026-12-25').some((x) => x.job.id === 'stadt-luebeck'));
  assert.ok(r.stepOf(b.find((j) => j.id === 'stadt-luebeck'), words['stadt-luebeck'], '2027-01-02') === null);
  const [sent] = r.join({ jobs: [{ ...get('stadt-luebeck'), state: 'applied' }] }, words); assert.match(r.stepOf(sent, sent.words, '2027-01-05').do, /Ask Stadt Lübeck/); assert.match(sent.words.said, /Sent/);
});
test('what they ask against what she has', () => {
  const a = (id) => Object.fromEntries(r.asks(get(id), data.who).map((x) => [x.what, x.ok]));
  assert.deepEqual(a('marsk'), { degree: 'yes', '4 years': 'yes', 'Danish or German': 'yes', 'field work': 'yes' });
  assert.deepEqual(a('nordhavn-studio'), { degree: 'yes', '7 years': 'nearly', English: 'yes' });
  assert.equal(a('ghent')['Dutch C1'], 'no'); assert.equal(a('ooststroom')['Dutch B1'], 'nearly'); assert.equal(a('haus-der-gaerten')['German C2'], 'yes');
  assert.equal(a('bygd').Norwegian, 'no'); assert.equal(a('kystnaer')['Norwegian or Danish'], 'yes'); assert.equal(a('gronn-by')['Norwegian or Swedish'], 'no'); assert.equal(a('tidewater').chartered, 'no');
});
test('the sun over Bremen', () => {
  const near = (a, b) => assert.ok(Math.abs(a - b) < 0.12, `${a} ${b}`), [a, b] = r.sun('2026-12-25'), [c, d] = r.sun('2026-06-21');
  near(a, 8 + 37 / 60); near(b, 16 + 9 / 60); near(c, 4 + 59 / 60); near(d, 21 + 52 / 60);
});
test('words about pay and the week', () => {
  assert.equal(r.payWords(get('marsk'), rates).against, '22,000 to 33,200 more than you earn now.');
  assert.equal(r.payWords(get('stadt-luebeck'), rates).against, 'From what you earn now to 9,000 more.');
  assert.equal(r.payWords(get('broen'), rates).against, '700 to 7,200 less than you earn now.');
  for (const j of all) { assert.equal(r.week(j).length, 5); assert.equal(r.week(j).filter((x) => x === 'home').length, r.homeDays(j)); }
});
test('what comes after today', () => {
  const a = r.ahead(all, '2026-12-25'); assert.equal(a.length, 5); assert.equal(a[0].job.id, 'kystnaer'); assert.ok(a.every((x) => !['stadt-luebeck', 'studio-weide', 'gruen-hoch-drei'].includes(x.job.id)));
  assert.deepEqual(r.ahead(all, '2027-02-20'), []);
});
test('the talk and the way', () => {
  assert.equal(r.talk(get('kystnaer'), words.kystnaer, '2026-12-25').by, '2026-12-29'); assert.equal(r.talk(get('kystnaer'), words.kystnaer, '2026-12-30'), null); assert.equal(r.talk(get('studio-weide'), words['studio-weide'], '2026-12-25'), null);
  const p = JSON.parse(fs.readFileSync(new URL('../data/places.json', import.meta.url))); assert.ok(Math.abs(r.far(p.Bremen, p.Hamburg) - 95) <= 10); assert.ok(Math.abs(r.far(p.Bremen, p.Bergen) - 840) <= 20);
});
test('what closes today is always shown, a perhaps too', () => {
  for (const j of all) if (j.state === 'new' && ['worth', 'perhaps'].includes(j.words.group)) { const l = r.todays(all, j.deadline, 8); assert.ok(l.some((x) => x.job === j) || l.every((x) => x.step.at || (x.step.last && r.days(j.deadline, x.step.last) < 2)), j.id); }
});
test('changed, odd and new records say nothing false and break nothing', () => {
  const base = get('nordhavn-studio'), odd = [...['applied', 'interview', 'rejected', 'missed', 'offer'].map((state) => ({ ...base, state })), { ...base, company: 'Neu', pay_in: 'CHF/year' }, { ...base, company: 'Ohne', pay_in: undefined, deadline: null, work: 'remote', asks: 'degree, 5+ years, Rhino or Vectorworks' }];
  const l = r.join({ jobs: odd }, words); assert.equal(new Set(l.map((j) => j.id)).size >= 4, true);
  for (const j of l) for (const d of ['2026-12-25', '2027-01-15']) { r.ranked(l, rates, d); r.lineOf(r.todays(l, d), d); r.payWords(j, rates); assert.ok(j.words.said); assert.ok(!/Mette/.test(j.words.said)); }
  const one = (state) => r.join({ jobs: [{ ...base, state }] }, words)[0];
  assert.match(r.stepOf(one('interview'), one('interview').words, '2027-01-08').do, /Get ready/); assert.equal(one('rejected').words.but, ''); assert.equal(one('applied').words.text, null);
  const o = l.at(-1); assert.equal(r.homeDays(o), 5); assert.ok(r.asks(o, data.who).every((x) => x.ok === 'yes')); assert.equal(r.pay(l.at(-2), rates), null);
});
test('the living files: every record has a page, every line holds, a month from now', () => {
  const d = read('../data/jobs.json'), a = r.join(d, read('../data/words.json'), read('../data/places.json')); assert.equal(new Set(a.map((j) => j.id)).size, a.length);
  const t0 = new Date().toISOString().slice(0, 10); for (let i = 0; i < 40; i++) { const day = r.plus(t0, i), l = r.todays(a, day); assert.ok(l.length <= 3); assert.ok(r.lineOf(l, day).length <= 52, r.lineOf(l, day)); r.ranked(a, d.exchange_to_eur, day); }
});
