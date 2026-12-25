// What each answer is worth at exactly these tables, worked out from the 312 cards of the shoe, never copied from a chart.
//   node tools/odds.mjs      reads data/rules.json, writes data/odds.json
// Cards already seen are taken out of the shoe. The dealer has looked under an ace or a ten and has no blackjack.
// A hit is followed by the best play afterwards; a split plays each hand out, doubling allowed, split again to four hands.
import fs from 'node:fs';
const rules = JSON.parse(fs.readFileSync(new URL('../data/rules.json', import.meta.url)));
const S17 = rules.dealer_soft_17 === 'stands';
if (!S17 || !rules.double_after_split || rules.surrender !== 'late' || !rules.dealer_peeks || rules.resplit_aces || rules.hit_split_aces) throw new Error('The rules have changed: this program and js/strategy.js know only the ones it was written for.');
const shoe = () => [0, ...Array(9).fill(4 * rules.decks), 16 * rules.decks]; // index 1 = ace, 10 = every ten
const value = (hard, ace) => (ace && hard <= 11 ? hard + 10 : hard);

const seen = new Map(); // player's hand + upcard -> [17,18,19,20,21,bust]
function dealer(counts, up) {
  const key = counts.join() + '|' + up, had = seen.get(key);
  if (had) return had;
  const out = [0, 0, 0, 0, 0, 0], c = counts.slice();
  let left = c.reduce((a, b) => a + b, 0);
  const go = (hard, ace, p, hole) => {
    const v = value(hard, ace);
    if (v > 21) { out[5] += p; return; }
    if (v >= 17) { out[v - 17] += p; return; }
    const bar = hole ? (up === 1 ? 10 : up === 10 ? 1 : 0) : 0, n = left - (bar ? c[bar] : 0);
    for (let x = 1; x <= 10; x++) {
      if (!c[x] || x === bar) continue;
      const q = p * c[x] / n;
      c[x]--; left--; go(hard + x, ace || x === 1, q, false); c[x]++; left++;
    }
  };
  go(up, up === 1, 1, true);
  seen.set(key, out);
  return out;
}
const without = (hand, up) => { const c = shoe(); c[up]--; for (const x of hand) c[x]--; return c; };
const total = (hand) => { const h = hand.reduce((a, b) => a + b, 0), s = hand.includes(1) && h <= 11; return { v: s ? h + 10 : h, soft: s }; };
const memo = new Map();
const of = (hand, up) => { // hand sorted
  hand = hand.slice().sort((a, b) => a - b);
  const key = hand.join() + '|' + up; let m = memo.get(key);
  if (!m) memo.set(key, m = { hand, up, c: without(hand, up) });
  return m;
};
const stand = (m) => m.s ??= (() => { const { v } = total(m.hand); if (v > 21) return -1; const d = dealer(m.c, m.up); let e = d[5]; for (let i = 0; i < 5; i++) e += d[i] * Math.sign(v - 17 - i); return e; })();
const each = (m, f) => { const n = m.c.reduce((a, b) => a + b, 0); let e = 0; for (let x = 1; x <= 10; x++) e += m.c[x] / n * f(of([...m.hand, x], m.up)); return e; };
const hit = (m) => m.h ??= each(m, (k) => (total(k.hand).v > 21 ? -1 : total(k.hand).v === 21 ? stand(k) : Math.max(stand(k), hit(k))));
const double = (m) => m.d ??= 2 * each(m, stand);
function split(p, up) {
  const m = of([p, p], up);
  if (p === 1) return 2 * each(of([1, 1], up), (k) => { const c = k.hand.slice(); c.splice(c.indexOf(1), 1); const h = total(c).v; const d = dealer(k.c, up); let e = d[5]; for (let i = 0; i < 5; i++) e += d[i] * Math.sign(h - 17 - i); return e; });
  const n = m.c.reduce((a, b) => a + b, 0);
  const one = (again) => { let e = 0; for (let x = 1; x <= 10; x++) { const k = of([p, x], up), v = Math.max(stand(k), hit(k), double(k)); e += m.c[x] / n * (x === p ? Math.max(v, again) : v); } return e; };
  const v0 = one(-9), v1 = one(2 * v0); // three and four hands
  return 2 * v1;
}
const ways = (hand, up) => { const c = shoe(); c[up]--; let w = 1; for (const x of hand) { w *= c[x]; c[x]--; } const k = {}; hand.forEach((x) => { k[x] = (k[x] || 0) + 1; }); let f = [1, 1, 2, 6][hand.length]; for (const n of Object.values(k)) f /= [1, 1, 2, 6][n]; return w * f; };
const round = (x) => Math.round(x * 1e4) / 1e4;

const two = {}, three = {}, bust = {};
const put = (o, key, m, w, more = {}) => { const t = o[key] ??= { w: 0, S: 0, H: 0, D: 0 }; t.w += w; t.S += w * stand(m); t.H += w * hit(m); t.D += w * double(m); Object.assign(t, more); };
for (let up = 1; up <= 10; up++) {
  bust[up] = round(dealer(without([], up), up)[5]);
  for (let a = 1; a <= 10; a++) for (let b = a; b <= 10; b++) {
    if (a === 1 && b === 10) continue;
    const m = of([a, b], up), w = ways([a, b], up);
    if (a === b) put(two, `p${a}:${up}`, m, w, { P: split(a, up) });
    else if (a === 1) put(two, `s${11 + b}:${up}`, m, w);
    else put(two, `h${a + b}:${up}`, m, w);
    for (let c = b; c <= 10; c++) {
      const h = [a, b, c], t = total(h);
      if (t.v > 20) continue;
      put(three, `${t.soft ? 's' : 'h'}${t.v}:${up}`, of(h, up), ways(h, up));
    }
  }
}
const tidy = (o, d) => Object.fromEntries(Object.entries(o).map(([k, t]) => [k, Object.fromEntries([['S', t.S / t.w], ['H', t.H / t.w], ...(d ? [['D', t.D / t.w], ['R', -0.5]] : []), ...(t.P !== undefined ? [['P', t.P]] : [])].map(([x, y]) => [x, round(y)]))]));
fs.writeFileSync(new URL('../data/odds.json', import.meta.url), JSON.stringify({ about: 'Won or lost, on average, for each 1 bet. two: the first two cards; three: three cards, no doubling and no surrender. bust: how often the dealer breaks with this upcard, after looking for blackjack. Made by tools/odds.mjs.', bust, two: tidy(two, true), three: tidy(three, false) }, null, 0).replace(/\},"/g, '},\n"'));
console.log('dealer breaks', bust, Object.keys(two).length, Object.keys(three).length);
