#!/usr/bin/env node
// What the real things look like: photographs of each on numbered sheets, one row for each thing, from one call.
//
//   node photos.js "Tower of Hercules" "Parker 51 = https://a.page/parker-51 https://another.page" [--each 4] [--out folder]
//
// A name alone is looked up in Wikipedia, then in Wikimedia Commons (which answers slowly: the tool waits as long as it is asked to, 60 seconds at most).
// After " = " stand pages or pictures that a web search found: a maker, a museum, a dealer. Their largest pictures are taken.
// For looking only: shape, parts, proportions, materials, what tells one from another. Nothing of them goes into a product.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFile } = require('child_process');
const { launch } = require('./proof.js');

const UA = 'Mozilla/5.0 (compatible; reference sheet)';
const until = Date.now() + 60000;
const wait = (ms) => new Promise((ok) => { setTimeout(ok, ms); });
const curl = (url, seconds = 15) =>
  new Promise((ok) => {
    execFile('curl', ['-gsSL', '-m', String(seconds), '-A', UA, '-w', '\n%{http_code} %header{retry-after}', '-G', url], { encoding: 'buffer', maxBuffer: 4e7 }, (e, out) => {
      if (e || !out) return ok({ code: 0 });
      const cut = out.lastIndexOf(10), [code, after] = out.subarray(cut + 1).toString().split(' ');
      ok({ code: Number(code), after: Number(after) || 5, body: out.subarray(0, cut) });
    });
  });
// One request after the other to the same house, and a pause of the length it asks for.
let turn = Promise.resolve();
const patient = (url) => {
  turn = turn.then(async () => {
    for (;;) {
      const r = await curl(url);
      if (r.code !== 429 || Date.now() + r.after * 1000 > until) return r;
      await wait(r.after * 1000 + 300);
    }
  });
  return turn;
};
const picture = (r) => {
  const b = r.body;
  if (r.code !== 200 || !b || b.length < 9000) return null;
  const kind = b[0] === 0xff && b[1] === 0xd8 ? 'jpeg' : b[0] === 0x89 && b[1] === 0x50 ? 'png' : b.subarray(8, 12).toString() === 'WEBP' ? 'webp' : b.subarray(4, 12).toString() === 'ftypavif' ? 'avif' : null;
  return kind && `data:image/${kind};base64,${b.toString('base64')}`;
};
async function commons(name, many) {
  const r = await patient(`https://commons.wikimedia.org/w/api.php?action=query&format=json&formatversion=2&generator=search&gsrnamespace=6&gsrlimit=${many + 3}&gsrsearch=${encodeURIComponent(`${name} filetype:bitmap`)}&prop=imageinfo&iiprop=url|size&iiurlwidth=500`);
  let pages = [];
  try { pages = JSON.parse(r.body).query.pages.sort((a, b) => a.index - b.index); } catch { return []; }
  const got = [];
  for (const p of pages.filter((x) => x.imageinfo?.[0]?.width > 500)) {
    if (got.length >= many || Date.now() > until) break;
    const data = picture(await patient(p.imageinfo[0].thumburl));
    if (data) got.push({ data, from: 'Commons' });
  }
  return got;
}
async function site(url, many) {
  const r = await curl(url), one = picture(r), from = new URL(url).hostname.replace(/^www\./, '');
  if (one) return [{ data: one, from }];
  if (r.code !== 200 || !r.body) return [];
  const html = r.body.toString('utf8').slice(0, 3e6), found = [];
  const add = (u) => { try { const x = new URL(u.replace(/&amp;/g, '&'), url).href; if (/^https?:/.test(x) && !/\.svg|\.gif|logo|icon|sprite|avatar|payment|flag|badge|banner|pixel/i.test(x) && !found.includes(x)) found.push(x); } catch { /* no address */ } };
  for (const m of html.matchAll(/<meta[^>]+(?:og:image|twitter:image)[^>]*>/gi)) add((m[0].match(/content=["']([^"']+)/i) || [])[1] || '');
  for (const m of html.matchAll(/<(?:img|source)\b[^>]*>/gi)) {
    if (Number((m[0].match(/\swidth=["']?(\d+)/i) || [])[1] || 999) < 120) continue; // a pin, a pencil, a flag
    const set = (m[0].match(/srcset=["']([^"']+)/i) || [])[1];
    if (set) add(set.split(/,\s+/).map((s) => s.trim().split(/\s+/)).sort((a, b) => (parseFloat(b[1]) || 0) - (parseFloat(a[1]) || 0))[0][0]);
    add((m[0].match(/\s(?:data-src|data-original|data-large_image|src)=["']([^"']+)/i) || [])[1] || '');
  }
  const slow = /wiki(pedia|media)\.org$/.test(from); // its picture house hands out one at a time
  const got = await Promise.all(found.slice(0, slow ? many + 2 : many * 3).map(async (u) => ({ data: picture(await (slow ? patient(u) : curl(u, 12))), from })));
  return got.filter((x) => x.data);
}

(async () => {
  const a = process.argv.slice(2), val = (k, d) => (a.includes(k) ? a[a.indexOf(k) + 1] : d);
  const things = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] || '').startsWith('--')).map((x) => { const [name, rest = ''] = x.split(/\s=\s?/); return { name: name.trim(), urls: rest.split(/\s+/).filter((u) => /^https?:/.test(u)) }; });
  if (!things.length) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 8).map((l) => l.slice(3)).join('\n')); process.exit(2); }
  const each = Number(val('--each', 4)), out = path.resolve(val('--out', path.join(os.tmpdir(), 'photos')));
  await Promise.all(things.map(async (t) => {
    const lists = await Promise.all(t.urls.map((u) => site(u, each).catch(() => [])));
    t.got = [];
    for (let i = 0; i < 12; i += 1) for (const l of lists) if (l[i]) t.got.push(l[i]);
    if (!t.got.length) t.got = await site(`https://en.wikipedia.org/w/index.php?go=Go&search=${encodeURIComponent(t.name)}`, each).catch(() => []);
    if (!t.got.length) t.got = await commons(t.name, each).catch(() => []);
  }));
  const some = things.filter((t) => t.got.length);
  if (some.length) {
    fs.mkdirSync(out, { recursive: true });
    const last = Math.max(0, ...fs.readdirSync(out).map((f) => Number((f.match(/^sheet-(\d+)\.jpg$/) || [])[1]) || 0)); // the sheets of an earlier call stay
    const browser = await launch(), page = await browser.newPage({ viewport: { width: 2200, height: 900 } });
    const esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
    for (let s = 0; s * 4 < some.length; s += 1) {
      await page.setContent(`<meta charset="utf-8"><body style="margin:0;padding:12px;background:#777;font:600 24px/32px sans-serif;color:#fff">${some.slice(s * 4, s * 4 + 4).map((t) => `<div>${esc(t.name)}<div class="row" style="display:flex;gap:10px;height:560px;margin-bottom:10px;overflow:hidden">${t.got.map((g) => `<img src="${g.data}" style="height:560px;max-width:900px;object-fit:contain;object-position:left top">`).join('')}</div></div>`).join('')}`);
      const left = await page.evaluate(async (n) => {
        await Promise.all([...document.images].map((i) => i.decode().catch(() => i.remove())));
        for (const i of [...document.images]) if (i.naturalWidth < 240 || i.naturalHeight < 160 || i.naturalWidth > i.naturalHeight * 4) i.remove();
        const small = (i) => { const c = Object.assign(document.createElement('canvas'), { width: 12, height: 12 }), x = c.getContext('2d'); x.drawImage(i, 0, 0, 12, 12); return [...x.getImageData(0, 0, 12, 12).data]; };
        for (const r of document.querySelectorAll('.row')) { // the same picture in two sizes stands there once, as the larger one
          const seen = [];
          for (const i of [...r.children]) {
            const d = small(i), twin = seen.find((o) => o.d.reduce((sum, v, k) => sum + Math.abs(v - d[k]), 0) / d.length < 7);
            if (!twin) seen.push({ i, d });
            else if (i.naturalWidth > twin.i.naturalWidth) { twin.i.src = i.src; i.remove(); } else i.remove();
          }
          [...r.children].slice(n).forEach((i) => i.remove());
        }
        await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
        return [...document.querySelectorAll('.row')].map((r) => r.children.length);
      }, each);
      left.forEach((n, i) => { if (!n) some[s * 4 + i].got = []; }); // too small, or no picture after all
      const file = path.join(out, `sheet-${last + s + 1}.jpg`);
      await page.screenshot({ path: file, fullPage: true, type: 'jpeg', quality: 86 }); console.log(`LOOK AT  ${file}  ${some.slice(s * 4, s * 4 + 4).map((t) => t.name).join(', ')}`);
    }
    await browser.close();
  }
  const none = things.filter((t) => !t.got.length);
  if (none.length) console.log(`Nothing for ${none.map((t) => t.name).join(', ')}: search the web once for all of them and give the pages: "name = https://…".`);
})().catch((e) => { console.log(`No sheet: ${String(e.message).split('\n')[0]}. Go on without it.`); });
