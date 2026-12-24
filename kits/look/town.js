#!/usr/bin/env node
/* eslint-disable */
// Draws any place on earth house by house, as the old panorama maps did: true ground plans, true heights, true hills, the light of a given hour.
// For the opening of an app about a trip, a place, a memory: far more detail than anyone expects, and it is really that place.
//
//   node town.js "<lat>,<lon>" <out folder> [json]
//   node town.js "44.1349,9.6829" img '{"wide":620,"look":120,"at":"2027-04-17T17:30","zone":2,"walls":["#e2a05c","#d9786a"],"roofs":["#b9694c"]}'
//
// writes town.png and town.json; town-night.png with "night": true and town-dusk.png with "dusk": true, in the same frame. The json may also be a file.
//
// The angle is found in one call and the pictures are drawn in one more, both in the background while you write the rest: a picture in full takes
// about half a minute, and so do all of them together. What the map server has given is kept, and only what is missing is asked for.
//   try           [{"look":20},{"look":70,"tilt":28,"wide":900}, ...]   up to twelve angles, small and by day, numbered on one sheet, try.png
//   views         {"opening":{},"desk":{"size":[2880,1800]},"sunday":{"point":[41.1455,-8.6070],"look":170}}   each drawn in full in a folder of its own;
//                 what stands beside "try" or "views" holds for all of them, "point" is another place than the one of the call
//   wide 700      metres across the picture where the point lies, 300 to 12000. From about 3000 it draws land: hills, woods, coast, villages as roofs
//   look 0        the direction one looks in, degrees from north      tilt 38   how steeply one looks down, 20 to 65
//   size [1170,1900]   free 0.25  part of the height left above for words      centre [0.5,0.62]  where the point stands in the picture
//   at, zone      local time there and hours from UTC: the sun, its shade and its colour
//   hand          ink       a pen line, flat colour and shade
//                 print     two or three inks and no line, form only by shade and cut, like a linocut (inks: [dark, warm, third], paper)
//                 paper     a model of tinted paper in soft light, the hills laid in sheets (paper)
//                 engraved  one ink, form by hatching that follows each plane, like a copperplate (inks: [ink], paper)
//   walls, roofs  lists of colours    roof "hip" "gable" "flat" "mixed"    storey 3  usual storeys    ground, water, green, sky  colours
//   pitch 0.62    how steep the roofs are    metal true  sheets instead of tiles    chimneys 0 to 1  how many houses have one
//   trees 1       how many of the trees that no map knows: 0 none, 2 twice as many    treeSize 1    boats 0  at the quays and moorings, none over another
//   treeKind      round cherry needle palm oak olive pine cypress birch willow mixed, one or a list: the first is the usual one there
//   front         the face of the houses: plain, shutter (south), lattice (Japan), sash (England, America), balcony (Alps), few (old Arab towns), iron (the north)
//   shutters, cloths   colours of shutters, and of stalls and parasols    rock, sand  colours    plots 0  metres: a long block is drawn as houses of that width
//   people 1      0 none, 2 twice as many    cars 0 to 3    stalls 0  on the squares    stallKind  stall or parasol    avenues 0 to 1  trees along the streets
//   mirror        0 to 1, how much still water gives back; the tool decides by itself
//   clouds 0      the sky is one calm tone with haze at its foot: whoever uses the tool draws the clouds of that place and hour himself, if any; 1 draws some
//   terraces 0    0 to 1: how much of the open steep land is laid in terraces, which maps seldom know
//   fill false    true: houses where the map has streets and leaves the blocks empty (old towns of Africa and Asia); town.json says how many
//   places        [{"name":"The harbour","at":[44.1351,9.6815]}]   town.json has the point and a place for each sign; signH, signFont in pixels
//   way           [[lat,lon], ...]    a walk, drawn on the street, hidden behind what stands before it (wayColour)
//   marks         a file of buildings drawn by hand; see below         map   a file instead of the services: {"elements":[...],"heights":12}
//   quick true    the map out of finished tiles, in seconds, without single trees, walls and shapes of roofs (what "try" does)
//   keep          the folder where map and heights are kept, ~/.cache/town: what was asked once is never asked again
//
// The map's own tags come first, then what you give, then what is usual among the neighbours. town.json says under "guessed" what nobody knew.
// LOOK AT TWO PHOTOGRAPHS OF THE PLACE BEFORE YOU BELIEVE THE COLOURS, and give walls, roofs and ground from them. Three to five buildings by
// which everybody knows the place deserve to be drawn by hand; town.json lists the named and unusual ones under "worth". A marks file:
//
//   MARKS.push({ id: 'w4567', at: [44.1351, 9.6827], draw(C, b) {     // id and at as town.json gives them; b has at, ang, w, l (long side), z, h, plan
//     C.prism(b.plan, b.z, b.z + 9, '#e8d8b8');                                   // walls on its own ground plan
//     C.roof(b.plan, b.z + 9, 5, '#b9694c', { gable: true });
//     const t = C.off(b, -b.l / 2 + 3, 0);                                        // a point along and across the building, in metres
//     C.block(t, b.z, 6, 6, 24, b.ang, '#e8d8b8', { art(c, len, high) { c.fillStyle = C.dark(); c.fillRect(len / 2 - 1, high - 5, 2, 3); } });
//     C.turned(t, b.z + 24, [[3, 0], [3.2, 2], [2, 5], [0, 7]], 12, '#8a6a58'); } });      // [radius, height] from below: domes, spires, round towers
//
// Beside id a mark may have: at [lat, lon] and turn, for what the map does not have; without, a list of buildings it replaces; high, for its shade;
// grow 1.5, drawn larger than it is, as the old maps did with what everybody came to see (say so where it matters); depth, metres it is drawn earlier;
// smoke true on a volcano. C.stones(c, len, high, 0.8) inside art lays courses of rough stone, C.ink() and C.dark() are the pen and the openings.
//
// With "point" in town.json any latitude and longitude can be put on the picture: require('./town.js').point(json.point, lat, lon), also in a page.
// What it cannot do: faces of buildings as they are, bridges with arches and towers (draw them as marks), the inside of anything, what the map
// does not have (many old towns have no heights, some have no houses), snow. People, cars, stalls, boats, boulders and most trees are invented, and so
// is what a front looks like. Farther away than about twice "wide" the houses are small
// roofs at the places the tiles know, then the land stands in four tones up to the skyline. A way through woods and over steep land is a thin line, half
// hidden by trees. An outline far larger than its neighbours is broken into houses unless the map says what it is; "guessed" says how many. Far mountains are flattened where they would cover the words.
//
// town.json also has "horizon", the row of pixels where the sea ends, and "boats", the outline of each boat in pixels.
//
// It asks public services for the map of that place and for nothing else: an Overpass server (OpenStreetMap), when none answers the finished tiles
// of OpenFreeMap (town-tiles.js says what those do not know), for the far land always those tiles, and Terrain Tiles (heights). No name goes with it. It draws places; it is not there to look up where somebody lives. The credit in town.json has to stand
// somewhere in the app.
const fs = require('fs');
const os = require('os');
const path = require('path');
const zlib = require('zlib');
const { execFileSync } = require('child_process');
const T = require('./town-hand.js');

const HOSTS = ['https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass-api.de/api/interpreter'];
const FINISHED = 'https://tiles.openfreemap.org/planet';
const TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium';
const CREDIT = 'Map data: OpenStreetMap contributors. Heights: Terrain Tiles (Mapzen, AWS Open Data).';
const credit = (o) => (o.tiles || o.far ? CREDIT.replace('contributors.', 'contributors, tiles by OpenFreeMap and OpenMapTiles.') : CREDIT);
const HANDS = ['ink', 'print', 'paper', 'engraved'];
const KNOWN = { wide: 700, look: 0, tilt: 38, size: [1170, 1900], free: 0.25, centre: [0.5, 0.62], at: '', zone: null, night: false, dusk: false, hand: 'ink', walls: null, roofs: null, roof: '', storey: 0, ground: '', water: '', green: '', sky: '', trees: 1, boats: 0, places: [], signH: 0, signFont: 0, way: null, wayColour: '', marks: '', map: '', keep: '', inks: null, paper: '', pitch: 0, metal: false, chimneys: null, treeKind: '', treeSize: 1, terraces: 0, fill: false, front: '', shutters: null, plots: 0, people: 1, cars: 0, stalls: 0, stallKind: '', cloths: null, avenues: 0, mirror: null, clouds: 0, rock: '', sand: '', quick: false }, ALSO = ['try', 'views'];
const KINDS = ['round', 'cherry', 'needle', 'palm', 'oak', 'olive', 'pine', 'cypress', 'birch', 'willow', 'mixed'], FRONTS = ['plain', 'shutter', 'lattice', 'sash', 'balcony', 'few', 'iron'];
const say = (t) => { throw Object.assign(new Error(t), { plain: true }); };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const hash = (t) => { let h = 5381; for (const c of t) h = ((h * 33) ^ c.charCodeAt(0)) >>> 0; return h.toString(36); };
const wait = (s) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, s * 1000);
const list = (a, n = 6) => a.slice(0, n).join(', ') + (a.length > n ? ` and ${a.length - n} more` : '');

const wishes = (json) => { if (!json) return {}; if (typeof json === 'object') return json; try { return JSON.parse(fs.existsSync(json) ? fs.readFileSync(json, 'utf8') : json); } catch (e) { return say(`The json cannot be read: ${e.message}`); } };
function options(argv) {
  const [where, out, json] = argv;
  const p = String(where || '').split(',').map(Number);
  if (p.length !== 2 || p.some((v) => !Number.isFinite(v)) || Math.abs(p[0]) > 80 || Math.abs(p[1]) > 180) say('The place is missing: give "<lat>,<lon>", for instance "44.1349,9.6829".');
  if (!out) say('The folder for the pictures is missing: node town.js "<lat>,<lon>" <out folder> [json]');
  const g = wishes(json); for (const k of Object.keys(g)) if (!(k in KNOWN)) say(`Unknown wish "${k}": there are ${[...Object.keys(KNOWN), ...ALSO].join(', ')}.`);
  const o = { ...KNOWN, ...g, lat: p[0], lon: p[1], out };
  const num = (k, a, b) => { if (!(typeof o[k] === 'number' && o[k] >= a && o[k] <= b)) say(`"${k}" has to be a number from ${a} to ${b}.`); };
  num('wide', 300, 12000); num('tilt', 20, 65); num('free', 0, 0.6); num('look', -360, 360); num('trees', 0, 4); num('boats', 0, 60); num('storey', 0, 40); num('pitch', 0, 3); num('treeSize', 0.3, 4); num('terraces', 0, 1); num('plots', 0, 40); num('people', 0, 4); num('cars', 0, 3); num('stalls', 0, 300); num('avenues', 0, 1); num('clouds', 0, 2); if (o.mirror != null) num('mirror', 0, 1);
  if (!Array.isArray(o.size) || o.size.length !== 2 || o.size.some((v) => !(v >= 200 && v <= 4000))) say('"size" has to be [width, height], 200 to 4000 pixels each.');
  if (!Array.isArray(o.centre) || o.centre.length !== 2 || !(o.centre[0] >= 0 && o.centre[0] <= 1 && o.centre[1] > o.free + 0.1 && o.centre[1] <= 1)) say('"centre" has to be [x, y] from 0 to 1, and y at least 0.1 below what is left free.');
  if (!HANDS.includes(o.hand)) say(`There is no hand "${o.hand}": there are ${HANDS.join(', ')}.`);
  if (o.roof && !['hip', 'gable', 'flat', 'mixed'].includes(o.roof)) say('"roof" is one of hip, gable, flat, mixed.');
  if (o.treeKind && [].concat(o.treeKind).some((k) => !KINDS.includes(k))) say(`"treeKind" is one or a list of ${KINDS.join(', ')}.`);
  if (o.front && !FRONTS.includes(o.front)) say(`"front" is one of ${FRONTS.join(', ')}.`); if (o.stallKind && !['stall', 'parasol'].includes(o.stallKind)) say('"stallKind" is stall or parasol.');
  if (o.at && !/^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(o.at)) say('"at" has to look like 2027-04-17T17:30.');
  for (const k of ['walls', 'roofs', 'inks', 'shutters', 'cloths']) if (o[k] && !(Array.isArray(o[k]) && o[k].length && o[k].every((c) => colour(c)))) say(`"${k}" has to be a list of colours like ["#e8d8b8"].`);
  for (const k of ['ground', 'water', 'green', 'sky', 'paper', 'wayColour', 'rock', 'sand']) if (o[k] && !colour(o[k])) say(`"${k}" has to be a colour like "#e8d8b8".`);
  for (const f of ['marks', 'map']) if (o[f] && !fs.existsSync(o[f])) say(`The file of "${f}" is not there: ${o[f]}`);
  if (!Array.isArray(o.places) || o.places.some((q) => !q || !q.name || !Array.isArray(q.at) || q.at.length !== 2)) say('"places" has to be a list of {"name": "...", "at": [lat, lon]}.');
  if (o.way && !(Array.isArray(o.way) && o.way.length > 1 && o.way.every((q) => Array.isArray(q) && q.length === 2))) say('"way" has to be a list of at least two points [lat, lon].');
  o.keep = o.keep || path.join(os.homedir(), '.cache', 'town');
  const R = Math.PI / 180; o.mx = 111412.84 * Math.cos(o.lat * R) - 93.5 * Math.cos(3 * o.lat * R); o.my = 111132.92 - 559.82 * Math.cos(2 * o.lat * R); o.back = (x, y) => [o.lat + y / o.my, o.lon + x / o.mx];
  return o;
}

const NAMES = { white: '#f4f1ea', black: '#33312f', grey: '#9a9894', gray: '#9a9894', lightgrey: '#c9c7c2', lightgray: '#c9c7c2', darkgrey: '#6c6a68', darkgray: '#6c6a68', silver: '#c3c6c8', red: '#b5483a', maroon: '#7c3a34', darkred: '#8a342c', brown: '#8a5f45', saddlebrown: '#87583c', orange: '#d88c4a', yellow: '#e6cc72', lightyellow: '#efe6b8', gold: '#d3ac4e', beige: '#e6dcc0', cream: '#efe6cf', ivory: '#f2eddc', tan: '#cfb48c', sand: '#dcc8a0', green: '#6c8f66', darkgreen: '#47664c', lightgreen: '#a9c49a', olive: '#87884e', blue: '#4f789c', darkblue: '#38506f', lightblue: '#a5c3d2', navy: '#34456a', pink: '#dfa8a0', purple: '#7e6284', salmon: '#dd957f', terracotta: '#b9694c' };
function colour(c) { const t = String(c || '').trim().toLowerCase().replace(/[ _-]/g, ''); if (NAMES[t]) return NAMES[t]; if (/^#[0-9a-f]{6}$/.test(t)) return t; if (/^#[0-9a-f]{3}$/.test(t)) return `#${[1, 2, 3].map((i) => t[i] + t[i]).join('')}`; return ''; }

// ---- the two services. Everything is kept; a kept map that covers what is asked for is used again.
function curl(args, to) {
  try { return execFileSync('curl', ['-s', '-m', '100', '-A', 'town-drawing-tool', '-w', '%{http_code}', '-o', to, ...args], { stdio: ['ignore', 'pipe', 'ignore'] }).toString(); } catch (e) { if (e.code === 'ENOENT') say('curl is not installed, and it is what fetches the map.'); return '000'; }
}
// Which of the servers answer now, the quickest first: a small question to all at once. A server that is overloaded would keep a drawing waiting for minutes
let awake = null; const NONE = 'TOWN_NO_SERVER';
function servers(o) {
  if (awake) return awake; if (process.env[NONE]) return (awake = []); const got = []; let t = '';
  try { t = execFileSync('curl', ['-Z', '-s', '-m', '9', '-A', 'town-drawing-tool', '-w', '%{http_code} %{time_total} %{url_effective}\n', '--data-urlencode', `data=[out:json][timeout:8][bbox:${[o.lat, o.lon, o.lat + 0.0004, o.lon + 0.0004].map((v) => v.toFixed(4)).join(',')}];way[building];out ids;`, ...HOSTS.flatMap((h) => ['-o', os.devNull, h])], { stdio: ['ignore', 'pipe', 'ignore'] }).toString(); } catch (e) { if (e.code === 'ENOENT') say('curl is not installed, and it is what fetches the map.'); t = String(e.stdout || ''); }
  for (const l of t.split('\n')) { const [code, sec, url] = l.split(' '); if (code === '200' && HOSTS.includes(url)) got.push([+sec, url]); } return (awake = got.sort((a, b) => a[0] - b[0]).map((q) => q[1]));
}
// What no kept map covers of a box, as a few oblong pieces; boxes are [south, west, north, east]
function gaps(box, have) {
  const cut = (i) => [...new Set([box[i], box[i + 2], ...have.flatMap((b) => [b[i], b[i + 2]]).filter((q) => q > box[i] && q < box[i + 2])])].sort((p, q) => p - q), Y = cut(0), X = cut(1), out = [];
  for (let j = 0; j + 1 < Y.length; j += 1) for (let i = 0; i + 1 < X.length; i += 1) {
    const y = (Y[j] + Y[j + 1]) / 2, x = (X[i] + X[i + 1]) / 2; if (have.some((b) => b[0] <= y && b[2] >= y && b[1] <= x && b[3] >= x)) continue;
    const l = out[out.length - 1]; if (l && l[0] === Y[j] && l[3] === X[i]) l[3] = X[i + 1]; else out.push([Y[j], X[i], Y[j + 1], X[i + 1]]);
  }
  for (let i = 0; i < out.length; i += 1) for (let j = i + 1; j < out.length; j += 1) if (out[i][1] === out[j][1] && out[i][3] === out[j][3] && out[i][2] === out[j][0]) { out[i][2] = out[j][2]; out.splice(j, 1); j = i; }
  return out;
}
const sizeOf = (all) => all.reduce((s, b) => s + (b[2] - b[0]) * (b[3] - b[1]), 0);
// a map as it is kept: without the numbers of its points and the blanks, half as long and read in half the time
const keepMap = (to, els) => { const t = half(to); fs.writeFileSync(t, JSON.stringify({ elements: els.map(({ nodes, bounds, ...e }) => (bounds && !e.geometry && !e.members ? { ...e, bounds } : e)) })); fs.renameSync(t, to); };
function overpass(o, what, box, query, ready) { // ready: only see to it that one kept file has it all, for those who read it afterwards
  const dir = path.join(o.keep, 'map'), at = (b) => path.join(dir, `${what}_${b.join('_')}.json`), read = (f) => JSON.parse(fs.readFileSync(f, 'utf8')).elements, have = []; fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) {
    const m = f.match(/^([a-z]+)_(-?[\d.]+)_(-?[\d.]+)_(-?[\d.]+)_(-?[\d.]+)\.json$/); if (!m || m[1] !== what) continue; const b = m.slice(2).map(Number);
    if (b[0] <= box[0] && b[1] <= box[1] && b[2] >= box[2] && b[3] >= box[3]) return ready ? null : read(path.join(dir, f)); if (b[0] < box[2] && b[2] > box[0] && b[1] < box[3] && b[3] > box[1]) have.push(b);
  }
  if (o.quick) return ready ? null : tiled(o, what, box);
  // several kept maps may cover it together, as few as do it; strips that are missing are asked for alone
  const use = []; let open = [box]; while (open.length) { const best = have.filter((b) => !use.includes(b)).map((b) => [sizeOf(open) - sizeOf(gaps(box, [...use, b])), b]).sort((p, q) => q[0] - p[0])[0]; if (!best || best[0] < 1e-9) break; use.push(best[1]); open = gaps(box, use); }
  const strips = use.length && open.length < 5 && sizeOf(open) < sizeOf([box]) * 0.6, seen = new Set(), els = [], add = (more) => { for (const e of more) { const k = `${e.type}${e.id}`; if (!seen.has(k)) { seen.add(k); els.push(e); } } };
  const part = half(at(box)); for (const q of strips || !open.length ? open.map((b) => b.map((v) => +v.toFixed(4))) : [box]) {
    let got = null; for (const h of servers(o)) {
      const code = curl(['--connect-timeout', '12', '--data-urlencode', `data=[out:json][timeout:90][maxsize:500000000][bbox:${q.join(',')}];${query}`, h], part);
      try { const j = JSON.parse(fs.readFileSync(part, 'utf8')); if (code === '200' && !/error/i.test(j.remark || '')) got = j.elements; } catch { /* a page of words instead of a map */ }
      if (got) break;
    }
    fs.rmSync(part, { force: true }); if (!got) return ready ? null : tiled(o, what, box); keepMap(at(q), got); if (!strips && open.length) return got; add(got);
  }
  for (const b of use) add(read(at(b))); if (ready) keepMap(at(box), els); return els;
}
// a finished tile, of whatever day it was kept: what was drawn once is drawn again from the same map
const shelf = new Map(), half = (f) => `${f}.${process.pid}.part`; // two calls at the same time do not write into the same half file
function here(o, q) { const dir = path.join(o.keep, 'tiles'), k = q.join('-'); if (!shelf.has(dir)) { const m = new Map(); shelf.set(dir, m); if (fs.existsSync(dir)) for (const f of fs.readdirSync(dir).sort()) { const g = f.match(/-(\d+-\d+-\d+)\.pbf$/); if (g && !m.has(g[1])) m.set(g[1], path.join(dir, f)); } } return shelf.get(dir).get(k); }
function fetched(o, all) { // asks for those that are not kept yet, all in one call; how many came
  const want = all.filter((q) => !here(o, q)); if (!want.length) return 0; const dir = path.join(o.keep, 'tiles'), about = path.join(dir, 'about.json'), none = () => say('No map server answered, and no tiles came. Try again in a few minutes; what has already come is kept.'); fs.mkdirSync(dir, { recursive: true });
  if (!fs.existsSync(about) || Date.now() - fs.statSync(about).mtimeMs > 6048e5) { if (curl([FINISHED], half(about)) === '200') fs.renameSync(half(about), about); }
  let url = ''; try { url = JSON.parse(fs.readFileSync(about, 'utf8')).tiles[0]; } catch { none(); } const day = (url.match(/planet\/([^/]+)\//) || ['', 'map'])[1], at = (q) => path.join(dir, `${day}-${q.join('-')}.pbf`);
  const ask = ['-Z', '--parallel-max', '8', '-f', '-s', '-m', '100', '-A', 'town-drawing-tool']; for (const q of want) ask.push('-o', half(at(q)), ['{z}', '{x}', '{y}'].reduce((s, k, i) => s.replace(k, q[i]), url));
  try { execFileSync('curl', ask, { stdio: 'ignore' }); } catch { /* what came is looked at below */ }
  let came = 0; for (const q of want) if (fs.existsSync(half(at(q)))) { fs.renameSync(half(at(q)), at(q)); shelf.get(dir).set(q.join('-'), at(q)); came += 1; } if (!came) none(); return came;
}
// no map server answered: the finished tiles, all that are missing in one call. Which ones a wide view needs shows only while it is read
function tiled(o, what, box) {
  o.tiles = true; for (let round = 0; round < 4; round += 1) {
    const want = [], els = require('./town-tiles.js').read(what, box, (...q) => { const f = here(o, q); if (f) return fs.readFileSync(f); want.push(q); return null; }, { sea, area2: T.area2 });
    if (!want.length) return els; fetched(o, want);
  }
  return say('No map server answered, and no tiles came. Try again in a few minutes; what has already come is kept.');
}
const HOUSES = '(way[building];rel[building];way["building:part"];rel["building:part"];';
const DETAIL = `${HOUSES}way[highway];way[natural];rel[natural];way[landuse];rel[landuse];way[leisure];rel[leisure];way[waterway];rel[waterway];way[man_made];rel[man_made];node[man_made];way[railway];way[barrier~"wall|hedge"];way[amenity=parking];way[place=square];node[natural=tree];node[natural=volcano];);out geom qt;`;
// The land beyond the map of the streets, out to where a house is a dot: only from the finished tiles, which have it in a few seconds. Without them
// (no net, or a map from a file) the picture goes on with fields and trees and says so
function beyond(o, v, see) {
  const d0 = see.far * 0.88, d1 = see.depth(0.1) * 1.03, keys = new Map(), X = (lon) => (lon + 180) / 360 * 16384, Y = (lat) => (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * 16384;
  for (let d = d0; d <= d1; d += 150) for (let i = 0; i <= 24; i += 1) { const r = ((i / 24) * (v.W + 80) - 40 - v.x) / v.s / see.at(d).m, [la, lo] = o.back(r * see.R[0] + d * see.D[0], r * see.R[1] + d * see.D[1]), q = [14, Math.floor(X(lo)), Math.floor(Y(la))]; if (!keys.has(q.join())) keys.set(q.join(), q); }
  const want = [...keys.values()].slice(0, 90); try { fetched(o, want); o.far = true; } catch (e) { if (!e.plain) throw e; return null; } return require('./town-tiles.js').distant(want, (...q) => { const f = here(o, q); return f ? fs.readFileSync(f) : null; }, T.area2);
}
const LAND = '(way[highway~"motorway|trunk|primary|secondary|tertiary|unclassified|residential|track|living"];way[natural];rel[natural];way[landuse];rel[landuse];way[leisure~"park|golf|nature"];way[waterway];rel[waterway=riverbank];way[man_made~"pier|breakwater"];node[natural=volcano];node[man_made=lighthouse];way[railway=rail];);out geom qt;way[building];out tags bb qt;';

function png(b) { // 8 bits, three or four colours, not interlaced: all that these tiles are
  let p = 8, w = 0, h = 0, n = 3; const z = [];
  while (p < b.length) { const l = b.readUInt32BE(p), t = b.toString('latin1', p + 4, p + 8), d = b.subarray(p + 8, p + 8 + l); if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); n = d[9] === 6 ? 4 : 3; } if (t === 'IDAT') z.push(d); p += l + 12; }
  const r = zlib.inflateSync(Buffer.concat(z)), s = w * n, o = Buffer.alloc(s * h);
  for (let y = 0; y < h; y += 1) {
    const f = r[y * (s + 1)];
    for (let x = 0; x < s; x += 1) {
      const a = x >= n ? o[y * s + x - n] : 0, u = y ? o[(y - 1) * s + x] : 0, c = y && x >= n ? o[(y - 1) * s + x - n] : 0; let v = r[y * (s + 1) + 1 + x];
      if (f === 1) v += a; else if (f === 2) v += u; else if (f === 3) v += (a + u) >> 1; else if (f === 4) { const q = a + u - c, A = Math.abs(q - a), U = Math.abs(q - u), Q = Math.abs(q - c); v += A <= U && A <= Q ? a : U <= Q ? u : c; }
      o[y * s + x] = v;
    }
  }
  return { w, h, n, d: o };
}
const kept = new Map();
function tile(o, z, x, y) {
  const n = 2 ** z; if (y < 0 || y >= n) return null; x = ((x % n) + n) % n;
  const k = `${z}-${x}-${y}`; if (kept.has(k)) return kept.get(k);
  const dir = path.join(o.keep, 'heights'), to = path.join(dir, `${k}.png`); fs.mkdirSync(dir, { recursive: true });
  for (let i = 0; !fs.existsSync(to) && i < 3; i += 1) { if (i) wait(3 * i); if (curl([`${TILES}/${z}/${x}/${y}.png`], half(to)) === '200') fs.renameSync(half(to), to); }
  if (!fs.existsSync(to)) say('The heights did not come (Terrain Tiles). Try again; what has already come is kept.');
  const t = png(fs.readFileSync(to)); kept.set(k, t); return t;
}
// heights on a grid of `step` metres around the point; smoothed where it is flat, since the tiles still have roofs and trees in them
const fine = (o, box, step) => { const res = 156543 * Math.cos(o.lat * Math.PI / 180); return clamp(Math.min(Math.round(Math.log2(res / step) + 0.4), Math.floor(Math.log2(res * 256 * 6 / Math.max(box[2] - box[0], box[3] - box[1])))), 4, 15); };
// the pieces of the height map a grid will ask for, those that are not kept fetched all at once
function heights(o, all) {
  const dir = path.join(o.keep, 'heights'), ask = ['-Z', '--parallel-max', '8', '-f', '-s', '-m', '60', '-A', 'town-drawing-tool'], want = new Map(); fs.mkdirSync(dir, { recursive: true });
  for (const [box, step] of all) { const z = fine(o, box, step), n = 2 ** z, at = (x, y) => { const [la, lo] = o.back(x, y); return [((lo + 180) / 360) * n - 0.004, ((1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2) * n - 0.004]; }, a = at(box[0], box[3]), b = at(box[2] + step, box[1]); for (let x = Math.floor(a[0]); x <= Math.floor(b[0] + 0.008); x += 1) for (let y = Math.max(0, Math.floor(a[1])); y <= Math.min(n - 1, Math.floor(b[1] + 0.008)); y += 1) { const k = `${z}-${((x % n) + n) % n}-${y}`, to = path.join(dir, `${k}.png`); if (!fs.existsSync(to)) want.set(k, to); } }
  if (!want.size || want.size > 200) return; for (const [k, to] of want) ask.push('-o', half(to), `${TILES}/${k.replace(/-/g, '/')}.png`); try { execFileSync('curl', ask, { stdio: 'ignore' }); } catch { /* what is missing is asked for once more, one by one */ }
  for (const to of want.values()) if (fs.existsSync(half(to))) fs.renameSync(half(to), to);
}
function grid(o, box, step, given) {
  const [x0, y0, x1, y1] = box, nx = Math.ceil((x1 - x0) / step) + 1, ny = Math.ceil((y1 - y0) / step) + 1, h = new Float32Array(nx * ny);
  if (given != null) {
    const q = typeof given === 'object' ? given : null;
    for (let j = 0; j < ny; j += 1) for (let i = 0; i < nx; i += 1) {
      if (!q) { h[j * nx + i] = Number(given) || 0; continue; }
      const [la, lo] = o.back(x0 + i * step, y0 + j * step), a = clamp((lo - q.lon) / q.step, 0, q.nx - 1.001), b = clamp((la - q.lat) / q.step, 0, q.ny - 1.001), I = a | 0, J = b | 0, f = a - I, g = b - J, H = (u, v) => q.h[v * q.nx + u];
      h[j * nx + i] = (H(I, J) * (1 - f) + H(I + 1, J) * f) * (1 - g) + (H(I, J + 1) * (1 - f) + H(I + 1, J + 1) * f) * g;
    }
    return { x0, y0, s: step, nx, ny, h };
  }
  const z = fine(o, box, step), n = 2 ** z;
  const px = (a, b) => { const t = tile(o, z, Math.floor(a / 256), Math.floor(b / 256)); if (!t) return 0; const i = ((b % 256 | 0) * 256 + (((a % 256) + 256) % 256 | 0)) * t.n; return t.d[i] * 256 + t.d[i + 1] + t.d[i + 2] / 256 - 32768; };
  for (let j = 0; j < ny; j += 1) for (let i = 0; i < nx; i += 1) {
    const [la, lo] = o.back(x0 + i * step, y0 + j * step), a = ((lo + 180) / 360) * n * 256 - 0.5, b = ((1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2) * n * 256 - 0.5, I = Math.floor(a), J = Math.floor(b), f = a - I, g = b - J;
    h[j * nx + i] = (px(I, J) * (1 - f) + px(I + 1, J) * f) * (1 - g) + (px(I, J + 1) * (1 - f) + px(I + 1, J + 1) * f) * g;
  }
  if (step <= 12) { // roofs, ships and cranes stand up out of flat land: what is narrower than a block is taken away there
    const r = Math.max(2, Math.round(30 / step)), low = edge(edge(h, nx, ny, r, Math.min), nx, ny, r, Math.max), g = blur(low, nx, ny, r); for (let j = 0; j < ny; j += 1) for (let i = 0; i < nx; i += 1) { const k = j * nx + i, I = clamp(i, 1, nx - 2), J = clamp(j, 1, ny - 2), sl = Math.hypot(g[J * nx + I + 1] - g[J * nx + I - 1], g[(J + 1) * nx + I] - g[(J - 1) * nx + I]) / 2 / step; h[k] += (low[k] - h[k]) * (1 - clamp((sl - 0.13) / 0.12, 0, 1)) * (1 - clamp((h[k] - low[k] - 9) / 6, 0, 1)); }
  }
  const near = blur(h, nx, ny, Math.max(1, Math.round(7 / step))), wide = blur(h, nx, ny, Math.max(1, Math.round(26 / step)));
  for (let j = 0; j < ny; j += 1) for (let i = 0; i < nx; i += 1) {
    const k = j * nx + i, I = clamp(i, 1, nx - 2), J = clamp(j, 1, ny - 2), sl = Math.hypot(wide[J * nx + I + 1] - wide[J * nx + I - 1], wide[(J + 1) * nx + I] - wide[(J - 1) * nx + I]) / 2 / step, t = clamp((sl - 0.08) / 0.22, 0, 1);
    h[k] = wide[k] * (1 - t) + near[k] * t;
  }
  return { x0, y0, s: step, nx, ny, h };
}
function edge(h, nx, ny, r, f) { let a = h; for (const [n, m, at] of [[nx, ny, (i, j) => j * nx + i], [ny, nx, (i, j) => i * nx + j]]) { const b = new Float32Array(h.length); for (let j = 0; j < m; j += 1) for (let i = 0; i < n; i += 1) { let v = a[at(i, j)]; for (let q = Math.max(0, i - r); q <= Math.min(n - 1, i + r); q += 1) v = f(v, a[at(q, j)]); b[at(i, j)] = v; } a = b; } return a; }
function blur(h, nx, ny, r) { // three times a mean over 2r+1 cells is as good as a bell curve
  let a = Float32Array.from(h), b = new Float32Array(h.length);
  const pass = (n, m, at) => { for (let j = 0; j < m; j += 1) { let s = 0; for (let i = -r; i <= r; i += 1) s += a[at(clamp(i, 0, n - 1), j)]; for (let i = 0; i < n; i += 1) { b[at(i, j)] = s / (2 * r + 1); s += a[at(Math.min(n - 1, i + r + 1), j)] - a[at(Math.max(0, i - r), j)]; } } [a, b] = [b, a]; };
  for (let k = 0; k < 3; k += 1) { pass(nx, ny, (i, j) => j * nx + i); pass(ny, nx, (i, j) => i * nx + j); }
  return a;
}
const level = (G, x, y) => { const a = clamp((x - G.x0) / G.s, 0, G.nx - 1.001), b = clamp((y - G.y0) / G.s, 0, G.ny - 1.001), i = a | 0, j = b | 0, f = a - i, g = b - j, k = j * G.nx + i; return (G.h[k] * (1 - f) + G.h[k + 1] * f) * (1 - g) + (G.h[k + G.nx] * (1 - f) + G.h[k + G.nx + 1] * f) * g; };

// ---- the sun over that place at that hour: [height, direction] in degrees
function sun(o, hours) {
  const t = Date.parse(`${o.at}:00Z`) - o.zone * 36e5 + (hours || 0) * 36e5, d = t / 864e5 - 10957.5, R = Math.PI / 180, g = (357.529 + 0.98560028 * d) * R;
  const l = (280.459 + 0.98564736 * d + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * R, e = 23.439 * R, ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)), de = Math.asin(Math.sin(e) * Math.sin(l));
  const ha = ((18.697374558 + 24.06570982441908 * d) * 15 + o.lon) * R - ra, la = o.lat * R;
  return [Math.asin(Math.sin(la) * Math.sin(de) + Math.cos(la) * Math.cos(de) * Math.cos(ha)) / R, ((Math.atan2(Math.sin(ha), Math.cos(ha) * Math.sin(la) - Math.tan(de) * Math.cos(la)) / R + 180) % 360 + 360) % 360];
}

// ---- where the camera of the old panorama maps stands: near things all in one measure, behind the point the land runs away to a horizon
function camera(o, horizon, flat) {
  const [W, H] = o.size, s = W / o.wide, R = Math.PI / 180, K = Math.sin(o.tilt * R), Z = Math.cos(o.tilt * R), up = ((o.centre[1] - horizon) * H) / s;
  const v = { lat: o.lat, lon: o.lon, mx: o.mx, my: o.my, W, H, look: o.look, s, K, Z, x: o.centre[0] * W, y: o.centre[1] * H, z0: o.z0 || 0, b: 0, w: up * 0.8, L: 1, flat: flat || 0 };
  let a = up * 0.05, b = up * 200;
  for (let i = 0; i < 60; i += 1) { v.L = Math.sqrt(a * b); if (T.rows({ ...v, z0: 0 }).end * K < up) a = v.L; else b = v.L; }
  return v;
}

// ---- from the map to things that can be drawn. x goes east, y north, in metres from the point
function tidy(p, eps) { // without points that say nothing
  const q = p.filter((a, i) => { const b = p[(i + 1) % p.length]; return Math.hypot(a[0] - b[0], a[1] - b[1]) > 0.05; });
  for (let i = 0; i < q.length && q.length > 3;) { const a = q[(i + q.length - 1) % q.length], b = q[i], c = q[(i + 1) % q.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; if (Math.abs((c[0] - a[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (c[1] - a[1])) / l < eps) q.splice(i, 1); else i += 1; }
  return q;
}
const same = (a, b) => Math.abs(a[0] - b[0]) < 0.02 && Math.abs(a[1] - b[1]) < 0.02;
function join(ways) { // pieces of a line put end to end, in the direction they were drawn where that is possible
  const left = ways.filter((w) => w.length > 1).map((w) => w.slice()), out = [];
  const key = (p) => `${Math.round(p[0] * 20)},${Math.round(p[1] * 20)}`, ends = new Map(), used = new Set();
  left.forEach((w, i) => { for (const p of [w[0], w[w.length - 1]]) { const k = key(p); if (!ends.has(k)) ends.set(k, []); ends.get(k).push(i); } });
  left.forEach((w, i) => {
    if (used.has(i)) return; used.add(i); let r = w;
    for (let go = true; go && !same(r[0], r[r.length - 1]);) {
      go = false;
      for (const j of ends.get(key(r[r.length - 1])) || []) if (!used.has(j)) { used.add(j); const n = left[j]; r = r.concat((same(n[0], r[r.length - 1]) ? n : n.slice().reverse()).slice(1)); go = true; break; }
      if (!go) for (const j of ends.get(key(r[0])) || []) if (!used.has(j)) { used.add(j); const n = left[j]; r = (same(n[n.length - 1], r[0]) ? n : n.slice().reverse()).slice(0, -1).concat(r); go = true; break; }
    }
    out.push(r);
  });
  return out;
}
// the sea lies on the right of every coastline: cut the lines at the edge of a box and walk along the edge from where one ends to where the next begins
function sea(lines, [x0, y0, x1, y1]) {
  const per = (p) => (Math.abs(p[1] - y1) < 1e-6 ? p[0] - x0 : Math.abs(p[0] - x1) < 1e-6 ? x1 - x0 + y1 - p[1] : Math.abs(p[1] - y0) < 1e-6 ? x1 - x0 + y1 - y0 + x1 - p[0] : 2 * (x1 - x0) + y1 - y0 + p[1] - y0); // clockwise from the upper left
  const all = 2 * (x1 - x0 + y1 - y0), corners = [[x1, y1], [x1, y0], [x0, y0], [x0, y1]], inside = (p) => p[0] > x0 && p[0] < x1 && p[1] > y0 && p[1] < y1, whole = [], open = [];
  for (const l of lines) {
    if (same(l[0], l[l.length - 1]) && l.every(inside)) { whole.push(l); continue; }
    let run = null;
    for (let i = 0; i + 1 < l.length; i += 1) {
      const a = l[i], b = l[i + 1], d = [b[0] - a[0], b[1] - a[1]]; let t0 = 0, t1 = 1;
      for (const [p, q] of [[-d[0], a[0] - x0], [d[0], x1 - a[0]], [-d[1], a[1] - y0], [d[1], y1 - a[1]]]) { if (p === 0) { if (q < 0) t0 = 2; } else if (p < 0) t0 = Math.max(t0, q / p); else t1 = Math.min(t1, q / p); }
      if (t0 >= t1) { run = null; continue; }
      const at = (t) => { const p = [a[0] + d[0] * t, a[1] + d[1] * t]; return t === 0 || t === 1 ? p : [Math.abs(p[0] - x0) < 1e-6 ? x0 : Math.abs(p[0] - x1) < 1e-6 ? x1 : p[0], Math.abs(p[1] - y0) < 1e-6 ? y0 : Math.abs(p[1] - y1) < 1e-6 ? y1 : p[1]]; };
      if (!run) { run = [at(t0)]; if (t0 > 0) run.cut = true; }
      run.push(at(t1)); if (t1 < 1) { if (run.cut) open.push(run); run = null; }
    }
    // a line that begins inside the box is a ring that was cut somewhere: its first piece belongs behind its last
    if (run && same(l[0], l[l.length - 1])) { const first = [l[0]]; for (let i = 1; i < l.length && inside(l[i - 1]); i += 1) { first.push(l[i]); } const last = first[first.length - 1]; if (run.cut && !inside(last)) { const p = first[first.length - 2], t = Math.min(...[[last[0] - p[0], x0 - p[0], x1 - p[0]], [last[1] - p[1], y0 - p[1], y1 - p[1]]].map(([d, m, n]) => (d < 0 ? m / d : d > 0 ? n / d : 9))); const e = [p[0] + (last[0] - p[0]) * t, p[1] + (last[1] - p[1]) * t]; first[first.length - 1] = [clamp(e[0], x0, x1), clamp(e[1], y0, y1)]; const r = run.concat(first.slice(1)); open.push(r); } }
  }
  const rings = [], done = new Set();
  open.forEach((s, i) => {
    if (done.has(i)) return; let ring = [], k = i;
    for (let guard = 0; guard <= open.length; guard += 1) {
      done.add(k); ring = ring.concat(open[k]); const from = per(open[k][open[k].length - 1]); let best = null;
      open.forEach((n, j) => { if (done.has(j) && j !== i) return; const w = (per(n[0]) - from + all) % all; if (!best || w < best[0]) best = [w, j]; });
      if (!best) break;
      corners.map((c) => [(per(c) - from + all) % all, c]).filter((c) => c[0] < best[0]).sort((a, b) => a[0] - b[0]).forEach((c) => ring.push(c[1]));
      if (best[1] === i) break; k = best[1];
    }
    rings.push(ring);
  });
  const isles = whole.filter((r) => T.area2(r) > 0), lagoons = whole.filter((r) => T.area2(r) <= 0);
  if (!open.length && isles.length) rings.push([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]);
  return rings.length || lagoons.length ? [...rings, ...isles, ...lagoons] : null;
}

const WIDTH = { motorway: 16, trunk: 14, primary: 12, secondary: 10, tertiary: 8, residential: 6.5, unclassified: 6, living_street: 5, pedestrian: 5.5, service: 3.5, track: 2.6, footway: 2, cycleway: 2, path: 1.2, bridleway: 1.5, steps: 2.4 };
const WIND = 'water|bay|wetland';
function kindOf(t) {
  const n = t.natural, l = t.landuse, s = t.leisure;
  if (n === 'water' || t.waterway === 'riverbank' || t.waterway === 'dock' || l === 'reservoir' || l === 'basin') return 'water';
  if (/^(pier|quay)$/.test(t.man_made || '')) return 'pier';
  if (/^(breakwater|groyne)$/.test(t.man_made || '')) return 'mole';
  if (n === 'wood' || l === 'forest') return 'wood';
  if (n === 'scrub' || n === 'heath') return 'scrub';
  if (l === 'vineyard' || l === 'orchard' || l === 'plant_nursery') return 'rows';
  if (l === 'farmland' || l === 'allotments' || l === 'greenhouse_horticulture') return 'field';
  if (s === 'park' || s === 'garden' || s === 'golf_course' || l === 'cemetery' || l === 'village_green' || l === 'recreation_ground') return 'park';
  if (l === 'grass' || l === 'meadow' || l === 'flowerbed' || n === 'grassland' || n === 'fell') return 'grass';
  if (s === 'swimming_pool') return 'pool';
  if (n === 'beach' || n === 'sand') return 'sand';
  if (/^(bare_rock|scree|rock|shingle|stone|cliff)$/.test(n || '')) return n === 'cliff' ? '' : 'rock';
  if (n === 'glacier') return 'ice';
  if (s === 'pitch' || s === 'track') return 'pitch';
  if (t.place === 'square' || (t.highway === 'pedestrian' && t.area === 'yes') || t.amenity === 'parking') return 'plaza';
  return '';
}

function scene(o, els, coast, G, F, v, more) {
  const see = T.lens(v), land = o.wide > 3000, S = { b: [], areas: [], roads: [], rails: [], walls: [], trees: [], rows: [], bridges: [], points: [], streams: [], gully: [] };
  const at = (p) => [(p.lon - o.lon) * o.mx, (p.lat - o.lat) * o.my], line = (g) => (g || []).filter(Boolean).map(at), high = (x, y) => T.ground(G, F, x, y);
  const known = { height: 0, levels: 0, roof: 0, colour: 0 }, W = v.W, H = v.H, far = see.far * 0.9;
  const inView = (p, m) => { const r = see.r(p[0], p[1]), d = see.d(p[0], p[1]); if (d > far) return false; const k = see.at(d); return v.x + r * v.s * k.m > -m && v.x + r * v.s * k.m < W + m && v.y - k.y * v.s < H * 1.9 + m; };
  const seen = new Set(), number = (x) => { const n = parseFloat(String(x == null ? '' : x).replace(',', '.')); return Number.isFinite(n) ? (/'|ft/.test(String(x)) ? n * 0.3048 : n) : null; };
  const rings = (e) => {
    if (e.type === 'way') { const g = line(e.geometry); return g.length > 3 && same(g[0], g[g.length - 1]) ? [{ out: g.slice(0, -1), holes: [] }] : []; }
    const m = (e.members || []).filter((x) => x.type === 'way' && x.geometry), get = (inner) => join(m.filter((x) => (x.role === 'inner') === inner).map((x) => line(x.geometry))).filter((r) => r.length > 3 && same(r[0], r[r.length - 1])).map((r) => r.slice(0, -1));
    const outs = get(false).map((r) => ({ out: r, holes: [] })), ins = get(true);
    for (const h of ins) { const w = outs.find((q) => T.within(h[0], q.out)) || outs[0]; if (w) w.holes.push(h); }
    return outs;
  };
  for (const e of els) {
    const id = `${e.type[0]}${e.id}`, t = e.tags || {}; if (seen.has(id)) continue; seen.add(id);
    if (e.type === 'node') { const p = at(e); if (!inView(p, 60)) continue; if (t.natural === 'tree') S.trees.push([...p, number(t.height) || 0, /palm|phoenix|washingtonia/i.test(`${t.species || ''} ${t.genus || ''} ${t.leaf_type || ''} ${t['species:en'] || ''} ${t.taxon || ''}`) ? 'palm' : t.leaf_type === 'needleleaved' ? 'needle' : '']); else if (t.man_made || t.natural === 'volcano') S.points.push({ id, p, k: t.man_made || 'volcano', n: t.name || '', h: number(t.height), active: /active/.test(t['volcano:status'] || '') }); continue; }
    const part = t['building:part'] && t['building:part'] !== 'no', house = (t.building && t.building !== 'no') || part;
    if (house) {
      if (t.location === 'underground' || number(t.layer) < 0 || t.building === 'roof' && land) continue;
      let shapes = e.geometry || e.members ? rings(e) : [];
      if (!shapes.length && e.bounds) { const b = e.bounds, p = at({ lat: (b.minlat + b.maxlat) / 2, lon: (b.minlon + b.maxlon) / 2 }), w = Math.max(4, (b.maxlon - b.minlon) * o.mx * 0.42), l = Math.max(4, (b.maxlat - b.minlat) * o.my * 0.42); shapes = [{ out: [[p[0] - w, p[1] - l], [p[0] + w, p[1] - l], [p[0] + w, p[1] + l], [p[0] - w, p[1] + l]], holes: [] }]; }
      for (const s of shapes) {
        const p = tidy(s.out, 0.3); if (p.length < 3) continue; const a = Math.abs(T.area2(p) / 2); if (a < 7 || !p.some((q) => inView(q, 40))) continue;
        const b = { i: id, p, c: s.holes.map((h) => tidy(h, 0.3)).filter((h) => Math.abs(T.area2(h) / 2) > 7), a, n: t.name || '', k: t.building && t.building !== 'yes' ? t.building : t['building:part'] || '', part: part && !t.building };
        if (/church|cathedral|chapel|mosque|temple|shrine|basilica|synagogue/.test(b.k) || t.amenity === 'place_of_worship') b.holy = 1; if (/tower|minaret|campanile|bell_tower|steeple/.test(`${b.k} ${t.man_made || ''} ${t['tower:type'] || ''}`)) b.tower = 1; if (t.historic || t.tourism || t.wikidata || t.heritage) b.old = 1;
        b.h = number(t.height); b.lv = number(t['building:levels']); b.low = number(t.min_height) || (number(t['building:min_level']) || 0) * 3.1; b.rh = number(t['roof:height']); b.rlv = number(t['roof:levels']) || 0; b.rs = t['roof:shape'] || ''; b.across = t['roof:orientation'] === 'across' ? 1 : 0;
        b.wc = colour(t['building:colour'] || t['building:color']); b.rc = colour(t['roof:colour'] || t['roof:color']); b.mat = t['building:material'] || ''; b.rm = t['roof:material'] || '';
        if (b.h > 400) b.h = null;
        if (b.h) known.height += 1; else if (b.lv) known.levels += 1; if (b.rs) known.roof += 1; if (b.wc || b.rc) known.colour += 1; S.b.push(b);
      }
      if (!t.highway) continue;
    }
    if (t.natural === 'coastline' || t.indoor || number(t.layer) < 0 && t.tunnel) continue;
    const g = e.type === 'way' ? line(e.geometry) : [], k = kindOf(t);
    if (k) {
      const R = rings(e);
      if (!R.length && (k === 'pier' || k === 'mole') && g.length > 1) R.push({ out: ribbon(g, number(t.width) || (t.man_made === 'pier' ? 2.4 : 7)), holes: [] });
      for (const r of R) if (r.out.some((q) => inView(q, 200)) || Math.abs(T.area2(r.out)) > 8e4) S.areas.push({ k, r: [r.out, ...r.holes], a: Math.abs(T.area2(r.out) / 2), river: /river|canal|stream/.test(t.water || '') || t.waterway === 'riverbank' ? 1 : 0, park: t.amenity === 'parking' ? 1 : 0, id });
      if (R.length) continue;
    }
    if (g.length < 2 || !g.some((q) => inView(q, 120))) continue;
    if (t.natural === 'tree_row') { S.rows.push(g); continue; }
    if (t.barrier && /wall|hedge/.test(t.barrier)) { S.walls.push({ g, k: t.barrier, h: number(t.height) || (t.barrier === 'city_wall' ? 7 : t.barrier === 'hedge' ? 1.3 : 1.8), w: number(t.width) || (t.barrier === 'city_wall' ? 2 : 0.6) }); continue; }
    if (t.waterway && /river|stream|canal/.test(t.waterway) && !t.tunnel) { const w = number(t.width) || { river: 9, canal: 7, stream: 1.8 }[t.waterway]; if (w < 4 && !land) S.gully.push(g); else S.streams.push({ g, w }); continue; } // a brook is not seen from above: what one sees is the green along it
    if (t.railway && /^(rail|tram|light_rail|narrow_gauge|funicular)$/.test(t.railway)) { if (t.tunnel) continue; if (t.bridge && t.bridge !== 'no') S.bridges.push({ g, w: 5, id }); S.rails.push(g); continue; }
    if (t.highway && !/^(corridor|elevator|construction|proposed|platform|via_ferrata)$/.test(t.highway)) {
      if (t.tunnel && t.tunnel !== 'no' || String(t.level || '0')[0] === '-') continue;
      const w = (WIDTH[t.highway.replace('_link', '')] || 3) * (land ? 0.8 : 1), bridge = t.bridge && t.bridge !== 'no' || t.man_made === 'pier';
      if (bridge && !land) S.bridges.push({ g, w: Math.max(2.4, w * 1.25), id, n: t.name || '' }); else S.roads.push({ g, w: number(t.width) && number(t.width) < 40 ? number(t.width) : w, k: t.highway });
    }
  }
  // where the parts of a building are drawn one by one, its outline is left out
  const parts = S.b.filter((b) => b.part);
  if (parts.length) S.b = S.b.filter((b) => { if (b.part) return true; let sum = 0; for (const q of parts) { const c = T.middle(q.p); if (Math.abs(c[0] - b.p[0][0]) < 300 && T.within(c, b.p)) { sum += q.a; if (!q.n) q.n = b.n; q.whole = b.i; if (b.holy) q.holy = 1; q.wc = q.wc || b.wc; q.rc = q.rc || b.rc; } } return sum < b.a * 0.55; });
  const box = [G.x0 - 1, G.y0 - 1, G.x0 + G.nx * G.s + 1, G.y0 + G.ny * G.s + 1], wide = [-o.sea, -o.sea, o.sea, o.sea], quay = new Set(); S.rails = join(S.rails).filter((g) => land || g.reduce((s, p, i) => (i ? s + Math.hypot(p[0] - g[i - 1][0], p[1] - g[i - 1][1]) : 0), 0) > 220); // a scrap of rail between two tunnels explains nothing
  const near9 = (x, y, fn) => { for (let i = -1; i < 2; i += 1) for (let j = -1; j < 2; j += 1) fn(`${Math.floor(x / 9) + i},${Math.floor(y / 9) + j}`); }; for (const g of [...S.b.map((b) => b.p), ...S.roads.filter((r) => r.w > 4).map((r) => r.g), ...S.areas.filter((a) => /pier|plaza|sand/.test(a.k)).map((a) => a.r[0])]) g.forEach((p, i) => { const q = g[(i + 1) % g.length], n = Math.min(60, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 7)) || 1; for (let j = 0; j < n; j += 1) near9(p[0] + ((q[0] - p[0]) * j) / n, p[1] + ((q[1] - p[1]) * j) / n, (k) => quay.add(k)); });
  const natural = (p) => Math.hypot(p[0], p[1]) < 2500 && !quay.has(`${Math.floor(p[0] / 9)},${Math.floor(p[1] / 9)}`); if (!land) for (const a of S.areas) if (a.k === 'mole' || a.k === 'rock') a.r = a.r.map((g) => ragged([...g, g[0]], natural).slice(0, -1));
  const shore = join(coast.map((e) => line(e.geometry))).map((g) => (land ? g : ragged(g, natural))), wet = sea(shore, wide); if (wet) S.areas.push({ k: 'sea', r: wet, a: 1e12 });
  S.sea = wet ? o.sea : 1e9;
  if (o.fill && !land) { const f = filled(o, S, inView); S.filled = f.length; S.b.push(...f); }
  waters(S, G); S.count = S.b.length; if (o.plots && !land) S.b = S.b.flatMap((b) => plots(b, o.plots)); if (!land) { const w = usual(S); S.b = S.b.flatMap((b) => { const q = b.whole || b.plan ? [b] : broken(o, b, w); if (q.length > 1) S.broken = (S.broken || 0) + 1; return q; }); seat(S, G); }
  if (!land) distant(S, more, els, { at, see, rings, line, number, near: see.far * 0.9, dH: see.depth(0.1), o });
  // heights and roofs that the map does not have: from the neighbours, then from what was wished, then from habit
  const cell = new Map(), near = (b) => { const c = T.middle(b.p), out = []; for (let i = -1; i < 2; i += 1) for (let j = -1; j < 2; j += 1) for (const q of cell.get(`${Math.floor(c[0] / 90) + i},${Math.floor(c[1] / 90) + j}`) || []) out.push(q); return out; };
  for (const b of S.b) if (b.a > 40 && !b.tower && !b.holy && (b.h || b.lv)) { const c = T.middle(b.p), k = `${Math.floor(c[0] / 90)},${Math.floor(c[1] / 90)}`; if (!cell.has(k)) cell.set(k, []); cell.get(k).push(b.h || b.lv * 3.1 + 0.8); }
  const guess = { height: 0, byNeighbours: 0 };
  for (const b of S.b) {
    const r = T.rng(T.seed(b.i)), z = b.p.map((q) => high(q[0], q[1])); b.z0 = Math.min(...z); b.z1 = Math.max(...z); b.known = !!(b.h || b.lv); b.total = !!b.h;
    if (!b.h && b.lv) b.h = (b.lv + b.rlv * 0.7) * 3.1 + 0.8;
    if (!b.h) {
      if (!/_\d+_[1-9]\d*$|_1_0$/.test(b.i)) guess.height += 1; const n = b.a > 40 && !o.storey ? near(b).sort((p, q) => p - q) : [];
      if (b.tower) b.h = clamp(Math.sqrt(b.a) * 4.5, 12, 40); else if (b.holy) b.h = o.roof === 'flat' || /mosque/.test(b.k) ? clamp(Math.sqrt(b.a) * 0.2, 5, 9) : clamp(T.frame(b.p).lv * 0.7, 5, 22); else if (b.a < 26 || /garage|shed|hut|carport|roof|greenhouse|kiosk/.test(b.k)) b.h = 2.7 + r() * 0.8;
      else if (n.length > 2) { b.h = n[Math.floor(n.length * (0.25 + r() * 0.5))]; guess.byNeighbours += 1; } else { const st = o.storey || (land ? 2 : 2.4); b.h = Math.max(1, Math.round(st + (r() - 0.5) * (st > 2.5 ? 1.8 : 1.2))) * 3.1 + 0.8 + r() * 0.8; if (b.a > 1500) b.h = Math.min(b.h, 11); }
    }
    b.h = Math.round(b.h * 10) / 10;
  }
  return { S, known, guess, high, inView, land };
}
// a natural shore is mapped with a point every ten metres: between them it is broken up, the same at every call
function ragged(g, natural) {
  const out = [g[0]]; for (let i = 0; i + 1 < g.length; i += 1) { const a = g[i], b = g[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.min(80, Math.floor(l / 2.6)), r = T.rng(Math.round(Math.abs(a[0] * 7 + a[1] * 13)) + 3), high = Math.min(1.7, l * 0.13); let s = 0; for (let j = 1; j < n; j += 1) { const t = j / n, p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; if (!natural(p)) continue; s = s * 0.45 + (r() - 0.5) * 2 * high; out.push([p[0] - ((b[1] - a[1]) / l) * s, p[1] + ((b[0] - a[0]) / l) * s]); } out.push(b); } return out;
}
// one outline in the map is often a whole row: cut across its long side it becomes the houses that stand there
function cut(p, nx, ny, c) { const out = []; p.forEach((a, i) => { const b = p[(i + 1) % p.length], u = a[0] * nx + a[1] * ny - c, w = b[0] * nx + b[1] * ny - c; if (u <= 0) out.push(a); if (u < 0 !== w < 0 && u !== w) { const t = u / (u - w); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } }); return out; }
function plots(b, w) {
  if (b.holy || b.tower || b.part || b.c.length || b.rs === 'dome' || b.a < w * w * 2 || b.k === 'filled') return [b]; const f = T.frame(b.p), r = T.rng(T.seed(b.i)), C = Math.cos(f.ang), D = Math.sin(f.ang), rows = f.lv > w * 2.7 ? 2 : 1, n = Math.max(1, Math.round(f.lu / w)); if (n * rows < 2 || n * rows > 40) return [b]; const at = [f.u0]; for (let i = 1; i < n; i += 1) at.push(f.u0 + (f.lu * (i + (r() - 0.5) * 0.45)) / n); at.push(f.u1); const out = [];
  for (let k = 0; k < rows; k += 1) { const v = f.v0 + f.lv * (rows === 1 ? 1 : 0.5 + (r() - 0.5) * 0.1), half = rows === 1 ? b.p : k ? cut(b.p, D, -C, -v) : cut(b.p, -D, C, v); for (let i = 0; i < n; i += 1) { const p = tidy(cut(cut(half, C, D, at[i + 1]), -C, -D, -at[i]), 0.25), a = Math.abs(T.area2(p) / 2); if (p.length < 3 || a < 9) continue; out.push({ ...b, i: `${b.i}_${k}_${i}`, whole: b.i, plan: b.p, p, a, n: out.length ? '' : b.n, h: b.h ? b.h * (0.92 + r() * 0.14) : b.h, lv: b.h ? null : b.lv && Math.max(1, b.lv + (r() < 0.25 ? -1 : 0)), wc: r() < 0.6 ? '' : b.wc }); } }
  return out.length ? out : [b];
}
// what is usual there: the narrow side of the houses and their ground, in the middle of all that are neither sheds nor halls
function usual(S) { const a = S.b.filter((b) => b.a > 40 && b.a < 600).map((b) => [T.frame(b.p).lv, b.a]); if (a.length < 9) return { w: 9, a: 110 }; const mid = (i) => a.map((q) => q[i]).sort((p, q) => p - q)[a.length >> 1]; return { w: clamp(mid(0), 6, 13), a: clamp(mid(1), 60, 260) }; }
// An outline that would stand there as one slab. A gabled roof of more than 25 m becomes houses side by side; a large flat one, of which the map says
// nothing but "building" and gives no height, is divided as its neighbours are, round the yards it has
function broken(o, b, usual) {
  if (b.holy || b.tower || b.part || b.k === 'filled' || /dome|onion|cone|round|pyramid|skillion|mansard/.test(b.rs)) return [b]; const f = T.frame(b.p), r = T.rng(T.seed(b.i) + 9), tall = b.h || (b.lv || 0) * 3.1, flat = b.rs === 'flat' || (!b.rs && (o.roof === 'flat' || (f.lv > 26 && f.fill < 0.8) || b.a > 2600 || tall > 27)), mere = !b.k && !b.n && !b.old, out = [], kin = r() < 0.5;
  const add = (p, c, ridge) => { const a = Math.abs(T.area2(p) / 2); if (p.length < 3 || a < 14) return; out.push({ ...b, i: `${b.i}_0_${out.length}`, whole: b.i, plan: b.p, p, c, a, n: out.length ? '' : b.n, h: b.h ? b.h * (0.93 + r() * 0.12) : null, lv: b.h || !b.lv ? null : Math.max(1, b.lv - (r() < 0.2 ? 1 : 0)), across: ridge, wc: b.wc, rc: b.rc }); };
  if (flat) {
    if (!mere || b.h || (b.lv || 0) > 3 || b.a < Math.max(420, usual.a * 3.5)) return [b]; const side = clamp(Math.sqrt(usual.a) * 1.25, 10, 18), C = Math.cos(f.ang), D = Math.sin(f.ang), hole = b.c.map((h) => { const u = h.map((q) => q[0] * C + q[1] * D), w = h.map((q) => q[1] * C - q[0] * D); return [Math.min(...u) - 1.5, Math.max(...u) + 1.5, Math.min(...w) - 1.5, Math.max(...w) + 1.5]; });
    const part = (p, u0, u1, v0, v1, mine, deep) => { // cut where no yard lies, nearest to the middle, the longer side first
      const go = deep < 9 && (u1 - u0) * (v1 - v0) > side * side * 1.7 ? [[u0, u1, 0], [v0, v1, 2]].sort((a, b) => b[1] - b[0] - a[1] + a[0]) : []; for (const [a, e, k] of go) { if (e - a < side * 1.5) continue; const at = (a + e) / 2 + (r() - 0.5) * side * 0.5; let best = null; for (let x = a + side * 0.6; x < e - side * 0.6; x += 0.7) if (!mine.some((i) => x > hole[i][k] && x < hole[i][k + 1]) && (best == null || Math.abs(x - at) < Math.abs(best - at))) best = x; if (best == null) continue;
        const nx = k ? -D : C, ny = k ? C : D, low = mine.filter((i) => hole[i][k] < best), high = mine.filter((i) => hole[i][k] >= best); if (k) { part(cut(p, nx, ny, best), u0, u1, v0, best, low, deep + 1); part(cut(p, -nx, -ny, -best), u0, u1, best, v1, high, deep + 1); } else { part(cut(p, nx, ny, best), u0, best, v0, v1, low, deep + 1); part(cut(p, -nx, -ny, -best), best, u1, v0, v1, high, deep + 1); } return; }
      add(tidy(p, 0.25), mine.map((i) => b.c[i]), 0); }; part(b.p, f.u0, f.u1, f.v0, f.v1, b.c.map((h, i) => i), 0);
    return out.length > 1 ? out : [b];
  }
  if (o.roof === 'hip' || f.lu < 25 || b.c.length || b.rs && b.rs !== 'gabled') return [b]; const wings = f.fill > 0.86 || b.p.length === 4 ? [b.p] : f.straight > 0.82 ? T.wings(b.p, f) : []; if (!wings.length) return [b]; let long = 0;
  for (const p of wings) { const g = T.frame(p), C = Math.cos(g.ang), D = Math.sin(g.ang), n = g.lu > 25 ? Math.max(2, Math.round(g.lu / Math.max(o.plots || 0, usual.w * (0.95 + r() * 0.5), g.lv * 0.62))) : 1, at = [g.u0]; if (n > 1) long += 1; for (let i = 1; i < n; i += 1) at.push(g.u0 + (g.lu * (i + (r() - 0.5) * 0.3)) / n); at.push(g.u1); for (let i = 0; i < n; i += 1) { const w = at[i + 1] - at[i]; add(n > 1 ? tidy(cut(cut(p, C, D, at[i + 1]), -C, -D, -at[i]), 0.25) : p, [], n > 1 && w < g.lv && (kin || r() < 0.6) ? 1 : 0); } }
  return long && out.length > 1 ? out : [b];
}
// what stands beyond the last street, as numbers: roofs as [x, y, half length, half width, direction, height], and the ground they stand on
function distant(S, more, els, { at, see, rings, line, number, near, dH, o }) {
  const far = [], D = see.D, trim = (g) => cut(g, -D[0], -D[1], -near), roof = (p, h) => { if (p.length < 3) return; const f = T.frame(p), c = f.mid; if (Math.min(...p.map((q) => see.d(...q))) <= near || see.d(...c) > dH || f.lu * f.lv < 24) return; far.push(...[c[0], c[1], f.lu / 2, f.lv / 2, f.ang, h || 6 + (Math.abs(Math.round(c[0] * 7 + c[1] * 3)) % 5)].map((x, i) => Math.round(x * (i === 4 ? 1000 : 10)) / (i === 4 ? 1000 : 10))); };
  if (!more) { for (const e of els) if (e.tags && e.tags.building && (e.geometry || e.members)) for (const r of rings(e)) roof(r.out, number(e.tags.height) || (number(e.tags['building:levels']) || 0) * 3.1); } else {
    S.farRoads = []; const areas = [];
    for (const e of more) { const g = e.g.map(line); if (e.kind === 'house') { roof(g[0], e.tags.h); continue; } if (e.kind === 'way') { for (const q of g) { let run = []; for (const p of q) { if (see.d(...p) > near) run.push(p); else { if (run.length > 1) S.farRoads.push({ g: run, w: (WIDTH[e.tags.highway] || 5) * 1.1 }); run = []; } } if (run.length > 1) S.farRoads.push({ g: run, w: (WIDTH[e.tags.highway] || 5) * 1.1 }); } continue; } const k = e.tags.town ? 'town' : kindOf(e.tags), r = g.map(trim).filter((q) => q.length > 2); if (k && r.length && k !== 'pier') areas.push({ k, r, a: r.reduce((s, q) => s + Math.abs(T.area2(q) / 2), 0), far: 1, river: 1 }); }
    S.areas.push(...areas);
  }
  S.far = far; S.farKnown = !!more;
}
// a house on a slope stands on a terrace of its own: the ground is levelled under it, or the hill would run through its windows
function seat(S, G) {
  const sum = new Float32Array(G.h.length), all = new Float32Array(G.h.length), q = Math.ceil(2.2 / G.s) + 1; for (const b of S.b) { const z = b.p.map((p) => level(G, p[0], p[1])), low = Math.min(...z), top = Math.max(...z); if (top - low < 0.8 || b.low) continue; const to = low * 0.55 + top * 0.45, x = b.p.map((p) => (p[0] - G.x0) / G.s), y = b.p.map((p) => (p[1] - G.y0) / G.s), P = b.p.map((p, i) => [x[i], y[i]]); for (let j = Math.max(0, Math.floor(Math.min(...y)) - q); j <= Math.min(G.ny - 1, Math.ceil(Math.max(...y)) + q); j += 1) for (let i = Math.max(0, Math.floor(Math.min(...x)) - q); i <= Math.min(G.nx - 1, Math.ceil(Math.max(...x)) + q); i += 1) { let e = T.within([i, j], P) ? 0 : 1e9; if (e) P.forEach((a, k) => { const c = P[(k + 1) % P.length], dx = c[0] - a[0], dy = c[1] - a[1], t = clamp(((i - a[0]) * dx + (j - a[1]) * dy) / (dx * dx + dy * dy || 1), 0, 1); e = Math.min(e, Math.hypot(i - a[0] - dx * t, j - a[1] - dy * t)); }); const w = clamp(1.6 - (e * G.s) / 2.4, 0, 1); if (w > 0) { sum[j * G.nx + i] += w * to; all[j * G.nx + i] += w; } } }
  for (let k = 0; k < G.h.length; k += 1) if (all[k]) { const w = Math.min(1, all[k]); G.h[k] = G.h[k] * (1 - w) + (sum[k] / all[k]) * w; }
}
// some countries count their heights from another nought (Iceland: 66 m): then the whole shore stands high above the sea, and the coarse
// heights, which come from somebody else, know nothing of it. Gives what has to be taken off
function drift(o, coast, G, E) {
  const x1 = G.x0 + (G.nx - 1) * G.s, y1 = G.y0 + (G.ny - 1) * G.s, wet = sea(join(coast.map((e) => (e.geometry || []).filter(Boolean).map((p) => [(p.lon - o.lon) * o.mx, (p.lat - o.lat) * o.my]))), [G.x0 - 1, G.y0 - 1, x1 + 1, y1 + 1]); if (!wet) return 0;
  const w = new Uint8Array(G.nx * G.ny), shore = [], diff = []; sweep(wet, G, (k) => { w[k] = 1; }); const q = Math.max(1, Math.round(16 / G.s)), mid = (a) => a.sort((p, r) => p - r);
  for (let j = q; j < G.ny - q; j += 1) for (let i = q; i < G.nx - q; i += 1) { const k = j * G.nx + i; if (w[k]) continue; if (w[k - q] || w[k + q] || w[k - q * G.nx] || w[k + q * G.nx]) shore.push(G.h[k]); if (i % 9 === 0 && j % 9 === 0) diff.push(G.h[k] - level(E, G.x0 + i * G.s, G.y0 + j * G.s)); }
  if (shore.length < 80) return 0; mid(shore); const at = (q) => shore[Math.floor(shore.length * q)], low = at(0.3); // some cells of the shore are already sea; a true cliff coast is uneven, another nought is not
  return low > 12 && at(0.75) - low < 10 && mid(diff)[diff.length >> 1] > 20 ? low - 2 : 0;
}
// every cell of a grid that lies in these rings
function sweep(rings, G, fn) { for (let j = 0; j < G.ny; j += 1) { const y = G.y0 + j * G.s, x = []; for (const g of rings) for (let i = 0; i < g.length; i += 1) { const a = g[i], b = g[(i + 1) % g.length]; if (a[1] > y !== b[1] > y) x.push(a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0])); } x.sort((a, b) => a - b); for (let q = 0; q + 1 < x.length; q += 2) for (let i = Math.max(0, Math.ceil((x[q] - G.x0) / G.s)); i <= Math.min(G.nx - 1, Math.floor((x[q + 1] - G.x0) / G.s)); i += 1) fn(j * G.nx + i, i, j); } }
// houses for blocks that the map leaves empty: along the nearest street, wall to wall, some with a yard
function filled(o, S, inView) {
  const c = 1.5, R = 1100, n = Math.ceil((2 * R) / c), G = { x0: -R, y0: -R, s: c, nx: n, ny: n }, full = new Uint8Array(n * n), near = new Uint8Array(n * n), out = []; const put = (x, y, r, a, v) => { const q = Math.ceil(r / c), I = Math.round((x + R) / c), J = Math.round((y + R) / c); for (let j = Math.max(0, J - q); j <= Math.min(n - 1, J + q); j += 1) for (let i = Math.max(0, I - q); i <= Math.min(n - 1, I + q); i += 1) if (Math.hypot(i - I, j - J) * c <= r) a[j * n + i] = v; };
  for (const b of S.b) sweep([b.p], G, (k) => { full[k] = 1; }); for (const a of S.areas) if (!/field|rows|scrub/.test(a.k)) sweep(a.r, G, (k) => { full[k] = 1; });
  const segs = new Map(); for (const r of S.roads) for (let i = 0; i + 1 < r.g.length; i += 1) { const a = r.g[i], b = r.g[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let t = 0; t <= l; t += 1.4) { const x = a[0] + ((b[0] - a[0]) * t) / (l || 1), y = a[1] + ((b[1] - a[1]) * t) / (l || 1); put(x, y, Math.min(r.w, 7) / 2 + 0.6, full, 1); const k = `${Math.floor(x / 20)},${Math.floor(y / 20)}`; if (!segs.has(k)) segs.set(k, []); if (t % 7 < 1.4) segs.get(k).push([x, y, Math.atan2(b[1] - a[1], b[0] - a[0])]); } }
  for (const b of S.b) put(...T.middle(b.p), 75, near, 1);
  const street = (x, y) => { let best = null; for (let i = -2; i < 3; i += 1) for (let j = -2; j < 3; j += 1) for (const s of segs.get(`${Math.floor(x / 20) + i},${Math.floor(y / 20) + j}`) || []) { const d = Math.hypot(s[0] - x, s[1] - y); if (!best || d < best[0]) best = [d, s[2]]; } return best; };
  for (const [w, l] of [[17, 15], [13, 12], [10, 9], [7.5, 7], [5.5, 5]]) for (let y = -R + 12; y < R - 12; y += 3) for (let x = -R + 12; x < R - 12; x += 3) {
    const I = Math.round((x + R) / c), J = Math.round((y + R) / c); if (full[J * n + I] || !near[J * n + I] || !inView([x, y], 30)) continue; const s = street(x, y); if (!s || s[0] > 42) continue; const a = s[1], C = Math.cos(a), D = Math.sin(a); let ok = true;
    for (let u = -w / 2; u <= w / 2 && ok; u += 1.3) for (let v = -l / 2; v <= l / 2; v += 1.3) if (full[Math.round((y + u * D + v * C + R) / c) * n + Math.round((x + u * C - v * D + R) / c)]) { ok = false; break; } if (!ok) continue;
    const q = T.rng(Math.round(x * 13 + y * 7 + 9e4)), box = (k) => [[-w, -l], [w, -l], [w, l], [-w, l]].map(([p, r]) => [x + (p * C - r * D) * k / 2, y + (p * D + r * C) * k / 2]), p = box(1.02); sweep([p], G, (k) => { full[k] = 1; }); out.push({ i: `f${Math.round(x)}_${Math.round(y)}`, p, c: w > 12 && q() < 0.75 ? [box(0.36)] : [], a: w * l, n: '', k: 'filled', rs: '', wc: '', rc: '', mat: '', rm: '', low: 0, rlv: 0 });
  }
  return out;
}
// how high every water stands: the sea at nothing, a lake level, a river as the land goes. A built-up shore and a beach are drawn down to it,
// since the heights know only a slope where there is a quay
function waters(S, G) {
  const n = G.nx * G.ny, lev = new Float32Array(n).fill(NaN), far = new Float32Array(n).fill(1e9), soft = new Uint8Array(n);
  const cells = (rings, fn) => sweep(rings, G, fn);
  const wet = S.areas.filter((a) => a.k === 'sea' || a.k === 'water').sort((a, b) => b.a - a.a).concat(S.streams.filter((t) => t.w >= 5).map((t) => ({ r: [ribbon(t.g, Math.max(t.w, G.s * 1.5))], river: 1 })));
  const low = (i, j) => { let m = 1e9; for (let b = -4; b < 5; b += 1) for (let a = -4; a < 5; a += 1) m = Math.min(m, G.h[clamp(j + b, 0, G.ny - 1) * G.nx + clamp(i + a, 0, G.nx - 1)]); return m; };
  for (const a of wet) { if (a.k === 'sea') { cells(a.r, (k) => { lev[k] = 0; far[k] = 0; }); continue; } const h = []; cells(a.r, (k) => h.push(G.h[k])); if (!h.length) { const c = T.middle(a.r[0]), z = level(G, c[0], c[1]); a.r[0].forEach((p) => { const k = Math.round((p[1] - G.y0) / G.s) * G.nx + Math.round((p[0] - G.x0) / G.s); if (k >= 0 && k < n && far[k] > 0) { lev[k] = z; far[k] = 0; } }); continue; } h.sort((x, y) => x - y); const z = h[Math.floor(h.length * 0.25)], runs = a.river || h[Math.floor(h.length * 0.85)] - z > 5; cells(a.r, (k, i, j) => { lev[k] = runs ? Math.max(low(i, j), G.h[k] - 3) : z; far[k] = 0; }); }
  const reach = 70 / G.s; for (const [from, to, d] of [[0, n, 1], [n - 1, -1, -1]]) for (let k = from; k !== to; k += d) { const i = k % G.nx; for (const [q, l] of [[-d, 1], [-d * G.nx, 1], [-d * G.nx - 1, 1.4], [-d * G.nx + 1, 1.4]]) { const m = k + q; if (m < 0 || m >= n || Math.abs((m % G.nx) - i) > 1) continue; if (far[m] + l < far[k] && far[m] + l < reach) { far[k] = far[m] + l; lev[k] = lev[m]; } } }
  for (const a of S.areas) if (a.k === 'sand' || a.k === 'pier' || a.k === 'mole') cells(a.r, (k) => { soft[k] = 1; }); for (const b of S.b) { const c = T.middle(b.p), r = Math.ceil((Math.sqrt(b.a) * 0.6 + 14) / G.s), I = Math.round((c[0] - G.x0) / G.s), J = Math.round((c[1] - G.y0) / G.s); for (let j = Math.max(0, J - r); j <= Math.min(G.ny - 1, J + r); j += 1) for (let i = Math.max(0, I - r); i <= Math.min(G.nx - 1, I + r); i += 1) if (!soft[j * G.nx + i]) soft[j * G.nx + i] = 2; }
  for (let k = 0; k < n; k += 1) if (far[k] < 1e9) { const m = far[k] * G.s; if (m === 0) G.h[k] = lev[k]; else if (soft[k]) { const to = lev[k] + (soft[k] === 1 ? 0.6 + m * 0.07 : 1.8 + Math.max(0, m - 8) ** 1.25 * 0.16), over = G.h[k] - to; if (over > 0) G.h[k] -= over * (soft[k] === 1 ? 1 : 1 - clamp((over - 6) / 5, 0, 1)); } } // a town on a rock keeps its rock
  const h = blur(G.h, G.nx, G.ny, 1); for (let k = 0; k < n; k += 1) if (far[k] > 0 && far[k] < 1e9 && soft[k]) G.h[k] = h[k];
  G.lev = Array.from(lev, (x, k) => (far[k] * G.s < Math.max(9, G.s * 2.2) ? Math.round(x * 10) / 10 : null));
}
function ribbon(g, w) { const l = [], r = []; g.forEach((p, i) => { const a = g[Math.max(0, i - 1)], b = g[Math.min(g.length - 1, i + 1)], q = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, x = (-(b[1] - a[1]) / q) * w / 2, y = ((b[0] - a[0]) / q) * w / 2; l.push([p[0] + x, p[1] + y]); r.unshift([p[0] - x, p[1] - y]); }); return [...l, ...r]; }

// ---- a place for every sign: beside its point, on no other sign, on no other point, inside the picture
function signs(o, v, high) {
  const see = T.lens(v), [W, H] = o.size, font = o.signFont || Math.round(W > H ? W / 62 : W / 30), h = o.signH || Math.round(font * 1.9), gap = Math.round(font * 1.1), rim = Math.round(font * 0.6);
  const all = o.places.map((q) => { const x = (q.at[1] - o.lon) * o.mx, y = (q.at[0] - o.lat) * o.my, z = high(x, y), p = see.p(x, y, z); return { name: q.name, at: q.at, x: Math.round(p[0]), y: Math.round(p[1]), hidden: T.behind(see, high, x, y, z + 4), w: Math.round([...q.name].reduce((s, c) => s + (/[mwMW]/.test(c) ? 0.86 : /[ilj.,' tfI]/.test(c) ? 0.33 : c > '\u2e80' ? 1.05 : /[A-Z]/.test(c) ? 0.7 : 0.54), 0) * font + font * 1.3), h }; });
  const out = [], not = [], placed = [], hit = (a, b, m) => a[0] < b[0] + b[2] + m && a[0] + a[2] + m > b[0] && a[1] < b[1] + b[3] + m && a[1] + a[3] + m > b[1];
  const here = all.filter((p) => { if (p.x < rim || p.y < rim || p.x > W - rim || p.y > H - rim) { not.push({ name: p.name, why: 'its point lies outside the picture' }); return false; } return true; });
  const crowd = (p) => here.filter((q) => Math.abs(q.x - p.x) < p.w && Math.abs(q.y - p.y) < 5 * h).length;
  for (const p of here.slice().sort((a, b) => crowd(b) - crowd(a) || a.y - b.y || (a.name < b.name ? -1 : 1))) {
    let best = null;
    for (const up of [1, 1.9, 2.8, 3.8, 5, 6.5, -1, -1.9, -2.8, -4]) for (const side of [0.5, 0.3, 0.7, 0.12, 0.88]) {
      const b = [Math.round(p.x - p.w * side), Math.round(up > 0 ? p.y - gap * up - h : p.y - gap * up), p.w, h]; if (b[0] < rim || b[1] < rim || b[0] + b[2] > W - rim || b[1] + b[3] > H - rim) continue;
      const stem = [p.x - 3, Math.min(p.y, b[1] + (up > 0 ? h : 0)), 6, Math.abs(p.y - b[1] - (up > 0 ? h : 0))];
      if (placed.some((q) => hit(b, q.b, 6) || hit(b, q.stem, 3) || hit(stem, q.b, 3)) || here.some((q) => hit(b, [q.x - rim, q.y - rim, 2 * rim, 2 * rim], 2))) continue;
      const cost = Math.abs(up) + (up < 0 ? 2.5 : 0) + Math.abs(side - 0.5) * 1.5; if (!best || cost < best.cost) best = { cost, b, stem };
    }
    if (!best) { not.push({ name: p.name, why: 'no room beside its point for a sign: fewer places, a smaller signFont or a wider picture' }); continue; }
    placed.push(best); out.push({ name: p.name, at: p.at, x: p.x, y: p.y, ...(p.hidden ? { hidden: true } : {}), sign: { x: best.b[0], y: best.b[1], w: best.b[2], h: best.b[3] } });
  }
  const order = o.places.map((q) => q.name); return { out: out.sort((a, b) => order.indexOf(a.name) - order.indexOf(b.name)), not, font };
}

function worth(S, v, high) { // the three to five that everybody knows are among these
  const see = T.lens(v), all = new Map();
  for (const b of S.b) {
    const c = T.middle(b.p), p = see.p(c[0], c[1], b.z0), k = b.whole || b.i; if (p[0] < 0 || p[0] > v.W || p[1] < v.H * 0.1 || p[1] > v.H) continue;
    const f = T.frame(b.plan || b.p), px = see.at(see.d(c[0], c[1])).m * v.s, tall = b.h, score = (b.n ? 2 : 0) + (b.old ? 2 : 0) + (b.holy ? 3 : 0) + (b.tower ? 4 : 0) + Math.min(4, tall / 12) + Math.min(3, b.a / 900) + (b.k && !/^(yes|house|residential|apartments|retail|commercial|office|hotel|detached|garage)$/.test(b.k) ? 1 : 0);
    if (score < 3.4) continue; const e = { id: k, name: b.n || '', kind: b.k || 'building', at: [+(v.lat + c[1] / v.my).toFixed(6), +(v.lon + c[0] / v.mx).toFixed(6)], size: [Math.round(f.lu), Math.round(f.lv)], height: tall, heightKnown: b.known, picture: [Math.round(p[0]), Math.round(p[1])], pixels: Math.round(tall * px * v.Z), score: score * Math.min(1.2, 0.4 + px / v.s) };
    const had = all.get(k); if (!had || had.height < e.height) all.set(k, e);
  }
  return [...all.values()].sort((a, b) => b.score - a.score).slice(0, 24).map(({ score, ...e }) => e);
}

// A first look at how far one sees, then the boxes for map and heights with a margin around it
function extent(o) {
  const v = camera(o, o.free + 0.02), see = T.lens(v), land = o.wide > 3000, S0 = [[0, v.H * 1.12], [v.W, v.H * 1.12]].map(([x, y]) => see.back(x, y)), far = see.far * 0.92, k = see.at(far).m;
  for (const x of [-60, v.W + 60]) { const r = (x - v.x) / v.s / k; S0.push([r * see.R[0] + far * see.D[0], r * see.R[1] + far * see.D[1]]); }
  const pad = o.wide * 0.06 + 40, box = [Math.min(...S0.map((p) => p[0])) - pad, Math.min(...S0.map((p) => p[1])) - pad, Math.max(...S0.map((p) => p[0])) + pad, Math.max(...S0.map((p) => p[1])) + pad];
  const step = Math.max(4, Math.round(Math.max(box[2] - box[0], box[3] - box[1]) / 520)), reach = Math.min(60000, see.depth(0.07) * 1.3), out = [-reach, -reach, reach, reach];
  const round = land ? 100 : 500, B = [...[0, 1].map((i) => Math.floor(o.back(box[0], box[1])[i] * round) / round), ...[0, 1].map((i) => Math.ceil(o.back(box[2], box[3])[i] * round) / round)];
  const C = Math.min(reach, 30000), CB = [...o.back(-C, -C).map((q) => Math.floor(q * 20) / 20), ...o.back(C, C).map((q) => Math.ceil(q * 20) / 20)], step2 = Math.max(step * 2, Math.round(reach / 170));
  return { v, see, land, box, step, reach, out, B, C, CB, step2, high: [[box, step], [out, step2], [FAR, 1100]] };
}
const FAR = [-95000, -95000, 95000, 95000], COAST = 'way[natural=coastline];out geom qt;';

async function town(argv) {
  const o = options(argv), t0 = Date.now(), guessed = [];
  if (o.zone == null) { o.zone = Math.round(o.lon / 15); guessed.push(`the time zone, ${o.zone} hours from UTC by its longitude`); }
  if (!o.at) { o.at = '2027-05-10T16:30'; guessed.push('the hour, half past four on a day in May'); }
  const given = o.map ? JSON.parse(fs.readFileSync(o.map, 'utf8')) : null; if (given && !Array.isArray(given.elements)) say('The map file has no "elements": it has to be an answer of Overpass with "out geom".');
  const { land, box, step, reach, out, B, C, CB, step2, high: pieces } = extent(o); let v, see; if (!given) heights(o, pieces);
  const els = given ? given.elements : overpass(o, land ? 'land' : 'town', B, land ? LAND : DETAIL);
  o.sea = C * 0.98; const coast = given ? els.filter((e) => e.tags && e.tags.natural === 'coastline') : overpass(o, 'coast', CB, COAST);
  const h = given ? given.heights || 0 : null, G = grid(o, box, step, h), F = grid(o, out, step2, h), E = grid(o, FAR, 1100, h); F.up = E;
  const off = given ? 0 : drift(o, coast, G, E); if (off) for (const Q of [G, F]) for (let i = 0; i < Q.h.length; i += 1) Q.h[i] = Math.max(0.5, Q.h[i] - off);
  const high0 = (x, y) => T.ground(G, F, x, y); o.z0 = Math.round(high0(0, 0));
  const top = (w) => { const q = T.lens(w); let y = 1e9; for (let i = 0; i <= 60; i += 1) for (let d = 0; d < q.depth(0.06); d += Math.max(step * 2, d * 0.03)) { const m = q.at(d).m; if (m < 0.42) break; const r = ((i / 60) * w.W - w.x) / w.s / m; y = Math.min(y, q.p(r * q.R[0] + d * q.D[0], r * q.R[1] + d * q.D[1], high0(r * q.R[0] + d * q.D[0], r * q.R[1] + d * q.D[1]))[1]); } return y; };
  let hor = o.free + 0.02, flat = 0; v = camera(o, hor);
  while (top(v) < o.free * v.H && hor < o.centre[1] - 0.16) v = camera(o, (hor += 0.02), flat);
  while (top(v) < o.free * v.H && flat < 1.2) v = camera(o, hor, (flat += 0.06));
  see = T.lens(v);
  const { S, known, guess, high } = scene(o, els, coast, G, F, v, given || land ? null : beyond(o, v, see)), n = S.count;
  const at = (q) => { const x = (q[1] - o.lon) * o.mx, y = (q[0] - o.lat) * o.my; return [x, y]; };
  if (o.way) { S.way = []; const w = o.way.map(at); w.forEach((p, i) => { if (!i) return S.way.push(p); const a = w[i - 1], l = Math.hypot(p[0] - a[0], p[1] - a[1]), c = Math.max(1, Math.ceil(l / Math.max(3, o.wide / 200))); for (let j = 1; j <= c; j += 1) S.way.push([a[0] + ((p[0] - a[0]) * j) / c, a[1] + ((p[1] - a[1]) * j) / c]); return 0; }); }
  const [alt, az] = sun(o), looks = [['town', alt, az, alt < -4 ? 'night' : alt < 1 ? 'dusk' : 'day']]; if (o.night) looks.push(['town-night', -20, az, 'night']); if (o.dusk) looks.push(['town-dusk', -3, az < 180 && alt < 20 ? az : 292, 'dusk']);
  // what was guessed, in plain words
  if (o.tiles) guessed.push('the map came as finished tiles, since no map server answered: single trees, walls and the shapes of roofs are missing in it; called again on another day it may have them');
  const share = (q) => `${q} of ${n}`;
  if (n && guess.height) guessed.push(`the height of ${share(guess.height)} buildings${guess.byNeighbours ? `, ${guess.byNeighbours} of them from their neighbours` : ''}${o.storey ? `, by the ${o.storey} storeys you gave` : ''}`);
  if (S.filled) guessed.push(`${S.filled} whole houses: the map has streets there and no houses, so they are invented between the streets`);
  if (S.broken) guessed.push(`where one house ends and the next begins in ${S.broken} large outlines, which the map gives in one piece: they are drawn as houses of the width that is usual there`);
  if (!land) guessed.push(S.farKnown ? `beyond ${Math.round(see.far * 0.9)} m: the shapes of the ${S.far.length / 6} roofs, and the fields and rows of trees where the map is silent` : `everything beyond ${Math.round(see.far * 0.9)} m but the hills and the shore: no map came for it, so there are fields and rows of trees`);
  if (o.boats) guessed.push('the boats and where they lie'); if (!land && S.areas.some((a) => !a.far && /^(sea|mole|rock)$/.test(a.k))) guessed.push('stones along the shore');
  if (n && known.roof < n) guessed.push(`the shape of ${share(n - known.roof)} roofs${o.roof ? `, by the "${o.roof}" you gave` : ', hipped, gabled or flat by their ground plan'}`);
  if (n && known.colour < n && (o.hand === 'ink' || !o.walls)) guessed.push(`the colours of ${share(n - known.colour)} buildings${o.walls && o.roofs ? ', out of the lists you gave' : ': no walls or roofs were given, they are only what is common in many places'}`);
  for (const w of ['ground', 'water', 'green']) if (!o[w] && o.hand === 'ink') guessed.push(`the colour of ${w === 'green' ? 'the green' : `the ${w}`}`);
  guessed.push(`trees in woods and parks${S.trees.length ? ` beside the ${S.trees.length} that the map has` : ''}: true in place and number only where the map has them`);
  const holy = S.b.filter((b) => b.holy && !b.part && !b.tower && b.n && !b.rs); if (holy.length) guessed.push(`towers and domes: the map has none for ${list(holy.map((b) => b.n), 4)}. Draw them as marks if they have some`);
  if (!n && !land) guessed.push('houses: the map has none here, so the picture is empty of them'); if (flat) guessed.push(`far mountains are drawn lower than they are, so that they leave the upper ${Math.round(o.free * 100)} percent free`);
  const all = worth(S, v, high), sg = signs(o, v, high), wish = { ...o, back: undefined, mirror: o.mirror == null ? (S.sea < 1e8 || o.hand === 'print' ? 0 : S.areas.some((a) => a.k === 'water' && !a.river && a.a > 2e5) ? 0.6 : 0.3) : o.mirror };
  const shots = await draw(o, { S, G: { ...pack(G), lev: G.lev }, F: pack(F), E: pack(E), v, wish, land }, looks);
  const nx = 26, ny = 40, xs = box[0], ys = box[1], dx = (box[2] - xs) / (nx - 1), dy = (box[3] - ys) / (ny - 1), hs = []; for (let j = 0; j < ny; j += 1) for (let i = 0; i < nx; i += 1) hs.push(Math.round(high(xs + i * dx, ys + j * dy)));
  const facts = { picture: shots.map((s) => s.file), size: o.size, place: [o.lat, o.lon], hand: o.hand, at: o.at, zone: o.zone, sun: { height: +alt.toFixed(1), direction: +az.toFixed(1) }, horizon: shots[0].horizon, ...(shots[0].boats.length ? { boats: shots[0].boats } : {}), credit: credit(o), known: { buildings: n, ...known, trees: S.trees.length, ways: S.roads.length }, guessed, warning: 'Look at two photographs of the place before you believe the colours.',
    signs: sg.out, signFont: sg.font, unplaced: sg.not, worth: all, point: { ...v, heights: { x: xs, y: ys, dx, dy, nx, ny, h: hs } }, seconds: Math.round((Date.now() - t0) / 1000) };
  fs.writeFileSync(path.join(o.out, 'town.json'), JSON.stringify(facts, null, 1).replace(/\n\s+(-?[\d.]+,?)(?=\n)/g, ' $1').replace(/\n\s+\]/g, ' ]'));
  console.log(`${shots.map((s) => path.join(o.out, s.file)).join('\n')}\n${n} buildings, ${S.roads.length} ways, ${S.areas.length} areas, drawn in ${facts.seconds} s; the sun stands ${Math.round(alt)} degrees high in ${Math.round(az)}.`);
  console.log(`The map knew: ${known.height} heights, ${known.levels} storeys, ${known.roof} roofs, ${known.colour} colours.\nGuessed: ${guessed.join('; ')}.\n${facts.warning}`);
  if (all.length) console.log(`Worth drawing by hand: ${all.slice(0, 8).map((e) => `${e.id} ${e.name || e.kind} (${e.size.join(' x ')} m, ${e.height} m high${e.heightKnown ? '' : '?'})`).join('; ')}.`);
  if (sg.not.length) console.log(`Without a sign: ${sg.not.map((q) => `${q.name}, ${q.why}`).join('; ')}.`);
  console.log(`Has to stand in the app: ${credit(o)}`);
}
const pack = (G) => ({ ...G, h: Array.from(G.h, (x) => Math.round(x * 10) / 10) });

async function draw(o, data, looks) {
  const { launch } = require('./proof.js'); fs.mkdirSync(o.out, { recursive: true });
  const b = await launch(), text = JSON.stringify(data);
  // each hour in a page of its own, all at the same time: day and night take no longer than the day
  const one = async ([name, alt, az, when]) => {
    const page = await (await b.newContext()).newPage(); page.on('console', (m) => { if (process.env.TOWN_TIMES) console.error(name, m.text()); }); let bad = null; page.on('pageerror', (e) => { bad = e; });
    await page.goto('about:blank'); await page.addScriptTag({ content: fs.readFileSync(path.join(__dirname, 'town-hand.js'), 'utf8') }); await page.addScriptTag({ content: `(${more})(window.TOWN)` });
    await page.evaluate(() => { window.MARKS = []; }); if (o.marks) { await page.addScriptTag({ content: fs.readFileSync(o.marks, 'utf8') }); if (bad) say(`The file of marks does not run: ${bad.message}`); }
    await page.evaluate((t) => { window.DATA = JSON.parse(t); }, text);
    const { url, horizon, boats } = await page.evaluate(([a, z, w]) => TOWN.draw(window.DATA, { alt: a, az: z, when: w }, window.MARKS), [alt, az, when]);
    fs.writeFileSync(path.join(o.out, `${name}.png`), Buffer.from(url.split(',')[1], 'base64')); return { file: `${name}.png`, horizon, boats };
  };
  try { return await Promise.all(looks.map(one)); } finally { await b.close(); }
}

// ---- a second part of the drawing half: the sky, the trails, the shore, the boats and what lies beyond the town. It is sent into the page
// behind town-hand.js and speaks its language: c the pen, L the light, this.p a point on the paper, this.under the ground drawn flat
function more(T) {
  const { sin, cos, min, max, abs, hypot, round, floor, ceil, sqrt, PI, exp, sign } = Math, { rng, frame, within, middle, css, mix, mul, lum, lerp, clamp, step, noise, rough, dice, RAD, hex, even, brush, shards, level, area2, ID } = T, P = T.Picture.prototype;
  const far2 = (a, b) => hypot(a[0] - b[0], a[1] - b[1]);
  Object.assign(P, {
    // One calm tone, and above the horizon a haze that has no beginning; clouds only when they are asked for
    heaven() {
      const { L, W, H, hand } = this, c = this.ctx, y1 = max(this.see.end, H * 0.12), eng = hand === 'engraved', reach = y1 * (L.dusk ? 0.3 : L.night ? 0.2 : 0.17), im = c.createImageData(W, H), d = im.data;
      for (let y = 0; y < H; y += 1) { const k = mix(L.sky, L.brim, y > y1 ? 1 : exp((y - y1) / reach) * 0.96); for (let x = 0; x < W; x += 1) { const o = (y * W + x) * 4, n = eng ? 0.5 : dice(x, y, 97); d[o] = k[0] + n; d[o + 1] = k[1] + n; d[o + 2] = k[2] + n; d[o + 3] = 255; } } c.putImageData(im, 0, 0);
      const line = (x0, x1, y, w, k) => { const g = []; for (let x = x0; x <= x1 + 6; x += 12) g.push([x, y + sin(x * 0.009 + y) * 0.7]); c.beginPath(); brush(c, g, (i) => w * sin(PI * clamp((i + 0.5) / g.length, 0.03, 0.97)) ** 0.5); c.fillStyle = css(mix(L.dark, L.sky, k)); c.fill(); };
      if (eng) for (let i = 0, y = y1 - 3; i < 9; i += 1, y -= 2.6 + i * 1.15) for (let x = -60 * dice(i, 1, 98); x < W;) { const n = 90 + dice(i, round(x), 98) * 330; if (dice(i, round(x), 99) > 0.12 + i * 0.09) line(x, x + n, y, this.lw0 * (0.62 - i * 0.05), 0.3 + i * 0.04); x += n + 8 + dice(i, round(x), 96) * 70; } // the haze of an engraver: level lines, thinner and rarer upwards
      if (L.night) { const q = rng(3); for (let i = 0; i < 70; i += 1) { c.fillStyle = `rgba(255,246,220,${0.15 + q() * 0.4})`; c.beginPath(); c.arc(q() * W, q() * y1 * 0.8, 0.5 + q() * 0.8, 0, 7); c.fill(); } }
      if (!this.o.clouds) return; const r = rng(floor(abs(this.v.lat * 977 + this.v.lon * 311)) + 2), n = max(1, round(this.o.clouds * 3)), u = min(W, H * 0.62);
      for (let i = 0; i < n; i += 1) { // a heap with a drawn, lobed edge on a nearly level foot, no two alike, small ones low down
        const y = y1 * (0.36 + 0.46 * ((i * 0.618 + r() * 0.25) % 1)), size = u * (0.36 - 0.2 * y / y1) * (0.6 + r() * 0.8), X = W * (((i + 0.5) / n + (r() - 0.5) * 0.5 + 1) % 1), m = 5 + floor(r() * 5), B = []; for (let j = 0; j < m; j += 1) { const t = (j + 0.5) / m * 2 - 1 + (r() - 0.5) * 0.25; B.push([X + t * size, size * (0.1 + 0.2 * r()) * (1.15 - t * t * 0.8)]); }
        const edge = (dx, dy, k) => { const x0 = min(...B.map((b) => b[0] - b[1])), x1 = max(...B.map((b) => b[0] + b[1])), g = []; for (let x = x0; x < x1 + 1.5; x += 1.5) { let t = 0; for (const [a, R] of B) { const e = (x - a) / R; if (abs(e) < 1) t = max(t, R * k * sqrt(1 - e * e)); } g.push([x + dx, y + dy - t - (noise(x / 7, i, 94) - 0.5) * 2.4]); } return [g, [...g].reverse().map(([x, z]) => [x, min(y + dy + size * 0.02 * noise(x / 26, i, 95) + 2, z + 400)])]; }, fill = ([a, b], col) => { c.beginPath(); a.concat(b).forEach((p, j) => (j ? c.lineTo(...p) : c.moveTo(...p))); c.closePath(); c.fillStyle = col; c.fill(); };
        const up = edge(0, 0, 1), sx = sign(this.see.r(L.sv[0], L.sv[1])) || 1, body = mix(L.cloud, L.brim, clamp((y / y1 - 0.5) * 0.9, 0, 0.4)); if (eng) { fill(up, css(L.low)); for (let a = 0; a < up[0].length - 8;) { const l = 14 + floor(r() * 30), g = up[0].slice(a, a + l); if (r() < 0.8 && g.length > 5) { c.beginPath(); brush(c, g, (j) => this.lw0 * 0.8 * sin(PI * clamp((j + 0.5) / g.length, 0.03, 0.97))); c.fillStyle = css(mix(L.dark, L.sky, 0.25)); c.fill(); } a += l; } for (let j = 0; j < 5; j += 1) line(X - size * (0.8 - j * 0.12) - sx * j * 9, X + size * (0.7 - j * 0.13) - sx * j * 9, y - j * 4, this.lw0 * 0.5, 0.35); continue; }
        if (hand === 'paper') fill(edge(-sx * 3, 4, 1), css(mul(L.sky, [0.9, 0.89, 0.92]))); fill(up, css(body)); fill(edge(-sx * size * 0.05, 0, 0.55), css(mix(body, L.sky, 0.42)));
      }
    },

    // Which part of a way is a street of the town and which a trail through hills and woods: only the first lies on the ground drawn flat
    leave(S, K, built) {
      const G = this.G, id = K.getImageData(0, 0, this.W, this.fh).data, kind = (x, y) => { const p = this.flat(x, y), X = p[0] | 0, Y = p[1] | 0; return X < 0 || Y < 0 || X >= this.W || Y >= this.fh ? 0 : round(id[(Y * this.W + X) * 4] / 8); }, town = []; S.wild = [];
      for (const r of S.roads) {
        const small = /path|footway|steps|bridleway|cycleway/.test(r.k), g = []; r.g.forEach((p, i) => { const q = r.g[i + 1]; g.push(p); if (q) { const n = min(300, floor(far2(p, q) / 7)); for (let j = 1; j < n; j += 1) g.push(lerp(p, q, j / n)); } });
        const at = g.map(([x, y]) => { const i = round((x - G.x0) / G.s), j = round((y - G.y0) / G.s), u = i > 0 && j > 0 && i < G.nx && j < G.ny ? built[j * G.nx + i] : 0, st = hypot(this.high(x + 9, y) - this.high(x - 9, y), this.high(x, y + 9) - this.high(x, y - 9)) / 18, a = kind(x, y), wood = a === ID.wood || a === ID.scrub; return [u < 0.42 && (wood || st > 0.17) ? 1 : u < 0.12 && small && st > 0.09 && a !== ID.park && a !== ID.plaza ? 1 : 0, wood ? 1 : 0]; }); for (let q = 0; q < 4; q += 1) for (let i = 1; i < at.length - 1; i += 1) if (at[i - 1][0] === at[i + 1][0]) at[i][0] = at[i - 1][0];
        for (let i = 0; i < g.length - 1;) { const w = at[i][0]; let j = i + 1; while (j < g.length - 1 && at[j][0] === w) j += 1; const part = g.slice(i, j + 1), wood = at.slice(i, j + 1).filter((a) => a[1]).length > (j - i) * 0.4; if (!w || j - i < 3 && i && j < g.length - 1) town.push({ ...r, g: part }); else S.wild.push({ g: part, k: r.k, wood, small, w: small ? 1.1 : clamp(r.w * 0.45, 2, 3.4) }); i = j; }
      } S.roads = town;
    },
    // A trail is one line on the hill, a mountain road a narrow band: quieter than the town, and what stands before it covers it
    trails(S) {
      const { L, hand } = this, c = this.ctx, A = L.area, eng = hand === 'engraved', pr = hand === 'print'; for (const t of S.wild || []) {
        const runs = []; let run = []; for (const q of even(t.g, 6)) { const d = this.d(...q), z = this.zAt(...q) + 0.1, p = this.p(...q, z), ok = d < this.see.far && p[0] > -60 && p[0] < this.W + 60 && p[1] < this.H + 60 && !this.hid(...q, z, d - 22); if (ok) run.push([...p, this.wide(q), d]); else if (run.length) { runs.push(run); run = []; } } runs.push(run);
        for (const g of runs) { if (g.length < 2) continue; for (let i = 0; i < g.length - 1; i += 12) { const a = g.slice(i, i + 13); this.fog = this.mist(a[0][3]); const put = (more, col) => { c.beginPath(); brush(c, a, (j, p) => max(t.small ? 0.9 : 1.3, t.w * p[2] * 0.8) * (0.9 + 0.2 * noise((i + j) / 5, 1, 89)) + more); c.fillStyle = col; c.fill(); };
          if (eng) { if (t.small) { c.beginPath(); brush(c, a, (j) => this.lw0 * 0.55 * (0.5 + noise((i + j) / 4, 2, 89))); c.fillStyle = this.col(L.dark); c.fill(); } else { put(this.lw0 * 1.1, this.col(L.dark)); put(0, css(L.low)); } continue; }
          const soil = pr ? L.cut : mix(A.road, t.wood ? A.rockface : A.wild, 0.22), tone = pr ? soil : mul(soil, [0.97, 0.96, 0.94]); if (!t.small && !pr) put(this.lw0 * 1.1, this.col(mul(tone, [0.72, 0.71, 0.7]), 0.7)); put(0, this.col(tone, pr ? 0.85 : 1)); } }
      } this.fog = 0;
    },

    // Beyond the last street that is drawn house by house: ever smaller roofs where houses are known, else trees along the fields and in the woods
    faraway(S) {
      if (this.land) return; const { L, hand, o, see, s, v } = this, c = this.ctx, eng = hand === 'engraved', pr = hand === 'print', U = this.under, dH = U.dH, all = [], pick = (a, q) => a[min(a.length - 1, floor(q ** 1.4 * a.length))], roofs = (o.roofs || (o.roof === 'flat' ? ['#d9cdb8', '#cbbfa8'] : ['#b56a4c', '#a85f45', '#8f5846'])).map(hex), walls = (o.walls || ['#efe6d3', '#e3d3b6']).map(hex), B = S.far || [];
      for (let i = 0; i < B.length; i += 6) { const d = this.d(B[i], B[i + 1]); if (d < dH) all.push([d, i]); }
      const gap = 5.2; for (let y = this.p(...see.back(0, 0), 0)[1] * 0 + floor(v.y - see.at(dH).y * s); y < v.y - see.at(see.far * 0.93).y * s; y += gap * 0.55) for (let x = 0; x < this.W; x += gap) { const i = round(x / gap), j = round(y / gap / 0.55), q = dice(i, j, 60), X = x + (dice(i, j, 61) - 0.5) * gap * 1.5, Y = y + (dice(i, j, 62) - 0.5) * gap * 0.6, [a, b] = see.back(X, Y), k = U.kind(...U.flat(a, b)); if (k === 15 || k < 0 || k > 12 && k !== 18) continue; const wood = k === 1, f = shards(a / 170, b / 120, 74), p = wood ? 0.95 : k === 5 ? 0.3 : k === 2 ? 0.4 : f[1] < 0.07 ? 0.7 : f[1] < 0.14 ? 0.25 : 0.05; if (q > p * min(1.4, o.trees + 0.3)) continue; all.push([this.d(a, b), -1, a, b, dice(i, j, 63)]); }
      all.sort((a, b) => b[0] - a[0] || a[1] - b[1]); const sx = sign(see.r(L.sv[0], L.sv[1])) || 1, dim = L.night ? [0.42, 0.44, 0.6] : L.dusk ? [0.74, 0.66, 0.78] : [1, 1, 1];
      for (const [d, i, a, b, q0] of all) {
        this.fog = min(0.8, this.mist(d) * (pr ? 1 : 0.95)); const m = see.at(d).m, k = s * m; if (i < 0) { const z = this.zAt(a, b), p = this.p(a, b, z); if (this.hid(a, b, z + 2, d)) continue; const R = (2.1 + q0 * 2) * k * (o.treeSize || 1); if (R < 0.45) continue; const w = max(0.8, R), h = max(0.8, R * 1.1), kind = [].concat(o.treeKind || 'round')[0]; c.beginPath(); if (kind === 'needle') { c.moveTo(p[0] - w * 0.6, p[1]); c.lineTo(p[0], p[1] - h * 2.6); c.lineTo(p[0] + w * 0.6, p[1]); } else c.ellipse(p[0], p[1] - h * 0.8, w, h * 0.8, 0, 0, 7); if (eng) { c.fillStyle = css(L.low); c.fill(); c.strokeStyle = this.col(L.dark); c.lineWidth = this.lw0 * 0.34; c.stroke(); continue; } const g = pr ? L.dark : hand === 'paper' ? mul(L.wood, [0.72, 0.76, 0.74]) : mul(mul(L.green, [0.7, 0.8, 0.68]), dim); c.fillStyle = this.col(g); c.fill(); continue; }
        const x = B[i], y = B[i + 1], q = dice(round(x), round(y), 64), q2 = dice(round(x), round(y), 65), z = this.zAt(x, y), h = B[i + 5] * (pr || eng ? 1 : 1.05), g = 1.06, l = B[i + 2] * g, w = B[i + 3] * g, ca = cos(B[i + 4]), sa = sin(B[i + 4]); if (l * k < 0.55 || this.hid(x, y, z + h, d)) continue; const p0 = this.p(x, y, z); if (p0[0] < -30 || p0[0] > this.W + 30) continue;
        const C = [[-l, -w], [l, -w], [l, w], [-l, w]].map(([e, f]) => [x + e * ca - f * sa, y + e * sa + f * ca]), lo = C.map((p) => this.p(...p, z)), hi = C.map((p) => this.p(...p, z + h)), wall = mul(pick(walls, q), dim), roof = mul(pick(roofs, q2), dim), flat = o.roof === 'flat' || l * w > 380;
        for (let e = 0; e < 4; e += 1) { const f = (e + 1) % 4; if (lo[f][0] <= lo[e][0]) continue; const nx = (C[f][1] - C[e][1]), ny = -(C[f][0] - C[e][0]), on = nx * L.sv[0] + ny * L.sv[1] > 0; this.poly([lo[e], lo[f], hi[f], hi[e]], eng ? (on ? css(L.low) : this.col(L.dark, 0.35)) : pr ? this.col(on ? L.low : L.dark) : this.col(mul(wall, on ? [1, 1, 1] : [0.76, 0.76, 0.82])), eng ? this.col(L.dark) : null, this.lw0 * 0.3); if (L.lit && q < 0.5 && k > 0.2) { c.fillStyle = css([255, 206, 122], 0.85 * (1 - this.fog * 0.5)); c.fillRect((lo[e][0] + lo[f][0]) / 2, (lo[e][1] + hi[e][1]) / 2, max(1, k * 1.2), max(0.9, k)); } }
        const col = eng ? css(L.low) : pr ? this.col(flat ? L.blush : this.cold(roof) ? L.mid : L.warm) : this.col(hand === 'paper' && !o.roofs ? mul(L.sheet, [0.97, 0.94, 0.92]) : roof); if (flat || w * k < 1) { this.poly(hi, col, eng ? this.col(L.dark) : null, this.lw0 * 0.3); continue; } const u = w * 0.55, r0 = this.p(x - l * ca, y - l * sa, z + h + u), r1 = this.p(x + l * ca, y + l * sa, z + h + u), shade = eng ? this.col(L.dark, 0.3) : pr ? this.col(L.dark) : this.col(mul(roof, [0.8, 0.79, 0.85])), n1 = sa * L.sv[0] - ca * L.sv[1] > 0; for (const [a1, b1, lit] of this.D[0] * -sa + this.D[1] * ca > 0 ? [[2, 3, !n1], [0, 1, n1]] : [[0, 1, n1], [2, 3, !n1]]) { const [e0, e1] = a1 ? [r1, r0] : [r0, r1]; this.poly([hi[a1], hi[b1], e1, e0], lit ? col : shade, eng ? this.col(L.dark) : null, this.lw0 * 0.3); }
      } this.fog = 0;
    },

    // A stone as the sea leaves it: five to nine corners, no two sides alike, a lit top, a broken plane; in the water it is cut off by it
    boulder(x, y, z, size, sd, wet) {
      const r = rng(sd), k = this.k, L = this.L, g = this.p(x, y, z), R = size * k, h = this.hand, c = this.ctx; if (R < 0.8) return; const n = 5 + floor(r() * 5), a0 = r() * 6.28, tall = 0.5 + r() * 0.5, lean = (r() - 0.5) * 0.7, q = []; let a = a0; for (let i = 0; i < n; i += 1) { a += (6.28 / n) * (0.55 + r() * 0.9); if (a > a0 + 6.2) break; const e = R * (0.72 + r() * 0.5), X = cos(a) * e, Y = sin(a) * e * tall; q.push([g[0] + X + Y * lean, g[1] - R * tall * 0.45 + Y]); } if (q.length < 4) return; const line = g[1] + R * (wet ? -0.02 : 0.32), base = q.map((p) => [p[0], min(p[1], line)]);
      const sx = sign(this.see.r(L.sv[0], L.sv[1])) || 1, t0 = 0.88 + r() * 0.2, c0 = mul(L.area.rock, [t0, t0, t0]), m = middle(q), t = 0.5 + r() * 0.3, top = q.map((p) => [m[0] + (p[0] - m[0]) * t + sx * R * 0.12, min(line, m[1] + (p[1] - m[1]) * t * 0.8 - R * tall * 0.26)]), dark = h === 'print' ? L.dark : mul(c0, [0.62, 0.59, 0.64]), pen = h === 'engraved' || (h === 'ink' && R > 2.2) ? this.ink(0.8) : null;
      if (wet && R > 2 && h !== 'engraved') { c.beginPath(); c.ellipse(g[0], line + 0.3, R * 1.12, R * 0.3, 0, 0, 6.3); c.fillStyle = h === 'print' ? this.col(L.foam) : css(L.waterD, 0.45); c.fill(); } this.poly(base, h === 'engraved' ? css(L.low) : this.col(dark), pen, this.lw * 0.6);
      if (h === 'engraved') { if (R < 2) return; c.save(); this.path(base); c.clip(); c.beginPath(); for (let i = 0; i < R * 1.3; i += 2.1) { const X = m[0] - sx * (R * 1.1 - i); c.moveTo(X, m[1] - R); c.lineTo(X - sx * R * 0.3, m[1] + R); } c.strokeStyle = this.col(L.dark); c.lineWidth = this.lw * 0.5; c.stroke(); c.restore(); this.poly(top, css(L.low), this.col(L.dark), this.lw * 0.4); return; }
      const side = base.map((p) => (p[0] - m[0]) * sx > -R * 0.1 ? p : [m[0] + sx * R * (0.05 - r() * 0.1), p[1]]); if (h !== 'print' && R > 3) this.poly(side, this.col(mul(c0, [0.82, 0.8, 0.82]))); this.poly(top, this.col(h === 'print' ? L.area.rock : mul(c0, [1.08, 1.06, 1.02]))); if (R > 5 && r() < 0.6) { const i = floor(r() * top.length); this.line(top[i], lerp(top[i], base[(i + 1) % base.length], 0.9), h === 'print' ? this.col(L.dark) : this.ink(0.45), this.lw * 0.5); }
      if (wet && R > 3 && h !== 'print') { c.beginPath(); c.moveTo(g[0] - R * 1.1, line + 0.6); c.quadraticCurveTo(g[0], line + R * 0.28, g[0] + R * 0.9, line + 0.8); c.strokeStyle = css(L.foam, 0.75); c.lineWidth = this.lw * 0.7; c.stroke(); }
    },
    // Stones lie in heaps where the sea throws them, of every size, some in the water; then there is a stretch with none. A mole has its heap on the side of the open sea
    rocks(S, things) {
      if (this.land) return; const U = this.under, G = { ...this.G, h: U.built }, is = (x, y) => U.kind(...U.flat(x, y));
      for (const a of S.areas) { if (a.far || (a.k !== 'sea' && a.k !== 'mole' && !(a.k === 'rock' && a.a < 9000))) continue; for (const g of a.r) for (let i = 0; i < g.length; i += 1) {
        const p = g[i], q = g[(i + 1) % g.length], l = far2(p, q); if (l > 900 || l < 0.1 || this.wide(p) * 1.4 < 1.6 || this.d(...p) > this.see.far * 0.7) continue; const nx = (q[1] - p[1]) / l, ny = -(q[0] - p[0]) / l;
        for (let e = 0; e < l; e += 1.9) { const m = lerp(p, q, e / l), k1 = is(m[0] + nx * 3.5, m[1] + ny * 3.5) === 15, k2 = is(m[0] - nx * 3.5, m[1] - ny * 3.5) === 15; if (k1 === k2) continue; const w = k1 ? 1 : -1, open = 1 - U.lee(...U.flat(m[0] + nx * w * 9, m[1] + ny * w * 9)), mole = a.k === 'mole', b = level(G, m[0], m[1]); if (!mole && b > 0.5) continue;
          const id = round(m[0] * 5) * 7 + round(m[1] * 5), r = rng(id & 0xffffff), heap = clamp((noise(m[0] / 17, m[1] / 17, 91) - 0.5) * 4.5, 0, 1), few = mole ? (open > 0.45 ? 0.35 + heap * 2.4 : heap * 0.35) : heap * (0.5 + open * 0.9); let n = floor(few + r());
          for (; n > 0; n -= 1) { const big = r(), out = mole ? (r() - 0.62) * 6.5 * (0.5 + open) : (r() - 0.45) * 5, x = m[0] + nx * w * out + (r() - 0.5) * 2, y = m[1] + ny * w * out + (r() - 0.5) * 2, k = is(x, y); if (k === 14 || k === 13 || k === 16 || k === 10 || k === 7 || k < 0) continue; const wet = k === 15, z = wet ? max(0, this.zLow([x, y]) || 0) : this.zAt(x, y) - 0.15, d = this.d(x, y), size = 0.36 + big ** 2.4 * (mole ? 2.1 : 2.2) * (0.6 + heap * 0.4), s = floor(r() * 1e6); if (mole && !wet && (size < 0.75 || open < 0.45)) continue; things.push({ d: d + 0.6, x, y, z, h: 2, f: () => { this.stand(d); this.boulder(x, y, z, size, s, wet); } }); } } } }
    },

    // Boats: first at the quays, side by side with water between them, then at moorings, all with their bow to the wind, a few out at sea, some
    // drawn up on a beach. Each keeps clear of every other, on the water and on the paper
    boats(S, n, things) {
      this.moored = []; if (!n) return; const U = this.under, calm = (x, y) => (this.zLow([x, y]) > 0.01 ? 1 : U.lee(...U.flat(x, y))), r = rng(17), Q = U.q, L = this.L, kind = (x, y) => U.kind(...U.flat(x, y)), done = [], wet = (x, y, e) => { const p = U.flat(x, y); return p[0] > 8 && p[0] < U.W - 8 && U.kind(...p) === 15 && U.off1(...p) > e; };
      const hull = (x, y, a, l, w) => [[-l, -w], [l, -w], [l, w], [-l, w]].map(([u, t]) => [x + u * cos(a) - t * sin(a), y + u * sin(a) + t * cos(a)]), apart = (A, B, e) => { for (const R of [A, B]) for (let i = 0; i < R.length; i += 1) { const a = R[i], b = R[(i + 1) % R.length], l = far2(a, b) || 1, nx = (b[1] - a[1]) / l, ny = -(b[0] - a[0]) / l, f = (P) => P.map((p) => p[0] * nx + p[1] * ny), u = f(A), t = f(B); if (min(...u) > max(...t) + e || min(...t) > max(...u) + e) return true; } return false; };
      const put = (x, y, a, q, out, z1) => {
        const l = 2.1 + q * 1.5, w = 0.8 + q * 0.32, z = z1 == null ? max(0, this.zLow([x, y]) || 0) : z1, k = this.wide([x, y]), high = out && q > 0.35 ? 6.4 : q > 0.62 ? 1.7 : 0.8, P = hull(x, y, a, l, w), p = P.map((e) => this.p(...e, z)), up = P.map((e) => this.p(...e, z + high)), all = [...p, ...up], X = all.map((e) => e[0]), Y = all.map((e) => e[1]), B = high > 2 ? [[min(...X), min(...Y)], [max(...X), min(...Y)], [max(...X), max(...Y)], [min(...X), max(...Y)]] : null, H = B || this.round(all), W1 = hull(x, y, a, l + 0.5, w + 0.45);
        if (z1 == null && !W1.every((e) => wet(...e, 0.25))) return false; if (min(...X) < 6 || max(...X) > this.W - 6 || max(...Y) > this.H - 6) return false; if (done.some((b) => far2(b.at, [x, y]) < 40 && (!apart(b.W, W1, 0) || !apart(b.H, H, max(1.6, k * 0.32))))) return false; const d = this.d(x, y); if (z1 == null && this.hid(x, y, z, d)) return false;
        done.push({ at: [x, y], W: W1, H }); this.moored.push(H.map((e) => [round(e[0] * 10) / 10, round(e[1] * 10) / 10])); things.push({ d, x, y, z, h: high, f: () => { this.stand(d); this.boat(x, y, a, q, out, z1); } }); return true; };
      let left = round(n * 0.5); let quays = [], spots = []; for (const e of S.areas) if (!e.far && /pier|mole|plaza/.test(e.k)) for (const g of e.r) for (let i = 0; i < g.length; i += 1) { const a = g[i], b = g[(i + 1) % g.length], l = far2(a, b); if (l < 7 || l > 300) continue; const c = lerp(a, b, 0.5), nx = (b[1] - a[1]) / l, ny = -(b[0] - a[0]) / l, w = wet(c[0] + nx * 5, c[1] + ny * 5, 1.5) ? 1 : wet(c[0] - nx * 5, c[1] - ny * 5, 1.5) ? -1 : 0; if (!w || this.wide(c) < 1.1) continue; quays.push([a, b, l, nx * w, ny * w, calm(c[0] + nx * w * 6, c[1] + ny * w * 6)]); }
      const lee = (a, i, n) => { const q = a.filter((e) => e[i] > n); return q.length ? q : a; }; quays = lee(quays, 5, 0.5); quays.sort((a, b) => b[2] - a[2]); // on an open coast no place is calm, there every one will do
      for (const [a, b, l, nx, ny] of quays) { const t = Math.atan2(ny, nx); let row = 0; for (let e = 2 + r() * 3; e < l - 2 && left > 0;) { if (!row) row = 2 + floor(r() * 4); const q = r() * 0.8, p = lerp(a, b, e / l), h = 3 + q * 1.5, ok = put(p[0] + nx * h, p[1] + ny * h, t + (r() - 0.5) * 0.12, q); if (ok) { left -= 1; row -= 1; e += 3 + r() * 0.8; if (!row) e += 6 + r() * 12; } else e += 0.6; } }
      left += round(n * 0.35); for (let i = 0; i < 1600; i += 1) { const x = r() * U.W, y = r() * U.fh, m = U.My[y | 0]; if (m < 0.35 || U.kind(x, y) !== 15) continue; const e = U.off1(x, y); if (e < 5 || e > 34) continue; const at = this.see.back(x / Q, (y + U.oy) / Q), l = calm(...at); spots.push([l + (l > 0.42 ? r() * 0.5 : 0) - e * 0.006, ...at, l]); } spots = lee(spots, 3, 0.42); spots.sort((a, b) => b[0] - a[0]); const wind = this.o.look * -RAD + 0.5 + r() * 0.7, buoys = [];
      for (const [, x, y] of spots) { if (left <= 0) break; if (done.some((b) => far2(b.at, [x, y]) < 8.5)) continue; const q = r(), a = wind + (r() - 0.5) * 0.35, bx = x + cos(a) * (4.6 + q * 1.5), by = y + sin(a) * (4.6 + q * 1.5); if (put(x, y, a, q)) { left -= 1; if (wet(bx, by, 0.5)) buoys.push([bx, by, x + cos(a) * (2.1 + q * 1.5), y + sin(a) * (2.1 + q * 1.5)]); } }
      for (const [x, y, X, Y] of buoys) { const z = max(0, this.zLow([x, y]) || 0), d = this.d(x, y); things.push({ d, x, y, z, h: 1, f: () => { this.stand(d); if (this.k < 1.6) return; const p = this.p(x, y, z + 0.2), c = this.ctx; this.line(p, this.p(X, Y, z + 0.5), this.ink(0.45), this.lw * 0.4); c.beginPath(); c.arc(p[0], p[1], max(0.9, this.k * 0.24), 0, 7); c.fillStyle = this.col(this.hand === 'engraved' ? L.low : this.hand === 'print' ? L.warm : mul([214, 104, 62], L.flat)); c.fill(); if (this.hand === 'engraved') { c.strokeStyle = this.col(L.dark); c.lineWidth = this.lw * 0.5; c.stroke(); } } }); }
      for (let i = 0, k = max(1, round(n * 0.1)); i < 300 && k > 0; i += 1) { const x = (0.12 + r() * 0.76) * U.W, y = r() * U.fh, m = U.My[y | 0]; if (m < 0.5 || U.kind(x, y) !== 15 || U.off1(x, y) < 26) continue; const [X, Y] = this.see.back(x / Q, (y + U.oy) / Q); if (done.some((b) => far2(b.at, [X, Y]) < 50) || this.p(X, Y, 0)[1] > this.H * 0.97) continue; if (put(X, Y, r() * 6.28, r(), 1)) k -= 1; }
      for (const a of S.areas) if (!a.far && a.k === 'sand' && a.a < 6000) { const f = frame(a.r[0]); for (let i = 0; i < 5; i += 1) { const q = f.back(f.u0 + f.lu * (0.2 + 0.13 * i), f.v0 + f.lv * (0.4 + r() * 0.25)), t = f.ang + PI / 2 + (r() - 0.5) * 0.5, e = r() * 0.5; if (kind(...q) === 7) put(q[0], q[1], t, e, 0, this.zAt(...q) + 0.1); } }
    },
    round(p) { const q = p.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), h = []; for (const l of [q, q.slice().reverse()]) { const s = h.length; for (const e of l) { while (h.length > s + 1 && (h[h.length - 1][0] - h[h.length - 2][0]) * (e[1] - h[h.length - 2][1]) - (h[h.length - 1][1] - h[h.length - 2][1]) * (e[0] - h[h.length - 2][0]) <= 0) h.pop(); h.push(e); } h.pop(); } return h; }, // the line round a few points
    boat(x, y, a, q, out, z1) {
      const z = z1 == null ? max(0, this.zLow([x, y]) || 0) : z1, L = this.L, H = this.hand, c = cos(a), s = sin(a), l = 2.1 + q * 1.5, w = 0.8 + q * 0.32, k = this.k, R = (e, dx = 0, dy = 0) => [[-l, -w * 0.55], [-l * 0.3, -w], [l * 0.35, -w * 0.82], [l * 0.8, -w * 0.34], [l, 0], [l * 0.8, w * 0.34], [l * 0.35, w * 0.82], [-l * 0.3, w], [-l, w * 0.55]].map(([u, t]) => [x + (u * c - t * s) * e + dx, y + (u * s + t * c) * e + dy]), pt = (u, t, h) => this.p(x + u * c - t * s, y + u * s + t * c, z + h), col = ['#f1ece0', '#38678c', '#f3eee2', '#a94c3a', '#e6dfcc', '#4a7864', '#d9a94e'][floor(q * 977 % 7)], X = this.ctx;
      const sh = L.night ? [0.3, -0.2] : [L.sh[0] * 0.8 * min(1.4, L.sl), L.sh[1] * 0.8 * min(1.4, L.sl)]; X.save(); this.poly(R(1.02, sh[0], sh[1]).map((p) => this.p(...p, z)), css(H === 'print' ? L.dark : z1 == null ? L.waterD : L.shade, H === 'engraved' ? 0.4 : H === 'print' ? 0.8 : 0.55)); X.restore();
      this.prism(R(1), z, z + 0.7, col, { blind: 1, top: null }); this.poly(R(1).map((p) => this.p(...p, z + 0.7)), H === 'engraved' || H === 'print' ? this.col(L.low) : this.col(mul(hex(H === 'paper' ? '#efe8d8' : col), L.flat)), this.ink(0.7), this.lw * 0.6); this.poly(R(0.76).map((p) => this.p(...p, z + 0.62)), H === 'engraved' ? this.col(L.low) : H === 'print' ? this.col(L.mid) : this.col(mul(H === 'paper' ? [214, 200, 178] : q * 7 % 1 < 0.3 ? [122, 148, 156] : [186, 146, 104], L.flat)), H === 'engraved' ? this.ink(0.6) : null, this.lw * 0.4);
      if (k > 2.2) for (const u of q > 0.62 ? [0.3] : [-0.45, 0.15]) this.line(pt(l * u, -w * 0.66, 0.68), pt(l * u, w * 0.66, 0.68), H === 'print' ? this.col(L.low) : this.ink(0.6), max(0.7, k * 0.16));
      if (out && q > 0.35) { const m = pt(0.2, 0, 6.4), b = pt(0.2, 0, 0.8), e = pt(-l * 0.95, 0.4, 1.5), j = pt(l * 0.95, 0, 0.9); this.line(b, m, this.ink(0.9), max(0.8, this.lw)); this.poly([m, [b[0], b[1] - k * 0.7], e], this.col(H === 'print' || H === 'engraved' ? L.low : mul([246, 240, 226], L.flat)), this.ink(0.6), this.lw * 0.6); this.poly([lerp(b, m, 0.86), j, lerp(b, m, 0.12)], this.col(H === 'print' ? L.warm : H === 'engraved' ? L.low : mul([228, 214, 190], L.flat)), this.ink(0.6), this.lw * 0.6); } else if (q > 0.62) this.block([x - c * 0.5, y - s * 0.5], z + 0.7, w * 1.1, 1.5, 0.8, a, '#f4f1ea', { blind: 1 });
      if (out && H !== 'engraved') { X.beginPath(); for (const e of [-1, 1]) { X.moveTo(...pt(-l, 0, 0)); X.quadraticCurveTo(...pt(-l * 1.6, e * w * 0.7, 0), ...pt(-l * 2.9, e * w * 1.5, 0)); } X.strokeStyle = css(L.foam, 0.6); X.lineWidth = this.lw * 0.7; X.stroke(); }
    },
  });
}

// Several pictures of one call. The map and the heights that all of them need are fetched once, then each is drawn by a process of its own
async function many([where, out, json]) {
  const { try: tries, views, ...all } = wishes(json), t0 = Date.now(), name = (n) => /^[a-z0-9][a-z0-9_-]{0,40}$/i.test(n) || say(`"${n}" cannot be the name of a folder: letters, digits and - only.`); if (tries && views) say('"try" finds the angle, "views" draws in full: give one of them.');
  if (tries && !(Array.isArray(tries) && tries.length && tries.length < 13)) say('"try" is a list of one to twelve sets of wishes, like [{"look":20},{"look":70,"tilt":28}].'); if (views && (typeof views !== 'object' || Array.isArray(views) || !Object.keys(views).length)) say('"views" is a set of named wishes, like {"opening":{},"desk":{"size":[2880,1800]}}.');
  const to = tries ? fs.mkdtempSync(path.join(os.tmpdir(), 'town-try-')) : out, list = (tries ? tries.map((w, i) => [String(i + 1), w]) : Object.entries(views)).map(([n, w]) => {
    name(n); const { point, ...own } = w || {}, g = { ...all, ...own }; if (tries) { const [W, H] = g.size || KNOWN.size, k = Math.min(1, 1000 / Math.max(W, H)); Object.assign(g, { size: [Math.max(200, Math.round(W * k)), Math.max(200, Math.round(H * k))], night: false, dusk: false, signH: 0, signFont: 0, quick: true }); }
    if (point && !(Array.isArray(point) && point.length === 2)) say('"point" has to be [lat, lon].'); const at = point ? point.join(',') : where; return { n, at, g, w: w || {}, o: options([at, path.join(to, n), g]) };
  });
  // what they need is fetched before they start: nearly the same box twice is asked for once, and of the next only what is missing
  const join = (a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])], sets = []; for (const e of list) { if (e.o.map) continue; const x = extent(e.o); heights(e.o, x.high); const s = sets.find((q) => q.land === x.land && q.o.keep === e.o.keep && sizeOf([join(q.B, x.B)]) < Math.max(sizeOf([q.B]), sizeOf([x.B])) * 1.2); if (s) { s.B = join(s.B, x.B); s.CB = join(s.CB, x.CB); } else sets.push({ o: e.o, land: x.land, B: x.B, CB: x.CB }); }
  if (!tries) for (const s of sets.sort((p, q) => sizeOf([q.B]) - sizeOf([p.B]))) { overpass(s.o, s.land ? 'land' : 'town', s.B, s.land ? LAND : DETAIL, true); overpass(s.o, 'coast', s.CB, COAST, true); } const map = Math.round((Date.now() - t0) / 1000);
  let i = 0, bad = 0; const told = []; await Promise.all(Array.from({ length: Math.min(list.length, Math.max(1, Math.min(tries ? 4 : 3, os.cpus().length - (tries ? 0 : 1)))) }, async () => {
    while (i < list.length) { const e = list[i++]; await new Promise((ok) => { let text = ''; const c = require('child_process').spawn(process.execPath, [__filename, e.at, path.join(to, e.n), JSON.stringify(e.g)], { stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, ...(awake && !awake.length ? { [NONE]: '1' } : {}) } }); for (const s of [c.stdout, c.stderr]) s.on('data', (d) => { text += d; }); c.on('close', (code) => { if (code) bad += 1; e.bad = code; told.push([e, text.trim()]); ok(); }); }); }
  }));
  told.sort((a, b) => list.indexOf(a[0]) - list.indexOf(b[0])); for (const [e, text] of told) if (!tries || e.bad) console.log(`${tries ? 'Try' : 'View'} ${e.n}${e.bad ? ' was not drawn' : ''}: ${text}\n`);
  if (tries) { const good = list.filter((e) => !e.bad); if (good.length) await sheet(good.map((e) => ({ n: e.n, w: Object.entries(e.w).map(([k, v]) => `${k} ${JSON.stringify(v).replace(/"/g, '')}`).join('  ') || 'as given', file: path.join(to, e.n, 'town.png') })), out); fs.rmSync(to, { recursive: true, force: true }); if (good.length) console.log(`${path.join(out, 'try.png')}\n${good.length} angles on one sheet. Look at it, choose one, then draw it in full.`); }
  console.log(`Map and heights ${map} s, all together ${Math.round((Date.now() - t0) / 1000)} s.`); if (bad) process.exit(1);
}
async function sheet(all, out) {
  const { launch } = require('./proof.js'); fs.mkdirSync(out, { recursive: true }); const size = (f) => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }, [w, h] = size(all[0].file), n = Math.min(all.length, w > h ? 2 : all.length > 8 ? 6 : 4), b = await launch();
  try { const p = await b.newPage({ viewport: { width: n * (w + 12) + 12, height: 400 } }); await p.setContent(`<style>body{margin:12px;background:#fff;display:grid;grid-template-columns:repeat(${n},${w}px);gap:12px;font:600 19px/1.25 sans-serif;color:#111}img{display:block;width:100%}p{margin:0 0 6px;min-height:48px}b{font-size:30px;margin-right:8px}</style>${all.map((e) => `<div><p><b>${e.n}</b>${e.w.replace(/[<&]/g, '')}</p><img src="data:image/png;base64,${fs.readFileSync(e.file).toString('base64')}"></div>`).join('')}`, { waitUntil: 'load' }); await p.screenshot({ path: path.join(out, 'try.png'), fullPage: true }); } finally { await b.close(); }
}

module.exports = { point: T.point, sea, join, sun, png, gaps };
if (require.main === module) (async (a) => { const g = wishes(a[2]); return g && (g.try || g.views) ? many(a) : town(a); })(process.argv.slice(2)).catch((e) => { console.error(e.plain ? e.message : e.stack); process.exit(e.plain ? 2 : 1); });
