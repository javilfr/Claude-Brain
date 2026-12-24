#!/usr/bin/env node
// What the real things look like: photographs of each on numbered sheets, one row for each thing, from one call.
//
//   node photos.js "Tower of Hercules" "Parker 51 = https://a.page/parker-51 https://another.page" "kingfisher = Alcedo atthis" [--each 4, at most 24] [--museum] [--out folder]
//   node photos.js --take "3 7 12=evening" --out <the same folder> --to <folder in the project> [--wide 2400]
//
// A name alone is looked up in Wikipedia, then in Wikimedia Commons (which answers slowly: the tool waits as long as it is asked to, 60 seconds at most).
// After " = " stand pages or pictures that a web search found: a maker, a museum, a dealer. Their largest pictures are taken.
// What lives or grows comes from iNaturalist, best by its Latin name after " = "; a bare name it knows gets half of its row from there.
// --museum looks each name up in two museums that give everything away (CC0): cups, clocks, tools, clothes on a plain ground, good to cut out,
// and paintings that show how a master did a cloud, water or a hand. Up to 5 pictures of a thing stand large, more of them smaller in several lines.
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
const HOUSES = [[/wiki(pedia|media)\.org$/, 'Commons'], [/inaturalist/, 'iNaturalist'], [/clevelandart\.org$/, 'the Cleveland Museum of Art'], [/artic\.edu$/, 'the Art Institute of Chicago']];
const house = (url) => { const at = new URL(url).hostname; return (HOUSES.find(([h]) => h.test(at)) || [0, at])[1]; };
// One request after the other to the same house, and a pause of the length it asks for.
const turns = {}, shut = {}, refused = new Set(), gave = new Set(); // shut: when a house that asked for a longer pause than there is time opens again
const patient = (url, seconds) => {
  const h = house(url);
  turns[h] = (turns[h] || Promise.resolve()).then(async () => {
    for (;;) {
      if (shut[h] > until) return { code: 429 };
      const r = await curl(url, seconds);
      if (kind(r)) gave.add(h);
      if (r.code !== 429) return r;
      if (Date.now() + r.after * 1000 > until) { shut[h] = Date.now() + r.after * 1000; refused.add(h); return r; }
      await wait(r.after * 1000 + 300);
    }
  });
  return turns[h];
};
const answer = async (url) => { // what an open catalogue says, or nothing
  const r = await patient(url);
  if (r.code !== 200) refused.add(house(url));
  try { return JSON.parse(r.body); } catch { return null; }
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
  const r = await answer(`https://commons.wikimedia.org/w/api.php?action=query&format=json&formatversion=2&generator=search&gsrnamespace=6&gsrlimit=${many + 3}&gsrsearch=${encodeURIComponent(`${name} filetype:bitmap`)}&prop=imageinfo&iiprop=url|size&iiurlwidth=500`);
  const pages = (r?.query?.pages || []).sort((a, b) => a.index - b.index), got = [];
  for (const p of pages.filter((x) => x.imageinfo?.[0]?.width > 500)) {
    if (got.length >= many) break;
    if (Date.now() > until) { refused.add('Commons'); break; }
    const data = picture(await patient(p.imageinfo[0].thumburl));
    if (data) got.push({ data, url: p.imageinfo[0].url, page: p.imageinfo[0].descriptionurl, file: p.title, wiki: 'commons.wikimedia.org' });
  }
  return got;
}
// Pictures of an open catalogue: a small one for the sheet, the large one for the take, author and licence at once.
const open = async (rows, many) => {
  const got = (await Promise.all(rows.slice(0, many).map(async ({ small, ...p }) => ({ data: picture(await patient(small)), ...p })))).filter((x) => x.data), rest = rows.slice(many);
  return got.length < many && rest.length ? [...got, ...await open(rest, many - got.length)] : got;
};
const FREE = { cc0: ['CC0', 'https://creativecommons.org/publicdomain/zero/1.0/'], 'cc-by': ['CC BY', 'https://creativecommons.org/licenses/by/4.0/'] };
async function living(name, latin, many, after = 0) {
  const same = (x) => String(x || '').toLowerCase() === name.toLowerCase(), api = 'https://api.inaturalist.org/v1';
  const taxa = (await answer(`${api}/taxa?q=${encodeURIComponent(name)}&per_page=30`))?.results || [];
  const kin = taxa.find((t) => same(t.name) || (!latin && ['species', 'subspecies', 'variety', 'hybrid', 'genus'].includes(t.rank) && (same(t.matched_term) || same(t.preferred_common_name))));
  if (!kin) return [];
  const seen = (await answer(`${api}/observations?taxon_id=${kin.id}&photo_license=cc0,cc-by&quality_grade=research&order_by=votes&per_page=${after + many + 2}`))?.results || [];
  return open(seen.slice(after).flatMap((o) => {
    const p = o.photos?.find((x) => FREE[x.license_code]), as = (v) => p.url.replace(/\/square\./, `/${v}.`);
    if (!p) return [];
    const by = (p.attribution?.match(/^\(c\)\s*(.+?), (?:some|no) rights reserved/i) || [])[1] || o.user?.name || o.user?.login || 'not named';
    return [{ small: as('medium'), url: as('original'), more: [as('large')], page: o.uri, title: o.taxon?.name || kin.name, by, licence: FREE[p.license_code][0], link: FREE[p.license_code][1] }];
  }), many);
}
async function museums(name, many) {
  const q = encodeURIComponent(name), [licence, link] = FREE.cc0, credit = (title, date, by) => ({ title: [plain(title), plain(date)].filter(Boolean).join(', '), by: plain(by) || 'not named', licence, link });
  const [cleveland, chicago] = await Promise.all([
    answer(`https://openaccess-api.clevelandart.org/api/artworks/?q=${q}&cc0=1&has_image=1&limit=${many * 2 + 4}`),
    answer(`https://api.artic.edu/api/v1/artworks/search?q=${q}&query[term][is_public_domain]=true&fields=id,title,image_id,artist_display,date_display&limit=${many * 2 + 4}`)]);
  const a = (cleveland?.data || []).filter((o) => o.images?.web?.url).map((o) => ({ small: o.images.web.url, url: (o.images.print || o.images.web).url, more: [o.images.web.url], page: o.url, ...credit(o.title, o.creation_date, (o.creators || []).map((c) => c.description).join('; ')) }));
  // It answers with anything when it has nothing (a score under 10), and hands out 843, 1686 and 3000 wide, no width between.
  const at = (o, w) => `https://www.artic.edu/iiif/2/${o.image_id}/full/${w},/0/default.jpg`;
  const b = (chicago?.data || []).filter((o) => o.image_id && !(o._score < 10)).map((o) => ({ small: at(o, 843), url: at(o, 3000), more: [at(o, 1686), at(o, 843)], page: `https://www.artic.edu/artworks/${o.id}`, ...credit(o.title, o.date_display, o.artist_display) }));
  const words = slug(name).split('-').map((w) => w.replace(/s$/, '')), hits = (p) => words.filter((w) => `-${slug(p.title)}`.includes(`-${w}`)).length; // what is called so stands before what only mentions it
  return open(Array.from({ length: Math.max(a.length, b.length) }, (_, i) => [a[i], b[i]]).flat().filter(Boolean).sort((x, y) => hits(y) - hits(x)), many);
}
async function site(url, many) {
  const r = await curl(url), one = picture(r), page = r.at || url;
  if (one) return [{ data: one, url, page: url, ...original(url) }];
  if (r.code === 429) refused.add(house(url));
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
  const got = await Promise.all(found.slice(0, slow ? many + 2 : Math.min(many * 3, Math.max(24, many + 6))).map(async (u) => ({ data: picture(await (slow ? patient(u) : curl(u, 12))), url: u, page, ...(more[u].length && { more: more[u] }), ...original(u) })));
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
    } else if (p.licence) {
      until = Date.now() + 60000;
      for (const url of [p.url, ...(p.more || [])]) {
        const r = await patient(url, 60), k = kind(r); code = r.code;
        if (k) got = { url, body: r.body, k, px: size(r.body, k) };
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
    said[name] = i ? { thing: p.thing, title: m('ObjectName') || i.title.replace(/^File:|\.\w+$/g, ''), by: m('Artist') || 'not named', licence: m('LicenseShortName') || 'not named', link: m('LicenseUrl'), page: i.descriptionurl, picture: got.url, ...(closed && { rights: 'not free: only for what stays private' }) } : p.licence ? { thing: p.thing, title: p.title, by: p.by, licence: p.licence, link: p.link, page: p.page, picture: got.url } : { thing: p.thing, page: p.page, picture: got.url, rights: 'rights not known: only for what stays private' };
    for (const n of Object.keys(said)) if (!fs.existsSync(path.join(to, n))) delete said[n];
    fs.writeFileSync(credits, `${JSON.stringify(said, null, 1)}\n`); // after each: a take that is cut off leaves no picture without its author
    console.log(`${name}  ${got.px.join('x')}  ${[said[name].by && `${said[name].by === 'not named' ? 'author not named' : said[name].by}, ${said[name].licence === 'not named' ? 'licence not named' : said[name].licence}`, said[name].rights].filter(Boolean).join(', ')}${note}`);
  }
  await browser?.close();
  return null;
}

(async () => {
  const a = process.argv.slice(2), val = (k, d) => (a.includes(k) ? a[a.indexOf(k) + 1] : d), out = path.resolve(val('--out', path.join(os.tmpdir(), 'photos')));
  if (val('--take')) { await take(val('--take'), out, path.resolve(val('--to', out)), Math.round(Number(val('--wide'))) || 2400); return; }
  const things = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] || '').startsWith('--')).map((x) => { const [name, rest = ''] = x.split(/\s=\s?/); const words = rest.split(/\s+/).filter(Boolean), urls = words.filter((u) => /^https?:/.test(u)), latin = words.filter((u) => !urls.includes(u)).join(' '); return { name: name.trim(), urls, latin: /^\p{Lu}[\p{Ll}-]+( [\p{Ll}-]+){1,2}$/u.test(latin) && latin }; });
  if (!things.length) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 14).map((l) => l.slice(3)).join('\n')); process.exit(2); }
  const each = Math.min(24, Math.max(1, Math.round(Number(val('--each', 4))) || 4)), museum = a.includes('--museum'), half = Math.ceil(each / 2);
  const calm = (p) => p.catch(() => []);
  const usual = async (name) => {
    const got = await calm(site(`https://en.wikipedia.org/w/index.php?go=Go&search=${encodeURIComponent(name)}`, each));
    return got.length && (each <= 5 || got.length >= each) ? got : [...got, ...await calm(commons(name, each - got.length))];
  };
  const mixed = (lists) => Array.from({ length: Math.max(0, ...lists.map((l) => l.length)) }, (_, i) => lists.map((l) => l[i])).flat().filter(Boolean);
  const bare = async (name) => { // half of the row from iNaturalist if it knows the name, more if the rest does not fill it
    const [alive, other] = await Promise.all([calm(living(name, false, half)), usual(name)]), room = each - alive.length - other.length;
    return mixed([alive, other, alive.length === half && room > 0 ? await calm(living(name, false, room, half)) : []]);
  };
  await Promise.all(things.map(async (t) => {
    t.got = mixed(await Promise.all([
      ...t.urls.map((u) => calm(site(u, each))),
      ...(t.latin ? [calm(living(t.latin, true, museum ? half : each))] : []),
      ...(museum ? [calm(museums(t.name, t.latin ? half : each))] : [])]));
    if (!t.got.length) t.got = await bare(t.name);
  }));
  const some = things.filter((t) => t.got.length);
  if (some.length) {
    fs.mkdirSync(out, { recursive: true });
    const last = Math.max(0, ...fs.readdirSync(out).map((f) => Number((f.match(/^sheet-(\d+)\.jpg$/) || [])[1]) || 0)); // the sheets of an earlier call stay, and their numbers
    const list = path.join(out, 'photos.json'), known = fs.existsSync(list) ? JSON.parse(fs.readFileSync(list, 'utf8')) : []; let n = Math.max(0, ...known.map((p) => p.n));
    const browser = await launch(), page = await browser.newPage({ viewport: { width: 2200, height: 900 } });
    const esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
    const on = each > 12 ? 1 : each > 5 ? 2 : 4; // things on one sheet
    for (let s = 0; s * on < some.length; s += 1) {
      await page.setContent(`<meta charset="utf-8"><body style="margin:0;padding:12px;background:#777;font:600 24px/32px sans-serif;color:#fff">${some.slice(s * on, s * on + on).map((t) => `<div>${esc(t.name)}<div class="row" style="display:flex;gap:10px;height:560px;margin-bottom:10px;overflow:hidden">${t.got.map((g, i) => `<img data-i="${i}"${g.licence ? ' data-own="1"' : ''} src="${g.data}" style="height:560px;max-width:900px;object-fit:contain;object-position:left top">`).join('')}</div></div>`).join('')}`);
      const left = await page.evaluate(async ([n, before, high]) => {
        await Promise.all([...document.images].map((i) => i.decode().catch(() => i.remove())));
        for (const i of [...document.images]) if (i.naturalWidth < 240 || i.naturalHeight < 160 || i.naturalWidth > i.naturalHeight * 4) i.remove();
        const small = (i) => { const c = Object.assign(document.createElement('canvas'), { width: 12, height: 12 }), x = c.getContext('2d'); x.drawImage(i, 0, 0, 12, 12); return [...x.getImageData(0, 0, 12, 12).data]; };
        for (const r of document.querySelectorAll('.row')) { // the same picture in two sizes stands there once, as the larger one; two cups of a museum on the same ground are nearly alike and stay
          const seen = [];
          for (const i of [...r.children]) {
            const d = small(i), twin = seen.find((o) => o.d.reduce((sum, v, k) => sum + Math.abs(v - d[k]), 0) / d.length < (i.dataset.own && o.i.dataset.own ? 2 : 7));
            if (!twin) seen.push({ i, d });
            else if (i.naturalWidth > twin.i.naturalWidth) { twin.i.src = i.src; twin.i.dataset.i = i.dataset.i; i.remove(); } else i.remove();
          }
          [...r.children].slice(n).forEach((i) => i.remove());
        }
        await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
        let no = before;
        for (const i of [...document.images]) { const box = document.createElement('div'); box.style.cssText = 'position:relative;flex:none'; i.replaceWith(box); no += 1; box.innerHTML = `<b style="position:absolute;left:0;top:0;padding:2px 9px;background:#000b;font-size:30px;line-height:36px">${no}</b>`; box.prepend(i); }
        for (const r of document.querySelectorAll('.row')) { // more than five: several lines, as large as the sheet has room for; fewer wide ones: smaller, so that the last is not cut off
          if (r.children.length <= 5) {
            for (let h = 550; h >= 250 && r.scrollWidth > r.clientWidth; h -= 10) { r.style.height = `${h}px`; for (const i of r.querySelectorAll('img')) Object.assign(i.style, { height: `${h}px`, maxWidth: `${h * 1.6}px` }); }
            continue;
          }
          Object.assign(r.style, { flexWrap: 'wrap', height: 'auto' });
          for (let h = 560; h >= 100; h -= 10) { for (const i of r.querySelectorAll('img')) Object.assign(i.style, { height: `${h}px`, maxWidth: `${h * 1.6}px`, display: 'block' }); if (r.offsetHeight <= high) break; }
        }
        return [...document.querySelectorAll('.row')].map((r) => [...r.querySelectorAll('img')].map((i) => Number(i.dataset.i)));
      }, [each, n, on === 1 ? 1900 : 1100]);
      const part = some.slice(s * on, s * on + on);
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
  if (refused.size) console.log(`${[...refused].join(' and ').replace(/^t/, 'T')} hand${refused.size > 1 ? '' : 's'} out ${[...refused].some((h) => gave.has(h)) ? 'no more' : 'nothing'} just now: search the web once and give the pages.`);
})().catch((e) => { console.log(`${process.argv.includes('--take') ? 'Not all taken' : 'No sheet'}: ${String(e.message).split('\n')[0]}. Go on without it.`); });
