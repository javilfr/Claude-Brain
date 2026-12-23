#!/usr/bin/env node
// What the real things look like: photographs of each on numbered sheets, one row for each thing, from one call.
//
//   node photos.js "Tower of Hercules" "Parker 51 = https://a.page/parker-51 https://another.page" [--each 4] [--out folder]
//   node photos.js --take "3 7 12=evening" --out <the same folder> --to <folder in the project> [--wide 2400]
//
// A name alone is looked up in Wikipedia, then in Wikimedia Commons (which answers slowly: the tool waits as long as it is asked to, 60 seconds at most).
// After " = " stand pages or pictures that a web search found: a maker, a museum, a dealer. Their largest pictures are taken.
// For looking first: shape, parts, proportions, materials, what tells one from another.
// --take brings the numbers in the largest size their source has, at most --wide pixels wide; credits.json says for each who made it and under which licence.
// What only its owner sees may hold any picture; what others can open only one that is free, with its author named beside it.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFile } = require('child_process');
const { launch } = require('./proof.js');

const UA = 'Mozilla/5.0 (compatible; reference sheet)';
let until = Date.now() + 60000;
const wait = (ms) => new Promise((ok) => { setTimeout(ok, ms); });
const curl = (url, seconds = 15) =>
  new Promise((ok) => {
    execFile('curl', ['-gsSL', '-m', String(seconds), '-A', UA, '-w', '\n%{http_code} %header{retry-after} %{url_effective}', '-G', url], { encoding: 'buffer', maxBuffer: 1e8 }, (e, out) => {
      if (e || !out) return ok({ code: 0 });
      const cut = out.lastIndexOf(10), [code, after, at] = out.subarray(cut + 1).toString().split(' ');
      ok({ code: Number(code), after: Number(after) || 5, at, body: out.subarray(0, cut) });
    });
  });
// One request after the other to the same house, and a pause of the length it asks for.
let turn = Promise.resolve();
const patient = (url, seconds) => {
  turn = turn.then(async () => {
    for (;;) {
      const r = await curl(url, seconds);
      if (r.code !== 429 || Date.now() + r.after * 1000 > until) return r;
      await wait(r.after * 1000 + 300);
    }
  });
  return turn;
};
const kind = (r) => {
  const b = r.body;
  if (r.code !== 200 || !b || b.length < 9000) return null;
  return b[0] === 0xff && b[1] === 0xd8 ? 'jpeg' : b[0] === 0x89 && b[1] === 0x50 ? 'png' : b.subarray(8, 12).toString() === 'WEBP' ? 'webp' : b.subarray(4, 12).toString() === 'ftypavif' ? 'avif' : null;
};
const picture = (r) => { const k = kind(r); return k && `data:image/${k};base64,${r.body.toString('base64')}`; };
// Width and height out of the first bytes: a take needs no browser unless a picture is too wide.
const size = (b, k) => {
  if (k === 'png') return [b.readUInt32BE(16), b.readUInt32BE(20)];
  if (k === 'webp') {
    const how = b.subarray(12, 16).toString(), v = b.readUInt32LE(21);
    return how === 'VP8X' ? [b.readUIntLE(24, 3) + 1, b.readUIntLE(27, 3) + 1] : how === 'VP8L' ? [(v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1] : [b.readUInt16LE(26) & 0x3fff, b.readUInt16LE(28) & 0x3fff];
  }
  let best = [0, 0];
  if (k === 'avif') { for (let i = b.indexOf('ispe'); i > 0 && i + 16 <= b.length; i = b.indexOf('ispe', i + 4)) if (b.readUInt32BE(i + 8) > best[0]) best = [b.readUInt32BE(i + 8), b.readUInt32BE(i + 12)]; return best; } // its tiles have sizes too
  for (let i = 2; i + 9 < b.length;) {
    const m = b[i + 1];
    if (b[i] !== 0xff || m === 0xff) i += 1;
    else if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    else i += 2 + b.readUInt16BE(i + 2);
  }
  return best;
};
// A Wikimedia address, small version or not, carries the name of the original and the wiki that keeps it.
const original = (url) => {
  const [, wiki, name] = url.match(/^https?:\/\/upload\.wikimedia\.org\/wikipedia\/([a-z-]+)\/(?:thumb\/)?[0-9a-f]\/[0-9a-f]{2}\/([^/?#]+)/) || [];
  try { return name && { file: `File:${decodeURIComponent(name).replace(/_/g, ' ')}`, wiki: `${wiki}.${wiki === 'commons' ? 'wikimedia' : 'wikipedia'}.org` }; } catch { return null; }
};
async function commons(name, many) {
  const r = await patient(`https://commons.wikimedia.org/w/api.php?action=query&format=json&formatversion=2&generator=search&gsrnamespace=6&gsrlimit=${many + 3}&gsrsearch=${encodeURIComponent(`${name} filetype:bitmap`)}&prop=imageinfo&iiprop=url|size&iiurlwidth=500`);
  let pages = [];
  try { pages = JSON.parse(r.body).query.pages.sort((a, b) => a.index - b.index); } catch { return []; }
  const got = [];
  for (const p of pages.filter((x) => x.imageinfo?.[0]?.width > 500)) {
    if (got.length >= many || Date.now() > until) break;
    const data = picture(await patient(p.imageinfo[0].thumburl));
    if (data) got.push({ data, url: p.imageinfo[0].url, page: p.imageinfo[0].descriptionurl, file: p.title, wiki: 'commons.wikimedia.org' });
  }
  return got;
}
async function site(url, many) {
  const r = await curl(url), one = picture(r), page = r.at || url;
  if (one) return [{ data: one, url, page: url, ...original(url) }];
  if (r.code !== 200 || !r.body) return [];
  const html = r.body.toString('utf8').slice(0, 3e6), found = [];
  const more = {}; // address: the other sizes the page offers of the same picture, the largest first
  const real = (u) => { try { const x = new URL(u.replace(/&amp;/g, '&'), page).href; return /^https?:/.test(x) && !/\.svg|\.gif|logo|icon|sprite|avatar|payment|flag|badge|banner|pixel/i.test(x) ? x : ''; } catch { return ''; /* no address */ } };
  const add = (u, others = []) => { const x = real(u); if (x && !found.includes(x)) { found.push(x); more[x] = [...new Set(others.map(real))].filter((o) => o && o !== x).slice(0, 4); } };
  for (const m of html.matchAll(/<meta[^>]+(?:og:image|twitter:image)[^>]*>/gi)) add((m[0].match(/content=["']([^"']+)/i) || [])[1] || '');
  for (const m of html.matchAll(/<(?:img|source)\b[^>]*>/gi)) {
    if (Number((m[0].match(/\swidth=["']?(\d+)/i) || [])[1] || 999) < 120) continue; // a pin, a pencil, a flag
    const set = ((m[0].match(/srcset=["']([^"']+)/i) || [])[1] || '').split(/,\s+/).map((s) => s.trim().split(/\s+/)).sort((a, b) => (parseFloat(b[1]) || 0) - (parseFloat(a[1]) || 0)).map((s) => s[0]).filter(Boolean);
    const link = (html.slice(Math.max(0, m.index - 600), m.index).match(/<a\b[^>]*\shref=["']([^"']+\.(?:jpe?g|png|webp|avif)(?:\?[^"']*)?)["'][^>]*>\s*(?:<picture[^>]*>\s*)?$/i) || [])[1];
    const own = [...m[0].matchAll(/\s(data-src|data-original|data-large_image|src)=["']([^"']+)/gi)], large = own.filter((o) => /large|original/i.test(o[1]));
    const all = [link, ...large.map((o) => o[2]), ...set, ...own.map((o) => o[2])].filter(Boolean);
    if (set.length) add(set[0], all);
    add(own[0]?.[2] || '', all);
  }
  const slow = /wiki(pedia|media)\.org$/.test(new URL(url).hostname); // its picture house hands out one at a time
  const got = await Promise.all(found.slice(0, slow ? many + 2 : many * 3).map(async (u) => ({ data: picture(await (slow ? patient(u) : curl(u, 12))), url: u, page, ...(more[u].length && { more: more[u] }), ...original(u) })));
  return got.filter((x) => x.data);
}

const plain = (s) => String(s || '').replace(/<(\w+)[^>]*display:\s*none[^>]*>.*?<\/\1>/gis, '').replace(/<(?:br|\/p|\/div|\/li)\b[^>]*>/gi, ' ').replace(/<[^>]+>/g, '').replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n))).replace(/&quot;/g, '"').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
const slug = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
// One question for all files a wiki keeps: how large, by whom, under which licence.
async function rights(wiki, files, wide) {
  const said = {};
  for (let i = 0; i < files.length; i += 50) { // it answers for fifty at a time
    until = Date.now() + 60000;
    const part = files.slice(i, i + 50), r = await patient(`https://${wiki}/w/api.php?action=query&format=json&formatversion=2&redirects=1&prop=imageinfo&iiprop=url|size|extmetadata&iiextmetadatafilter=Artist|LicenseShortName|LicenseUrl|ObjectName|NonFree&iiurlwidth=${wide}&titles=${encodeURIComponent(part.join('|'))}`);
    let q = null;
    try { q = r.code === 200 ? JSON.parse(r.body).query : null; } catch { /* no answer */ }
    for (const f of part) {
      const title = [...(q?.normalized || []), ...(q?.redirects || [])].reduce((t, x) => (x.from === t ? x.to : t), f), info = q?.pages?.find((p) => p.title === title)?.imageinfo?.[0];
      said[f] = info ? { ...info, title } : { why: q ? `${wiki} has no ${f} any more` : `${wiki} does not say just now whose it is (${r.code}), so it was not taken` };
    }
  }
  return said;
}
async function take(wanted, out, to, wide) {
  const list = path.join(out, 'photos.json'), stop = (why) => { console.log(why); process.exitCode = 1; };
  if (!fs.existsSync(list)) return stop(`There are no numbered sheets in ${out}: make one first, or give its folder with --out.`);
  const known = JSON.parse(fs.readFileSync(list, 'utf8')), jobs = wanted.split(/\s+/).filter(Boolean).map((w) => { const [no, own = ''] = w.split('='); return { no, own, p: known.find((x) => x.n === Number(no)) }; });
  const lost = jobs.filter((j) => !j.p).map((j) => j.no);
  if (lost.length) return stop(`There is no number ${lost.join(', ')} on the sheets in ${out} (1 to ${Math.max(0, ...known.map((p) => p.n))}): nothing was taken.`);
  const credits = path.join(to, 'credits.json'), said = fs.existsSync(credits) ? JSON.parse(fs.readFileSync(credits, 'utf8')) : {}, info = {}, names = new Set();
  fs.mkdirSync(to, { recursive: true });
  for (const wiki of new Set(jobs.map((j) => j.p.wiki).filter(Boolean))) info[wiki] = await rights(wiki, [...new Set(jobs.filter((j) => j.p.wiki === wiki).map((j) => j.p.file))], wide);
  let browser;
  for (const { no, own, p } of jobs) {
    const i = p.wiki && info[p.wiki][p.file]; let got = null, code = 0;
    if (i?.why) { console.log(`${no}: ${i.why}`); continue; }
    if (i) {
      until = Date.now() + 60000; // each picture may wait its minute
      for (const url of new Set([i.width > wide || /\.tiff?$/i.test(i.url) ? i.thumburl : i.url, i.url])) {
        const r = await patient(url, 60), k = kind(r); code = r.code;
        if (k) got = { url: i.url, body: r.body, k, px: size(r.body, k) };
        if (k || code === 429) break;
      }
    } else {
      const all = await Promise.all([p.url, ...(p.more || [])].map(async (url) => { const r = await curl(url, 60), k = kind(r); code ||= r.code; return k && { url, body: r.body, k, px: size(r.body, k) }; }));
      const shape = (g) => g.px[0] / g.px[1], like = all.filter((g) => g && (!all[0] || Math.abs(shape(g) / shape(all[0]) - 1) < 0.04)); // of other proportions: cut differently, or another picture
      [got] = like.sort((x, y) => y.px[0] - x.px[0]);
    }
    if (!got) { console.log(`${no}: ${new URL(p.url).hostname} does not hand it out just now (${code || 'no answer'})`); continue; }
    let note = '';
    if (got.px[0] > wide) {
      try {
        browser ||= await launch();
        const page = await browser.newPage(), type = got.k === 'jpeg' ? 'jpeg' : 'webp'; // webp keeps what is transparent
        await page.setContent(`<img src="data:image/${got.k};base64,${got.body.toString('base64')}">`);
        const data = await page.evaluate(async ([w, t]) => { const m = document.images[0]; await m.decode(); const c = Object.assign(document.createElement('canvas'), { width: w, height: Math.round((m.naturalHeight * w) / m.naturalWidth) }), x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(m, 0, 0, c.width, c.height); return c.toDataURL(`image/${t}`, 0.92); }, [wide, type]);
        await page.close(); const body = Buffer.from(data.split(',')[1], 'base64'); got = { ...got, body, k: type, px: size(body, type) };
      } catch { note = `  (wider than ${wide}: no browser here to make it smaller)`; }
    }
    const stem = slug(own) || `${slug(p.thing) || 'photo'}-${no}`, end = got.k === 'jpeg' ? 'jpg' : got.k; let name = `${stem}.${end}`;
    for (let c = 2; names.has(name) || (fs.existsSync(path.join(to, name)) && said[name]?.picture !== got.url); c += 1) name = `${stem}-${c}.${end}`; // only the same picture is written over
    names.add(name); fs.writeFileSync(path.join(to, name), got.body);
    const m = (k) => plain(i.extmetadata?.[k]?.value), closed = i && (m('NonFree') || !m('LicenseShortName'));
    said[name] = i ? { thing: p.thing, title: m('ObjectName') || i.title.replace(/^File:|\.\w+$/g, ''), by: m('Artist') || 'not named', licence: m('LicenseShortName') || 'not named', link: m('LicenseUrl'), page: i.descriptionurl, picture: got.url, ...(closed && { rights: 'not free: only for what stays private' }) } : { thing: p.thing, page: p.page, picture: got.url, rights: 'rights not known: only for what stays private' };
    for (const n of Object.keys(said)) if (!fs.existsSync(path.join(to, n))) delete said[n];
    fs.writeFileSync(credits, `${JSON.stringify(said, null, 1)}\n`); // after each: a take that is cut off leaves no picture without its author
    console.log(`${name}  ${got.px.join('x')}  ${[i && `${said[name].by === 'not named' ? 'author not named' : said[name].by}, ${said[name].licence === 'not named' ? 'licence not named' : said[name].licence}`, said[name].rights].filter(Boolean).join(', ')}${note}`);
  }
  await browser?.close();
  return null;
}

(async () => {
  const a = process.argv.slice(2), val = (k, d) => (a.includes(k) ? a[a.indexOf(k) + 1] : d), out = path.resolve(val('--out', path.join(os.tmpdir(), 'photos')));
  if (val('--take')) { await take(val('--take'), out, path.resolve(val('--to', out)), Math.round(Number(val('--wide'))) || 2400); return; }
  const things = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] || '').startsWith('--')).map((x) => { const [name, rest = ''] = x.split(/\s=\s?/); return { name: name.trim(), urls: rest.split(/\s+/).filter((u) => /^https?:/.test(u)) }; });
  if (!things.length) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 11).map((l) => l.slice(3)).join('\n')); process.exit(2); }
  const each = Number(val('--each', 4));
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
    const last = Math.max(0, ...fs.readdirSync(out).map((f) => Number((f.match(/^sheet-(\d+)\.jpg$/) || [])[1]) || 0)); // the sheets of an earlier call stay, and their numbers
    const list = path.join(out, 'photos.json'), known = fs.existsSync(list) ? JSON.parse(fs.readFileSync(list, 'utf8')) : []; let n = Math.max(0, ...known.map((p) => p.n));
    const browser = await launch(), page = await browser.newPage({ viewport: { width: 2200, height: 900 } });
    const esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
    for (let s = 0; s * 4 < some.length; s += 1) {
      await page.setContent(`<meta charset="utf-8"><body style="margin:0;padding:12px;background:#777;font:600 24px/32px sans-serif;color:#fff">${some.slice(s * 4, s * 4 + 4).map((t) => `<div>${esc(t.name)}<div class="row" style="display:flex;gap:10px;height:560px;margin-bottom:10px;overflow:hidden">${t.got.map((g, i) => `<img data-i="${i}" src="${g.data}" style="height:560px;max-width:900px;object-fit:contain;object-position:left top">`).join('')}</div></div>`).join('')}`);
      const left = await page.evaluate(async ([n, before]) => {
        await Promise.all([...document.images].map((i) => i.decode().catch(() => i.remove())));
        for (const i of [...document.images]) if (i.naturalWidth < 240 || i.naturalHeight < 160 || i.naturalWidth > i.naturalHeight * 4) i.remove();
        const small = (i) => { const c = Object.assign(document.createElement('canvas'), { width: 12, height: 12 }), x = c.getContext('2d'); x.drawImage(i, 0, 0, 12, 12); return [...x.getImageData(0, 0, 12, 12).data]; };
        for (const r of document.querySelectorAll('.row')) { // the same picture in two sizes stands there once, as the larger one
          const seen = [];
          for (const i of [...r.children]) {
            const d = small(i), twin = seen.find((o) => o.d.reduce((sum, v, k) => sum + Math.abs(v - d[k]), 0) / d.length < 7);
            if (!twin) seen.push({ i, d });
            else if (i.naturalWidth > twin.i.naturalWidth) { twin.i.src = i.src; twin.i.dataset.i = i.dataset.i; i.remove(); } else i.remove();
          }
          [...r.children].slice(n).forEach((i) => i.remove());
        }
        await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
        let no = before;
        for (const i of [...document.images]) { const box = document.createElement('div'); box.style.cssText = 'position:relative;flex:none'; i.replaceWith(box); no += 1; box.innerHTML = `<b style="position:absolute;left:0;top:0;padding:2px 9px;background:#000b;font-size:30px;line-height:36px">${no}</b>`; box.prepend(i); }
        return [...document.querySelectorAll('.row')].map((r) => [...r.querySelectorAll('img')].map((i) => Number(i.dataset.i)));
      }, [each, n]);
      const part = some.slice(s * 4, s * 4 + 4);
      left.forEach((l, i) => { part[i].got = l.map((k) => { n += 1; return { n, thing: part[i].name, ...part[i].got[k] }; }); }); // none: too small, or no picture after all
      const file = path.join(out, `sheet-${last + s + 1}.jpg`);
      await page.screenshot({ path: file, fullPage: true, type: 'jpeg', quality: 86 }); console.log(`LOOK AT  ${file}  ${part.map((t) => (t.got.length ? `${t.name}: ${t.got[0].n}-${t.got.at(-1).n}` : t.name)).join(', ')}`);
      known.push(...part.flatMap((t) => t.got.map(({ data, ...p }) => p))); fs.writeFileSync(list, `${JSON.stringify(known, null, 1)}\n`);
    }
    await browser.close();
    console.log(`Take them: node ${path.relative(process.cwd(), __filename) || 'photos.js'} --take "<number> <number>=<name>" --out ${out} --to <folder in the project>`);
  }
  const none = things.filter((t) => !t.got.length);
  if (none.length) console.log(`Nothing for ${none.map((t) => t.name).join(', ')}: search the web once for all of them and give the pages: "name = https://…".`);
})().catch((e) => { console.log(`${process.argv.includes('--take') ? 'Not all taken' : 'No sheet'}: ${String(e.message).split('\n')[0]}. Go on without it.`); });
