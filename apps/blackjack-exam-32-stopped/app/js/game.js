// The deal, the rules of the table and the memory of what sits. No page in here: everything can be played by a test.
import { answer, total, worth, CELLS, CHART, UPS, right } from './strategy.js';
const RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K'], SUITS = ['S', 'H', 'D', 'C'];
export const FULL = 312, CUT = 78;
export const freshShoe = () => { const s = {}; for (const r of RANKS) for (const u of SUITS) s[r + u] = 6; return s; };
export const left = (shoe) => Object.values(shoe).reduce((a, b) => a + b, 0);
export const card = (id) => ({ r: id[0], s: id[1] });
export function draw(shoe, rand, fits = () => true) {
  let ids = Object.keys(shoe).filter((k) => shoe[k] > 0 && fits(card(k)));
  if (!ids.length) { Object.assign(shoe, freshShoe()); ids = Object.keys(shoe).filter((k) => fits(card(k))); }
  let x = rand() * ids.reduce((a, k) => a + shoe[k], 0);
  const id = ids.find((k) => (x -= shoe[k]) < 0) ?? ids.at(-1);
  shoe[id]--;
  return card(id);
}
export const fresh = () => ({ v: 1, n: 0, cells: {}, last: '', run: 0, best: 0, shoe: freshShoe() });

// --- what sits, what comes back ---
export const waiting = (m) => Object.keys(m.cells).filter((k) => m.cells[k].owe > 0).sort((a, b) => m.cells[a].due - m.cells[b].due); // the next one first
export const sits = (m, key) => { const c = m.cells[key]; return !!c && !c.owe && c.row >= 2; };
export const once = (m) => CELLS.filter((k) => m.cells[k]?.row === 1 && !m.cells[k].owe).length;
export const sitting = (m) => CELLS.filter((k) => sits(m, k)).length;
export function grade(m, key, ok) {
  const c = m.cells[key] ??= { row: 0, owe: 0, due: 0, no: 0, yes: 0 };
  c.at = m.n;
  if (ok) {
    c.yes++; c.row++; m.run++; m.best = Math.max(m.best, m.run);
    if (c.owe && m.n >= c.due) { c.owe--; c.due = m.n + (c.owe === 2 ? 8 : 20); }
  } else { c.no++; c.row = 0; c.owe = 3; c.due = m.n + 3; m.run = 0; }
  return c;
}
const EASY = /^(h8|h17|s19|s20|p10):/;
export function next(m, rand) {
  const due = waiting(m).filter((k) => m.cells[k].due <= m.n && k !== m.last).sort((a, b) => m.cells[a].due - m.cells[b].due);
  if (due.length) return { key: due[0], back: true };
  // Right once may have been luck: asked again a dozen hands later, half of the time.
  const once = Object.keys(m.cells).filter((k) => m.cells[k].row === 1 && !m.cells[k].owe && !k.endsWith(':n') && k !== m.last && m.n - (m.cells[k].at || 0) >= 12).sort((a, b) => (m.cells[a].at || 0) - (m.cells[b].at || 0));
  if (once.length && rand() < .5) return { key: once[0], back: false };
  const pool = CELLS.filter((k) => k !== m.last && !(m.cells[k]?.owe > 0));
  const weight = (k) => { const c = m.cells[k], w = EASY.test(k) ? .3 : 1; return !c ? w : c.row >= 2 ? w * (c.no ? .12 : .05) : w * 1.6; };
  if (!pool.length) return { key: waiting(m).find((k) => k !== m.last), back: true };
  let x = rand() * pool.reduce((a, k) => a + weight(k), 0);
  return { key: pool.find((k) => (x -= weight(k)) < 0) ?? pool.at(-1), back: false };
}
// The worths of the first two cards for a situation, and the third one where it needs three.
export function opening(key, rand) {
  const [row, us, n] = key.split(':'), up = +us, t = +row.slice(1), all = [];
  if (n) {
    for (let a = 1; a <= 10; a++) for (let b = a + 1; b <= 10; b++) for (let c = 1; c <= 10; c++) {
      if (a === 1 && b === 10) continue;
      const two = [a, b].map(mk), three = [a, b, c].map(mk);
      if (answer(two, up, { D: true, R: true }).act === 'H' && answer(three, up, {}).key === key) all.push([a, b, c]);
    }
  } else if (row[0] === 'p') all.push([t, t]);
  else if (row[0] === 's') all.push([1, t - 11]);
  else for (let v = row === 'h8' ? 5 : t; v <= (row === 'h17' ? 19 : t); v++) for (let a = 2; a < v - a; a++) if (v - a <= 10) all.push([a, v - a]);
  if (!all.length) return null;
  const pick = all[Math.floor(rand() * all.length)];
  return (rand() < .5 ? pick : [pick[1], pick[0], ...pick.slice(2)]);
}
// Three cards that ask for this without doubling can hardly come up (soft 13 to 15 against 5 and 6): a mistake there counts for the first two cards.
const trains = (key) => (key.endsWith(':n') && !opening(key, () => 0) ? key.slice(0, -2) : key);
const mk = (w) => ({ r: w === 1 ? 'A' : w === 10 ? 'T' : String(w), s: 'S' });

// --- one hand ---
export function deal(m, rand = Math.random, want) {
  m.n++;
  const reshuffled = left(m.shoe) < CUT;
  if (reshuffled) m.shoe = freshShoe();
  const { key, back } = want ? { key: want, back: false } : next(m, rand);
  m.last = key;
  const up = +key.split(':')[1], [a, b, c] = opening(key, rand), of = (w) => (x) => worth(x.r) === w;
  const one = draw(m.shoe, rand, of(a)), show = draw(m.shoe, rand, of(up)), two = draw(m.shoe, rand, of(b));
  const hole = draw(m.shoe, rand, (x) => !(up === 1 && worth(x.r) === 10) && !(up === 10 && x.r === 'A')); // the dealer has looked: no blackjack
  return { key, back, reshuffled, up, dealer: [show, hole], open: false, rigged: c ? [c] : [], hands: [{ cards: [one, two], bet: 1, out: '' }], at: 0, over: false, wrong: null };
}
export const hand = (g) => g.hands[g.at];
export function can(g) {
  const h = hand(g), two = h.cards.length === 2;
  return { D: two, R: two && g.hands.length === 1, P: two && worth(h.cards[0].r) === worth(h.cards[1].r) && g.hands.length < 4 && !h.aces };
}
export const asks = (g) => answer(hand(g).cards, g.up, can(g));
const take = (g, m, rand) => { const w = g.rigged.shift(); return draw(m.shoe, rand, w ? (x) => worth(x.r) === w : undefined); };
// One answer. Returns what happened, in order, for the page to show: {t:'card'|'split'|'double'|'surrender'|'stand'|'next'|'hole'|'dealer', …}
export function play(g, m, act, rand = Math.random) {
  if (g.over) throw new Error('This hand is over.');
  const may = can(g), w = asks(g);
  if ('DPR'.includes(act) && !may[act]) throw new Error('Not allowed now: ' + act);
  const ok = act === w.act;
  grade(m, trains(w.key), ok);
  if (!ok) { g.over = true; g.wrong = { key: w.key, chose: act, act: w.act }; return { ok, ...w, can: may, steps: [] }; }
  const steps = [], h = hand(g);
  const give = (i) => { const c = take(g, m, rand); g.hands[i].cards.push(c); steps.push({ t: 'card', hand: i, card: c, across: g.hands[i].bet === 2 }); };
  if (act === 'H') { give(g.at); if (total(h.cards).v > 21) h.out = 'broke'; }
  if (act === 'S') { h.out = 'stands'; steps.push({ t: 'stand', hand: g.at }); }
  if (act === 'D') { h.bet = 2; steps.push({ t: 'double', hand: g.at }); give(g.at); h.out = total(h.cards).v > 21 ? 'broke' : 'stands'; }
  if (act === 'R') { h.out = 'gave up'; steps.push({ t: 'surrender', hand: g.at }); }
  if (act === 'P') {
    const aces = h.cards[0].r === 'A', other = { cards: [h.cards.pop()], bet: 1, out: '', aces }; h.aces = aces;
    g.hands.splice(g.at + 1, 0, other); steps.push({ t: 'split', hand: g.at });
    give(g.at);
    if (aces) { h.out = 'stands'; give(g.at + 1); other.out = 'stands'; }
  }
  while (!g.over) { // on to the hand that still has to be played
    const x = hand(g);
    if (!x.out && total(x.cards).v === 21) x.out = 'stands';
    if (!x.out) break;
    if (g.at === g.hands.length - 1) { finish(g, m, rand, steps); break; }
    g.at++; steps.push({ t: 'next', hand: g.at });
    if (hand(g).cards.length === 1) give(g.at);
  }
  return { ok, ...w, can: may, steps };
}
function finish(g, m, rand, steps) {
  g.over = true;
  if (g.hands.some((h) => h.out !== 'gave up')) { g.open = true; steps.push({ t: 'hole' }); }
  if (g.hands.some((h) => h.out === 'stands')) while (total(g.dealer).v < 17) { const c = draw(m.shoe, rand); g.dealer.push(c); steps.push({ t: 'dealer', card: c }); }
  const d = total(g.dealer).v;
  for (const h of g.hands) { const v = total(h.cards).v; h.won = h.out === 'gave up' ? -.5 : h.out === 'broke' ? -h.bet : h.bet * (d > 21 ? 1 : Math.sign(v - d)); }
  g.won = g.hands.reduce((a, h) => a + h.won, 0);
}
export function result(g) {
  if (g.wrong) return '';
  if (g.hands[0].out === 'gave up') return 'Half of your 25 comes back.';
  if (g.hands.every((h) => h.out === 'broke')) return g.hands.length > 1 ? 'All your hands break.' : 'You break. Still right.';
  const d = total(g.dealer).v, n = Math.abs(g.won);
  return `${d > 21 ? 'Dealer breaks' : `Dealer has ${d}`}. ${g.won ? `You ${g.won > 0 ? 'win' : 'lose'}${n > 1 ? ' ' + n : ''}.` : g.hands.some((h) => h.won) ? 'You are even.' : 'Nobody wins.'}`;
}

// --- kept on the phone ---
export const read = (text) => { try { const m = JSON.parse(text); if (m?.v !== 1 || !Number.isFinite(m.n)) return fresh();
    const whole = (c) => c && ['row', 'owe', 'due', 'no', 'yes'].every((k) => Number.isFinite(c[k])), known = (k) => CELLS.includes(k.replace(/:n$/, '')) && trains(k) === k;
    const cells = Object.fromEntries(Object.entries(m.cells || {}).filter(([k, c]) => known(k) && whole(c))), clean = freshShoe();
    const shoe = m.shoe && Object.keys(clean).every((k) => Number.isInteger(m.shoe[k]) && m.shoe[k] >= 0 && m.shoe[k] <= 6) ? m.shoe : clean;
    return { ...fresh(), ...m, cells, shoe, run: +m.run || 0, best: +m.best || 0 }; } catch { /* damaged or empty: begin again */ } return fresh(); };
export { UPS, CHART, CELLS, right, total, worth };
