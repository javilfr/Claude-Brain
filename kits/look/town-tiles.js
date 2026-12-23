/* eslint-disable */
// The second source of town.js: finished map tiles of OpenFreeMap (OpenMapTiles scheme, built from OpenStreetMap), handed on as if an Overpass
// server had answered. They come in a second and are there when no server is. They know houses with their heights, streets, bridges, water, woods,
// piers and the names of sights; they do not know single trees, walls, breakwaters, the shapes of roofs, how many storeys a house has or whether a
// volcano smokes. The numbers of things are made up here: a mark finds its building by where it stands.
const zlib = require('zlib');

// ---- a vector tile: layers of things with tags; every thing is a list of lines, rings or points in 4096 steps a side
function tile(b) {
  if (b[0] === 0x1f && b[1] === 0x8b) b = zlib.gunzipSync(b);
  const num = (c) => { let v = 0, k = 1; for (;;) { const x = c.b[c.i++]; v += (x & 127) * k; if (x < 128) return v; k *= 128; } };
  const each = (buf, fn) => { const c = { b: buf, i: 0 }; while (c.i < buf.length) { const t = num(c), n = t >>> 3, w = t & 7; if (w === 0) fn(n, num(c)); else if (w === 2) { const l = num(c); fn(n, buf.subarray(c.i, c.i + l)); c.i += l; } else { const l = w === 1 ? 8 : 4; fn(n, buf.subarray(c.i, c.i + l), w); c.i += l; } } };
  const list = (buf) => { const c = { b: buf, i: 0 }, out = []; while (c.i < buf.length) out.push(num(c)); return out; };
  const value = (buf) => { let v = null; each(buf, (n, x, w) => { v = n === 1 ? x.toString('utf8') : n === 2 ? x.readFloatLE(0) : n === 3 ? x.readDoubleLE(0) : n === 6 ? (x % 2 ? -(x + 1) / 2 : x / 2) : n === 7 ? !!x : x; }); return v; };
  const layers = {};
  each(b, (n, l) => {
    if (n !== 3) return; let name = '', size = 4096; const keys = [], vals = [], raw = [];
    each(l, (k, x) => { if (k === 1) name = x.toString('utf8'); else if (k === 2) raw.push(x); else if (k === 3) keys.push(x.toString('utf8')); else if (k === 4) vals.push(value(x)); else if (k === 5) size = x; });
    layers[name] = raw.map((r) => {
      const f = { t: {}, id: 0, kind: 0, g: [] }; let geo = [];
      each(r, (k, x) => { if (k === 1) f.id = x; else if (k === 2) { const q = list(x); for (let i = 0; i + 1 < q.length; i += 2) f.t[keys[q[i]]] = vals[q[i + 1]]; } else if (k === 3) f.kind = x; else if (k === 4) geo = list(x); });
      let x = 0, y = 0, line = null; const step = (v) => (v % 2 ? -(v + 1) / 2 : v / 2), u = 4096 / size;
      for (let i = 0; i < geo.length;) { const c = geo[i] & 7, m = geo[i] >>> 3; i += 1; if (c === 7) { if (line) line.push(line[0].slice()); continue; } for (let j = 0; j < m; j += 1) { x += step(geo[i]); y += step(geo[i + 1]); i += 2; if (c === 1) { line = []; f.g.push(line); } line.push([x * u, y * u]); } }
      return f;
    });
  });
  return layers;
}

// the part of a segment inside a square, as two shares of its length, or null
function inside(a, b, x0, y0, x1, y1) {
  let t0 = 0, t1 = 1; const d = [b[0] - a[0], b[1] - a[1]];
  for (const [p, q] of [[-d[0], a[0] - x0], [d[0], x1 - a[0]], [-d[1], a[1] - y0], [d[1], y1 - a[1]]]) { if (p === 0) { if (q < 0) return null; } else if (p < 0) t0 = Math.max(t0, q / p); else t1 = Math.min(t1, q / p); }
  return t0 < t1 ? [t0, t1] : null;
}
const on = (a, b, t) => (t === 0 ? a : t === 1 ? b : [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
function cut(line, x0, y0, x1, y1, out) { // the pieces of a line inside a square (out: outside of it)
  const r = []; let run = null; const add = (p, q) => { if (run && run[run.length - 1][0] === p[0] && run[run.length - 1][1] === p[1]) run.push(q); else r.push(run = [p, q]); };
  for (let i = 0; i + 1 < line.length; i += 1) { const a = line[i], b = line[i + 1], w = inside(a, b, x0, y0, x1, y1); if (!out) { if (w) add(on(a, b, w[0]), on(a, b, w[1])); } else if (!w) add(a, b); else { if (w[0] > 0) add(a, on(a, b, w[0])); if (w[1] < 1) add(on(a, b, w[1]), b); } }
  return r;
}

const BIG = 4096 * 2 ** 14; // everything is counted in the steps of level 14, x to the east, y to the south
const lonOf = (x) => (x / BIG) * 360 - 180, latOf = (y) => (Math.atan(Math.sinh(Math.PI * (1 - (2 * y) / BIG))) * 180) / Math.PI;
const xOf = (lon) => ((lon + 180) / 360) * BIG, yOf = (lat) => ((1 - Math.asinh(Math.tan((lat * Math.PI) / 180)) / Math.PI) / 2) * BIG;
const span = (box, z) => { const s = 4096 * 2 ** (14 - z); return [Math.floor(xOf(box[1]) / s), Math.floor(yOf(box[2]) / s), Math.floor(xOf(box[3]) / s), Math.floor(yOf(box[0]) / s)]; };
const count = (r) => (r[2] - r[0] + 1) * (r[3] - r[1] + 1);
const level = (box, most, from) => { let z = from; while (z > 4 && count(span(box, z)) > most) z -= 1; return z; };

// What the names of the tiles are called on the map itself
const COVER = { wood: { natural: 'wood' }, forest: { landuse: 'forest' }, grass: { landuse: 'grass' }, meadow: { landuse: 'meadow' }, grassland: { natural: 'grassland' }, scrub: { natural: 'scrub' }, shrubbery: { natural: 'scrub' }, heath: { natural: 'heath' }, fell: { natural: 'fell' }, tundra: { natural: 'fell' }, flowerbed: { landuse: 'flowerbed' }, allotments: { landuse: 'allotments' }, park: { leisure: 'park' }, garden: { leisure: 'garden' }, golf_course: { leisure: 'golf_course' }, village_green: { landuse: 'village_green' }, recreation_ground: { landuse: 'recreation_ground' }, farmland: { landuse: 'farmland' }, farm: { landuse: 'farmland' }, orchard: { landuse: 'orchard' }, vineyard: { landuse: 'vineyard' }, plant_nursery: { landuse: 'plant_nursery' }, bare_rock: { natural: 'bare_rock' }, rock: { natural: 'bare_rock' }, scree: { natural: 'scree' }, sand: { natural: 'sand' }, beach: { natural: 'beach' }, dune: { natural: 'sand' }, glacier: { natural: 'glacier' }, ice: { natural: 'glacier' }, ice_shelf: { natural: 'glacier' } };
const USE = { cemetery: { landuse: 'cemetery' }, pitch: { leisure: 'pitch' }, track: { leisure: 'track' } };
const ROAD = { minor: 'residential', raceway: 'service', busway: 'service', bus_guideway: 'service' };
const SIGHT = /^(place_of_worship|castle|museum|monument|lighthouse|attraction|theatre|art_gallery|town_hall|ruins|palace|fort|archaeological_site|viewpoint|station|railway)$/;

// box: [south, west, north, east]; what: town, land or coast; get(z, x, y) gives the tile or null; tools: sea and area2 of town.js
function read(what, box, get, { sea, area2 }) {
  const out = []; let id = 0; const place = ([x, y]) => ({ lat: +latOf(y).toFixed(7), lon: +lonOf(x).toFixed(7) });
  const way = (g, tags) => out.push({ type: 'way', id: (id += 1), tags, geometry: g.map(place) }), node = (p, tags) => out.push({ type: 'node', id: (id += 1), tags, ...place(p) });
  const one = (z, x, y) => { const s = 4096 * 2 ** (14 - z), n = 2 ** z, b = y < 0 || y >= n ? null : get(z, ((x % n) + n) % n, y); return b && b.length ? [{ x: x * s, y: y * s, k: s / 4096, s, l: tile(b) }] : []; };
  const tiles = (z, r) => { const list = []; for (let y = r[1]; y <= r[3]; y += 1) for (let x = r[0]; x <= r[2]; x += 1) list.push(...one(z, x, y)); return list; };
  const at = (t, g) => g.map((p) => [t.x + p[0] * t.k, t.y + p[1] * t.k]);
  const edges = (t, f) => f.g.flatMap((g) => cut(at(t, g), t.x, t.y, t.x + t.s, t.y + t.s)); // what lies on the rim of a tile is no edge of anything

  if (what === 'coast') { // fine where the town lies, coarse out to the horizon; sea on the right of every line, as on the map
    const mid = [(xOf(box[1]) + xOf(box[3])) / 2, (yOf(box[0]) + yOf(box[2])) / 2], R = 3.4 * 4096, near = [latOf(mid[1] + R), lonOf(mid[0] - R), latOf(mid[1] - R), lonOf(mid[0] + R)];
    const wet = (t) => (t.l.water || []).filter((f) => f.kind === 3 && f.t.class === 'ocean').flatMap((f) => edges(t, f)), zo = level(box, 40, 12), r = span(near, 14), s = 4096;
    let lines = tiles(14, r).flatMap(wet); if (zo < 14) lines = lines.concat(tiles(zo, span(box, zo)).flatMap(wet).flatMap((l) => cut(l, r[0] * s, r[1] * s, (r[2] + 1) * s, (r[3] + 1) * s, true)));
    for (const l of stitch(lines, 90)) way(l, { natural: 'coastline' });
    return out;
  }
  const z = what === 'land' ? level(box, 48, 13) : level(box, 80, 14), r = span(box, z), all = tiles(z, r), s = 4096 * 2 ** (14 - z), areas = new Map(), rim = [r[0] * s, r[1] * s, (r[2] + 1) * s, (r[3] + 1) * s];
  const area = (t, f, tags) => { const k = JSON.stringify(tags); if (!areas.has(k)) areas.set(k, { tags, lines: [], full: 0 }); const a = areas.get(k), e = edges(t, f); a.lines.push(...e); if (!e.length) a.full += 1; };
  const houses = [], sights = [], split = [];
  if (z < 14) { // small houses are only in the finest tiles: these are asked for where the map names a village, the nearest first
    const c = [(xOf(box[1]) + xOf(box[3])) / 2, (yOf(box[0]) + yOf(box[2])) / 2], want = new Map(); for (const t of all) { t.l.building = []; for (const f of t.l.place || []) if (/city|town|village|hamlet|suburb|quarter|neighbourhood/.test(f.t.class || '')) { const p = at(t, f.g[0])[0], X = Math.floor(p[0] / 4096), Y = Math.floor(p[1] / 4096); for (let i = -1; i < 2; i += 1) for (let j = -1; j < 2; j += 1) want.set(`${X + i},${Y + j}`, [X + i, Y + j]); } }
    for (const [X, Y] of [...want.values()].sort((a, b) => Math.hypot((a[0] + 0.5) * 4096 - c[0], (a[1] + 0.5) * 4096 - c[1]) - Math.hypot((b[0] + 0.5) * 4096 - c[0], (b[1] + 0.5) * 4096 - c[1])).slice(0, 90)) for (const t of one(14, X, Y)) all.push({ ...t, l: { building: t.l.building, poi: t.l.poi } });
  }
  for (const t of all) {
    const own = (p) => p[0] >= t.x && p[0] < t.x + t.s && p[1] >= t.y && p[1] < t.y + t.s, L = (n) => t.l[n] || [];
    for (const f of L('building')) {
      if (f.kind !== 3) continue; const g = f.g.map((q) => at(t, q)), sets = []; for (const q of g) if (area2(q) > 0 || !sets.length) sets.push([q]); else sets[sets.length - 1].push(q);
      for (const q of sets) { const X = q[0].map((p) => p[0]), Y = q[0].map((p) => p[1]); if (!own([(Math.min(...X) + Math.max(...X)) / 2, (Math.min(...Y) + Math.max(...Y)) / 2])) continue; const tags = { building: 'yes' }, h = f.t.render_height, m = f.t.render_min_height; const side = Math.max(Math.max(...X) - Math.min(...X), Math.max(...Y) - Math.min(...Y)) * 40075017 * Math.cos(latOf(Y[0]) * Math.PI / 180) / BIG; if (h && h !== 5 && h < 10 * side) tags.height = String(h); /* 4 m wide and 60 m high is a slip in the map */ if (m) tags.min_height = String(m); if (f.t.colour) tags['building:colour'] = f.t.colour; (f.t.hide_3d ? split : houses).push({ q, tags }); }
    }
    for (const f of L('water')) if (f.kind === 3 && f.t.class !== 'ocean' && !/tunnel/.test(f.t.brunnel || '')) area(t, f, f.t.class === 'swimming_pool' ? { leisure: 'swimming_pool' } : { natural: 'water', ...(f.t.class === 'river' ? { water: 'river' } : {}) });
    for (const f of L('landcover')) { const c = COVER[f.t.subclass] || COVER[f.t.class]; if (c && f.kind === 3) area(t, f, c); }
    for (const f of L('landuse')) if (USE[f.t.class] && f.kind === 3) area(t, f, USE[f.t.class]);
    for (const f of L('waterway')) if (f.kind === 2 && !/tunnel/.test(f.t.brunnel || '') && /river|canal|stream/.test(f.t.class || '')) for (const g of edges(t, f)) way(g, { waterway: f.t.class });
    for (const f of L('transportation')) {
      const c = String(f.t.class || ''), sub = f.t.subclass || '', b = f.t.brunnel === 'bridge' ? { bridge: 'yes' } : f.t.brunnel === 'tunnel' ? { tunnel: 'yes' } : {}; if (/ferry|construction|aerialway/.test(c) || f.t.indoor) continue;
      const tags = c === 'pier' ? { man_made: 'pier' } : /^(rail|transit)$/.test(c) ? { railway: sub || 'rail', ...b } : { highway: ROAD[c] || (c === 'path' ? sub || 'path' : c), ...b };
      if (f.kind === 3) area(t, f, c === 'pier' ? tags : { highway: 'pedestrian', area: 'yes' }); else if (f.kind === 2) for (const g of edges(t, f)) way(g, tags);
    }
    for (const f of L('mountain_peak')) if (f.kind === 1 && f.t.class === 'volcano') { const p = at(t, f.g[0])[0]; if (own(p)) node(p, { natural: 'volcano', name: f.t.name || '' }); }
    for (const f of L('poi')) if (f.kind === 1 && (f.t.subclass || f.t.class) === 'lighthouse') { const p = at(t, f.g[0])[0]; if (own(p)) node(p, { man_made: 'lighthouse', name: f.t.name || '' }); } else if (f.kind === 1 && f.t.name && (SIGHT.test(f.t.class || '') || SIGHT.test(f.t.subclass || ''))) { const p = at(t, f.g[0])[0]; if (own(p)) sights.push({ p, name: f.t['name:latin'] || f.t.name, c: SIGHT.test(f.t.class || '') ? f.t.class : f.t.subclass }); }
  }
  const within = (p, g) => { let w = false; for (let i = 0, j = g.length - 1; i < g.length; j = i, i += 1) if (g[i][1] > p[1] !== g[j][1] > p[1] && p[0] < ((g[j][0] - g[i][0]) * (p[1] - g[i][1])) / (g[j][1] - g[i][1]) + g[i][0]) w = !w; return w; };
  // a building that is drawn in parts comes twice: whole, and in its parts, which nothing but their place tells apart from a house
  for (const b of split) { const X = b.q[0].map((p) => p[0]), Y = b.q[0].map((p) => p[1]), r = [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)]; for (const h of houses) { const c = h.q[0].reduce((s, p) => [s[0] + p[0] / h.q[0].length, s[1] + p[1] / h.q[0].length], [0, 0]); if (c[0] > r[0] && c[0] < r[2] && c[1] > r[1] && c[1] < r[3] && within(c, b.q[0])) { h.tags['building:part'] = 'yes'; delete h.tags.building; } } }
  houses.unshift(...split);
  for (const a of sights) { const h = houses.find((b) => b.tags.building && Math.abs(b.q[0][0][0] - a.p[0]) < 900 && Math.abs(b.q[0][0][1] - a.p[1]) < 900 && within(a.p, b.q[0])); if (h && !h.tags.name) Object.assign(h.tags, { name: a.name }, a.c === 'place_of_worship' ? { amenity: a.c } : { tourism: 'attraction' }); }
  for (const h of houses) if (h.q.length === 1) way(h.q[0], h.tags); else out.push({ type: 'relation', id: (id += 1), tags: h.tags, members: h.q.map((g, i) => ({ type: 'way', role: i ? 'inner' : 'outer', geometry: g.map(place) })) });
  // areas run on from tile to tile: put together from their edges, closed along the rim of all tiles
  for (const a of areas.values()) {
    const up = ([x, y]) => [x - rim[0], rim[3] - y], down = ([x, y]) => [x + rim[0], rim[3] - y], lines = stitch(a.lines, 2), closed = [], open = [];
    for (const l of lines) (l.length > 3 && l[0][0] === l[l.length - 1][0] && l[0][1] === l[l.length - 1][1] ? closed : open).push(l.map(up));
    const w = rim[2] - rim[0], h = rim[3] - rim[1], outer = closed.filter((g) => area2(g) <= 0), inner = closed.filter((g) => area2(g) > 0);
    if (open.length) { const e = 1e-3, m = sea(open.map((l) => l.map(([x, y]) => [Math.min(w, Math.max(0, x)), Math.min(h, Math.max(0, y))])), [e, e, w - e, h - e]); if (m) outer.push(...m.map((g) => (g[0][0] === g[g.length - 1][0] && g[0][1] === g[g.length - 1][1] ? g : [...g, g[0]]))); }
    else if (inner.some((g) => !outer.some((q) => within(g[0], q))) || (!lines.length && a.full)) outer.push([[0, 0], [0, h], [w, h], [w, 0], [0, 0]]);
    if (outer.length) out.push({ type: 'relation', id: (id += 1), tags: a.tags, members: [...outer.map((g) => ['outer', g]), ...inner.map((g) => ['inner', g])].map(([role, g]) => ({ type: 'way', role, geometry: g.map(down).map(place) })) });
  }
  return out;
}
// lines that run on in the next tile become one; ends that miss each other by less than `gap` steps meet
function stitch(lines, gap) {
  const left = lines.filter((l) => l.length > 1), start = new Map(), used = new Uint8Array(left.length), key = (p) => `${Math.round(p[0])},${Math.round(p[1])}`, end = (l) => l[l.length - 1], out = [];
  left.forEach((l, i) => { const k = key(l[0]); if (!start.has(k)) start.set(k, []); start.get(k).push(i); });
  const next = (p) => (start.get(key(p)) || []).find((j) => !used[j]);
  for (let i = 0; i < left.length; i += 1) { if (used[i]) continue; used[i] = 1; let l = left[i].slice(); for (let j = next(end(l)); j !== undefined && key(end(l)) !== key(l[0]); j = next(end(l))) { used[j] = 1; l = l.concat(left[j].slice(1)); } if (key(end(l)) === key(l[0])) l[l.length - 1] = l[0].slice(); out.push(l); }
  // a line taken up in its middle: its first half was begun by itself
  for (let go = true; go;) {
    go = false; const open = out.filter((l) => key(l[0]) !== key(end(l))); let best = null;
    for (const a of open) for (const b of open) { const d = Math.hypot(end(a)[0] - b[0][0], end(a)[1] - b[0][1]); if (d <= gap && (!best || d < best[0])) best = [d, a, b]; if (best && best[0] === 0) break; }
    if (best) { const [, a, b] = best; go = true; if (a === b) a.push(a[0].slice()); else { a.push(...b.slice(best[0] < 1.5 ? 1 : 0)); out.splice(out.indexOf(b), 1); if (key(end(a)) === key(a[0])) a[a.length - 1] = a[0].slice(); } }
  }
  return out;
}

// The land beyond a town, for its roofs, woods, waters and roads as seen from afar: tile by tile, without joining what runs on in the next one
function distant(tiles, get, area2) {
  const out = []; for (const [z, x, y] of tiles) {
    const b = get(z, x, y); if (!b || !b.length) continue; const l = tile(b), S = 4096 * 2 ** (14 - z), k = S / 4096, geo = (g) => g.map((p) => { const X = x * S + p[0] * k, Y = y * S + p[1] * k; return { lat: latOf(Y), lon: lonOf(X) }; }), own = (g) => { let a = 0, c = 0; for (const p of g) { a += p[0] / g.length; c += p[1] / g.length; } return a >= 0 && a < 4096 && c >= 0 && c < 4096; };
    for (const f of l.building || []) if (f.kind === 3) for (const g of f.g) if (area2(g) > 0 && own(g)) out.push({ kind: 'house', tags: { h: f.t.render_height && f.t.render_height !== 5 ? f.t.render_height : 0 }, g: [geo(g)] });
    for (const f of l.water || []) if (f.kind === 3 && f.t.class !== 'ocean') out.push({ kind: 'area', tags: { natural: 'water' }, g: f.g.map(geo) });
    for (const f of l.landcover || []) { const c = COVER[f.t.subclass] || COVER[f.t.class]; if (c && f.kind === 3) out.push({ kind: 'area', tags: c, g: f.g.map(geo) }); }
    for (const f of l.landuse || []) if (f.kind === 3) { const c = USE[f.t.class] || (/residential|commercial|industrial|retail|suburb|quarter|neighbourhood/.test(f.t.class || '') ? { town: 1 } : null); if (c) out.push({ kind: 'area', tags: c, g: f.g.map(geo) }); }
    for (const f of l.transportation || []) { const c = String(f.t.class || ''); if (f.kind === 2 && /^(motorway|trunk|primary|secondary|tertiary|minor)$/.test(c) && f.t.brunnel !== 'tunnel') out.push({ kind: 'way', tags: { highway: ROAD[c] || c }, g: f.g.map(geo) }); }
  }
  return out;
}

module.exports = { read, tile, stitch, distant };
