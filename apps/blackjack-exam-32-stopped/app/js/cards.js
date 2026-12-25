// The cards that lie on the cloth. Each is one element that knows where it lies; when the game goes on it slides there.
// Places are points of the picture; --k, which scene.js keeps, makes pixels of them.
import { total } from './strategy.js';
const RED = 'HD';
export const NAMES = { A: 'ace', T: '10', J: 'jack', Q: 'queen', K: 'king' };
const SUIT = { S: 'spades', H: 'hearts', D: 'diamonds', C: 'clubs' };
export const said = (c) => `${NAMES[c.r] || c.r} of ${SUIT[c.s]}`;
const calm = matchMedia('(prefers-reduced-motion: reduce)');
export const file = (c) => `img/cards/${c.r}${c.s}.webp`;
const loaded = new Map();
const image = (src) => { const i = new Image(); i.src = src; i.alt = ''; i.draggable = false; return i; };
export const warm = () => { for (const r of 'A23456789TJQK') for (const s of 'SHDC') { const i = image(file({ r, s })); loaded.set(r + s, i); i.decode?.().catch(() => {}); } };

// The table is seen from the seat, slightly from above: `matrix` takes a millimetre on the cloth to a point of the picture.
// The layer is that cloth, so a card that is turned or slides on it is seen as the drawn things are. U: pixels for a millimetre before that.
const U = 4;
const inverse = ([[a, b, c], [d, e, f], [g, h, i]]) => { const A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, D = a * A + b * B + c * C; return [[A, c * h - b * i, b * f - c * e], [B, a * i - c * g, c * d - a * f], [C, b * g - a * h, a * e - b * d]].map((r) => r.map((v) => v / D)); };
const through = (m, x, y) => { const w = m[2][0] * x + m[2][1] * y + m[2][2]; return [(m[0][0] * x + m[0][1] * y + m[0][2]) / w, (m[1][0] * x + m[1][1] * y + m[1][2]) / w]; };

export function cloth(s, place) {
  const layer = document.createElement('div');
  layer.className = 'cloth';
  layer.setAttribute('aria-hidden', 'true');
  s.add(layer, 0, 0);
  let on = new Map(), back; // the card of the game -> its element
  const P = () => place(s.view.split('-')[0]);
  const lean = () => {
    const m = P().matrix, k = s.k; back = inverse(m);
    const [a, b, c] = m;
    layer.style.transform = `matrix3d(${[a[0] * k / U, b[0] * k / U, 0, c[0] / U, a[1] * k / U, b[1] * k / U, 0, c[1] / U, 0, 0, 1, 0, a[2] * k, b[2] * k, 0, c[2]].map((v) => +v.toFixed(9)).join()})`;
  };
  const mm = (x, y) => through(back, x, y);
  const lay = (e, x, y, w, turn, z) => { const [a, b] = mm(x, y); e.style.transform = `translate(${(a * U).toFixed(2)}px,${(b * U).toFixed(2)}px) rotate(${turn}deg) scale(${w})`; if (z != null) e.style.zIndex = z; };
  const make = (c) => {
    const e = document.createElement('div'); e.className = 'karte'; const f = document.createElement('div'); f.className = 'turns';
    const a = image(file(c)), b = image('img/cards/back.webp'); a.className = 'face'; b.className = 'back'; f.append(a, b); e.append(f);
    return e;
  };
  // Where every card lies in this state of the game.
  function plan(g) {
    const p = P(), out = [], n = g.hands.length;
    const dw = p.dealer.w, room = p.dealer.room, many = g.dealer.length;
    const gap = many < 3 ? dw * p.dealer.gap : Math.min(dw * p.dealer.gap, (room - dw) / (many - 1));
    g.dealer.forEach((c, i) => { const x = i < 2 ? 1 - i : i; out.push({ c, x: p.dealer.x + x * gap, // the hole card lies under the open one
 y: p.dealer.y, w: p.dealer.scale, turn: [-.7, .9, -.4, .6, -.8, .3, .5][i % 7], up: i !== 1 || g.open, z: 10 + x }); });
    g.hands.forEach((h, j) => {
      const size = n === 1 ? 1 : p.player.split[n - 2], w = p.player.w * size, len = h.cards.length;
      const cx = n === 1 ? p.player.x : p.player.from + (p.player.wide * (j + .5)) / n;
      const roomX = n === 1 ? p.player.room : p.player.wide / n - 6;
      const sx = h.bet === 2 ? w * p.player.step[0] : len < 2 ? 0 : Math.min(w * p.player.step[0], (roomX - w) / (len - 1)), sy = -Math.min(w * p.player.step[1], p.player.rise / Math.max(1, len - 1));
      h.cards.forEach((c, i) => {
        const across = h.bet === 2 && i === 2;
        out.push({ c, x: across ? cx + w * .1 : cx + (i - ((h.bet === 2 ? 2 : len) - 1) / 2) * sx, y: across ? p.player.low + w * .16 : p.player.low + i * sy + (n > 1 && j !== g.at && !g.over ? 7 : 0), w: p.player.scale * size, turn: across ? 84 : [-2.2, 1.6, -.9, 2, -1.4, .8][i % 6], up: true, z: 30 + j * 10 + i, dim: n > 1 && !g.over && j !== g.at });
      });
    });
    return out;
  }
  const show = (g, delays = new Map()) => {
    const p = P();
    for (const q of plan(g)) {
      let e = on.get(q.c); const wait = delays.get(q.c) || 0;
      if (!e) {
        e = make(q.c); on.set(q.c, e); layer.append(e);
        e.style.transition = 'none'; lay(e, p.shoe.x, p.shoe.y, p.shoe.scale, p.shoe.turn, 90); e.classList.add('unseen');
        e.getBoundingClientRect(); e.style.transition = '';
      }
      const go = () => { if (on.get(q.c) !== e) return; e.classList.remove('unseen'); lay(e, q.x, q.y, q.w, q.turn, q.z); e.dataset.up = q.up ? '1' : ''; e.classList.toggle('waits', !!q.dim); };
      if (wait && !calm.matches) setTimeout(go, wait); else go();
    }
  };
  // All of them leave: to the rack when the hand was played, back into the shoe when it was wrong.
  const away = (where) => {
    const p = P()[where], old = [...on.values()]; on = new Map();
    old.forEach((e, i) => { e.dataset.leaves = '1'; setTimeout(() => { e.dataset.up = ''; e.classList.add('goes'); lay(e, p.x, p.y, p.scale, p.turn, 80 - i); setTimeout(() => e.remove(), calm.matches ? 0 : 330); }, calm.matches ? 0 : i * 22); });
  };
  const again = (g) => { lean(); layer.classList.add('still'); show(g); layer.getBoundingClientRect(); layer.classList.remove('still'); };
  lean();
  return { show, away, again, layer, mm, lay, clear: () => { on.forEach((e) => e.remove()); on = new Map(); } };
}
// What stands on the raised cards of the shoe: which hand is waiting, the next one in front.
const HANDS = (r) => (r[0] === 'h' ? r.slice(1) : r[0] === 's' ? `A,${r.slice(1) - 11}` : r === 'p1' ? 'A,A' : `${r.slice(1)},${r.slice(1)}`);
export function notes(s, all) {
  const layer = document.createElement('div'); layer.className = 'notes'; layer.setAttribute('aria-hidden', 'true'); s.add(layer, 0, 0);
  const W = 240, H = 336;
  return (keys) => {
    const lie = all[s.view.split('-')[0]]?.[Math.min(8, keys.length)] || [], k = s.k;
    layer.replaceChildren(...lie.map((c, i) => {
      const [row, up] = keys[i].split(':'), [a, b, d] = c.m, e = document.createElement('div');
      e.style.transform = `matrix3d(${[a[0] * k / W, b[0] * k / W, 0, d[0] / W, a[1] * k / H, b[1] * k / H, 0, d[1] / H, 0, 0, 1, 0, a[2] * k, b[2] * k, 0, 1].map((v) => +v.toFixed(9)).join()})`;
      e.style.clipPath = `inset(0 0 ${(1 - c.to) * 100}% 0)`; e.style.fontSize = Math.min(29, c.to * H * .74) + 'px'; e.style.paddingTop = (i ? Math.max(1, c.to * H * .5 - 17) : 26) + 'px';
      e.textContent = `${HANDS(row)} against ${up === '1' ? 'ace' : up}`;
      return e;
    }));
  };
}
export const describe = (cs) => `${cs.map(said).join(', ')}, together ${total(cs).v}`;

// The thirteen cards that may come next: the ones that break a hard hand of v lie dark.
export function spread(v) {
  const e = document.createElement('div'); e.className = 'spread'; e.setAttribute('aria-hidden', 'true');
  [...'A23456789TJQK'].forEach((r, i) => { const c = document.createElement('span'), w = r === 'A' ? 1 : 'TJQK'.includes(r) ? 10 : +r; c.append(image(file({ r, s: 'SHCD'[i % 4] }))); c.style.setProperty('--i', i); if (v + w > 21) c.className = 'breaks'; e.append(c); });
  return e;
}
