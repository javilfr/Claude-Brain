// The picture is the app: a drawn world fills the window, and the things in it are tapped, change and move.
// Copy this file into the app; `python3 LOOK/scene.py <the illustrator's folder> --to <app>/img/lake` makes the folder it reads.
//
//   import { scene, travel } from './scene.js';
//   const s = await scene(document.querySelector('main'), 'img/lake');   fills the element; the phone's or the computer's picture, day or night, by itself
//        { night: () => hour > 17, hold: true }   when it is night (else as the phone is set); hold: a stroke of the finger belongs to the app and never scrolls
//   s.words('line', 'Flick low and flat.');     real text in the place and the type the picture keeps for it; a text, an element, or null to take it away
//   s.tap('stone-1', () => { … });              the piece is a button from now on: for a thumb, a mouse, the keyboard and a voice. Null: no longer
//   s.set('stone-1', 'lifted');                 another state, a cut, as in a film made by hand; null: gone.   s.state('stone-1') -> 'lifted'
//   s.place('stone-1', 200, 540, { turn: 20, size: .6, over: 9 });   its middle lies there now, in points of the picture; s.place('stone-1') puts it back
//   s.middle('stone-1') -> [x, y]    s.at(event) -> [x, y] in points of the picture    s.on(x, y) -> [x, y] in the window    s.hit(x, y) -> the name of what lies there
//   const r = s.copy('ring', '1', 230, 410, { size: .6, turn: 0, over: 4, clear: 1 });   one more of the same piece, as many as one likes: rings on the water,
//        a flock, a hand of cards. size may be [across, up]. r.set('2', { x: 232, clear: .5 }) another state or place; r.gone() takes it away
//   s.add(element, x, y)                        something of your own in the world, its middle there: a number that has just been thrown
//   s.stir()                                    what can be tapped moves once, one after the other: how a drawn screen says that it can be touched
//   s.view                                      'phone', 'desk', 'phone-night' or 'desk-night'; s.el has the event 'view' after it has changed
//   await travel(s, t, x, y)                    from scene s into scene t, through the point x, y of s; travel(t, s, x, y, true) the way back, x, y of s again
//
// A window lower than the picture cuts its upper and lower edge, never what stands in "keep". Where that would not fit the picture gets smaller: by a hair
// (a phone with all its bars), and it is drawn out sideways again, which nobody sees; by more (a tablet upright, a phone on its side), and the world goes on
// at both sides, mirrored; only beyond a quarter of its width one scrolls.
// A picture much longer than a screen (on a phone more than 2.4 times as high as it is wide, on a computer more than .8 times) is a page: as wide as the
// window, nothing of it cut, and one scrolls to its foot.
// Added to the home screen the picture begins below the clock, and the strip there has the colour of its upper edge: no `black-translucent` in the page's head.
// The place of a piece is known to six points, so a finger beside a small thing still finds it (22 points), and one on a gap finds what lies behind.
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const dark = matchMedia('(prefers-color-scheme: dark)');
const CSS = `
.scene{position:relative;overflow:hidden;min-height:100vh;min-height:100lvh;isolation:isolate;-webkit-tap-highlight-color:transparent;-webkit-touch-callout:none;user-select:none;-webkit-user-select:none}
.scene .world{position:absolute;left:0;top:0;background-size:100% 100%;transform-origin:50% 0}
.scene .world>picture>img,.scene .piece img{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}
.scene .world>.wing>img{scale:-1 1}
.scene .piece{position:absolute;padding:0;margin:0;border:0;background:none;color:inherit;font:inherit;pointer-events:none;transform-origin:50% 50%}
.scene .piece>span{position:absolute;inset:0;display:block;transition:translate .12s,scale .12s}
.scene .piece[data-near]>span{translate:0 -2px}
.scene .piece[data-held]>span{translate:0 1px;scale:.985;transition:none}
.scene .piece:focus{outline:none}
.scene .piece:focus-visible>span{outline:3px solid currentColor;outline-offset:5px;border-radius:9px}
.scene .words{position:absolute;margin:0;pointer-events:none;user-select:text;-webkit-user-select:text}
.scene .words a,.scene .words button,.scene .added a,.scene .added button{pointer-events:auto}
.scene .added{position:absolute;translate:-50% -50%;pointer-events:none}`;
let probe;
const heights = () => { // what a phone shows with its bars, and without them
  if (!probe) {
    probe = document.createElement('div');
    probe.style.cssText = 'position:absolute;visibility:hidden;width:0;left:0;top:0;height:100vh';
    probe.innerHTML = '<i style="position:absolute;height:100svh"></i><i style="position:absolute;height:100lvh"></i>';
    document.body.append(probe);
  }
  const [a, b] = [...probe.children].map((i) => i.offsetHeight);
  return [a || innerHeight, b || innerHeight];
};
const picture = (url, file, small = {}) => {
  const p = document.createElement('picture'), s = document.createElement('source'), i = new Image();
  if (!small[file] && !globalThis.NO_AVIF) { s.type = 'image/avif'; s.srcset = new URL(file + '.avif', url); p.append(s); }
  p.append(i); i.alt = ''; i.decoding = small[file] ? 'sync' : 'async'; i.draggable = false; i.src = small[file] || new URL(file + '.webp', url);
  return p;
};
const bit = ([w, rows], x, y) => { // is there something of the thing in this cell
  const r = rows[y]; if (r === undefined || x < 0 || x >= w) return false;
  const n = w - 1 - x, c = r[r.length - 1 - (n >> 2)];
  return c !== undefined && (parseInt(c, 16) >> (n & 3)) & 1;
};

export async function scene(el, folder, { night = () => dark.matches, hold = false } = {}) {
  if (!document.getElementById('scene-css')) document.head.append(Object.assign(document.createElement('style'), { id: 'scene-css', textContent: CSS }));
  const url = new URL(String(folder).replace(/\/?$/, '/'), document.baseURI);
  const data = await (await fetch(new URL('scene.json', url))).json();
  const now = {}, taps = {}, texts = {}, added = new Set(), copies = new Set();
  const small = {}, warm = new Set(); // the small pieces, which come together in one file; and all the others, fetched before anybody needs them
  let view = '', v, world, k = 1, flat = 1, left = 0, top = 0, parts = {}, near = '', held = '', clock = 0;
  el.classList.add('scene');
  if (hold) el.style.touchAction = 'none';

  const which = () => {
    const f = data.desk && innerWidth > innerHeight * 1.1 ? 'desk' : data.phone ? 'phone' : 'desk';
    return night() && data[f + '-night'] ? f + '-night' : f;
  };
  const shape = (name) => v.pieces[name] && now[name] && v.pieces[name].states[now[name].state];
  const put = (p, s, n, over) => {
    p.hidden = !s;
    if (!s) return;
    const [x, y, w, h] = s[0].at, [W, H] = v.size;
    Object.assign(p.style, { left: (x / W) * 100 + '%', top: (y / H) * 100 + '%', width: (w / W) * 100 + '%', height: (h / H) * 100 + '%', zIndex: n.over ?? over, opacity: n.clear ?? 1 });
    p.style.transform = n.at ? `translate(${(n.at[0] - x - w / 2) * k}px,${(n.at[1] - y - h / 2) * k}px) rotate(${n.turn || 0}deg) scale(${n.size ?? 1})` : '';
    const box = p.firstChild;
    if (box.dataset.state !== n.state) {
      box.dataset.state = n.state;
      box.replaceChildren(...s.map((one, i) => {
        const q = picture(url, one.file, small); q.hidden = i > 0;
        const [a, b, c, d] = one.at; // prints differ by a hair in size: each stands where it was drawn
        q.lastChild.style.cssText = `inset:auto;left:${((a - x) / w) * 100}%;top:${((b - y) / h) * 100}%;width:${(c / w) * 100}%;height:${(d / h) * 100}%`;
        return q;
      }));
    }
  };
  const paint = (name) => { if (parts[name]) put(parts[name], shape(name), now[name], v.pieces[name].over); }; // the piece as it is now
  const again_ = (c) => put(c.e, v.pieces[c.name]?.states[c.state], c, v.pieces[c.name]?.over);
  const write = (name) => {
    const w = data.words && data.words[name], t = texts[name], place = w && (w[view] || w[view.split('-')[0]]);
    world.querySelector(`.words[data-name="${name}"]`)?.remove();
    if (t == null || !place) return;
    const p = document.createElement('div');
    p.className = 'words'; p.dataset.name = name; p.append(t);
    const [x, y, wide] = place, size = place[3] || w.size || 17;
    Object.assign(p.style, { left: (x / v.size[0]) * 100 + '%', top: (y / v.size[1]) * 100 + '%', width: (wide / v.size[0]) * 100 + '%', zIndex: 50, textAlign: w.align || 'left', fontFamily: w.font ? `"${w.font}",system-ui` : '', fontWeight: w.weight || '', color: (view.endsWith('night') && w.night) || w.colour || '', lineHeight: w.lead || 1.25, fontSize: `max(15px,${size * k}px)` });
    world.append(p);
  };
  const fit = () => {
    const [W, H] = v.size, [a, b] = v.keep, [small, large] = heights(), wide = el.clientWidth;
    const page = H > W * (view.startsWith('desk') ? .8 : 2.4);
    k = Math.max(page ? Math.min(wide / W, 1.7) : wide / W, large / H);
    if (!page && (b - a) * k > small) k = Math.max(small / (b - a), large / H, wide / (W * 1.5));
    const cut = Math.max(0, H * k - large);
    const share = (cut * a) / Math.max(1, a + H - b);
    top = page ? 0 : Math.max(0, Math.min(cut, a * k, Math.max(share, b * k - small))); // what has to be seen stands between the bars
    const more = Math.max(0, b * k - top - Math.max(small, large - 90));
    left = (wide - W * k) / 2;
    flat = left > 0 && left < W * k * .04 ? wide / (W * k) : 1; // a strip of a few points, mirrored, shows as a seam in every line that runs out of the picture
    const wings = world.querySelectorAll(':scope>.wing');
    if (left < 1 || flat > 1) wings.forEach((w) => w.remove());
    else if (!wings.length) for (const side of [-1, 1]) { const w = picture(url, v.file); w.className = 'wing'; w.lastChild.style.left = `calc(${side * 100}% - ${side}px)`; world.prepend(w); }
    el.style.height = (page ? H * k : Math.min(H * k - top, large + more)) + 'px';
    Object.assign(world.style, { width: W * k + 'px', height: H * k + 'px', left: left + 'px', top: -top + 'px', transform: flat > 1 ? `scaleX(${flat})` : '' });
    world.style.setProperty('--k', k);
    Object.keys(v.pieces).forEach(paint); copies.forEach(again_); Object.keys(texts).forEach(write);
    added.forEach((one) => { one.e.style.left = one.x * k + 'px'; one.e.style.top = one.y * k + 'px'; });
  };
  const build = async () => {
    const before = view;
    view = which(); v = data[view];
    const old = world, w = document.createElement('div');
    w.className = 'world'; w.style.backgroundImage = `url(${v.tiny})`;
    const g = picture(url, v.file), mine = view; w.append(g); parts = {};
    await Promise.all((v.small || []).filter((f) => !small[' ' + f]).map(async (f) => { try { Object.assign(small, await (await fetch(new URL(f + '.json', url))).json(), { [' ' + f]: 1 }); } catch { /* without a net they are fetched the next time */ } }));
    if (mine !== view) return;
    for (const [name, p] of Object.entries(v.pieces)) {
      if (!now[name] || (now[name].state && !p.states[now[name].state])) now[name] = { state: p.first };
      if (before.split('-')[0] !== view.split('-')[0]) now[name].at = null;
      const b = document.createElement(taps[name] ? 'button' : 'div');
      b.className = 'piece'; b.dataset.name = name; b.append(document.createElement('span'));
      if (taps[name]) { b.type = 'button'; b.setAttribute('aria-label', p.says || name); } else b.setAttribute('aria-hidden', 'true');
      parts[name] = b; w.append(b);
    }
    if (before && before.split('-')[0] !== view.split('-')[0]) copies.clear(); // points of the phone mean nothing on the computer
    copies.forEach((c) => { delete c.e.firstChild.dataset.state; w.append(c.e); });
    world = w; el.append(w); fit();
    added.forEach((one) => w.append(one.e));
    if (!old) { document.documentElement.style.backgroundColor = v.top; } // the strip behind the phone's clock
    await g.lastChild.decode().catch(() => {});
    old?.remove();
    document.documentElement.style.backgroundColor = v.top;
    for (const p of Object.values(v.pieces)) for (const one of Object.values(p.states).flat()) if (!small[one.file] && !warm.has(one.file)) { warm.add(one.file); const q = picture(url, one.file); warm.add(q); q.lastChild.decode().catch(() => {}); } // a state that is shown for the first time must not blink
    if (before) el.dispatchEvent(new CustomEvent('view', { detail: view }));
  };

  const at = (e) => { const r = world.getBoundingClientRect(); return [(e.clientX - r.left) / (k * flat), (e.clientY - r.top) / k]; };
  const hit = (x, y, all = false) => { // what lies there; the topmost, or the nearest within 22 points
    let best = '', far = 22.5, high = -1;
    for (const name of Object.keys(v.pieces)) {
      const s = shape(name); if (!s || (!all && !taps[name])) continue;
      const n = now[name], [a, b, w, h] = s[0].at, m = s[0].mask, c = w / m[0], z = n.over ?? v.pieces[name].over;
      let px = x - (n.at ? n.at[0] : a + w / 2), py = y - (n.at ? n.at[1] : b + h / 2);
      const t = (-(n.turn || 0) * Math.PI) / 180, g = n.size ?? 1;
      [px, py] = [(px * Math.cos(t) - py * Math.sin(t)) / g + w / 2, (px * Math.sin(t) + py * Math.cos(t)) / g + h / 2];
      if (px < -23 || py < -23 || px > w + 23 || py > h + 23) continue;
      let d = 99;
      const X = Math.floor(px / c), Y = Math.floor(py / c), R = Math.ceil(23 / c);
      if (bit(m, X, Y)) d = 0;
      else for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) if (bit(m, X + i, Y + j)) d = Math.min(d, Math.hypot((X + i + .5) * c - px, (Y + j + .5) * c - py));
      if (d === 0 ? far > 0 || z >= high : d < far) { best = name; far = d; high = z; }
    }
    return best;
  };
  const mark = (name, kind, was) => { if (was && parts[was]) delete parts[was].dataset[kind]; if (name && parts[name]) parts[name].dataset[kind] = ''; return name; };
  const mine = (e) => !e.target.closest('.words a,.words button,.added a,.added button');
  el.addEventListener('pointerdown', (e) => { if (mine(e)) held = mark(hit(...at(e)), 'held', held); });
  for (const t of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(t, () => { held = mark('', 'held', held); if (t === 'pointerleave') near = mark('', 'near', near); });
  el.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; near = mark(mine(e) ? hit(...at(e)) : '', 'near', near); el.style.cursor = near ? 'pointer' : ''; });
  el.addEventListener('click', (e) => {
    const key = e.detail === 0 && e.target.closest('.piece'); // from the keyboard or a voice
    if (!key && !mine(e)) return;
    const name = key ? key.dataset.name : hit(...at(e));
    if (name && taps[name]) taps[name](e, name);
  });
  const again = () => { if (el.isConnected || !world) which() === view ? fit() : build(); };
  addEventListener('resize', again); dark.addEventListener('change', again);
  setInterval(() => { // living things: another print of the same, six times a second
    if (document.hidden || calm.matches || !el.isConnected) return;
    if (which() !== view) return void build();
    clock++;
    for (const name in parts) { const all = parts[name].firstChild.children; if (all.length > 1 && !parts[name].hidden) [...all].forEach((q, i) => { q.hidden = i !== clock % all.length; }); }
  }, 165);
  await build();

  const known = (name) => !!v.pieces[name] || void console.warn(`scene: the ${view} picture has no ${name}`);
  const s = {
    el, at, get view() { return view; }, get k() { return k; },
    hit: (x, y) => hit(x, y, true),
    on: (x, y) => { const r = world.getBoundingClientRect(); return [r.left + x * k * flat, r.top + y * k]; },
    middle: (name) => { if (!known(name)) return [0, 0]; const n = now[name], [x, y, w, h] = (shape(name) || Object.values(v.pieces[name].states)[0])[0].at; return n.at || [x + w / 2, y + h / 2]; },
    state: (name) => now[name] && now[name].state,
    set: (name, state) => { if (state && !v.pieces[name]?.states[state]) return console.warn(`scene: ${name} has no state ${state}`); (now[name] ||= {}).state = state; paint(name); },
    place: (name, x, y, { turn = 0, size = 1, over } = {}) => { if (!known(name)) return; Object.assign(now[name], x == null ? { at: null, turn: 0, size: 1, over: undefined } : { at: [x, y], turn, size, over }); paint(name); },
    tap: (name, f) => {
      if (f) taps[name] = f; else delete taps[name];
      const old = parts[name]; if (!old) return;
      const b = document.createElement(f ? 'button' : 'div');
      b.className = 'piece'; b.dataset.name = name; b.append(old.firstChild);
      if (f) { b.type = 'button'; b.setAttribute('aria-label', v.pieces[name].says || name); } else b.setAttribute('aria-hidden', 'true');
      old.replaceWith(b); parts[name] = b; paint(name);
    },
    words: (name, t) => { texts[name] = t; write(name); },
    copy: (name, state, x, y, how = {}) => {
      const e = document.createElement('div'), c = { ...how, name, state, at: [x, y], e };
      e.className = 'piece'; e.setAttribute('aria-hidden', 'true'); e.append(document.createElement('span'));
      const show = () => { if (Array.isArray(c.size)) c.size = c.size.join(); again_(c); };
      if (known(name)) { copies.add(c); world.append(e); show(); }
      return {
        set: (st, { x: a, y: b, ...more } = {}) => { if (!copies.has(c)) return; Object.assign(c, st && { state: st }, more); c.at = [a ?? c.at[0], b ?? c.at[1]]; show(); },
        gone: () => { copies.delete(c); e.remove(); },
      };
    },
    add: (e, x, y) => {
      const one = { e, x, y }; added.add(one); e.classList.add('added'); e.style.left = x * k + 'px'; e.style.top = y * k + 'px'; world.append(e);
      return () => { added.delete(one); e.remove(); };
    },
    stir: () => {
      if (calm.matches) return;
      Object.keys(taps).filter((n) => parts[n] && !parts[n].hidden).forEach((n, i) => parts[n].firstChild.animate([{ translate: '0 0' }, { translate: '0 -5px' }, { translate: '0 1px' }, { translate: '0 0' }], { duration: 420, delay: 140 * i, easing: 'ease-out' }));
    },
  };
  return s;
}

// Through a point of one world into the next: one comes closer until the other one is there; back the same way.
export async function travel(from, to, x, y, back = false) {
  const outer = back ? to : from, r = outer.el.getBoundingClientRect(), [px, py] = outer.on(x, y);
  const o = { duration: calm.matches ? 1 : 460, easing: 'cubic-bezier(.45,0,.2,1)', fill: 'both' };
  const point = `${px - r.left}px ${py - r.top}px`;
  from.el.style.transformOrigin = to.el.style.transformOrigin = point;
  to.el.hidden = false;
  const run = [from.el.animate(back ? [{ scale: 1, opacity: 1 }, { scale: .45, opacity: 0 }] : [{ scale: 1, opacity: 1 }, { scale: 2.6, opacity: 0 }], o),
    to.el.animate(back ? [{ scale: 2.6, opacity: 0 }, { scale: 1, opacity: 1 }] : [{ scale: .45, opacity: 0 }, { scale: 1, opacity: 1 }], o)];
  await Promise.all(run.map((a) => a.finished));
  from.el.hidden = true; run.forEach((a) => a.cancel());
  dispatchEvent(new Event('resize'));
}
