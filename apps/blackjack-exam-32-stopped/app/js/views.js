// The three other places of the table: the strategy card, the dealer's ten upcards, the hand signals. Each opens at an address of its own (#card, #ten, #signals).
import { scene, travel } from './scene.js';
import { UPS, right } from './strategy.js';
import { sits } from './game.js';
import { NAME, RULE, why, upName } from './words.js';
const ORDER = ['card', 'ten', 'signals'];
const TITLE = { table: 'Third Base: blackjack by heart', card: 'The strategy card, Third Base', ten: 'The dealer’s ten cards, Third Base', signals: 'Say it with your hand, Third Base' };
const LINK = { card: 'The strategy card', ten: 'The dealer’s ten cards', signals: 'Say it with your hand' };
const HAND = (r) => (r === 'h8' ? '8 or less' : r === 'h17' ? '17 or more' : r[0] === 'h' ? r.slice(1) : r[0] === 's' ? `Ace and ${r.slice(1) - 11}` : r === 'p1' ? 'Two aces' : `Two ${{ 2: 'twos', 3: 'threes', 4: 'fours', 5: 'fives', 6: 'sixes', 7: 'sevens', 8: 'eights', 9: 'nines', 10: 'tens' }[r.slice(1)]}`);
const TEN = {
  2: 'Weak, but not very: hit your 12, and stand from 13.', 3: 'Still hit your 12. From a 3 to a 6 you double 9, ace and 6, ace and 7.', 4: 'Now even 12 stands. Let the dealer take the risk.',
  5: 'As good as a 6: double your soft hands and split nearly everything.', 6: 'The weakest card there is. Put your money out now, and never break your own hand.', 7: 'The first strong one: count on a 17. Hit until you have a hard 17.',
  8: 'Count on an 18. Hit your 12 to 16, and split two nines.', 9: 'Count on a 19. Hit your 12 to 15, surrender a hard 16, and hit even soft 18.', 10: 'Four cards in thirteen look like this one. Surrender a hard 15 or 16, and double only 11.', 1: 'The strongest. Double nothing, surrender a hard 16, and say no to insurance.',
};
const link = (to, text) => Object.assign(document.createElement('a'), { href: '#' + to, textContent: text });

export function openView({ table, scene: home, know, odds, drill }) {
  const made = {}; let want = '', at = 'table', busy = Promise.resolve(), from = [195, 700];
  const voice = document.getElementById('voice');
  const build = async (name) => {
    const box = document.createElement('section'); box.hidden = true; box.className = 'place'; box.setAttribute('aria-label', LINK[name]); table.after(box);
    box.hidden = false; box.style.visibility = 'hidden';
    const s = await scene(box, 'img/' + name, { night: () => false });
    box.hidden = true; box.style.visibility = '';
    s.tap('back', () => leave());
    const i = ORDER.indexOf(name);
    const feet = () => { if (i > 0) s.words('prev', link(ORDER[i - 1], LINK[ORDER[i - 1]])); if (i < 2) s.words('next', link(ORDER[i + 1], LINK[ORDER[i + 1]])); };
    feet();
    if (name === 'signals') s.words('sources', Object.assign(document.createElement('a'), { href: 'credits.html', textContent: 'Sources' }));
    const v = { s, box, show: () => {} };
    if (name === 'card') await card(v); else if (name === 'ten') ten(v);
    return v;
  };
  // --- the card: a finger anywhere on the grid reads that square ---
  async function card(v) {
    const { s, box } = v, cells = await (await fetch('img/card/cells.json')).json();
    let here = '', copies = [], frame = null;
    const bare = () => { for (const n of ['here', 'tick', 'ring']) s.set(n, null); }; bare(); // they are only copied
    const map = () => cells[s.view.split('-')[0]] || cells.phone;
    const text = (key) => {
      const [r, us] = key.split(':'), u = +us, act = right(key);
      s.words('head', `${HAND(r)} against ${upName(u)}: ${NAME[act].toLowerCase()}`);
      s.words('text', why(key, odds)); 
      const deal = Object.assign(document.createElement('button'), { type: 'button', className: 'deal', textContent: 'Deal me this one' });
      deal.onclick = () => { drill(key); leave(); };
      s.words('rule', RULE[r]); s.words('deal', deal);
      voice.textContent = `${HAND(r)} against ${upName(u)}: ${NAME[act]}. ${why(key, odds)} ${RULE[r]}`;
    };
    const pick = (key) => {
      if (key === here || !map()[key]) return; here = key;
      const [x, y, w, h] = map()[key];
      frame?.gone(); frame = s.copy('here', 'rest', x + w / 2, y + h / 2, { over: 9 });
      text(key);
    };
    const find = (e) => { const [x, y] = s.at(e), all = Object.entries(map()); let best = '', far = 16; for (const [k, [a, b, w, h]] of all) { const d = Math.hypot(Math.max(a - x, 0, x - a - w), Math.max(b - y, 0, y - b - h)); if (d < far) { far = d; best = k; } } return best; };
    let down = false;
    box.addEventListener('pointerdown', (e) => { const k = find(e); if (k) { down = true; pick(k); } });
    box.addEventListener('pointermove', (e) => { if (down) { const k = find(e); if (k) pick(k); } });
    for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => { down = false; });
    box.addEventListener('touchmove', (e) => { if (down) e.preventDefault(); }, { passive: false });
    v.key = (e) => {
      const d = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }[e.key]; if (!d) return;
      const all = Object.entries(map()), [x, y, w, h] = map()[here]; let best = '', far = 1e9;
      for (const [k, [a, b]] of all) { const p = (a - x) * d[0] + (b - y) * d[1], q = Math.abs((a - x) * d[1]) + Math.abs((b - y) * d[0]); if (p > 2 && p + q * 8 < far) { far = p + q * 8; best = k; } }
      if (best) { e.preventDefault(); pick(best); } void w; void h;
    };
    v.show = () => {
      const m = know(); copies.forEach((c) => c.gone()); copies = [];
      const wrong = [];
      for (const key of Object.keys(map())) {
        const [x, y, w, h] = map()[key], owe = m.cells[key]?.owe || m.cells[key + ':n']?.owe;
        if (owe) { wrong.push(key); copies.push(s.copy('ring', 'rest', x + w / 2, y + h / 2, { over: 7, turn: (x * 7 + y) % 40 - 20 })); } else if (sits(m, key)) copies.push(s.copy('tick', 'rest', x + w * .82, y + h * .4, { over: 6, turn: (x * 3 + y) % 14 - 7 }));
      }
      const last = want || here || wrong[0] || 'h16:10'; want = here = ''; pick(last);
    };
    box.addEventListener('view', () => { bare(); v.show(); });
  }
  // --- the dealer's ten ---
  function ten(v) {
    const { s, box } = v; let up = 6;
    const show = (u) => {
      if (up && s.state('up-' + up) === 'lifted') s.set('up-' + up, 'rest');
      up = u; s.set('up-' + u, 'lifted');
      const t = `${upName(u).replace(/^a/, 'A')} breaks ${Math.round(odds.bust[u] * 100)} times in 100. ${TEN[u]}`;
      s.words('text', t); voice.textContent = t;
    };
    for (const u of UPS) s.tap('up-' + u, () => show(u));
    v.key = (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); show(UPS[(UPS.indexOf(up) + d + 10) % 10]); } };
    v.show = () => show(up); box.addEventListener('view', () => show(up));
  }
  // --- from one to the other ---
  const leave = () => { if (history.state?.in) history.back(); else location.hash = ''; };
  const slide = (a, b, way) => { const o = { duration: matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 300, easing: 'cubic-bezier(.3,.7,.2,1)' }; b.hidden = false; b.classList.add('over'); return Promise.all([a.animate([{ translate: '0 0' }, { translate: `${-way * 100}% 0` }], o).finished, b.animate([{ translate: `${way * 100}% 0` }, { translate: '0 0' }], o).finished]).then(() => { a.hidden = true; b.classList.remove('over'); }); };
  const go = async () => {
    const to = ORDER.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'table';
    if (to === at) return;
    if (to !== 'table') { try { made[to] ??= await build(to); } catch (e) { delete made[to]; document.querySelectorAll('.place:not([aria-hidden])').forEach((b) => { if (b.style.visibility) b.remove(); }); history.replaceState(null, '', location.pathname); return; } }
    const was = at; at = to; document.body.dataset.view = to; document.title = TITLE[to];
    const A = was === 'table' ? { s: home, box: table } : made[was], B = to === 'table' ? { s: home, box: table } : made[to];
    B.show?.();
    scrollTo(0, 0);
    if (was === 'table') { from = home.middle('chart'); await travel(home, B.s, ...from); } else if (to === 'table') await travel(A.s, home, ...from, true); else await slide(A.box, B.box, Math.sign(ORDER.indexOf(to) - ORDER.indexOf(was)));
    B.show?.();
    if (to === 'table') { voice.textContent = ''; table.dispatchEvent(new Event('return')); }
  };
  const queue = () => { busy = busy.then(go); };
  addEventListener('hashchange', () => { if (location.hash.length > 1 && !history.state?.in) history.replaceState({ in: true }, ''); queue(); });
  addEventListener('keydown', (e) => { if (at === 'table') return; if (e.key === 'Escape') leave(); else made[at]?.key?.(e); });
  // a stroke of the thumb leads to the neighbour, where it does not begin on the grid; the address takes the place of the last one, so that Back leads to the table
  const turnTo = (way) => { const to = ORDER[ORDER.indexOf(at) + way]; if (to) { history.replaceState({ in: true }, '', '#' + to); queue(); } };
  document.addEventListener('click', (e) => { const a = e.target.closest('.words a[href^="#"]'); if (a && at !== 'table') { e.preventDefault(); history.replaceState({ in: true }, '', a.getAttribute('href')); queue(); } });
  let sx = null, sy;
  addEventListener('touchstart', (e) => { const t = e.touches[0], b = made[at]; sx = null; if (at === 'table' || e.touches.length > 1 || t.clientX < 24 || t.clientX > innerWidth - 24) return; if (at === 'card') { const [, y] = b.s.at(t); if (y > 85 && y < 625) return; } sx = t.clientX; sy = t.clientY; }, { passive: true });
  addEventListener('touchend', (e) => { if (sx == null) return; const t = e.changedTouches[0], d = t.clientX - sx; if (Math.abs(d) > 60 && Math.abs(d) > 2 * Math.abs(t.clientY - sy)) turnTo(d < 0 ? 1 : -1); sx = null; });
  if (location.hash.length > 1) queue();
  return { get at() { return at; }, look: (key) => { want = key || ''; } };
}

