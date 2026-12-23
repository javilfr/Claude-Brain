#!/usr/bin/env node
// Drawn by a great hand already: plates, engravings and prints of a thing out of open libraries and museums, free to use, numbered on sheets.
//
//   node plates.js "kingfisher = Alcedo atthis, Alcedo ispida" "puffin = Fratercula arctica" [--each 7] [--out folder]
//   node plates.js --take "4 11@.08,.1,.92,.85:.5,.3+.4,.6 12@.2,.1,.8,.7:.5,.4+.5,.6-.7,.8" --out <the same folder> --to <folder in the project>
//
// Living things: always give the Latin name, and the older one too when there is one (the plates are mostly older than 1900). Stones and modern things are rare here.
// --take brings the numbers in their full size, the paper made white: laid on a light ground with `mix-blend-mode: multiply` it is as if printed there.
// With @ the thing is cut out of its paper (cut.py), so that it stands on any colour: a box, left,top,right,bottom, then after a colon two to five points
// that lie on the thing, well apart, joined by +, and after a - what does not belong to it (the branch, the neighbour). All in tenths of the page, as the marks
// along its edges say. A plate may be asked for several times, each piece with a name: "4@…:…=leaf 4@…:…=flower". credits.json says for each who made it.
// Everything here is from 1930 or older, or given to all by its museum. Look at each plate: is it this very kind, and the best one of it?
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFile, spawn } = require('child_process');
const { launch } = require('./proof.js');

const UA = 'Mozilla/5.0 (compatible; reference sheet)';
const curl = (url, seconds = 20) =>
  new Promise((ok) => {
    execFile('curl', ['-gsSL', '-m', String(seconds), '-A', UA, '-w', '\n%{http_code}', '-G', url], { encoding: 'buffer', maxBuffer: 6e7 }, (e, out) => {
      if (e || !out) return ok({ code: 0 });
      const cut = out.lastIndexOf(10);
      ok({ code: Number(out.subarray(cut + 1)), body: out.subarray(0, cut) });
    });
  });
const json = async (url) => { const r = await curl(url); try { return r.code === 200 ? JSON.parse(r.body) : null; } catch { return null; } };
const plain = (s) => String(s || '').replace(/<[^>]+>/g, ' ').replace(/&#0?39;|&rsquo;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
const q = encodeURIComponent;
const kind = (b) => (b && b.length > 3000 ? (b[0] === 0xff && b[1] === 0xd8 ? 'jpeg' : b[0] === 0x89 && b[1] === 0x50 ? 'png' : b.subarray(8, 12).toString() === 'WEBP' ? 'webp' : null) : null);

// Each house: from a name to plates {title, by, year, house, page, small, big}. A house that does not answer gives none.
const HOUSES = {
  // Biodiversity Heritage Library: its plates stand, named by species, in an open feed; the scans come from the library itself.
  async life(name) {
    const latin = /^[A-Z][a-z]+ [a-z-]{3,}$/.test(name), tag = latin ? `taxonomy:binomial=${name.toLowerCase()}` : name.toLowerCase().replace(/\s+/g, '');
    const d = await json(`https://www.flickr.com/services/feeds/photos_public.gne?id=61021753@N02&tags=${q(tag)}&format=json&nojsoncallback=1`);
    return (d?.items || []).map((i) => {
      const t = i.description || '', page = (t.match(/biodiversitylibrary\.org\/page\/(\d+)/) || [])[1], lines = (t.split('</p>')[2] || '').split(/<br ?\/?>/).map(plain), year = Number((plain(t).match(/\b(1[5-9]\d\d|20\d\d)\b(?!.*\b1[5-9]\d\d\b)/) || [])[1]);
      return page && { title: lines[0], by: lines[1] || '', year, house: 'Biodiversity Heritage Library', page: `https://www.biodiversitylibrary.org/page/${page}`, small: `https://www.biodiversitylibrary.org/pagethumb/${page},700,1000`, big: `https://www.biodiversitylibrary.org/pagethumb/${page},3000,4500`, sure: latin };
    }).filter((p) => p && p.year && p.year <= 1930);
  },
  async wellcome(name) {
    const d = await json(`https://api.wellcomecollection.org/catalogue/v2/images?query=${q(name)}&locations.license=pdm,cc-0&pageSize=6`);
    return (d?.results || []).map((r) => { const at = r.locations?.[0]?.url?.replace(/\/info\.json$/, ''), title = plain(r.source?.title); return at && { title, by: '', year: Number((title.match(/\b1[4-9]\d\d\b/) || [])[0]) || null, house: 'Wellcome Collection', page: `https://wellcomecollection.org/works/${r.source?.id}`, small: `${at}/full/,900/0/default.jpg`, big: `${at}/full/full/0/default.jpg` }; }).filter(Boolean);
  },
  async chicago(name) {
    const d = await json(`https://api.artic.edu/api/v1/artworks/search?q=${q(name)}&query[term][is_public_domain]=true&limit=6&fields=id,title,image_id,artist_display,date_display`);
    return (d?.data || []).filter((x) => x.image_id).map((x) => ({ title: plain(x.title), by: plain(String(x.artist_display).split('\n')[0]), year: Number((String(x.date_display).match(/\d{4}/) || [])[0]) || null, house: 'Art Institute of Chicago', page: `https://www.artic.edu/artworks/${x.id}`, small: `https://www.artic.edu/iiif/2/${x.image_id}/full/843,/0/default.jpg`, big: `https://www.artic.edu/iiif/2/${x.image_id}/full/1686,/0/default.jpg` }));
  },
  async met(name) {
    const d = await json(`https://collectionapi.metmuseum.org/public/collection/v1.1/search?q=${q(name)}&hasImages=true&isPublicDomain=true&limit=6`);
    const all = await Promise.all((d?.objectIDs || []).slice(0, 6).map((id) => json(`https://collectionapi.metmuseum.org/public/collection/v1/objects/${id}`)));
    return all.filter((o) => o?.isPublicDomain && o.primaryImage).map((o) => ({ title: plain(o.title), by: plain(o.artistDisplayName), year: o.objectEndDate || null, house: 'The Metropolitan Museum of Art', page: o.objectURL, small: o.primaryImageSmall, big: o.primaryImage }));
  },
  async cleveland(name) {
    const d = await json(`https://openaccess-api.clevelandart.org/api/artworks/?q=${q(name)}&has_image=1&cc0=1&limit=6`);
    return (d?.data || []).filter((x) => x.images?.web).map((x) => ({ title: plain(x.title), by: plain(x.creators?.[0]?.description), year: x.creation_date_latest || null, house: 'Cleveland Museum of Art', page: x.url, small: x.images.web.url, big: (x.images.print || x.images.web).url }));
  },
  // Library of Congress: photochrom prints, posters, engravings and photographs of places, buildings and machines.
  async congress(name) {
    const d = await json(`https://www.loc.gov/photos/?q=${q(name)}&fo=json&c=12&dates=1700/1930&fa=access-restricted:false`);
    return (d?.results || []).map((r) => { const urls = (r.image_url || []).map((u) => u.split('#')[0]).filter((u) => /\.(jpg|png)$/i.test(u)), big = urls.find((u) => /v\.jpg$/.test(u)) || urls.at(-1); return big && { title: plain(r.title), by: plain(r.contributor?.[0]), year: Number((String(r.date).match(/\d{4}/) || [])[0]) || null, house: 'Library of Congress', page: r.id || r.url, small: big, big }; }).filter(Boolean);
  },
};

(async () => {
  const a = process.argv.slice(2), val = (k, d) => (a.includes(k) ? a[a.indexOf(k) + 1] : d), out = path.resolve(val('--out', path.join(os.tmpdir(), 'plates'))), list = path.join(out, 'plates.json');
  const known = fs.existsSync(list) ? JSON.parse(fs.readFileSync(list, 'utf8')) : [];
  if (val('--take')) {
    const to = path.resolve(val('--to', out)), credits = path.join(to, 'credits.json'), said = fs.existsSync(credits) ? JSON.parse(fs.readFileSync(credits, 'utf8')) : {};
    fs.mkdirSync(to, { recursive: true }); const jobs = [], pages = {}, names = new Set();
    await Promise.all(val('--take').split(/\s+/).filter(Boolean).map(async (one, i) => {
      const [what, own = ''] = one.split('='), [no, rest = ''] = what.split('@'), p = known.find((x) => x.n === Number(no)), num = (t) => t.split(',').map(Number), [box, points = ''] = rest.split(':');
      if (!p) return console.log(`${no}: no plate with this number in ${list}`);
      const at = points.split('-')[0].split('+').filter(Boolean).map(num), not = points.split('-').slice(1).join('+').split('+').filter(Boolean).map(num), good = (v, n) => v.length === n && v.every((x) => x >= 0 && x <= 1);
      if (rest && !(good(num(box), 4) && num(box)[0] < num(box)[2] && num(box)[1] < num(box)[3] && [...at, ...not].every((v) => good(v, 2)))) return console.log(`${one}: write 4@.1,.1,.9,.8:.5,.3+.4,.6 (box, then points on the thing)`);
      const had = fs.readdirSync(out).find((f) => f.startsWith(`page-${no}.`)); // several pieces of one plate bring it once
      if (!had) pages[no] ||= curl(p.big, 60);
      const r = had ? { code: 200, body: fs.readFileSync(path.join(out, had)) } : await pages[no], k = kind(r.body); if (r.code !== 200 || !k) return console.log(`${no}: ${p.house} does not hand it out just now (${r.code})`);
      const plain_ = (t) => t.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''), file = path.join(out, had || `page-${no}.${k}`), stem = `${plain_(p.thing)}-${no}${own ? `-${plain_(own)}` : rest ? '-cut' : ''}`; if (!had) fs.writeFileSync(file, r.body);
      let name = `${stem}.webp`; for (let c = 2; names.has(name); c += 1) name = `${stem}-${c}.webp`; names.add(name);
      said[name] = { thing: p.thing, title: p.title, by: p.by, year: p.year, house: p.house, page: p.page }; jobs[i] = { page: file, out: path.join(to, name), box: rest ? num(box) : null, at, not };
      return null;
    }));
    const last = Math.max(0, ...fs.readdirSync(out).map((f) => Number((f.match(/^taken-(\d+)\.jpg$/) || [])[1]) || 0));
    await new Promise((ok) => { const c = spawn('python3', [path.join(__dirname, 'cut.py'), '-', '--sheet', path.join(out, `taken-${last + 1}.jpg`)], { stdio: ['pipe', 'inherit', 'inherit'] }); c.on('close', ok); c.on('error', ok); c.stdin.end(JSON.stringify(jobs.filter(Boolean))); });
    for (const n of Object.keys(said)) if (!fs.existsSync(path.join(to, n))) delete said[n];
    fs.writeFileSync(credits, `${JSON.stringify(said, null, 1)}\n`); return;
  }
  const things = a.filter((x, i) => !x.startsWith('--') && !(a[i - 1] || '').startsWith('--')).map((x) => { const [name, rest = ''] = x.split(/\s=\s?/); return { name: name.trim(), names: rest.split(',').map((s) => s.trim()).filter(Boolean) }; });
  if (!things.length) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 12).map((l) => l.slice(3)).join('\n')); process.exit(2); }
  const each = Number(val('--each', 7)); let n = Math.max(0, ...known.map((p) => p.n));
  await Promise.all(things.map(async (t) => {
    const latin = t.names.filter((x) => /^[A-Z][a-z]+ [a-z-]{3,}$/.test(x)), ask = t.names.length ? t.names : [t.name], words = [t.name, ...t.names].join(' ').toLowerCase().split(/[^a-z\u00c0-\u024f]+/).filter((w) => w.length > 3);
    const life = await Promise.all((latin.length ? latin : ask).map((x) => HOUSES.life(x).catch(() => []))), art = await Promise.all(['congress', 'chicago', 'wellcome', 'met', 'cleveland'].map((h) => HOUSES[h](t.name).catch(() => [])));
    if (latin.length && life.flat().length < 3) life.push(await HOUSES.life(t.name.split(/[\s-]+/).at(-1)).catch(() => [])); // rarely tagged by its Latin name: by the last word of its common one
    t.all = []; t.more = []; const put = (to, p) => { if (p?.small && !t.all.some((o) => o.page === p.page) && !t.more.some((o) => o.page === p.page)) to.push(p); };
    for (let i = 0; i < 20; i += 1) for (const l of life) put(t.all, l[i]);
    for (let i = 0; i < 12; i += 1) for (const l of art) if (l[i] && words.some((w) => l[i].title.toLowerCase().includes(w.replace(/s$/, '')))) put(t.more, l[i]); // a museum finds more than was asked for
  }));
  const book = (p) => p.title.toLowerCase().replace(/[^a-z]+/g, ' ').trim().slice(0, 40), has = {}; // one hand for all: a book that shows many of the things stands first
  for (const t of things) for (const k of new Set(t.all.map(book))) (has[k] = has[k] || []).push(t.name);
  await Promise.all(things.map(async (t) => {
    const seen = {}; for (const p of t.all) { p.rank = (seen[book(p)] = (seen[book(p)] || 0) + 1) * 3 - has[book(p)].length * 2; }
    t.got = [...t.all.sort((x, y) => x.rank - y.rank).slice(0, each * 2), ...t.more.slice(0, t.all.length > 5 ? 3 : each * 2)];
    await Promise.all(t.got.map(async (p) => { const r = await curl(p.small, 25), k = kind(r.body); if (r.code === 200 && k) p.data = `data:image/${k};base64,${r.body.toString('base64')}`; }));
    t.got = t.got.filter((p) => p.data).slice(0, each);
  }));
  const some = things.filter((t) => t.got.length);
  if (some.length) {
    fs.mkdirSync(out, { recursive: true }); const last = Math.max(0, ...fs.readdirSync(out).map((f) => Number((f.match(/^sheet-(\d+)\.jpg$/) || [])[1]) || 0));
    for (const t of some) for (const p of t.got) { n += 1; p.n = n; p.thing = t.name; }
    const browser = await launch(), page = await browser.newPage({ viewport: { width: 2300, height: 900 } }), esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`), short = (s, m) => (s.length > m ? `${s.slice(0, m - 1)}…` : s);
    const marks = [1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => `<i style="left:${i * 10}%;top:0">${i}</i><i style="left:0;top:${i * 10}%">${i}</i>`).join(''); // tenths of the page, to read a box and points from
    for (let s = 0; s * 3 < some.length; s += 1) {
      const part = some.slice(s * 3, s * 3 + 3);
      await page.setContent(`<meta charset="utf-8"><style>body{margin:0;padding:12px;background:#666;font:600 22px/26px sans-serif;color:#fff}h2{font-size:28px;line-height:40px;margin:0}.row{display:flex;gap:12px;margin-bottom:14px}.row>div{flex:none}.p{position:relative}img{display:block}i{position:absolute;font:700 12px/12px sans-serif;color:#c0003c;background:#ffffffb0;padding:0 2px}b{font-size:32px;line-height:38px}span{font-weight:400;font-size:17px;line-height:20px;display:block}</style>${part.map((t) => `<h2>${esc(t.name)}</h2><div class="row">${t.got.map((p) => `<div><div class="p"><img src="${p.data}">${marks}</div><b>${p.n}</b> ${esc(p.year || '')}<span>${esc(short(p.title, 58))}</span></div>`).join('')}</div>`).join('')}`);
      await page.evaluate(async () => {
        await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
        for (const r of document.querySelectorAll('.row')) { // as high as the row allows, and no picture left out at the right
          const all = [...r.querySelectorAll('img')], sum = all.reduce((t, i) => t + (i.naturalWidth || 1) / (i.naturalHeight || 1), 0), high = Math.min(600, (2276 - 12 * (all.length - 1)) / sum);
          for (const i of all) { i.style.height = `${high}px`; i.closest('.row>div').style.width = `${(high * (i.naturalWidth || 1)) / (i.naturalHeight || 1)}px`; }
        }
      });
      const file = path.join(out, `sheet-${last + s + 1}.jpg`); await page.screenshot({ path: file, fullPage: true, type: 'jpeg', quality: 86 }); console.log(`LOOK AT  ${file}  ${part.map((t) => `${t.name} ${t.got[0].n}-${t.got.at(-1).n}`).join(', ')}`);
    }
    await browser.close();
    fs.writeFileSync(list, `${JSON.stringify([...known, ...some.flatMap((t) => t.got.map(({ data, ...p }) => p))], null, 1)}\n`);
    const shared = {}; for (const t of some) for (const p of t.got) if (p.house.startsWith('Bio')) (shared[book(p)] = shared[book(p)] || { title: p.title, year: p.year, things: new Set(), at: [] }).things.add(t.name) && shared[book(p)].at.push(p.n);
    for (const b of Object.values(shared).filter((x) => some.length > 1 && x.things.size > some.length / 2).sort((x, y) => y.things.size - x.things.size).slice(0, 3)) console.log(`One hand for ${b.things.size} of ${some.length}: ${short(b.title, 70)}, ${b.year}: ${b.at.join(' ')}`);
    console.log(`Take them: node ${path.relative(process.cwd(), __filename) || 'plates.js'} --take "<number>@<box>:<point>+<point>" --out ${out} --to <folder in the project>`);
  }
  const none = things.filter((t) => !t.got.length);
  if (none.length) console.log(`Nothing for ${none.map((t) => t.name).join(', ')}. For a living thing give its Latin name, for others the plainest word ("lighthouse", "comet").`);
})().catch((e) => { console.log(`No sheet: ${String(e.message).split('\n')[0]}. Go on without it.`); });
