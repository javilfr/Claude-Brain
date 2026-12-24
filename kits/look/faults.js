/* eslint-disable */
// What proof.js runs inside the page: where to scroll, when it has settled, and the faults a machine can prove there.
// `inPage` is handed to the browser as text, so it uses nothing from outside itself. `measure` runs in a blank page of our own.
// A fault is reported only when it is sure; what is hidden, rotated, decorative (aria-hidden) or disabled is left to the eye.
function inPage() {
  if (window.__proof) return;
  const P = (window.__proof = {});
  const cs = (e) => getComputedStyle(e);
  const later = window.setTimeout;
  const wait = (ms) => new Promise((r) => later(r, ms));
  const shown = (e) => e.checkVisibility({ opacityProperty: true, visibilityProperty: true });
  const pen = () =>
    P.pen ||
    (P.pen = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', {
      willReadFrequently: true,
    }));
  const label = (e) => {
    const c = typeof e.className === 'string' ? e.className.trim().split(/\s+/).filter(Boolean).slice(0, 2) : [];
    return (e.tagName.toLowerCase() + (e.id ? `#${e.id}` : c.map((x) => `.${x}`).join(''))).slice(0, 48);
  };
  const quote = (t) => {
    const s = t.replace(/\s+/g, ' ').trim();
    return `“${s.length > 34 ? `${s.slice(0, 33)}…` : s}”`;
  };
  // Words that say "not finished yet". A dash alone stands for a value nobody has.
  const UNFINISHED = new RegExp(
    [
      '\\b(coming soon|under construction|work in progress|lorem ipsum|placeholder|tb[cd]|to be (confirmed|added|announced|determined|decided))\\b',
      '\\bnot (yet )?(recorded|known|added|confirmed|specified|built|written|noted)\\b|\\b(no|none|nothing)\\b[\\p{L} ]{0,24}\\byet\\b|\\bnothing (here|recorded)\\b',
      '\\bstill (empty|missing)\\b|\\badd (your|the) first\\b|\\bsample (data|text)\\b|\\bunknown\\b(?! (soldier|warrior))|^untitled\\b',
      '^(0|no) (entries|items|photos?|photographs?|pictures?|visits?|places?|records?|notes?|things?|pieces?)(?= *[^\\p{L} ]*$| (yet|here|recorded|added|so far)\\b)|^[-–—]$',
      '\\b(próximamente|aún no|todavía no|sin datos|desconocid[oa]|por confirmar)\\b',
    ].join('|'),
    'iu',
  );
  // A value that went wrong. NaN, Invalid Date and [object Object] always are. "undefined" is where it is the whole text,
  // begins it, or stands at a unit, a currency, a colon or another separator; inside a sentence ("the slope of this line
  // is undefined") it may be meant. "null" the same, but in German and Norwegian it is the number. Built when the page
  // is measured: before that it has no language yet.
  const wentWrong = () => {
    const NULL = /^(de|n[bno])\b/i.test(document.documentElement.lang) ? '' : 'null|';
    const GONE = `(?:undefined|NaN|${NULL}Invalid Date|\\[object \\w+\\])`;
    const all = `^[^\\p{L}\\d]*${GONE}[^\\p{L}\\d]*$`;
    const sure = [
      all,
      `(?<![\\p{L}\\d_.])${GONE} ?(?:[%°€$£¥]|(?:km|cm|mm|mi|ft|kg|lb|oz|ml|min|px|m|h|g)(?![\\p{L}\\d]))`,
      `(?:[$€£¥] ?|\\d|\\d ?[/×] ?)${GONE}(?![\\p{L}\\d_])|(?<![\\p{L}\\d_.])${GONE} ?[/×] ?\\d`,
      `[:·|,–—] ?${GONE} *(?:$|[·|,;)])|^${GONE} ?[·|,–—]`,
      '(?<![\\p{L}\\d_.])(?:NaN|Invalid Date)(?![\\p{L}\\d_])|\\[object \\w+\\]|^undefined(?![\\p{L}\\d_])',
    ].join('|');
    return { all: new RegExp(all, 'u'), sure: new RegExp(sure, 'u'), maybe: /(?<![\p{L}\d_.])undefined(?![\p{L}\d_])/u };
  };
  const view = () => {
    const v = window.visualViewport;
    return { w: v ? v.width : innerWidth, h: v ? v.height : innerHeight };
  };
  const colours = {};
  const rgba = (c) => {
    if (!colours[c]) {
      const p = pen();
      p.clearRect(0, 0, 1, 1);
      p.fillStyle = '#000';
      p.fillStyle = c;
      p.fillRect(0, 0, 1, 1);
      const d = p.getImageData(0, 0, 1, 1).data;
      colours[c] = [d[0], d[1], d[2], d[3] / 255];
    }
    return colours[c];
  };
  const sheet = (css) => {
    const s = new CSSStyleSheet();
    s.replaceSync(css);
    document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
    return () => {
      document.adoptedStyleSheets = document.adoptedStyleSheets.filter((x) => x !== s);
    };
  };

  // Canvases drawn on since the last question. A map draws in bursts while its data arrives; one that draws for 40 questions
  // without a pause is an animation, and nobody waits for the end of that.
  const drew = new Set();
  const moving = new WeakSet();
  let runs = new Map();
  for (const [kind, ways] of [
    ['CanvasRenderingContext2D', 'fill stroke fillRect clearRect strokeRect fillText strokeText drawImage putImageData'],
    ['WebGLRenderingContext', 'drawArrays drawElements'],
    ['WebGL2RenderingContext', 'drawArrays drawElements drawArraysInstanced drawElementsInstanced'],
    ['ImageBitmapRenderingContext', 'transferFromImageBitmap'],
    ['GPUCanvasContext', 'getCurrentTexture'],
  ])
    for (const way of window[kind] ? ways.split(' ') : []) {
      const real = window[kind].prototype[way];
      window[kind].prototype[way] = function (...a) {
        drew.add(this.canvas);
        return real.apply(this, a);
      };
    }
  P.drawn = () => {
    const v = view();
    const now = new Map();
    for (const c of drew) {
      if (!c.isConnected) continue;
      const r = c.getBoundingClientRect();
      if (r.width * r.height < 2000 || r.bottom < 0 || r.top > v.h || r.right < 0 || r.left > v.w) continue;
      now.set(c, (runs.get(c) || 0) + 1);
      if (now.get(c) > 40) moving.add(c);
    }
    drew.clear();
    runs = now;
    return [...now.keys()].some((c) => !moving.has(c));
  };

  // What the page has planned for the next 3 seconds, in ms from now: a map that draws its route 2.5 s after it came into view looks
  // finished until then. The same plan is waited for three times at most: a carousel makes a new one after each picture.
  const plans = new Map();
  const waited = new Map();
  const cancel = window.clearTimeout;
  window.setTimeout = (what, ms = 0, ...a) => {
    if (typeof what !== 'function' || !(ms > 300 && ms <= 3000)) return later(what, ms, ...a);
    const id = later(() => {
      plans.delete(id);
      what(...a);
    }, ms);
    plans.set(id, { due: performance.now() + ms, code: ms + String(what) });
    return id;
  };
  window.clearTimeout = (id) => {
    plans.delete(id);
    cancel(id);
  };
  P.planned = () => {
    const fresh = [...plans.values()].filter((p) => (waited.get(p.code) || 0) < 3);
    for (const code of new Set(fresh.map((p) => p.code))) waited.set(code, (waited.get(code) || 0) + 1);
    return Math.max(0, ...fresh.map((p) => p.due - performance.now()));
  };

  P.settle = async (cap) => {
    // a page may never go idle, so every wait has an end
    const v = view();
    const seen = [...document.images].filter((i) => {
      const r = i.getBoundingClientRect();
      return r.bottom > 0 && r.top < v.h && r.right > 0 && r.left < v.w && r.width > 0;
    });
    await Promise.race([
      Promise.all([
        document.fonts.ready,
        ...seen.map(
          (i) =>
            i.complete ||
            new Promise((r) => {
              i.addEventListener('load', r);
              i.addEventListener('error', r);
            }),
        ),
      ]),
      wait(cap),
    ]);
    const moving = document
      .getAnimations()
      .filter((a) => a.playState === 'running' && a.effect && a.effect.getComputedTiming().endTime < 3000);
    await Promise.race([Promise.all(moving.map((a) => a.finished.catch(() => 0))), wait(1500)]);
    await wait(80);
  };

  // What scrolls: the page itself, or the largest inner part that does.
  P.main = () => {
    const v = view();
    const root = document.scrollingElement || document.documentElement;
    let best = root;
    let far = root.scrollHeight - innerHeight;
    if (
      /hidden|clip/.test(cs(document.documentElement).overflowY) ||
      (cs(document.documentElement).overflowY === 'visible' && document.body && /hidden|clip/.test(cs(document.body).overflowY))
    )
      far = 0;
    for (const e of document.querySelectorAll('body *')) {
      const more = e.scrollHeight - e.clientHeight;
      if (more <= far + 4 || !/auto|scroll/.test(cs(e).overflowY)) continue;
      const r = e.getBoundingClientRect();
      const w = Math.min(r.right, v.w) - Math.max(r.left, 0);
      const h = Math.min(r.bottom, v.h) - Math.max(r.top, 0);
      if (w > 0 && h > 0 && w * h > 0.35 * v.w * v.h && shown(e)) {
        best = e;
        far = more;
      }
    }
    return { e: best, root: best === root, far: Math.max(0, far) };
  };
  // Bars that stay while the page scrolls cover part of every screen.
  const bars = () => {
    const v = view();
    let top = 0;
    let bottom = v.h;
    let low = null;
    for (const e of document.querySelectorAll('body *')) {
      if (!/fixed|sticky/.test(cs(e).position)) continue;
      const r = e.getBoundingClientRect();
      if (r.width < 0.6 * v.w || r.height > 0.35 * v.h || r.height < 8 || !shown(e)) continue;
      if (r.top > -2 && r.top < 24) top = Math.max(top, r.bottom);
      else if (r.bottom < v.h + 2 && r.bottom > v.h - 24 && r.top < bottom) {
        bottom = r.top;
        low = e;
      }
    }
    return { top, bottom, low };
  };
  P.go = (y) => {
    const m = P.main();
    const o = { top: y === 'end' ? m.far + 9 : y, behavior: 'instant' };
    if (m.root) window.scrollTo(o);
    else m.e.scrollTo(o);
  };
  P.where = () => {
    const m = P.main();
    const b = bars();
    const v = view();
    const r = m.root ? { top: 0, bottom: v.h } : m.e.getBoundingClientRect();
    const y = m.root ? window.scrollY : m.e.scrollTop;
    const h = Math.min(r.bottom, b.bottom) - Math.max(r.top, b.top);
    return { y, far: m.far, step: Math.max(h - 16, (r.bottom - r.top) / 2), end: y >= m.far - 2 };
  };
  P.look = () =>
    [...document.querySelectorAll('html,body,body *')]
      .slice(0, 1500)
      .map((e) => {
        const s = cs(e);
        return s.color + s.backgroundColor + s.backgroundImage.slice(0, 80) + s.fill;
      })
      .join('|');

  // What leads to another view: of each kind of link and button the first, then of each kind the last. Links come first: they open at every
  // size and change nothing. A button only on a page served from this machine, never one that sends, deletes or leaves.
  P.doors = () => {
    const LEAVES = /\b(log ?out|sign ?out|delete|remove|reset|send|submit|pay|buy|order|unsubscribe|print|share|download|salir|borrar|eliminar|enviar|pagar|comprar|imprimir|compartir|descargar)\b/i;
    const here = /^(127\.0\.0\.1|localhost|\[::1\]|)$/.test(location.hostname);
    const kinds = new Map();
    [...document.querySelectorAll('a, area, button, [role=button], [role=link], [role=tab], [onclick]')].forEach((e, i) => {
      const r = e.getBoundingClientRect();
      if (!shown(e) || r.width < 8 || r.height < 8) return;
      const text = (e.getAttribute('aria-label') || e.innerText || e.textContent || '').replace(/\s+/g, ' ').trim();
      const href = e.getAttribute('href') || e.getAttribute('xlink:href');
      let to = '';
      if (href) {
        const u = new URL(href, document.baseURI);
        if (u.protocol !== location.protocol || u.host !== location.host || u.href.replace(/#$/, '') === location.href.replace(/#$/, '')) return;
        if (e.hasAttribute('download') || (/\.\w{2,5}$/.test(u.pathname) && !/\.html?$/i.test(u.pathname)) || LEAVES.test(text)) return;
        to = u.href;
      } else if (!here || LEAVES.test(text) || e.disabled || e.closest('form')) return;
      let kind = to ? 'link' : 'button';
      for (let a = e, n = 0; a && a !== document.body && n < 4; a = a.parentElement, n += 1) kind += `>${a.tagName}.${typeof a.className === 'string' ? a.className.replace(/\S*\d\S*/g, '').trim() : ''}`;
      e.dataset.proofDoor = i;
      kinds.set(kind, [...(kinds.get(kind) || []), { kind, to, i, text: text.slice(0, 40) }]);
    });
    const all = [...kinds.values()];
    const row = [...all.map((k) => k[0]), ...all.filter((k) => k.length > 1).map((k) => k[k.length - 1])];
    return [...row.filter((d) => d.to), ...row.filter((d) => !d.to)];
  };
  // What a view is built of: two pages of one kind, two birds, are built alike.
  P.built = () => [...new Set([...document.querySelectorAll('body *')].filter(shown).slice(0, 3000).map(label))];

  // Boxes that hide what sticks out of them. An absolute element escapes the boxes that are not its own container.
  const clippers = (e) => {
    const out = [];
    let need = null;
    for (let a = e; a && a !== document.body && a !== document.documentElement; a = a.parentElement) {
      const s = cs(a);
      const holds = s.transform !== 'none' || s.filter !== 'none' || (need === 'absolute' && s.position !== 'static');
      if (need && !holds) continue;
      need = null;
      if (s.display !== 'inline' && (s.overflowX !== 'visible' || s.overflowY !== 'visible'))
        out.push({
          a,
          x: s.overflowX,
          y: s.overflowY,
          dots: s.textOverflow === 'ellipsis' || (s.webkitLineClamp && s.webkitLineClamp !== 'none'),
        });
      if (s.position === 'absolute' || s.position === 'fixed') need = s.position;
    }
    return out;
  };
  const turned = (e) => {
    if (cs(e).writingMode !== 'horizontal-tb') return true;
    if (e.ownerSVGElement) {
      const m = e.getScreenCTM();
      if (m && (Math.abs(m.b) > 0.01 || Math.abs(m.c) > 0.01)) return true;
    }
    for (let a = e; a; a = a.parentElement) {
      const t = cs(a).transform;
      if (t !== 'none') {
        const m = new DOMMatrix(t);
        if (Math.abs(m.b) > 0.01 || Math.abs(m.c) > 0.01 || !m.is2D) return true;
      }
    }
    return false;
  };
  const solid = (e) => {
    const s = cs(e);
    let o = 1;
    for (let a = e; a; a = a.parentElement) o *= +cs(a).opacity;
    return (
      o > 0.3 && (rgba(s.backgroundColor)[3] * o > 0.05 || s.backgroundImage !== 'none' || /^(IMG|VIDEO|IFRAME)$/.test(e.tagName))
    );
  };
  // Pictures with fewer pixels of their own than the screen has under them, and pictures pressed out of their proportions. The browser is asked
  // for the file it would take on that screen. One without fine edges (a shadow, a wash of colour) loses nothing and is not named, nor is a
  // texture that repeats.
  const files = new Map();
  const raw = (src) => {
    if (!files.has(src))
      files.set(
        src,
        (async () => {
          const i = new Image();
          i.src = src;
          await Promise.race([i.decode(), wait(4000).then(() => Promise.reject(new Error('late')))]);
          const [w, h] = [i.naturalWidth, i.naturalHeight];
          let fine = 1;
          try {
            const c = Object.assign(document.createElement('canvas'), { width: Math.min(w, 700), height: Math.min(h, 700) });
            const x = c.getContext('2d', { willReadFrequently: true });
            x.fillStyle = '#888';
            x.fillRect(0, 0, c.width, c.height);
            x.drawImage(i, (c.width - w) >> 1, (c.height - h) >> 1);
            const d = x.getImageData(0, 0, c.width, c.height).data;
            const l = (k) => (2 * d[k] + 5 * d[k + 1] + d[k + 2]) / 8;
            const row = 4 * c.width;
            let edges = 0;
            for (let k = row; k < d.length - row; k += 4)
              if (Math.max(Math.abs(2 * l(k) - l(k - 4) - l(k + 4)), Math.abs(2 * l(k) - l(k - row) - l(k + row))) > 24) edges += 1;
            fine = edges / (d.length / 4);
          } catch (e) {} // a picture from elsewhere cannot be read: taken as one with edges
          return { w, h, fine: fine > 0.004 };
        })().catch(() => null),
      );
    return files.get(src);
  };
  // What a screen with `need` pixels for each point takes out of a list of files.
  const chosen = (e, need) => {
    const near = e.parentElement && e.parentElement.tagName === 'PICTURE' ? [...e.parentElement.querySelectorAll('source')] : [];
    const set = [...near.filter((s) => (!s.media || matchMedia(s.media).matches) && (!s.type || s.type !== 'image/jxl')), e]
      .map((s) => s.getAttribute('srcset'))
      .find(Boolean);
    const list = (set || '')
      .split(/,\s+/)
      .map((c) => c.trim().split(/\s+/))
      .filter((c) => /^[\d.]+[wx]$/.test(c[1] || ''))
      .map(([u, d]) => ({ u, k: parseFloat(d) / (/w$/.test(d) ? e.naturalWidth || 1 : 1) }))
      .sort((a, b) => a.k - b.k);
    const c = list.find((x) => x.k >= need - 0.01) || list[list.length - 1];
    return c ? new URL(c.u, document.baseURI).href : e.currentSrc || e.src;
  };
  P.soft = async (need) => {
    const v = view();
    const found = [];
    const jobs = [];
    const inView = (e, r) => r.bottom > 0 && r.top < v.h && r.right > 0 && r.left < v.w && r.width >= 24 && shown(e);
    const look = async (e, src, how, w, h) => {
      if (/^data:image\/svg|\.svg([?#]|$)/i.test(src) || w < 24) return;
      const f = await raw(src);
      if (!f || !f.w || !f.fine) return;
      const name = /^data:|^blob:/.test(src) ? label(e) : decodeURIComponent(src.split(/[?#]/)[0].split('/').pop()).slice(-44);
      if (h < 2) return found.push({ name, flat: true });
      const [a, b] = [f.w / w, f.h / h];
      const k = how === 'contain' || how === 'scale-down' ? Math.max(a, b) : how === 'none' ? 1 : Math.min(a, b);
      if (k < 0.85 * need) found.push({ name, wide: Math.round(how === 'cover' || how === 'contain' ? f.w / k : w), have: f.w, k });
      if (how === 'fill' && Math.abs(Math.log(a / b)) > 0.05) found.push({ name, bent: `${(f.w / f.h).toFixed(2)} to 1, drawn at ${(w / h).toFixed(2)} to 1`, k: 0 });
    };
    // the box a picture is laid out in, as large as it stands on the screen, turned or not
    const box = (e) => {
      const r = e.getBoundingClientRect();
      if (e.ownerSVGElement || e.offsetWidth === undefined || !e.offsetWidth) return [r.width, r.height];
      const s = cs(e);
      const pad = (...x) => x.reduce((t, p) => t + (parseFloat(s[p]) || 0), 0);
      const z = turned(e) ? 1 : r.width / e.offsetWidth;
      return [
        z * (e.offsetWidth - pad('paddingLeft', 'paddingRight', 'borderLeftWidth', 'borderRightWidth')),
        z * (e.offsetHeight - pad('paddingTop', 'paddingBottom', 'borderTopWidth', 'borderBottomWidth')),
      ];
    };
    for (const e of document.querySelectorAll('img, svg image')) {
      const r = e.getBoundingClientRect();
      if (!inView(e, r)) continue;
      if (e.tagName === 'IMG') {
        if (e.complete && e.naturalWidth) jobs.push(look(e, chosen(e, need), cs(e).objectFit, ...box(e)));
      } else {
        const p = e.getAttribute('preserveAspectRatio') || '';
        if (e.href.baseVal && !turned(e)) jobs.push(look(e, new URL(e.href.baseVal, document.baseURI).href, /none/.test(p) ? 'fill' : /slice/.test(p) ? 'cover' : 'contain', r.width, r.height));
      }
    }
    const each = (s) => s.split(/,(?![^(]*\))/).map((x) => x.trim());
    for (const e of [document.body, ...document.querySelectorAll('body *')]) {
      const r = e.getBoundingClientRect();
      if (e.ownerSVGElement || r.bottom <= 0 || r.top >= v.h) continue;
      for (const at of ['', '::before', '::after']) {
        const s = getComputedStyle(e, at || null);
        if (!/url\(/.test(s.backgroundImage) || (at && s.content === 'none')) continue;
        const [w, h] = at ? [parseFloat(s.width), parseFloat(s.height)] : [r.width, r.height];
        if (!(w >= 24 && h >= 24) || !inView(e, at ? { ...r.toJSON(), width: Math.max(r.width, w) } : r)) continue;
        const [sizes, repeats] = [each(s.backgroundSize), each(s.backgroundRepeat)];
        each(s.backgroundImage).forEach((layer, i) => {
          const m = /^url\("?(.*?)"?\)$/.exec(layer);
          const how = sizes[i % sizes.length];
          if (!m || (!/^(cover|contain)$/.test(how) && repeats[i % repeats.length] !== 'no-repeat')) return;
          jobs.push(
            (async () => {
              if (/^(cover|contain)$/.test(how)) return look(e, m[1], how, w, h);
              const f = await raw(m[1]);
              if (!f || !f.w) return;
              const part = (x, whole) => (/%$/.test(x) ? (parseFloat(x) * whole) / 100 : /px$/.test(x) ? parseFloat(x) : 0);
              const [x, y = 'auto'] = how.split(/\s+/);
              let [dw, dh] = [part(x, w), part(y, h)];
              const free = !dw || !dh;
              if (!dw && !dh) [dw, dh] = [f.w, f.h];
              dw = dw || (dh * f.w) / f.h;
              dh = dh || (dw * f.h) / f.w;
              return look(e, m[1], free ? 'cover' : 'fill', dw, dh);
            })(),
          );
        });
      }
    }
    for (const c of document.querySelectorAll('canvas')) {
      const r = c.getBoundingClientRect();
      const k = c.width / (turned(c) ? c.offsetWidth : r.width);
      if (inView(c, r) && k < 0.6 * Math.min(devicePixelRatio, need)) found.push({ name: label(c), wide: Math.round(r.width), have: c.width, k });
    }
    await Promise.all(jobs);
    return found;
  };

  // What is drawn small on this screen: icons, thumbnails, stamps. Each with the share of it that is seen: at the edge of one screen it is
  // cut, and on the next one it may be whole. A <picture> is its img; what holds a word of the page says something by that word.
  P.small = () => {
    const v = view();
    const taken = new Set();
    const out = [];
    let words = null;
    const undo = sheet('*{pointer-events:auto!important}');
    try {
      for (const e of document.querySelectorAll('body *')) {
        if (e.ownerSVGElement) continue;
        const r = e.getBoundingClientRect();
        const long = Math.max(r.width, r.height);
        if (long < 14 || long > 72 || Math.min(r.width, r.height) < 2 || r.bottom <= 0 || r.top >= v.h || r.right <= 0 || r.left >= v.w || !shown(e)) continue;
        const s = cs(e);
        const back = /url\(/.test(s.backgroundImage);
        if (!back && !/^(img|svg|canvas)$/i.test(e.tagName)) continue;
        if (e.tagName === 'IMG' && !(e.complete && e.naturalWidth)) continue;
        let inside = false;
        for (let a = e.parentElement; a && !inside; a = a.parentElement) inside = taken.has(a);
        if (inside || (back && e.childNodes.length && (words = words || texts()).some((t) => e.contains(t.e)))) continue;
        const b = { l: Math.max(0, r.left), t: Math.max(0, r.top), r: Math.min(v.w, r.right), b: Math.min(v.h, r.bottom) };
        for (const c of clippers(e.parentElement)) {
          const q = c.a.getBoundingClientRect();
          if (c.x !== 'visible') [b.l, b.r] = [Math.max(b.l, q.left), Math.min(b.r, q.right)];
          if (c.y !== 'visible') [b.t, b.b] = [Math.max(b.t, q.top), Math.min(b.b, q.bottom)];
        }
        const part = (Math.max(0, b.r - b.l) * Math.max(0, b.b - b.t)) / (r.width * r.height);
        if (part < 0.5 || covered(e, (b.l + b.r) / 2, (b.t + b.b) / 2) !== false) continue;
        taken.add(e);
        let source = e.innerHTML;
        if (e.tagName === 'IMG') source = e.currentSrc || e.src;
        else if (back) source = s.backgroundImage + s.backgroundPosition;
        else if (e.tagName === 'CANVAS') source = `${location.href} ${[...document.querySelectorAll('canvas')].indexOf(e)}`;
        out.push({ key: `${Math.round(r.width)} ${Math.round(r.height)} ${source}`, b, part });
      }
      return out;
    } finally {
      undo();
    }
  };

  // Is something else painted over element e at this point? null when the point cannot be asked.
  const covered = (e, x, y) => {
    const s = document.elementsFromPoint(x, y);
    if (!s.length) return null;
    for (const t of s) {
      if (t === e || t.contains(e) || e.contains(t)) return false;
      if (solid(t)) return true;
    }
    return false;
  };

  // A bar that stays while the page moves: a word on its way under it is met by nothing.
  const barAt = (e, x, y) => {
    for (const t of document.elementsFromPoint(x, y)) {
      if (t === e || t.contains(e) || e.contains(t)) return false;
      for (let a = t; a && !a.contains(e); a = a.parentElement) if (/fixed|sticky/.test(cs(a).position)) return true;
    }
    return false;
  };

  // Text partly under something that merely stands beside it in the page. Menus, bars and dialogs lie over text on purpose.
  const under = (e, l) => {
    for (const y of [0.15, 0.5, 0.85])
      for (const x of [0.1, 0.5, 0.9])
        for (const t of document.elementsFromPoint(l.l + (l.r - l.l) * x, l.t + (l.b - l.t) * y)) {
          if (t === e || t.contains(e) || e.contains(t)) break;
          let floats = false;
          for (let a = t; a && !a.contains(e); a = a.parentElement)
            floats = floats || /absolute|fixed|sticky/.test(cs(a).position);
          if (floats) break;
          if (rgba(cs(t).backgroundColor)[3] > 0.5 && shown(t)) return t;
        }
    return null;
  };

  // Kept for screen readers only by a clip of nothing. A table needs it: it ignores a width of 1 px. "inset(50% 0 0)" shows a half and is none.
  const clipped = (e) => {
    for (let a = e; a; a = a.parentElement) {
      const s = cs(a);
      if (/^inset\((50|100)%\)/.test(s.clipPath)) return true;
      if (/^rect\([01]px,? [01]px,? [01]px,? [01]px\)/.test(s.clip) && /absolute|fixed/.test(s.position)) return true;
    }
    return false;
  };

  // A large first letter made by ::first-letter: where it ends in its text, and its style. It has no element of its own.
  const initial = (n, e) => {
    const m = /^\s*\p{P}*[\p{L}\p{N}]\p{M}*\p{P}*/u.exec(n.data);
    for (let a = e; m && a; a = a.parentElement) {
      const f = getComputedStyle(a, '::first-letter');
      if (f.fontSize === cs(a).fontSize && (f.initialLetter || 'normal') === 'normal') continue;
      const w = document.createTreeWalker(a, NodeFilter.SHOW_TEXT);
      let t = w.nextNode();
      while (t && !t.data.trim()) t = w.nextNode();
      return t === n && [m[0].length, f];
    }
    return null;
  };
  // Do two lines touch where their boxes lie over each other? Asked where one is a single large letter: the box of a T or a Q is mostly
  // empty, and a line may well stand in it. Both are drawn once more, letter by letter where the page has them, and share a dot or not.
  const lone = (t) => t.part && /^(\p{P}*[\p{L}\p{N}]\p{M}*\p{P}*|\p{P})$/u.test(t.part.n.data.slice(t.part.from, t.part.to).trim());
  const touch = (a, b, x0, y0, x1, y1) => {
    const [w, h] = [Math.ceil(2 * (x1 - x0)), Math.ceil(2 * (y1 - y0))];
    const p = Object.assign(document.createElement('canvas'), { width: w, height: h }).getContext('2d', { willReadFrequently: true });
    const g = document.createRange();
    const [one, two] = [a, b].map(({ of: t, base }) => {
      p.setTransform(1, 0, 0, 1, 0, 0);
      p.clearRect(0, 0, w, h);
      p.setTransform(2, 0, 0, 2, -2 * x0, -2 * y0);
      p.font = `${t.s.fontStyle} ${t.s.fontWeight} ${t.z}px ${t.s.fontFamily}`;
      let i = t.part.from;
      for (const c of t.part.n.data.slice(i, t.part.to)) {
        g.setStart(t.part.n, i);
        g.setEnd(t.part.n, (i += c.length));
        const r = [...g.getClientRects()].pop();
        if (!r || !c.trim() || base < r.top || base > r.bottom || r.right < x0 - t.z || r.left > x1 + t.z) continue; // on another line, or far from here
        p.fillText(t.s.textTransform === 'uppercase' ? c.toUpperCase() : c, r.left, base);
      }
      return p.getImageData(0, 0, w, h).data;
    });
    let n = 0;
    for (let i = 3; i < one.length; i += 4) n += one[i] > 100 && two[i] > 100;
    return n > 3;
  };

  // Every visible piece of text on this screen, with the box of its ink rather than of its line.
  const texts = () => {
    const v = view();
    const found = [];
    const p = pen();
    const inkOf = (s, t) => {
      p.font = `${s.fontStyle} ${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;
      return p.measureText(s.textTransform === 'uppercase' ? t.toUpperCase() : t);
    };
    const add = (e, text, rects, s, field, part) => {
      if (/icon|symbols|awesome/i.test(s.fontFamily)) return; // the "text" of an icon font is a drawing
      if (clipped(e)) return;
      const m = inkOf(s, part ? part.n.data.slice(part.from, part.to).trim() : text);
      const full = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent;
      const z = parseFloat(s.fontSize);
      const skew = turned(e);
      let cut = null;
      let dots = false;
      const lines = [];
      let scale = 1;
      const clip = clippers(e).map((c) => {
        const r = c.a.getBoundingClientRect();
        return {
          ...c,
          l: r.left + c.a.clientLeft,
          t: r.top + c.a.clientTop,
          r: r.right - c.a.clientLeft,
          b: r.bottom - c.a.clientTop,
        };
      });
      if (clip.some((c) => c.r - c.l < 3 || c.b - c.t < 3)) return; // kept for screen readers only
      for (const r of rects) {
        if (r.width < 1 || r.height < 1) continue;
        const k = !skew && full ? r.height / full : 1;
        if (Math.abs(k - 1) > 0.08) scale = k;
        const b =
          field || skew
            ? { l: r.left, t: r.top, r: r.right, b: r.bottom }
            : {
                l: r.left,
                r: r.right,
                t: r.top + (m.fontBoundingBoxAscent - m.actualBoundingBoxAscent) * k,
                b: r.bottom - (m.fontBoundingBoxDescent - m.actualBoundingBoxDescent) * k,
                base: r.top + m.fontBoundingBoxAscent * k,
              };
        let side = null;
        for (const c of clip) {
          const over = [
            ['left', c.l - b.l, c.x],
            ['right', b.r - c.r, c.x],
            ['top', c.t - b.t, c.y],
            ['bottom', b.b - c.b, c.y],
          ].filter((o) => o[1] > 2 && /hidden|clip/.test(o[2]));
          b.l = Math.max(b.l, c.l);
          b.r = Math.min(b.r, c.r);
          b.t = Math.max(b.t, c.t);
          b.b = Math.min(b.b, c.b);
          if (b.r - b.l < 2 || b.b - b.t < 2) {
            side = null;
            break;
          }
          if (over.length && c.dots) dots = true;
          else if (over.length && !side) side = `${over[0][0]} side cut by ${label(c.a)}`;
        }
        if (b.r - b.l < 2 || b.b - b.t < 2 || b.b < 1 || b.t > v.h - 1 || b.r < 1 || b.l > v.w - 1) continue;
        if (!side && b.r > v.w + 2 && !P.sideways()) side = 'right side cut by the edge of the screen';
        else if (!side && b.l < -2) side = 'left side cut by the edge of the screen';
        if (side && !skew) cut = cut || side;
        lines.push({ l: Math.max(0, b.l), t: Math.max(0, b.t), r: Math.min(v.w, b.r), b: Math.min(v.h, b.b), base: b.base });
      }
      if (!lines.length) return;
      let o = 1;
      for (let a = e; a; a = a.parentElement) o *= +cs(a).opacity;
      const ink = e.ownerSVGElement ? s.fill : s.webkitTextFillColor || s.color;
      const c = /^url|none/.test(ink) ? null : rgba(ink);
      found.push({
        e,
        text,
        lines,
        cut,
        dots,
        skew,
        s,
        part,
        z: z * scale,
        bold: +s.fontWeight >= 700,
        colour: c && c[3] ? [c[0], c[1], c[2], c[3] * o] : null,
        family: s.fontFamily,
        quiet: !!e.closest('[aria-hidden=true]'),
        off: !!e.closest(':disabled,[aria-disabled=true],[inert]'),
      });
    };
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      const e = n.parentElement;
      if (!n.data.trim() || !e || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TITLE|DESC|OPTION|TEXTAREA)$/i.test(e.tagName)) continue;
      const g = document.createRange();
      g.selectNodeContents(n);
      const rects = [...g.getClientRects()];
      if (!rects.some((r) => r.bottom > -9 && r.top < v.h + 9) || !shown(e)) continue; // a list of thousands is mostly off the screen
      const s = cs(e);
      const to = n.data.length;
      const big = rects[0].height > 1.6 * parseFloat(s.fontSize) && initial(n, e);
      if (big) {
        // measured by itself: at its size, the ink of the whole paragraph would reach far into the lines beside it
        const [cut, look] = big;
        g.setEnd(n, cut);
        add(e, n.data.slice(0, cut).trim(), [...g.getClientRects()], look, false, { n, from: 0, to: cut });
        if (!n.data.slice(cut).trim()) continue;
        g.setEnd(n, to);
        g.setStart(n, cut);
        add(e, n.data.trim(), [...g.getClientRects()], s, false, { n, from: cut, to });
      } else add(e, n.data.trim(), rects, s, false, { n, from: 0, to });
    }
    for (const e of document.querySelectorAll('input,textarea,select')) {
      const hint = !e.value;
      const t = e.tagName === 'SELECT' ? (e.selectedOptions[0] || {}).text : e.value || e.placeholder;
      if (!t || !shown(e) || /^(checkbox|radio|range|color|file|hidden|image)$/.test(e.type)) continue;
      const s = cs(e);
      const r = e.getBoundingClientRect();
      const l = r.left + parseFloat(s.paddingLeft) + e.clientLeft;
      const right = r.right - parseFloat(s.paddingRight) - e.clientLeft;
      const wide = inkOf(s, t).width;
      const before = found.length;
      const mid = (r.top + r.bottom) / 2;
      const half = Math.min(r.height / 2, parseFloat(s.fontSize) * 0.6);
      add(
        e,
        t,
        [
          {
            left: l,
            right: Math.min(right, l + wide),
            top: mid - half,
            bottom: mid + half,
            width: Math.min(right - l, wide),
            height: half * 2,
          },
        ],
        hint && e.placeholder && e.tagName !== 'SELECT' ? { ...plain(s), webkitTextFillColor: cs(e, '::placeholder').color } : s,
        true,
      );
      if (
        found.length > before &&
        e.tagName !== 'TEXTAREA' &&
        wide > right - l + 3 &&
        (hint || e.tagName === 'SELECT' || e.readOnly)
      )
        found[before].cut = 'does not fit its field';
    }
    return found;
  };
  const plain = (s) => ({
    fontStyle: s.fontStyle,
    fontWeight: s.fontWeight,
    fontSize: s.fontSize,
    fontFamily: s.fontFamily,
    textTransform: s.textTransform,
  });

  P.sideways = () => {
    const h = cs(document.documentElement).overflowX;
    const b = document.body ? cs(document.body).overflowX : 'visible';
    const locked = /hidden|clip/.test(h) || (h === 'visible' && /hidden|clip/.test(b));
    return locked ? 0 : Math.max(0, document.documentElement.scrollWidth - P.width);
  };
  const wider = () => {
    // the outermost element that sticks out though its parent does not, then down while a child is what makes it wide
    const out = [];
    const X = window.scrollX;
    const past = (e) => e.getBoundingClientRect().right + X > P.width + 1;
    for (const e of document.querySelectorAll('body *')) {
      if (
        !past(e) ||
        (e.parentElement !== document.body && past(e.parentElement)) ||
        !shown(e) ||
        cs(e).position === 'fixed' ||
        clippers(e.parentElement).some((c) => c.x !== 'visible')
      )
        continue;
      let d = e;
      for (let c = d; c;) {
        c = [...d.children].find((k) => {
          if (!past(k) || !k.style) return false;
          const old = k.style.cssText;
          k.style.setProperty('display', 'none', 'important');
          const freed = !past(d);
          k.style.cssText = old;
          return freed;
        });
        if (c) d = c;
      }
      const r = d.getBoundingClientRect();
      out.push(`${label(d)} is ${Math.round(r.width)} px wide and ends at ${Math.round(r.right + X)} of ${P.width}`);
      if (out.length === 2) break;
    }
    return out;
  };

  const taps = () => {
    const v = view();
    const out = [];
    const list = new Set(
      document.querySelectorAll(
        'button,a[href],input:not([type=hidden]),select,textarea,summary,[role=button],[role=tab],[role=switch],[role=checkbox],[role=radio],[role=link],[onclick]',
      ),
    );
    for (const e of document.querySelectorAll('body *')) {
      const r = e.getBoundingClientRect();
      if (r.bottom > 0 && r.top < v.h && cs(e).cursor === 'pointer' && cs(e.parentElement).cursor !== 'pointer') list.add(e);
    }
    const inside = (e) => {
      for (let a = e.parentElement; a; a = a.parentElement) if (list.has(a) && !a.matches('body,main,section')) return true;
      return false;
    };
    for (const e of list) {
      const own = e.getBoundingClientRect();
      if (own.bottom < 0 || own.top > v.h) continue;
      const tight = (b) => Math.min(b.width, b.height);
      const r = [e, ...(e.labels || [])].map((x) => x.getBoundingClientRect()).sort((a, b) => tight(b) - tight(a))[0]; // its label answers a tap too
      if (r.width < 2 || r.height < 2 || r.left < 0 || r.top < 0 || r.right > v.w || r.bottom > v.h) continue;
      if (!shown(e) || e.matches(':disabled') || inside(e)) continue;
      const s = cs(e);
      if (
        s.display === 'inline' &&
        e.parentElement.textContent.trim().length > e.textContent.trim().length + 2 &&
        e.tagName === 'A'
      )
        continue; // a link inside a sentence
      if (r.width >= 40 && r.height >= 40) continue;
      if (
        clippers(e.parentElement).some((c) => {
          const b = c.a.getBoundingClientRect();
          return b.left > r.left + 1 || b.right < r.right - 1 || b.top > r.top + 1 || b.bottom < r.bottom - 1;
        })
      )
        continue;
      const x = (r.left + r.right) / 2;
      const y = (r.top + r.bottom) / 2;
      const answers = (t) =>
        t &&
        (e.contains(t) ||
          (t.closest('label') && (t.closest('label').control === e || t.closest('label').contains(e))) ||
          (e.tagName === 'LABEL' && t === e.control));
      if (!answers(document.elementFromPoint(x, y))) continue; // covered now
      const reach = (dx, dy) => {
        let n = 0;
        while (n < 22 && answers(document.elementFromPoint(x + dx * (n + 1), y + dy * (n + 1)))) n += 1;
        return n;
      };
      const w = Math.max(r.width, reach(-1, 0) + reach(1, 0) + 1);
      const h = Math.max(r.height, reach(0, -1) + reach(0, 1) + 1); // the area that answers, padding of a ::after included
      if (Math.min(w, h) < 39.5)
        out.push({
          kind: 'tap',
          who: label(e),
          what: `${quote(e.innerText || e.getAttribute('aria-label') || e.value || e.title || '')} ${label(e)}: ${Math.round(w)} x ${Math.round(h)} px`,
          x: r.left,
          y: r.top,
        });
    }
    return out;
  };

  // A dialog taller than the phone that nothing scrolls: he sees the form and never reaches its button.
  // Only modal ones, and none that is pushed down: a sheet that hangs below the screen is pulled up by hand.
  const lost = () => {
    const v = view();
    const out = [];
    for (const d of document.querySelectorAll('dialog, [aria-modal=true]')) {
      const t = cs(d).transform;
      if (!shown(d) || (d.tagName === 'DIALOG' && !d.matches(':modal, [aria-modal=true]')) || (t !== 'none' && new DOMMatrix(t).f > 2)) continue;
      const reached = (e) => {
        for (let a = e; a && a !== document.documentElement; a = a.parentElement) {
          if (a !== e && /auto|scroll/.test(cs(a).overflowY) && a.scrollHeight > a.clientHeight + 1) return true;
          if (cs(a).position === 'fixed') return false;
        }
        const m = P.main();
        return m.root && m.far > 0;
      };
      const past = [...d.querySelectorAll('button,a[href],input,select,textarea,[role=button],p,h1,h2,h3,li,label')].filter((e) => {
        const r = e.getBoundingClientRect();
        return r.width > 2 && r.height > 2 && (r.bottom > v.h + 4 || r.top < -4) && shown(e) && !reached(e);
      });
      const e = past.filter((x) => x.matches('button,a,input,select,textarea,[role=button]')).pop() || past.pop();
      if (!e) continue;
      const r = e.getBoundingClientRect();
      const name = quote(e.innerText || e.getAttribute('aria-label') || e.value || e.placeholder || '');
      out.push([e, `${name} ${label(e)} in ${label(d)} ${r.bottom > v.h ? `ends ${Math.round(r.bottom - v.h)} px below` : `starts ${Math.round(-r.top)} px above`} the screen, and the dialog does not scroll`, { l: Math.max(0, r.left), t: Math.min(Math.max(0, r.top), v.h) }]);
    }
    return out;
  };

  // The box a text flows in: what stands in one sentence may stand close.
  const flow = (e) => {
    let a = e;
    while (a.parentElement && !a.ownerSVGElement && cs(a).display === 'inline') a = a.parentElement;
    return a;
  };
  // Where the line under a word ends, when somebody gave it a weight or a distance of its own: the browser keeps its own line clear.
  const underline = (t, l) => {
    if (l.base === undefined) return 0;
    for (let a = t.e; a; a = a.parentElement) {
      const s = cs(a);
      if (/underline/.test(s.textDecorationLine)) {
        const far = parseFloat(s.textUnderlineOffset);
        const thick = parseFloat(s.textDecorationThickness);
        return far || thick ? l.base + (far || t.z * 0.08) + (thick || t.z * 0.06) : 0;
      }
      if (!/inline|contents/.test(s.display)) return 0;
    }
    return 0;
  };

  // What begins nearer to the edge of a phone than the page's other lines: all three readers of one site named the same row, 5 px from the edge
  // where everything else begins at 16. A drawing's own words, a strip that slides sideways and what begins at the very edge are left alone.
  const outOfLine = (L) => {
    const slides = (e) => {
      for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) if (/auto|scroll/.test(cs(a).overflowX) && a.scrollWidth > a.clientWidth + 2) return true;
      return false;
    };
    const first = (l) => !L.some((o) => o !== l && o.l < l.l - 1 && Math.min(o.b, l.b) - Math.max(o.t, l.t) > 0.5 * (l.b - l.t));
    const rows = L.filter((l) => !l.of.quiet && !l.of.e.ownerSVGElement && first(l));
    const at = (x) => rows.filter((l) => Math.abs(l.l - x) <= 1.5);
    const most = rows.map((l) => at(l.l)).sort((a, b) => b.length - a.length)[0] || [];
    const from = most.length ? most[0].l : 0;
    if (most.length < 4 || from < 10 || from > 40) return null;
    const out = rows.find((l) => l.l > 1.5 && l.l < 0.5 * from && !slides(l.of.e));
    return out && [out, Math.round(out.l), Math.round(from)];
  };

  // The faults of what is on the screen now, and the boxes whose contrast is measured on the pictures.
  P.scan = (last, phone) => {
    const v = view();
    const faults = [];
    const say = (kind, e, what, b) => faults.push({ kind, who: label(e), what, x: b.l, y: b.t, b: b.r && b });
    const both = (a, b) => ({ l: Math.min(a.l, b.l), t: Math.min(a.t, b.t), r: Math.max(a.r, b.r), b: Math.max(a.b, b.b) });
    if (phone) faults.push(...taps());
    for (const [e, what, b] of lost()) say('cut', e, what, b);
    const undo = sheet('*{pointer-events:auto!important}');
    const T = texts();
    const L = [];
    try {
      const bar = last ? bars() : {};
      for (const t of T) {
        const b = t.lines[0];
        const q = quote(t.text);
        if (t.cut && covered(t.e, (b.l + b.r) / 2, (b.t + b.b) / 2) !== true) say('cut', t.e, `${q} ${t.cut}`, b);
        const hid = !t.skew && !t.quiet && t.lines.map((l) => [l, under(t.e, l)]).find((x) => x[1]);
        if (hid) say('cut', t.e, `${q} is partly under ${label(hid[1])}`, hid[0]);
        if (t.z < 10.9 && !t.quiet) say('small', t.e, `${q} is ${+t.z.toFixed(1)} px`, b);
        if (bar.low && solid(bar.low) && !bar.low.contains(t.e)) {
          const u = t.lines.find((l) => l.b - bar.bottom > 3 && l.t < v.h - 2);
          let fixed = false;
          for (let a = t.e; a; a = a.parentElement) fixed = fixed || cs(a).position === 'fixed';
          if (u && !fixed && covered(t.e, (u.l + u.r) / 2, Math.min(u.b, v.h) - 1))
            say('cut', t.e, `${q} stays under ${label(bar.low)} with the page scrolled to its end`, u);
        }
        if (!t.skew) for (const l of t.lines) L.push({ ...l, of: t });
      }
      const row = phone && outOfLine(L);
      if (row) say('line', row[0].of.e, `${quote(row[0].of.text)} begins ${row[1]} px from the edge, the other lines at ${row[2]}`, row[0]);
      for (let i = 0; i < Math.min(L.length, 700); i += 1)
        for (let j = i + 1; j < Math.min(L.length, 700); j += 1) {
          const a = L[i];
          const b = L[j];
          if (a.of === b.of || a.of.text === b.of.text) continue;
          const x0 = Math.max(a.l, b.l);
          const x1 = Math.min(a.r, b.r);
          const y0 = Math.max(a.t, b.t);
          const y1 = Math.min(a.b, b.b);
          const seen = () => [a, b].every((k) => covered(k.of.e, (k.l + k.r) / 2, (k.t + k.b) / 2) === false);
          // Side by side: readers named each pair closer than a third of the letters' size, and none from 0.6 of it on. A number and its unit belong together.
          const [one, two] = a.l < b.l ? [a, b] : [b, a];
          const gap = two.l - one.r;
          if (gap > 0 && gap < 0.45 * Math.min(a.of.z, b.of.z) && y1 - y0 > 0.5 * Math.min(a.b - a.t, b.b - b.t)) {
            const unit = /\d$/.test(one.of.text) && /^[^\d\s]{1,6}$/.test(two.of.text);
            if (!unit && one.of.text.length > 1 && two.of.text.length > 1 && flow(one.of.e) !== flow(two.of.e) && seen())
              say('close', one.of.e, `${quote(one.of.text)} and ${quote(two.of.text)} stand ${Math.max(1, Math.round(gap))} px apart`, both(one, two));
          }
          if (x1 - x0 >= 3)
            for (const [up, low] of [
              [a, b],
              [b, a],
            ]) {
              const y = underline(up.of, up);
              if (y && low.t > up.base && low.t - y < 2.5 && seen())
                say('close', up.of.e, `the line under ${quote(up.of.text)} touches ${quote(low.of.text)}`, both(up, low));
            }
          if (x1 - x0 < 3 || y1 - y0 < 0.25 * Math.min(a.b - a.t, b.b - b.t)) continue;
          const x = (x0 + x1) / 2;
          const y = (y0 + y1) / 2;
          if (covered(a.of.e, x, y) !== false || covered(b.of.e, x, y) !== false) continue;
          const [big, less] = a.of.z > b.of.z ? [a.of, b.of] : [b.of, a.of];
          if (big.z > 1.6 * less.z && lone(big) && less.part && !touch(a, b, x0, y0, x1, y1)) continue;
          say('overlap', a.of.e, `${quote(a.of.text)} and ${quote(b.of.text)}`, both(a, b));
        }
      for (const e of document.images)
        if (e.getAttribute('src') && shown(e)) {
          const r = e.getBoundingClientRect();
          if (r.bottom > 0 && r.top < v.h && !(e.complete && e.naturalWidth))
            say('image', e, `${e.complete ? 'did not load' : 'still loading'}: ${(e.currentSrc || e.src).slice(0, 120)}`, {
              l: r.left,
              t: r.top,
            });
        }
      const boxes = T.filter((t) => !t.quiet && !t.off).map((t) => {
        const b = t.lines[0];
        const x = (b.l + b.r) / 2;
        const y = (b.t + b.b) / 2;
        let veil = false;
        for (const u of document.elementsFromPoint(x, y)) {
          if (u === t.e || u.contains(t.e) || t.e.contains(u)) break;
          const r = u.getBoundingClientRect();
          if (solid(u) && r.width * r.height > 0.9 * v.w * v.h) veil = true;
        }
        return {
          b,
          lines: t.lines.slice(0, 8),
          colour: t.colour,
          skew: t.skew,
          need: t.z >= 24 || (t.z >= 18.6 && t.bold) ? 3 : 4.5,
          text: quote(t.text),
          hidden: veil || covered(t.e, x, y) !== false,
          half: t.lines.some((l) => [l.t - 4, l.t + 1, l.b - 1, l.b + 4].some((at) => barAt(t.e, (l.l + l.r) / 2, at))),
          own: [...(t.e.closest('label') || t.e.parentElement || t.e).querySelectorAll('input,select,progress,meter')].slice(0, 6).map((i) => i.getBoundingClientRect()).map((q) => [q.left - 1, q.right + 1, q.top - 1, q.bottom + 1]), // the box to tick beside its words is no drawing
        };
      });
      const art = [...document.querySelectorAll('canvas')].some((c) => {
        const r = c.getBoundingClientRect();
        return r.width * r.height > 0.5 * v.w * v.h;
      });
      return { faults, boxes, art, k: v.w, dots: T.filter((t) => t.dots).length };
    } finally {
      undo();
    }
  };
  P.hideText = () => {
    const still = sheet('*,*::before,*::after{transition:none!important}');
    const hide = sheet(
      '*,*::before,*::after,::placeholder{color:transparent!important;-webkit-text-fill-color:transparent!important;-webkit-text-stroke-color:transparent!important;text-decoration-color:transparent!important;text-shadow:none!important;caret-color:transparent!important}text,tspan,textPath{fill:transparent!important;stroke:transparent!important}',
    );
    P.showText = () => {
      hide();
      void document.body.offsetWidth;
      cs(document.body).color;
      still();
    };
  };

  // A ground that only runs from one colour to another. Of fourteen finished apps one had it, and there all three readers named it first.
  // Two colours that meet at an edge (sky and sea) are none, nor are two close tones, nor what covers less than most of the screen.
  const groundRuns = () => {
    const whole = innerWidth * innerHeight;
    for (const e of [document.documentElement, document.body, ...document.body.querySelectorAll('*')]) {
      const s = cs(e);
      if (!s.backgroundImage.includes('linear-gradient(')) continue;
      const r = e.getBoundingClientRect();
      const page = e === document.documentElement || e === document.body;
      const seen = Math.max(0, Math.min(innerWidth, r.right) - Math.max(0, r.left)) * Math.max(0, Math.min(innerHeight, r.bottom) - Math.max(0, r.top));
      if (!page && (!shown(e) || seen < 0.6 * whole)) continue;
      const text = /(?:^|, )linear-gradient\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)/.exec(s.backgroundImage);
      if (!text) continue;
      const long = Math.max(1, /^(?:90|270)deg|^to (?:left|right)/.test(text[1]) ? r.width : r.height);
      const at = (w) => {
        const q = /^calc\((-?[\d.]+)% ([+-]) ([\d.]+)px\)$/.exec(w);
        if (q) return Number(q[1]) / 100 + ((q[2] === '-' ? -1 : 1) * Number(q[3])) / long;
        return w ? parseFloat(w) / (w.endsWith('px') ? long : 100) : NaN;
      };
      const stops = [...text[1].matchAll(/((?:rgba?|color|oklch|oklab|lab|lch|hsla?|hwb)\([^()]*\))((?: (?:calc\([^()]*\)|-?[\d.]+(?:%|px)))*)/g)].flatMap((m) =>
        (m[2].match(/calc\([^()]*\)|-?[\d.]+(?:%|px)/g) || ['']).map((w) => ({ c: rgba(m[1]), at: at(w) })),
      );
      if (stops.length < 2 || stops.some((x) => x.c[3] < 0.9)) continue;
      if (Number.isNaN(stops[0].at)) stops[0].at = 0;
      if (Number.isNaN(stops.at(-1).at)) stops.at(-1).at = 1;
      for (let i = 1; i < stops.length; i += 1)
        if (Number.isNaN(stops[i].at)) {
          const next = stops.findIndex((x, k) => k > i && !Number.isNaN(x.at));
          stops[i].at = stops[i - 1].at + (stops[next].at - stops[i - 1].at) / (next - i + 1);
        }
      const far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
      let best = null;
      for (let i = 0; i < stops.length - 1; i += 1)
        for (let j = i + 1; j < stops.length && stops[j].at - stops[j - 1].at >= 0.15; j += 1) {
          const run = { over: Math.min(1, stops[j].at) - Math.max(0, stops[i].at), far: far(stops[i].c, stops[j].c), from: stops[i].c, to: stops[j].c };
          if (run.over >= 0.5 && run.far >= 40 && (!best || run.far > best.far)) best = run;
        }
      const hex = (c) => `#${c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')}`;
      if (best) return `the ground runs from ${hex(best.from)} to ${hex(best.to)} (${label(e)}): strangers take that for a backdrop. One calm tone, or a sky that is drawn, with its clouds, its haze and its horizon`;
    }
    return null;
  };

  // Behind its clock an iPhone paints a strip of its own: in the ground of a bar that is fixed along the top edge, else in the page's, body over html over
  // white. No photograph shows it, and of ten finished apps four began under a stripe of another colour. null: the page is not at its top, a dialog
  // darkens it for a moment, or a fixed picture lies there and the phone takes the colour from it.
  P.strip = () => {
    if (scrollY > 1 || document.querySelector(':modal')) return null;
    const over = (a, b) => b.map((v, i) => a[i] * a[3] + v * (1 - a[3]));
    for (const u of document.elementsFromPoint(innerWidth / 2, 2))
      for (let a = u; a && a !== document.body; a = a.parentElement)
        if (/fixed|sticky/.test(cs(a).position) && a.getBoundingClientRect().width >= 0.8 * innerWidth) {
          const c = rgba(cs(a).backgroundColor);
          return c[3] > 0.9 ? c.slice(0, 3) : null;
        }
    return [document.documentElement, document.body].reduce((c, e) => over(rgba(cs(e).backgroundColor), c), [255, 255, 255]).map(Math.round);
  };

  // The page as a whole, in each state that is photographed: sideways scroll, fonts, and the habits of generated pages (counted, never a fault).
  P.page = () => {
    const faults = [];
    const notes = [];
    if ([...document.querySelectorAll('body *')].some((e) => (e.shadowRoot || e.tagName === 'IFRAME') && shown(e) && e.getBoundingClientRect().height > 8))
      notes.push('what is inside a frame or a web component is in the pictures, but was not checked for faults');
    const run = groundRuns();
    if (run) notes.push(run);
    const by = P.sideways();
    const real = document.documentElement.clientWidth;
    if (real > P.width + 1)
      faults.push({
        kind: 'sideways',
        what: `the page has no <meta name="viewport" content="width=device-width">: a phone lays it out ${real} px wide and shrinks it`,
      });
    else if (by > 1)
      faults.push({
        kind: 'sideways',
        what: `${by} px${wider()
          .map((w) => `; ${w}`)
          .join('')}`,
      });
    // What sticks out of a page that is locked with overflow: hidden cannot be scrolled to, but a phone still zooms out to make room for it.
    else if (innerWidth > P.width + 1)
      faults.push({
        kind: 'sideways',
        what: `something sticks out to ${Math.round(innerWidth)} px although the page is locked: a phone shows the whole page smaller; clip it in a box of its own${wider()
          .map((w) => `; ${w}`)
          .join('')}`,
      });
    const known =
      /^(system-ui|-apple-system|blinkmacsystemfont|ui-.*|serif|sans-serif|monospace|cursive|fantasy|emoji|math|inherit|sf .*|new york|segoe ui.*|helvetica.*|arial.*|georgia|times.*|palatino.*|iowan old style|charter|avenir.*|futura|didot|bodoni.*|menlo|monaco|consolas|courier.*|verdana|tahoma|trebuchet ms|roboto.*|gill sans.*|optima|baskerville|hoefler text|cochin|american typewriter|rockwell|copperplate|cambria|constantia|book antiqua|impact|marker felt|snell roundhand|apple color emoji|noto color emoji|noto sans.*|noto serif.*)$/i;
    const norm = (f) => f.trim().replace(/^["']|["']$/g, '');
    const p = pen();
    const wide = (f) => {
      p.font = `40px ${f}`;
      return p.measureText('mWil0Qg&fi').width;
    };
    const here = (f) => ['monospace', 'serif', 'sans-serif'].some((g) => wide(`"${f}",${g}`) !== wide(g));
    const seen = new Map();
    const T = [...document.querySelectorAll('body *')].filter(
      (e) => shown(e) && [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim()),
    );
    for (const e of T) {
      const f = norm(cs(e).fontFamily.split(',')[0]);
      if (!seen.has(f)) seen.set(f, e);
    }
    for (const [f, e] of seen) {
      const own = [...document.fonts].filter((x) => norm(x.family).toLowerCase() === f.toLowerCase());
      const at = `${quote(e.textContent)} ${label(e)}`;
      if (own.length) {
        if (own.some((x) => x.status === 'loaded')) continue;
        const bad = own.find((x) => x.status !== 'unloaded');
        if (bad)
          faults.push({
            kind: 'font',
            what: `"${f}" ${bad.status === 'error' ? 'did not load' : 'is still loading'}: a substitute shows in ${at}`,
          });
      } else if (known.test(f)) {
        if (!here(f) && !/^(-apple-system|blink|ui-|system-ui)/i.test(f))
          notes.push(`"${f}" is not on this machine: the pictures show a substitute`);
      } else
        faults.push({
          kind: 'font',
          what: `"${f}" is asked for by ${at}, but the page brings no such font${here(f) ? ': it is only on this machine, a phone shows a substitute' : ': a substitute shows'}`,
        });
    }
    const S = T.map((e) => {
      const s = cs(e);
      return {
        e,
        t: e.textContent.trim(),
        z: parseFloat(s.fontSize),
        f: s.fontFamily.split(',')[0],
        ls: parseFloat(s.letterSpacing) || 0,
        up: s.textTransform === 'uppercase' || (/[A-Z]{3}/.test(e.textContent) && e.textContent === e.textContent.toUpperCase()),
      };
    });
    // What stands on the page instead of a value, and words that say "not finished". Only the words an element holds itself.
    const unfinished = [];
    const gone = wentWrong();
    for (const { e } of S) {
      const own = [...e.childNodes].map((x) => (x.nodeType === 3 ? x.data : ' ')).join('').replace(/\s+/g, ' ').trim();
      if (e.closest('code,pre,kbd,samp')) continue;
      if (gone.sure.test(own)) faults.push({ kind: 'value', what: `${quote(own)} ${label(e)}` });
      else if (gone.maybe.test(own)) notes.push(`may be a value that went wrong: ${quote(own)} ${label(e)}`);
      else if (UNFINISHED.test(own) && own.length < 120 && !(own.length === 1 && e.closest('button,[role=button]'))) unfinished.push(quote(own));
    }
    for (const e of document.querySelectorAll('input:not([type=hidden]),textarea,[alt],[aria-label],[placeholder],[title]')) {
      // Of the fields only those that show their value: nobody sees that of a tick box or of an entry in a list.
      const shows = e.matches('textarea,input:not([type=hidden],[type=radio],[type=checkbox],[type=image],[type=file],[type=color],[type=range])');
      const bad = [shows && e.value, ...['alt', 'aria-label', 'placeholder', 'title'].map((a) => e.getAttribute(a))].find((v) => typeof v === 'string' && gone.all.test(v));
      if (bad && shown(e)) faults.push({ kind: 'value', what: `${quote(bad)} in ${label(e)}` });
    }
    const n = (f) => S.filter(f).length;
    const g = [document.body, document.documentElement].map((e) => rgba(cs(e).backgroundColor)).find((c) => c[3] > 0.5) || [
      255, 255, 255,
    ];
    const habits = {
      'small spaced capitals': n((t) => t.up && t.ls >= 0.04 * t.z && t.z <= 14),
      'monospaced texts': n((t) => /mono|courier|code/i.test(t.f)),
      '01/02/03 labels': n((t) => /^0\d$|^\w+ 0\d\b/.test(t.t)),
      'middle dots': n((t) => /\S · \S/.test(t.t)),
      'arrows on links': n((t) => t.e.closest('a,button') && /\S\s*[→↗›]$/.test(t.t)),
      'one odd word in a heading': [...document.querySelectorAll('h1,h2')].filter((h) =>
        [...h.querySelectorAll('em,i,b,span,strong')].some((x) => {
          const w = x.textContent.trim();
          return (
            w &&
            w !== h.textContent.trim() &&
            w.split(/\s+/).length < 4 &&
            (cs(x).color !== cs(h).color || cs(x).fontStyle !== cs(h).fontStyle)
          );
        }),
      ).length,
      'cream ground': +(g[0] > 232 && g[0] - g[2] >= 6 && g[0] - g[2] < 40),
      'near-black ground': +(Math.max(g[0], g[1], g[2]) < 28),
    };
    return {
      faults,
      notes,
      unfinished,
      habits: Object.entries(habits)
        .filter((x) => x[1])
        .map(([k, v]) => (/ground/.test(k) ? k : `${v} ${k}`)),
    };
  };
}

// In a blank page of our own: contrast of each text against what is really painted behind it (photo, gradient, canvas).
async function measure({ shown, bare, boxes, k }) {
  const pixels = async (png) => {
    const i = (window.held || {})[png] || Object.assign(new Image(), { src: `data:image/png;base64,${png}` });
    await i.decode();
    const c = Object.assign(document.createElement('canvas'), { width: i.width, height: i.height });
    const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(i, 0, 0);
    return x.getImageData(0, 0, i.width, i.height);
  };
  const A = await pixels(shown);
  const B = bare ? await pixels(bare) : null;
  let flat = true;
  for (let i = 0; i < A.data.length && flat; i += 28)
    for (let c = 0; c < 3; c += 1) if (Math.abs(A.data[i + c] - A.data[c]) > 6) flat = false;
  const straight = (v) => (v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
  const table = Array.from({ length: 256 }, (_, v) => straight(v)); // each of a million points asks for three of these
  const light = (v) => (table[v] === undefined ? straight(v) : table[v]);
  const lum = (d, i) => light(d[i]) * 0.2126 + light(d[i + 1]) * 0.7152 + light(d[i + 2]) * 0.0722;
  const apart = (x, y) => (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  const ratio = (a, b) => apart(lum(a, 0), lum(b, 0));
  const hex = (c) => `#${c.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')}`;
  const z = A.width / k;
  // The picture without its words shows what lies behind them: one ground, and across it a thin part in another colour.
  const groundOf = (x0, x1, y0, y1) => {
    const tone = new Map();
    let all = 0;
    for (let y = y0; y < y1; y += 2)
      for (let x = x0; x < x1; x += 2) {
        const i = (y * A.width + x) * 4;
        const at = ((B.data[i] >> 5) << 6) | ((B.data[i + 1] >> 5) << 3) | (B.data[i + 2] >> 5);
        const had = tone.get(at);
        if (had) had[0] += 1;
        else tone.set(at, [1, [B.data[i], B.data[i + 1], B.data[i + 2]]]);
        all += 1;
      }
    const [most, ground] = [...tone.values()].sort((a, b) => b[0] - a[0])[0] || [0, null];
    return [most < all / 2 ? null : ground, all]; // a picture or a pattern: only the eye can judge that
  };
  // Something drawn begins closer to a word than 3 px: the fault readers name most often. A line as long as the word is
  // its underline, a rule or the edge of a button, and one thin line is a pointer that ends there: neither counts.
  const touches = (x0, x1, y0, y1, own) => {
    const [ground] = groundOf(x0, x1, y0, y1);
    if (!ground) return false;
    const under = lum(ground, 0);
    const d = Math.round(3 * z);
    const drawn = (x, y) => {
      if (x < 0 || y < 0 || x >= A.width || y >= A.height || own.some((q) => x >= q[0] * z && x <= q[1] * z && y >= q[2] * z && y <= q[3] * z)) return false;
      return apart(lum(B.data, (y * A.width + x) * 4), under) > 1.7;
    };
    const share = (from, to, hit) => {
      let n = 0;
      for (let k = from; k < to; k += 1) if (hit(k)) n += 1;
      return [n / (to - from), n / z];
    };
    const deep = Array.from({ length: d }, (_, k) => k);
    for (const at of [(k) => y0 - 1 - k, (k) => y1 + k]) {
      const [part, long] = share(x0, x1, (x) => deep.some((k) => drawn(x, at(k))));
      if (long >= 5 && part >= 0.1 && part <= 0.8) return true;
    }
    return [(k) => x0 - 1 - k, (k) => x1 + k].some((at) => share(y0, y1, (y) => deep.some((k) => drawn(at(k), y)))[0] >= 0.4);
  };
  const crosses = (x0, x1, y0, y1) => {
    const [ground, all] = groundOf(x0, x1, y0, y1);
    if (!ground) return false;
    const under = lum(ground, 0);
    let other = 0;
    for (let y = y0; y < y1; y += 2)
      for (let x = x0; x < x1; x += 2) if (apart(lum(B.data, (y * A.width + x) * 4), under) > 2) other += 1;
    return other > 0.04 * all;
  };
  const low = [];
  const crossed = [];
  const near = [];
  if (B)
    for (const t of boxes) {
      const x0 = Math.max(0, Math.round(t.b.l * z));
      const x1 = Math.min(A.width, Math.round(t.b.r * z));
      const y0 = Math.max(0, Math.round(t.b.t * z));
      const y1 = Math.min(A.height, Math.round(t.b.b * z));
      const seen = [];
      const told = [];
      let n = 0;
      const step = Math.max(1, Math.floor((x1 - x0) / 400));
      for (let y = y0; y < y1; y += 1)
        for (let x = x0; x < x1; x += step) {
          const i = (y * A.width + x) * 4;
          n += 1;
          const other = Math.max(Math.abs(A.data[i] - B.data[i]), Math.abs(A.data[i + 1] - B.data[i + 1]), Math.abs(A.data[i + 2] - B.data[i + 2])) > 12;
          const mixed = t.colour && n % 7 === 0;
          if (!other && !mixed) continue;
          const a = [A.data[i], A.data[i + 1], A.data[i + 2]];
          const b = [B.data[i], B.data[i + 1], B.data[i + 2]];
          if (other) seen.push([ratio(a, b), a, b]);
          if (mixed)
            told.push([
              ratio(
                b.map((v, c) => v + (t.colour[c] - v) * t.colour[3]),
                b,
              ),
              b.map((v, c) => v + (t.colour[c] - v) * t.colour[3]),
              b,
            ]);
        }
      if (n < 20 || t.hidden) continue; // something lies over it, so its colour is not what he sees
      const through = !t.skew && !t.half && crosses(x0, x1, y0, y1);
      const beside = !t.skew && !t.half && !through && t.lines.find((l) => touches(...[l.l, l.r, l.t, l.b].map((v) => Math.round(v * z)), t.own));
      if (through) crossed.push([t.text, t.b]);
      if (beside) near.push([t.text, beside]);
      seen.sort((a, b) => a[0] - b[0]);
      told.sort((a, b) => a[0] - b[0]); // what was painted is the truth, but thin strokes are paler than their colour: the better of the two counts
      const best = [seen[Math.floor(seen.length * 0.95)], told[Math.floor(told.length / 4)]]
        .filter(Boolean)
        .sort((a, b) => b[0] - a[0])[0];
      if (best && best[0] < t.need - 0.05)
        low.push({
          kind: 'contrast',
          who: `${hex(best[1])} on ${hex(best[2])}`,
          what: `${t.text} ${best[0].toFixed(1)}, needs ${t.need} (${hex(best[1])} on ${hex(best[2])})`,
          x: t.b.l,
          y: t.b.t,
        });
    }
  return { flat, low, crossed, near };
}

module.exports = { inPage, measure };
