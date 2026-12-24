#!/usr/bin/env node
/* eslint-disable */
// Photographs a page the way he sees it, one phone screen per picture, and lists the faults a machine can prove.
//
//   node proof.js <url | page.html | folder> [--out folder] [--steps steps.json] [--dark] [--wide] [--alone] [--at 2026-10-17T16:00] [--zone America/New_York] [--size 402x874] [--beside folder] [--webp] [--ref source.jpg]...
//
//   --out     where the pictures go. Without it: a temporary folder, so that they never lie in the project and hold up a release.
//   folder    holding an index.html: served on a local port, as a built app needs. Holding only pictures: one numbered sheet of them.
//   --dark    only the dark version. Without it: light, and dark too when the page has one.
//             A dark version behind a button of the page, not behind the phone's setting, is reached with a step.
//             Where the opening view is the same in the dark, no dark picture is kept and nothing further is opened in the dark.
//   --wide    also at 1440 x 900.
//   --alone   only this page. Without it, and without --steps, the tool opens up to three pages behind it by itself, one of each kind that a
//             link or a button leads to, photographs them too and names their faults.
//   --at      the day and hour at which the page's clock starts, and it runs on: for an app that shows today, tonight, the season.
//             It is the time in --zone, unless it ends in Z or an offset (+02:00).
//   --zone    the time zone of the page. Without it: this machine's.
//   --size    the phone's size in points, in place of 390x844.
//   --beside  a second folder of pictures this tool took, of the same views after a repair; the first one holds them from before. Each screen stands
//             beside what it became, on sheets for a fresh pair of eyes: whoever repaired does not see what it cost.
//   --webp    the finished pictures as WebP under 400 kB each, small enough to push. Without it: PNG.
//   --ref     a picture of the real thing, set first on the contact sheet. Repeat for more.
//   --steps   a list of steps, done in order after the opening view. A step with a "name" is photographed, and all its screens with "all": true:
//             [{"click": "text=Add", "name": "empty form"}, {"type": ["#title", "Tulip shell"], "press": "Enter", "name": "saved", "all": true}]
//             Actions: goto (url), click (selector or [x, y]), type ([selector, text]), press (key), scroll (selector or pixels), wait (ms).
//
// A game, a hand of cards, a form filled in: what steps cannot reach, a script of your own plays, and its pictures are measured as well:
//   const { shot, told } = require('<this folder>/proof.js');
//   await shot(page, '/tmp/before/hand.png'); // in place of page.screenshot({ path }), as often as you like
//   await told(); // prints what this tool would have said about them, and gives back how many faults a machine can prove
//
// Beside the pictures: words.png, where words meet something, and small.png, what is drawn 72 px or smaller, numbered and without its words.
//
// Never one picture of a whole long page: a model reads a picture at 2,576 px at most, so ten screens in one come out with 5 px letters.
// Exit code 0 when everything asked for was photographed, whatever the faults: this is a report, not a gate.
process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY = '1'; // a font that never arrives must not stop the picture
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const { pathToFileURL } = require('url');
const { inPage, measure } = require('./faults.js');

const MAX_SCREENS = 12;
const PICTURE = /\.(png|jpe?g|webp|svg|gif|avif)$/i;
const OWN = /^(phone|wide)(-dark)?-\d+(-.+)?\.(png|webp)$/; // a picture this tool took
const MIME = {
  html: 'text/html',
  js: 'text/javascript',
  mjs: 'text/javascript',
  css: 'text/css',
  json: 'application/json',
  svg: 'image/svg+xml',
  png: 'image/png',
  jpg: 'image/jpeg',
  jpeg: 'image/jpeg',
  webp: 'image/webp',
  gif: 'image/gif',
  avif: 'image/avif',
  woff: 'font/woff',
  woff2: 'font/woff2',
  ttf: 'font/ttf',
  wasm: 'application/wasm',
  webmanifest: 'application/manifest+json',
};
const ACTIONS = ['goto', 'click', 'type', 'press', 'scroll', 'wait', 'swipe', 'run'];
const mime = (f) => MIME[path.extname(f).slice(1).toLowerCase()] || 'application/octet-stream';
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
const first = (e) => String((e && e.message) || e).split('\n')[0];
const stop = (why) => {
  throw new Error(why);
};

// A folder of its own for each page, the same one on the next run.
const aside = (tool, name) => path.join(os.tmpdir(), tool, name.replace(/[^\p{L}\p{N}.]+/gu, '-').replace(/^-+|-+$/g, '').slice(-80) || 'page');

// The moment meant by a day and an hour: what a clock in that zone shows then, or as it is when it brings its own offset.
function moment(at, zone) {
  const [, day, offset] = /^(\d{4}-\d\d-\d\dT\d\d:\d\d)(?::00)?(Z|[+-]\d\d:\d\d)?$/.exec(at) || [];
  const wall = Date.parse(`${day}Z`);
  if (Number.isNaN(wall) || new Date(wall).toISOString().slice(0, 16) !== day || (offset && Number.isNaN(Date.parse(day + offset))))
    stop(`--at ${at}: no such day and hour, write it as 2026-10-17T16:00`);
  if (offset) return Date.parse(day + offset);
  const clock = new Intl.DateTimeFormat('en', { timeZone: zone, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' });
  const ahead = (t) => {
    const p = Object.fromEntries(clock.formatToParts(t).map((x) => [x.type, +x.value]));
    return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - t;
  };
  return wall - ahead(wall - ahead(wall)); // twice: the first guess may lie on the other side of a change to summer time
}

function options(argv) {
  const o = { out: '', refs: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--dark' || a === '--wide' || a === '--webp' || a === '--alone') o[a.slice(2)] = true;
    else if (a === '--out' || a === '--steps' || a === '--ref' || a === '--beside' || a === '--at' || a === '--zone' || a === '--size') {
      const v = argv[(i += 1)] || stop(`${a} needs a value`);
      if (a === '--ref') o.refs.push(v);
      else o[a.slice(2)] = v;
    } else if (a.startsWith('--')) stop(`unknown option ${a} (have --out, --steps, --dark, --wide, --alone, --at, --zone, --size, --beside, --webp, --ref)`);
    else if (o.target) stop(`one page at a time: "${o.target}" and "${a}"`);
    else o.target = a;
  }
  if (!o.target)
    stop('usage: node proof.js <url | page.html | folder> [--out folder] [--steps steps.json] [--dark] [--wide] [--alone] [--at 2026-10-17T16:00] [--zone America/New_York] [--size 402x874] [--beside folder] [--webp] [--ref picture]');
  if (!o.out) o.out = aside('proof', /^(https?|file|data|about):/.test(o.target) ? o.target : path.resolve(o.target));
  if (o.zone) {
    try {
      o.zone = new Intl.DateTimeFormat('en', { timeZone: /^[a-z]/i.test(o.zone) ? o.zone : '-' }).resolvedOptions().timeZone;
    } catch (e) {
      stop(`--zone ${o.zone}: no such time zone (one is America/New_York)`);
    }
  }
  if (o.at) o.at = moment(o.at, o.zone);
  if (o.size) {
    const [w, h] = (/^\d{3,4}x\d{3,4}$/.test(o.size) ? o.size : '0x0').split('x').map(Number);
    if (Math.min(w, h) < 200 || Math.max(w, h) > 1600) stop(`--size ${o.size}: width x height in points, 200 to 1600 each, as 402x874`);
    o.size = [w, h];
  }
  for (const r of o.refs) if (!fs.existsSync(r)) stop(`no such picture: ${r}`);
  if (o.steps) {
    try {
      o.steps = JSON.parse(fs.readFileSync(o.steps, 'utf8'));
    } catch (e) {
      stop(`${o.steps}: ${first(e)}`);
    }
    if (!Array.isArray(o.steps)) stop('the steps file must hold a list: [{"click": "text=Add", "name": "form"}]');
    ready(o.steps, 'the steps file');
  } else o.steps = [];
  return o;
}

// The Playwright of the project, else the one installed for the whole machine: a chat may start without NODE_PATH, and a project may
// bring a version whose browser was never downloaded. The first that opens a browser is taken.
async function launch(args = [], more = {}) {
  const all = path.join(path.dirname(process.execPath), '..', 'lib', 'node_modules');
  const npm = () => require('child_process').execSync('npm root -g', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim();
  const places = [() => 'playwright', () => require.resolve('playwright', { paths: [process.cwd()] }), () => path.join(all, 'playwright'), () => path.join(npm(), 'playwright')];
  let why = 'Playwright is missing: npm install -g playwright, then npx playwright install chromium';
  for (const place of places) {
    let found;
    try {
      found = require(place());
    } catch (e) {
      continue;
    }
    try {
      return await found.chromium.launch({ args, ...more });
    } catch (e) {
      why = `Playwright is here, but its browser does not start (npx playwright install chromium): ${first(e)}`;
    }
  }
  return stop(why);
}

// The sub-folder a site was built for: its page asks for /shop/assets/x.js and the folder holds assets/x.js. Found in the page and not
// guessed for each file, so a file that is really missing is still reported.
function base(root) {
  const there = (f) => fs.existsSync(path.join(root, f)) && fs.statSync(path.join(root, f)).isFile();
  for (const [, f] of fs.readFileSync(path.join(root, 'index.html'), 'utf8').matchAll(/\b(?:src|href)\s*=\s*["']?(\/[^/"'\s>?#][^"'\s>?#]*\.\w+)/g)) {
    const parts = decodeURI(f).split('/').slice(1);
    for (let n = 0; n < parts.length; n += 1) if (there(parts.slice(n).join('/'))) return n ? `/${parts.slice(0, n).join('/')}` : '';
  }
  return '';
}

// A built app opened from disk finds neither /assets nor its modules, so a folder is served.
function serve(root, under) {
  const server = http.createServer((req, res) => {
    let name = req.url.split(/[?#]/)[0];
    try {
      name = decodeURIComponent(name);
    } catch (e) {} // a stray % is part of the name
    name = path.normalize(name);
    if (under && `${name}/`.startsWith(`${under}/`)) name = name.slice(under.length);
    let f = path.join(root, name);
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
    if (!fs.existsSync(f) && !path.extname(f)) f = path.join(root, 'index.html'); // a route of a one-page app
    if (!f.startsWith(root) || !fs.existsSync(f)) {
      res.writeHead(404);
      res.end();
      return;
    }
    res.writeHead(200, { 'content-type': mime(f) });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok(server)));
}

const TITLES = {
  sideways: 'the page scrolls sideways',
  blank: 'nothing is drawn',
  cut: 'text cut off or covered',
  close: 'words that run into each other',
  overlap: 'text over text',
  line: 'a row out of line with the rest',
  contrast: 'too little contrast',
  small: 'text under 11 px',
  tap: 'tap target under 40 px',
  value: 'a value that went wrong (unless the page is about code or maths)',
  image: 'image missing',
  strip: 'on an iPhone a stripe of another colour above the page',
  soft: 'picture softer than the screen, or out of its proportions',
  request: 'file that did not load',
  font: 'font replaced',
  console: 'error in the console',
};

async function within(ms, what, work) {
  let t;
  try {
    return await Promise.race([
      work,
      new Promise((_, no) => {
        t = setTimeout(() => no(new Error(what)), ms);
      }),
    ]);
  } finally {
    clearTimeout(t);
  }
}

async function shoot(page, file) {
  try {
    await page.screenshot({ path: file, timeout: 15000 });
  } catch (e) {
    // a page that paints without rest can starve the usual way
    const c = await page.context().newCDPSession(page);
    const r = await within(
      20000,
      'the page could not be photographed: it keeps the browser busy without a pause',
      c.send('Page.captureScreenshot', { format: 'png' }),
    );
    fs.writeFileSync(file, Buffer.from(r.data, 'base64'));
  }
}

// One picture held against the page it shows: photographed again at once, without its words; then both are compared.
async function bared(page, photo, ask, last, phone) {
  const shown = fs.readFileSync(photo).toString('base64');
  const scan = await ask(([l, p]) => window.__proof.scan(l, p), [last, phone]);
  let bare = null;
  if (scan.boxes.length) {
    await ask(() => window.__proof.hideText());
    const f = path.join(path.dirname(photo), `.${path.basename(photo, '.png')}-bare.png`);
    try {
      await shoot(page, f);
      bare = fs.readFileSync(f).toString('base64');
    } finally {
      fs.rmSync(f, { force: true });
      await ask(() => window.__proof.showText());
    }
  }
  return { scan, bare, shown };
}
const weighed = (bench, { scan, bare, shown }) => bench.evaluate(measure, { shown, bare, boxes: scan.boxes, k: scan.k });

// Runs in the browser: the same picture as WebP, as fine as 400 kB allow.
async function pack(png) {
  const i = new Image();
  i.src = `data:image/png;base64,${png}`;
  await i.decode();
  const c = Object.assign(document.createElement('canvas'), { width: i.naturalWidth, height: i.naturalHeight });
  c.getContext('2d').drawImage(i, 0, 0);
  let made = '';
  for (const quality of [0.86, 0.74, 0.6, 0.45, 0.3]) {
    made = c.toDataURL('image/webp', quality).split(',')[1];
    if (made.length * 0.75 < 400e3) break;
  }
  return made;
}

// Width to height of a picture, out of its head: PNG, WebP, JPEG; any other counts as square.
function shape(f) {
  const b = fs.readFileSync(f);
  if (b.toString('latin1', 12, 16) === 'IHDR') return b.readUInt32BE(16) / b.readUInt32BE(20);
  if (b.toString('latin1', 0, 4) === 'RIFF') {
    const kind = b.toString('latin1', 12, 16);
    if (kind === 'VP8X') return (1 + b.readUIntLE(24, 3)) / (1 + b.readUIntLE(27, 3));
    if (kind === 'VP8L') return (1 + (b.readUInt32LE(21) & 0x3fff)) / (1 + ((b.readUInt32LE(21) >> 14) & 0x3fff));
    return (b.readUInt16LE(26) & 0x3fff) / (b.readUInt16LE(28) & 0x3fff);
  }
  if (b[0] === 0xff && b[1] === 0xd8)
    for (let i = 2; i < b.length - 9 && b[i] === 0xff; i += 2 + b.readUInt16BE(i + 2))
      if (b[i + 1] >= 0xc0 && b[i + 1] <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(b[i + 1])) return b.readUInt16BE(i + 7) / b.readUInt16BE(i + 5);
  return 1;
}

// Every tile on one sheet a model reads without shrinking it (2,576 px and 4,784 squares of 28 px); a second sheet only when the tiles would get too small.
async function contact(browser, tiles, w, h, least, file, pairs) {
  const step = pairs ? 2 : 1; // two that belong together stand in one row and on one sheet
  const fit = (n) => {
    let best = { s: 0 };
    for (let c = n - (n % step); c > 0; c -= step) {
      const r = Math.ceil(n / c);
      for (let s = 1; s > best.s; s -= 0.02) {
        const W = Math.ceil(c * (w * s + 14) + 14);
        const H = Math.ceil(r * (h * s + 40) + 14);
        if (Math.max(W, H) <= 2576 && Math.ceil(W / 28) * Math.ceil(H / 28) <= 4784) {
          best = { s, c, W, H };
          break;
        }
      }
    }
    return best;
  };
  let per = tiles.length;
  while (per > step && fit(per).s < least) per -= step;
  const made = [];
  for (let i = 0; i < tiles.length; i += per) {
    const part = tiles.slice(i, i + per);
    const { s, c, W, H } = fit(per);
    const tw = Math.floor(w * s);
    const th = Math.floor(h * s);
    const page = await browser.newPage({
      viewport: {
        width: Math.min(W, part.length * (tw + 14) + 14),
        height: part.length < per ? Math.ceil(Math.ceil(part.length / c) * (th + 40) + 14) : H,
      },
    });
    const html = path.join(path.dirname(file), '.sheet.html'); // beside the pictures: forty of them inside one page would fill the memory
    fs.writeFileSync(
      html,
      `<!doctype html><meta charset="utf-8"><body style="margin:0;padding:7px 14px;background:#8c8c8c;display:grid;grid-template-columns:repeat(${Math.min(c, part.length)},${tw}px);gap:0 14px;font:600 17px/28px sans-serif;color:#000">${part.map((t) => `<div style="height:${th + 40}px;overflow:hidden;white-space:nowrap">${esc(t.label)}${t.file ? `<br><img src="${esc(pathToFileURL(path.resolve(t.file)).href)}" style="max-width:${tw}px;max-height:${th}px">` : ''}</div>`).join('')}`,
    );
    try {
      await page.goto(pathToFileURL(path.resolve(html)).href);
    } finally {
      fs.rmSync(html, { force: true });
    }
    const bad = await page.evaluate(() =>
      Promise.all(
        [...document.images].map((x) =>
          x.decode().then(
            () => 0,
            () => 1,
          ),
        ),
      ),
    );
    const broken = part.filter((t) => t.file).filter((_, k) => bad[k]).map((t) => t.label);
    if (broken.length) stop(`not a readable picture: ${broken.join(', ')}`);
    const f = tiles.length > per ? file.replace(/\.png$/, `-${i / per + 1}.png`) : file;
    await page.screenshot({ path: f });
    await page.close();
    made.push(f);
  }
  return made;
}

// The pictures in a folder, view by view: this tool's own, the opening, then each page behind it or each named step, in the order they were taken, one of each view in the dark;
// and those of any other tool by their name, upright ones with the phone's, wide ones with the computer's.
function views(dir) {
  const found = { phone: new Map(), wide: new Map() };
  for (const f of fs.readdirSync(dir).sort((a, b) => a.localeCompare(b, 'en', { numeric: true }))) {
    const [, kind, dark, , name] = /^(phone|wide)(-dark)?-(\d+)(?:-(.+))?\.(?:png|webp)$/.exec(f) || [];
    if (!kind) {
      if (!/\.(png|webp|jpe?g)$/i.test(f) || /^(sheet|pairs|small|words)\b/.test(f)) continue;
      found[shape(path.join(dir, f)) > 1 ? 'wide' : 'phone'].set(f.replace(PICTURE, ''), [path.join(dir, f)]);
      continue;
    }
    const key = `${(name || 'opening').replace(/-/g, ' ')}${dark ? ', dark' : ''}`;
    if (!found[kind].has(key)) found[kind].set(key, []);
    if (!dark || !found[kind].get(key).length) found[kind].get(key).push(path.join(dir, f));
  }
  return found;
}

// Each view before beside the same view now. A page whose link got other words is the one at the same place among those left over.
async function beside(browser, before, now, file) {
  const [old, young] = [before, now].map((d) => (fs.existsSync(d) ? views(d) : stop(`no such folder: ${d}`)));
  for (const [d, v] of [[before, old], [now, young]]) if (!v.phone.size && !v.wide.size) stop(`${d} holds no picture that could stand beside another`);
  const made = [];
  const alike = new Set(); // what the repair left as it was: room on the sheet for nothing
  for (const [kind, w, h, least] of [['phone', 390, 844, 0.85], ['wide', 1440, 900, 0.72]]) {
    const left = [...young[kind].keys()].filter((k) => !old[kind].has(k));
    const tiles = [];
    const said = [];
    for (const [k, was] of old[kind]) {
      const same = young[kind].has(k) ? k : k.endsWith(', dark') || !OWN.test(path.basename(was[0])) ? undefined : left.find((x) => !x.endsWith(', dark') && OWN.test(path.basename(young[kind].get(x)[0])));
      const is = young[kind].get(same) || [];
      if (left.includes(same)) left.splice(left.indexOf(same), 1);
      if (!is.length && k.endsWith(', dark')) continue;
      for (let i = 0; i < Math.max(was.length, is.length); i += 1) {
        const name = `${k}${was.length + is.length > 2 ? ` ${i + 1}` : ''}`;
        if (was[i] && is[i] && fs.readFileSync(was[i]).equals(fs.readFileSync(is[i]))) {
          alike.add(name);
          continue;
        }
        tiles.push({ file: was[i], label: was[i] ? `before: ${name}` : 'before: ended above' }, { file: is[i], label: is[i] ? `now: ${name}` : is.length ? 'now: ends above' : 'now: not photographed' });
        said.push(name);
      }
    }
    if (tiles.length) for (const f of await contact(browser, tiles, w, h, least, file(`pairs-${kind}.png`), true)) made.push([f, kind, said.join(', ')]);
  }
  if (!made.length) stop('every picture is the same in both folders: nothing was repaired, or one of them was photographed twice');
  return { made, alike: [...alike] };
}

// How rich and how still is the opening screen, 390 px wide? Rich: by how much lightness varies inside the middle one of all squares of 26 px. Still: of the
// calmest third of its height, the share of squares of 13 px in which next to nothing changes. Against the marks of 152 screens judged blind: from 12 on the
// first went with more detail, and from 70% on the second with calm (7.3 of 10, below that 5.7); neither says anything about the idea.
async function even(png) {
  const i = new Image();
  i.src = `data:image/png;base64,${png}`;
  await i.decode();
  const w = 390;
  const h = Math.round((i.naturalHeight * w) / i.naturalWidth);
  const c = Object.assign(document.createElement('canvas'), { width: w, height: h });
  const x = c.getContext('2d', { willReadFrequently: true });
  x.imageSmoothingQuality = 'high';
  x.drawImage(i, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data;
  const lin = (v) => (v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
  const root = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const lab = [0, 1, 2].map(() => new Float32Array(w * h)); // lightness, green to red, blue to yellow
  for (let p = 0; p < w * h; p += 1) {
    const [r, g, b] = [lin(d[4 * p]), lin(d[4 * p + 1]), lin(d[4 * p + 2])];
    const [X, Y, Z] = [(0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089].map(root);
    lab[0][p] = 116 * Y - 16;
    lab[1][p] = 500 * (X - Y);
    lab[2][p] = 200 * (Y - Z);
  }
  // how much a value varies inside each square, row by row
  const varies = (of, side) =>
    Array.from({ length: Math.floor(h / side) }, (_, ty) =>
      Array.from({ length: Math.floor(w / side) }, (__, tx) => {
        let sum = 0;
        let squares = 0;
        for (let y = ty * side; y < (ty + 1) * side; y += 1)
          for (let k = tx * side; k < (tx + 1) * side; k += 1) {
            const v = of[y * w + k];
            sum += v;
            squares += v * v;
          }
        return Math.sqrt(Math.max(0, squares / side ** 2 - (sum / side ** 2) ** 2));
      }),
    );
  const all = varies(lab[0], 26).flat().sort((a, b) => a - b);
  const [l, a, b] = lab.map((of) => varies(of, 13));
  const rows = l.map((row, y) => row.filter((v, k) => v + (a[y][k] + b[y][k]) / 2 < 4).length / row.length).sort((x1, x2) => x2 - x1);
  const third = rows.slice(0, Math.max(1, Math.floor(rows.length / 3)));
  return { middle: all[Math.floor(0.5 * (all.length - 1))], still: third.reduce((s, v) => s + v, 0) / third.length };
}

// The places where words meet a drawing, an edge or each other, cut out at double size onto one sheet: a list of names is read over, a picture is not.
// With `alone` each is cut out along its own edge, with nothing of the page around it.
async function spots({ list, photos, w, h, bar, most, alone }) {
  const gap = 14;
  const cols = Math.min(most, list.length);
  const c = Object.assign(document.createElement('canvas'), { width: cols * (w + gap) + gap, height: Math.ceil(list.length / cols) * (h + bar + gap) + gap });
  const x = c.getContext('2d');
  x.fillStyle = '#8c8c8c';
  x.fillRect(0, 0, c.width, c.height);
  x.imageSmoothingQuality = 'high';
  const pictures = {};
  for (const [n, s] of list.entries()) {
    if (!pictures[s.photo]) {
      pictures[s.photo] = new Image();
      pictures[s.photo].src = `data:image/png;base64,${photos[s.photo]}`;
      await pictures[s.photo].decode();
    }
    const i = pictures[s.photo];
    const dots = i.naturalWidth / s.k; // pixels of the picture for each point of the page
    const by = alone ? 2 : Math.min(2, (w - 40) / Math.max(1, s.b.r - s.b.l)); // a long line whole, everything else at double size
    const [tw, th] = alone ? [by * (s.b.r - s.b.l), by * (s.b.b - s.b.t)] : [w, h];
    const [sw, sh] = [(tw / by) * dots, (th / by) * dots];
    const left = Math.max(0, Math.min(i.naturalWidth - sw, ((s.b.l + s.b.r) / 2) * dots - sw / 2));
    const top = Math.max(0, Math.min(i.naturalHeight - sh, ((s.b.t + s.b.b) / 2) * dots - sh / 2));
    const [tx, ty] = [gap + (n % cols) * (w + gap), gap + Math.floor(n / cols) * (h + bar + gap)];
    x.drawImage(i, left, top, sw, sh, tx, ty + bar, tw, th);
    x.fillStyle = '#000';
    x.font = '600 20px sans-serif';
    x.fillText(alone ? `${n + 1}` : `${n + 1}  ${s.what}, ${s.where}`, tx, ty + 24, w);
  }
  return c.toDataURL('image/png').split(',')[1];
}

// The largest rectangle of a computer's screen in which nothing is drawn, in hundredths of its width and height. Of 25 such screens judged
// blind, six had one of 13% or more, and readers called just these empty or half empty; for the others they did not agree.
async function bareOf(png) {
  const i = (window.held || {})[png] || Object.assign(new Image(), { src: `data:image/png;base64,${png}` });
  await i.decode();
  const [w, h, side] = [1440, 900, 12];
  const c = Object.assign(document.createElement('canvas'), { width: w, height: h });
  const x = c.getContext('2d', { willReadFrequently: true });
  x.imageSmoothingQuality = 'high';
  x.drawImage(i, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data;
  const cols = w / side;
  const rows = h / side;
  const up = new Array(cols).fill(0); // how many still squares lie above each other, up to this row
  let best = [0, 0, 0, 0, 0];
  for (let ty = 0; ty < rows; ty += 1) {
    for (let tx = 0; tx < cols; tx += 1) {
      let sum = 0;
      let squares = 0;
      for (let y = ty * side; y < (ty + 1) * side; y += 1)
        for (let k = tx * side; k < (tx + 1) * side; k += 1) {
          const v = 0.299 * d[4 * (y * w + k)] + 0.587 * d[4 * (y * w + k) + 1] + 0.114 * d[4 * (y * w + k) + 2];
          sum += v;
          squares += v * v;
        }
      up[tx] = squares / side ** 2 - (sum / side ** 2) ** 2 < 2.56 ? up[tx] + 1 : 0;
    }
    for (let from = 0; from < cols; from += 1)
      for (let to = from, high = up[from]; to < cols && high; to += 1) {
        high = Math.min(high, up[to]);
        const area = high * (to - from + 1);
        if (area > best[0]) best = [area, from / cols, (to + 1) / cols, (ty + 1 - high) / rows, (ty + 1) / rows];
      }
  }
  return { share: best[0] / (cols * rows), at: best.slice(1).map((v) => Math.round(100 * v)) };
}

// How much of a phone's screen is drawn once its words are away, in squares of 12 points. "Screen after screen of text" was what readers named
// most often behind a good opening: such screens had 0 to 9% left, those nobody called so 15 to 50%.
async function drawnOn(png) {
  const i = (window.held || {})[png] || Object.assign(new Image(), { src: `data:image/png;base64,${png}` });
  await i.decode();
  const [w, side] = [195, 6];
  const h = Math.round((i.naturalHeight * w) / i.naturalWidth);
  const x = Object.assign(document.createElement('canvas'), { width: w, height: h }).getContext('2d', { willReadFrequently: true });
  x.drawImage(i, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data;
  let drawn = 0;
  let all = 0;
  for (let ty = 0; ty + side <= h; ty += side)
    for (let tx = 0; tx + side <= w; tx += side) {
      let sum = 0;
      let squares = 0;
      for (let y = ty; y < ty + side; y += 1)
        for (let k = tx; k < tx + side; k += 1) {
          const v = 0.299 * d[4 * (y * w + k)] + 0.587 * d[4 * (y * w + k) + 1] + 0.114 * d[4 * (y * w + k) + 2];
          sum += v;
          squares += v * v;
        }
      all += 1;
      drawn += squares / side ** 2 - (sum / side ** 2) ** 2 >= 4;
    }
  return all ? drawn / all : 1;
}
const WORDY = 0.1;

// The strip behind an iPhone's clock (`P.strip`) against the edge of the page under it. Where little of that edge has its colour and the edge as a whole
// has another, he sees a stripe: then the colour that would join them, the one most of the edge has, or its mean where it is a picture of many.
async function stripe([png, c]) {
  const i = (window.held || {})[png] || Object.assign(new Image(), { src: `data:image/png;base64,${png}` });
  await i.decode();
  const w = 195;
  const x = Object.assign(document.createElement('canvas'), { width: w, height: 1 }).getContext('2d', { willReadFrequently: true });
  x.drawImage(i, 0, 0, i.naturalWidth, i.naturalWidth / w, 0, 0, w, 1);
  const d = x.getImageData(0, 0, w, 1).data;
  const edge = Array.from({ length: w }, (_, k) => [d[4 * k], d[4 * k + 1], d[4 * k + 2]]);
  const far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const mean = (list) => [0, 1, 2].map((n) => Math.round(list.reduce((s, p) => s + p[n], 0) / list.length));
  const near = (a) => edge.filter((p) => far(p, a) <= 40);
  if (near(c).length > 0.4 * w || far(c, mean(edge)) <= 45) return null;
  const most = edge.map(near).sort((a, b) => b.length - a.length)[0];
  const hex = (v) => `#${v.map((n) => n.toString(16).padStart(2, '0')).join('')}`;
  return `behind the clock it paints ${hex(c)}, the ground of body and html, and the page begins with ${hex(mean(most.length > 0.4 * w ? most : edge))}: give them that background-color, in the dark its own`;
}

// The share of a screen that another picture of it shows differently.
async function apart([a, b]) {
  const [one, two] = await Promise.all(
    [a, b].map(async (png) => {
      const i = new Image();
      i.src = `data:image/png;base64,${png}`;
      await i.decode();
      const c = Object.assign(document.createElement('canvas'), { width: 64, height: 128 });
      const x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(i, 0, 0, 64, 128);
      return x.getImageData(0, 0, 64, 128).data;
    }),
  );
  let n = 0;
  for (let k = 0; k < one.length; k += 4) n += Math.abs(one[k] - two[k]) + Math.abs(one[k + 1] - two[k + 1]) + Math.abs(one[k + 2] - two[k + 2]) > 36;
  return (4 * n) / one.length;
}

// The places on this picture where words meet something, each name once.
function meets({ places, crossed, near }, scan, seen, photo, base) {
  const where = path.basename(photo, '.png').replace(/^((?:phone|wide)(?:-dark)?-\d+).*/, '$1');
  const spot = (what, b, of, word) => places.push({ what, b, of, word, k: scan.k, photo, where });
  for (const [t, b] of seen.crossed) if (!crossed.has(t)) crossed.set(t, base) && spot('a line through it', b, null, t);
  for (const [t, b] of seen.near) if (!near.has(t)) near.set(t, base) && spot('something touches it', b, null, t);
  for (const f of scan.faults) if (f.b && !places.some((p) => p.of === f.what)) spot({ close: 'too close', cut: 'cut or covered', overlap: 'over each other', line: 'out of line' }[f.kind], f.b, f.what);
}

const MOST = 16; // places on one sheet
const wordsSay = (places) => `${places.length === 1 ? 'the place' : `${Math.min(MOST, places.length)} places`} where words meet a drawing, an edge or each other, at double size: strangers see these first, and none stays that somebody who draws for a living would not have put there`;
async function enlarged(bench, places, to) {
  const order = ['over each other', 'cut or covered', 'too close', 'out of line', 'a line through it', 'something touches it'];
  const list = places.filter((s) => fs.existsSync(s.photo)).sort((a, b) => order.indexOf(a.what) - order.indexOf(b.what)).slice(0, MOST);
  if (!list.length) return false;
  return laid(bench, { list, w: 520, h: 236, bar: 34, most: 4 }, to);
}
async function laid(bench, what, to) {
  const photos = Object.fromEntries([...new Set(what.list.map((s) => s.photo))].map((f) => [f, fs.readFileSync(f).toString('base64')]));
  const made = await bench.evaluate(spots, { ...what, photos }).catch(() => null);
  if (made) fs.writeFileSync(to, Buffer.from(made, 'base64'));
  return !!made;
}

// 57 of the 211 faults strangers named in finished apps were things too small to say anything: ten thumbnails alike, a drawing in a side card.
// Beside its words each seems clear to whoever made it, so the words stay away.
const TINY = 60; // on one sheet
const tinySay = (n) => `${n > TINY ? `the first ${TINY} of ${n}` : n} things shown 72 px or smaller, without their words. Can you say what each is? What says nothing is drawn again for its size (two features, larger and stronger) or goes.`;

function softOf(soft, faults) {
  for (const [kind, need, whose] of [
    ['phone', 3, 'his phone'],
    ['wide', 2, 'a good computer'],
  ])
    for (const [sort, say, words] of [
      ['few', (s) => `${s.name} ${s.wide} points wide with ${s.have} pixels, ${s.k.toFixed(1)} for each`, () => `with fewer pixels than ${whose} shows (${need} for each point), to be made again at that size, never enlarged`],
      ['bent', (s) => `${s.name} ${s.bent}`, (n) => `pressed out of ${n > 1 ? 'their' : 'its'} proportions`],
      ['flat', (s) => s.name, () => 'pressed flat, without any height'],
    ]) {
      const all = [...soft].filter(([k]) => k.startsWith(`${kind}|${sort}|`)).map((x) => x[1]);
      if (!all.length || (kind === 'wide' && sort !== 'few' && all.every((s) => soft.has(`phone|${sort}|${s.name}`)))) continue;
      all.sort((a, b) => (a.k || 0) - (b.k || 0));
      faults.set(`soft|${kind}|${sort}`, {
        kind: 'soft',
        what: `${all.length} ${all.length > 1 ? 'pictures' : 'picture'} ${words(all.length)}: ${all.slice(0, 5).map(say).join('; ')}${all.length > 5 ? ` and ${all.length - 5} more` : ''}`,
        where: all[0].where,
      });
    }
}

function listed(faults) {
  for (const [kind, title] of Object.entries(TITLES)) {
    const all = [...faults.values()].filter((f) => f.kind === kind);
    if (!all.length) continue;
    const groups = new Map();
    for (const f of all) groups.set(f.who || f.what, [...(groups.get(f.who || f.what) || []), f]);
    console.log(`${title} (${all.length})`);
    [...groups.values()]
      .slice(0, 8)
      .forEach((g) =>
        console.log(
          `  ${g[0].what}${g[0].where ? `  [${g[0].where}]` : ''}${g.length > 1 ? `, and ${g.length - 1} more like it` : ''}`,
        ),
      );
    if (groups.size > 8) console.log(`  and ${groups.size - 8} more kinds`);
  }
}

function metWords(crossed, near) {
  const notes = [];
  for (const [list, what, then] of [
    [crossed, 'a line or an edge seems to run through', 'look at these words at full size'],
    [near, 'something drawn begins less than 3 px from', 'strangers name that before anything else: move the word to where it is still, with 8 px free on every side'],
  ])
    if (list.size) {
      const words = [...list].map(([t, where]) => `${t} [${where}]`);
      notes.push(`${what} ${words.slice(0, 6).join(', ')}${words.length > 6 ? ` and ${words.length - 6} more` : ''}: ${then}`);
    }
  return notes;
}

function sayBare(bare) {
  for (const [what, bared] of bare)
    console.log(
      `\n${what}: one rectangle, ${Math.round(100 * bared.share)}% of it, holds nothing at all (from ${bared.at[0]} to ${bared.at[1]}% of its width, ${bared.at[2]} to ${bared.at[3]}% of its height). Readers called every such screen empty: compose it anew for this width, larger or with what the phone shows further down.`,
    );
}

// `wordy`: what each screen is, and how much of it is drawn. One such screen between two drawings or at the end is no fault; the first of a page is, and two in a row.
function sayWordy(wordy) {
  const pages = new Map();
  for (const [what, share] of wordy) {
    const [, page, n] = /^(.*?)(?:, screen (\d+) of.*)?$/.exec(what);
    pages.set(page, [...(pages.get(page) || []), [+(n || 1), share]]);
  }
  for (const [page, all] of pages) {
    const plain = (x) => x && x[1] < WORDY;
    const bad = all.filter((x, i) => plain(x) && (i === 0 || plain(all[i - 1]) || plain(all[i + 1])));
    if (!bad.length) continue;
    console.log(
      `\nOnly words: ${page}, ${all.length > 1 ? `${bad.length > 1 ? 'screens' : 'screen'} ${bad.map((x) => x[0]).join(', ')} of ${all.length}` : 'the whole screen'}: without them ${bad.map((x) => `${Math.round(100 * x[1])}%`).join(', ')} is drawn. Readers name this first. What stands there only as words becomes a drawing made from its facts, or falls away.`,
    );
  }
}

// For a script that plays the app by itself: the same measures for each picture it takes. One list for all of them, told at the end.
const mine = { faults: new Map(), crossed: new Map(), near: new Map(), places: [], soft: new Map(), bare: [], wordy: [], moving: [], dir: '', n: 0 };
// Runs in the browser: pictures the next questions are about, under a name.
async function hold(pictures) {
  window.held = {};
  for (const [name, png] of Object.entries(pictures)) if (png) await (window.held[name] = Object.assign(new Image(), { src: `data:image/png;base64,${png}` })).decode();
}
// Pictures are weighed on empty pages, up to three at the same time: on a single one, ten views taken at once stood in a queue.
const benches = [0, 1, 2].map(() => ({ page: null, waits: 0, end: Promise.resolve() }));
function weigh(browser, work) {
  const b = benches.reduce((a, x) => (x.waits < a.waits ? x : a));
  b.waits += 1;
  const turn = b.end.then(async () => {
    if (!b.page || b.page.isClosed()) b.page = await browser.newPage();
    return work(b.page);
  });
  b.end = turn.catch(() => {}).then(() => {
    b.waits -= 1;
  });
  return turn;
}
async function shot(page, to, options = {}) {
  fs.mkdirSync(path.dirname(path.resolve(to)), { recursive: true });
  if (!/\.png$/i.test(to)) {
    await page.screenshot({ ...options, path: to }); // another kind of picture is taken and not measured
    return to;
  }
  await page.evaluate(inPage); // does nothing where it already is
  await shoot(page, to);
  if (options.clip || options.fullPage) await page.screenshot({ ...options, path: to });
  try {
    const { width } = page.viewportSize() || { width: 390 };
    const phone = width < 700;
    const base = path.basename(to);
    const ask = (fn, arg) => within(25000, 'the page stopped answering', page.evaluate(fn, arg));
    const whole = options.clip || options.fullPage ? path.join(path.dirname(to), `.${base}`) : to;
    if (whole !== to) await shoot(page, whole);
    try {
      const got = await bared(page, whole, ask, false, phone);
      const strip = phone && whole === to && (await ask(() => window.__proof.strip()));
      const { scan, shown, bare } = got;
      mine.n += 1;
      mine.dir = path.dirname(to);
      const z = Buffer.from(shown.slice(0, 32), 'base64').readUInt32BE(16) / scan.k; // how wide the picture is stands in its head
      const { seen, empty, drawn } = await weigh(page.context().browser() || page.context(), async (bench) => {
        await bench.evaluate(hold, { shown, bare }); // handed over once: they weigh megabytes
        const held = { ...got, shown: 'shown', bare: bare && 'bare' };
        const seen = await weighed(bench, held);
        if (bare && (await bench.evaluate(stirred, { ...held, boxes: scan.boxes, k: scan.k }))) {
          // More than the words went away: a shadow of theirs, or a stone in flight, and then the two pictures show two moments. A third one, with its words, tells.
          const again = path.join(path.dirname(to), `.${base.replace(/\.png$/, '')}-again.png`);
          await shoot(page, again);
          const now = fs.readFileSync(again).toString('base64');
          fs.rmSync(again, { force: true });
          if ((await bench.evaluate(stirred, { shown: 'shown', bare: now, boxes: [], k: scan.k })) > 0.0003) {
            mine.moving.push(base);
            seen.crossed = seen.near = seen.low = [];
          }
        }
        const line = strip && (await bench.evaluate(stripe, ['shown', strip]));
        if (line) scan.faults.push({ kind: 'strip', what: line, x: 0, y: 0 });
        return { seen, empty: !phone && whole === to && (await bench.evaluate(bareOf, 'shown')), drawn: phone && whole === to && (await bench.evaluate(drawnOn, held.bare || 'shown')) };
      });
      for (const f of [...scan.faults, ...seen.low]) if (!mine.faults.has(`${f.kind}|${f.who || ''}|${f.what}`)) mine.faults.set(`${f.kind}|${f.who || ''}|${f.what}`, { ...f, where: `${base} at ${Math.round(f.x * z)}, ${Math.round(f.y * z)}` });
      if (whole === to) meets(mine, scan, seen, to, base);
      for (const s of await ask((n) => window.__proof.soft(n), phone ? 3 : 2)) {
        const key = `${phone ? 'phone' : 'wide'}|${s.flat ? 'flat' : s.bent ? 'bent' : 'few'}|${s.name}`;
        if (!mine.soft.has(key) || mine.soft.get(key).k > s.k) mine.soft.set(key, { ...s, where: base });
      }
      if (empty && empty.share >= 0.13) mine.bare.push([base, empty]);
      if (drawn !== false) mine.wordy.push([base, drawn]);
    } finally {
      if (whole !== to) fs.rmSync(whole, { force: true });
    }
  } catch (e) {
    mine.moving.push(`${path.basename(to)} (${first(e).slice(0, 80)})`);
  }
  return to;
}
async function told() {
  const { faults, crossed, near, places, soft, bare, wordy, moving, dir, n } = mine;
  const open = benches.map((b) => b.page).filter((p) => p && !p.isClosed());
  if (open.length) {
    const sheet = path.join(dir, 'words.png');
    if (await enlarged(open[0], places, sheet)) console.log(`LOOK AT  ${sheet}  ${wordsSay(places)}`);
    for (const p of open) await p.close().catch(() => {});
  }
  softOf(soft, faults);
  console.log(faults.size ? `${faults.size} fault${faults.size > 1 ? 's' : ''} a machine can prove in ${n} picture${n > 1 ? 's' : ''}:` : `No fault a machine can prove in ${n} picture${n === 1 ? '' : 's'}.`);
  listed(faults);
  sayBare(bare);
  const plain = wordy.filter((x) => x[1] < WORDY).map((x) => x[0]);
  if (plain.length) console.log(`Only words: ${plain.join(', ')}: without them under ${100 * WORDY}% of the screen is drawn. Readers name this first: what stands there only as words becomes a drawing made from its facts, or falls away.`);
  metWords(crossed, near).forEach((x) => console.log(`Note: ${x}.`));
  if (moving.length) console.log(`Note: these moved while they were taken, so their words were not measured: ${moving.join(', ')}.`);
  Object.assign(mine, { faults: new Map(), crossed: new Map(), near: new Map(), places: [], soft: new Map(), bare: [], wordy: [], moving: [], n: 0 });
  return faults.size;
}

// How much of a screen changed between two pictures of it, its words left out.
async function stirred({ shown, bare, boxes, k }) {
  const [a, b] = await Promise.all(
    [shown, bare].map(async (png) => {
      const i = (window.held || {})[png] || Object.assign(new Image(), { src: `data:image/png;base64,${png}` });
      await i.decode();
      const w = 390;
      const c = Object.assign(document.createElement('canvas'), { width: w, height: Math.round((i.naturalHeight * w) / i.naturalWidth) });
      const x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(i, 0, 0, c.width, c.height);
      return x.getImageData(0, 0, c.width, c.height);
    }),
  );
  const z = a.width / k;
  const words = new Uint8Array(a.width * a.height);
  for (const l of boxes.flatMap((t) => [t.b, ...t.lines]))
    for (let y = Math.max(0, Math.ceil(l.t * z - 4)); y <= Math.min(a.height - 1, l.b * z + 4); y += 1) {
      const from = Math.max(0, Math.ceil(l.l * z - 4));
      const to = Math.min(a.width - 1, Math.floor(l.r * z + 4));
      if (to >= from) words.fill(1, y * a.width + from, y * a.width + to + 1);
    }
  let n = 0;
  let of = 0;
  for (let y = 0; y < a.height; y += 2)
    for (let x = 0; x < a.width; x += 2) {
      if (words[y * a.width + x]) continue;
      const i = (y * a.width + x) * 4;
      of += 1;
      n += Math.abs(a.data[i] - b.data[i]) + Math.abs(a.data[i + 1] - b.data[i + 1]) + Math.abs(a.data[i + 2] - b.data[i + 2]) > 36;
    }
  return of ? n / of : 0;
}

// One page in a browser of its own, and what is done with it: go somewhere, wait until it rests, ask it. `memo` is what the browser remembers
// already; `heard` gets the errors, `early` why a picture was taken before the page had come to rest.
async function desk(browser, { width, height, phone, dark, at, zone, url, heard = [], early = () => {}, memo }) {
  const ctx = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: phone ? 2 : 1,
    isMobile: phone,
    hasTouch: phone,
    colorScheme: dark ? 'dark' : 'light',
    ignoreHTTPSErrors: true,
    timezoneId: zone,
  });
  if (at) await ctx.clock.install({ time: at }); // before the page's scripts and ours; timers, frames and animations go on
  const page = await ctx.newPage();
  page.setDefaultTimeout(5000);
  if (memo)
    await page.addInitScript((m) => {
      try {
        for (const [k, v] of Object.entries(m)) if (localStorage.getItem(k) === null) localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v));
      } catch (e) {} // a page without a place of its own remembers nothing
    }, memo);
  await page.addInitScript(inPage);
  page.on('pageerror', (e) => heard.push({ kind: 'console', what: first(e).slice(0, 220) }));
  page.on('console', (m) => {
    if (m.type() === 'error' && !/^Failed to load resource/.test(m.text()))
      heard.push({
        kind: 'console',
        what: first(m.text()).slice(0, 220) + (/^file:/.test(url) && /at 'file:/.test(m.text()) ? ' (give the folder instead of the file: it is then served)' : ''),
      });
  });
  page.on('requestfailed', (r) => {
    const why = (r.failure() || {}).errorText || '';
    if (!/ABORTED/.test(why)) heard.push({ kind: 'request', what: `${r.resourceType()} ${r.url().slice(0, 140)} (${why.replace('net::', '')})` });
  });
  page.on('response', (r) => {
    if (r.status() >= 400 && !/favicon\.ico$/.test(r.url())) heard.push({ kind: 'request', what: `${r.request().resourceType()} ${r.url().slice(0, 140)} (${r.status()})` });
  });
  const onWay = new Set(); // requests on their way
  const stuck = new Set(); // those that were waited for in vain
  const asks = {}; // how often each address was asked for: a page that looks for news again and again is not loading
  page.on('request', (r) => {
    const where = r.url().split('?')[0];
    asks[where] = (asks[where] || 0) + 1;
    if (asks[where] < 6 && !/eventsource|websocket|ping|media/.test(r.resourceType())) onWay.add(r);
  });
  for (const end of ['requestfinished', 'requestfailed']) page.on(end, (r) => onWay.delete(r) || stuck.delete(r));
  let patience = 10000;
  let alive = false; // a canvas that is never at rest: water, a game
  const ask = (fn, arg) => within(25000, 'the page stopped answering: a script runs without end', page.evaluate(fn, arg));
  // At rest: nothing on its way, no canvas in view drawn on, and a page that answers at once. Two equal pictures prove less: while a
  // map works out its next layer the browser hands out the last frame again. A canvas gets a longer silence, its layers come in bursts;
  // one that is drawn on without a pause for three seconds, with nothing on its way, lives, and no picture of it waits again.
  // After opening and scrolling, what the page has planned for the next seconds is waited for too; after a tap it is not, or a
  // short message would be gone before its picture.
  const rest = async (cap, tapped) => {
    const end = Date.now() + patience;
    let since = Date.now();
    let art = false;
    let why = '';
    let asked = !!tapped;
    let left = '';
    let still = Date.now(); // when the canvas last was at rest, or something was on its way
    for (;;) {
      await page.waitForTimeout(80);
      const t = Date.now();
      const drawn = await ask(() => window.__proof.drawn()).catch((e) => /context|navigat/i.test(e.message) || stop(first(e))); // it moved on to another page
      const now = Date.now();
      art = art || drawn;
      if (!drawn || onWay.size) still = now;
      if (drawn && !onWay.size && now - still > (alive ? 300 : 3000)) {
        alive = true;
        break;
      }
      const busy = drawn ? 'a canvas' : onWay.size ? [...onWay][0].url().slice(0, 100) : now - t > 250 ? 'a script' : '';
      if (busy) [since, why] = [now, busy];
      if (now - since > (art ? 1000 : 350)) {
        const ms = asked ? 0 : await ask(() => window.__proof.planned());
        asked = true;
        if (!ms) break;
        await page.waitForTimeout(ms + 50);
        since = Date.now();
        continue;
      }
      if (now > end) {
        left = why;
        onWay.forEach((r) => stuck.add(r)); // what stays open for ever is waited for once
        onWay.clear();
        patience = 3000;
        break;
      }
    }
    if (stuck.size) left = [...stuck][0].url().slice(0, 100);
    early(left);
    await ask(
      ([ms, w]) => {
        window.__proof.width = w;
        return window.__proof.settle(ms);
      },
      [cap, width],
    );
  };
  const settle = async (tapped) => {
    await page.waitForLoadState('domcontentloaded', { timeout: 15000 }).catch(() => {});
    await rest(8000, tapped);
  };
  // Through one of its doors: the page again from the start, then the link's address, or a tap on the button.
  const enter = async (d) => {
    await page.goto(url, { waitUntil: 'commit', timeout: 30000 });
    await settle();
    if (d.to) await page.goto(d.to, { waitUntil: 'commit', timeout: 30000 });
    else {
      const i = (await ask(() => window.__proof.doors())).find((x) => x.kind === d.kind && x.text === d.text);
      if (!i) return false;
      await page.locator(`[data-proof-door="${i.i}"]`).first().click({ timeout: 2000 });
    }
    await settle(true);
    return new URL(page.url()).host === new URL(url).host;
  };
  const close = () => within(5000, '', ctx.close()).catch(() => {});
  return { page, ask, rest, settle, enter, close };
}

// One step of a list: what a person does next.
async function act({ page, ask }, s, url) {
  const at = (sel) => page.locator(sel).locator('visible=true').first();
  for (const [k, v] of Object.entries(s)) {
    if (k === 'goto') await page.goto(new URL(v, url).href, { waitUntil: 'commit', timeout: 30000 });
    else if (k === 'click') {
      if (Array.isArray(v)) await page.mouse.click(...v);
      else await at(v).click();
    } else if (k === 'type') await at(v[0]).fill(String(v[1]));
    else if (k === 'press') await page.keyboard.press(v);
    else if (k === 'scroll') {
      if (typeof v === 'number' || v === 'end') await ask((y) => window.__proof.go(y), v);
      else await at(v).evaluate((e) => e.scrollIntoView({ block: 'start', inline: 'center', behavior: 'instant' }));
    } else if (k === 'wait') await page.waitForTimeout(v);
    else if (k === 'run') await ask((code) => (0, eval)(code), v);
    else if (k === 'swipe') {
      // a finger, or the mouse where there is none: from here to there in so many milliseconds, faster towards the end as a hand is
      const [from, to, ms = 160] = v;
      const steps = Math.max(4, Math.round(ms / 12));
      const spot = (i) => [0, 1].map((n) => from[n] + (to[n] - from[n]) * (i / steps) ** 1.5);
      const cdp = await page.context().newCDPSession(page);
      const finger = await ask(() => navigator.maxTouchPoints > 0);
      const send = (type, [x, y]) => (finger ? cdp.send('Input.dispatchTouchEvent', { type: `touch${{ down: 'Start', move: 'Move', up: 'End' }[type]}`, touchPoints: type === 'up' ? [] : [{ x, y }] }) : cdp.send('Input.dispatchMouseEvent', { type: { down: 'mousePressed', move: 'mouseMoved', up: 'mouseReleased' }[type], x, y, button: 'left', buttons: 1, clickCount: 1 }));
      await send('down', from);
      for (let i = 1; i <= steps; i += 1) {
        await page.waitForTimeout(ms / steps);
        await send('move', spot(i));
      }
      await send('up', to);
      await cdp.detach().catch(() => {});
    }
  }
}
// A list of steps, checked before a browser is opened.
const ready = (steps, where) => {
  if (!Array.isArray(steps)) stop(`${where}: the steps must be a list: [{"click": "text=Add"}]`);
  steps.forEach((s, i) => Object.keys(s).forEach((k) => [...ACTIONS, 'name', 'all'].includes(k) || stop(`${where}, step ${i + 1}: unknown "${k}" (have ${ACTIONS.join(', ')}, name, all)`)));
  return steps;
};

// Something one run finds out and another waits for.
function later() {
  let done;
  const p = new Promise((ok) => (done = ok));
  return Object.assign(p, {
    known: false,
    done(v) {
      p.known = true;
      done(v);
    },
  });
}
// What is collected about words and pictures, each thing once.
const lists = () => ({
  faults: new Map(),
  crossed: new Map(), // words that something runs through -> the first picture that shows it
  near: new Map(), // words that something drawn touches
  soft: new Map(), // pictures with too few pixels, the worst place of each
  tiny: new Map(), // what is drawn small, each where most of it is seen
});
const BEHIND = 3; // pages behind the first one that are looked at

async function main() {
  const began = Date.now();
  const o = options(process.argv.slice(2));
  const isUrl = /^(https?|file|data|about):/.test(o.target);
  let url = o.target;
  let server;
  let folder = false;
  if (!isUrl) {
    const f = path.resolve(o.target);
    if (!fs.existsSync(f)) stop(`no such page: ${f}`);
    folder = fs.statSync(f).isDirectory();
    url = pathToFileURL(f).href;
  }
  const pictures =
    folder && !fs.existsSync(path.join(o.target, 'index.html'))
      ? fs
          .readdirSync(o.target)
          .filter((x) => PICTURE.test(x) && !/^sheet(-\d+)?\.png$/.test(x))
          .sort((a, b) => a.localeCompare(b, 'en', { numeric: true }))
      : null;
  if (pictures && !pictures.length) stop(`${o.target} holds neither an index.html nor a picture`);
  fs.mkdirSync(o.out, { recursive: true });
  const file = (n) => path.join(o.out, n);
  if (!pictures)
    for (const f of fs.readdirSync(o.out))
      if (/^((phone|wide)(-dark)?-\d+(-.*)?|sheet-(phone|wide)(-behind)?(-\d+)?|small|words)\.(png|webp)$/.test(f)) fs.unlinkSync(file(f)); // an old picture beside new ones misleads
  if (folder && !pictures) {
    const under = base(path.resolve(o.target));
    server = await serve(path.resolve(o.target), under);
    url = `http://127.0.0.1:${server.address().port}${under}/`;
  }
  const browser = await launch(['--enable-unsafe-swiftshader']); // WebGL without a graphics card
  try {
    if (o.beside) {
      if (!pictures) stop(`--beside compares two folders of pictures: ${o.target} is a page`);
      if ([o.target, o.beside].some((d) => path.resolve(d) === path.resolve(o.out))) stop('--out must be a folder of its own, or the sheets would lie among the pictures');
      for (const f of fs.readdirSync(o.out)) if (/^pairs-(phone|wide)(-\d+)?\.png$/.test(f)) fs.unlinkSync(file(f));
      const { made, alike } = await beside(browser, o.target, o.beside, file);
      const told = new Set();
      for (const [f, kind, said] of made) {
        console.log(`LOOK AT  ${f}  ${kind === 'phone' ? 'the phone' : 'the computer'}, each screen before and now${told.has(kind) ? '' : `: ${said}`}`);
        told.add(kind);
      }
      if (alike.length) console.log(`the same in both, left out: ${alike.join(', ')}`);
      console.log('\nThese sheets go to a fresh `eye`, with the request word for word, who holds each device where, and the words "before and after a repair". Its list goes back to whoever repaired, once.');
      return 0;
    }
    if (pictures) {
      const numbered = pictures.some((x) => /^\d{1,3}(?!\d)[a-z]?(?=[\s._-])/i.test(x)); // the number choose.js shows him: a second one beside it would mislead
      const tiles = [
        ...o.refs.map((r) => ({ file: r, label: `source: ${path.basename(r)}` })),
        ...pictures.map((x, i) => ({ file: path.join(o.target, x), label: `${numbered ? '' : `${i + 1}  `}${x.replace(PICTURE, '')}` })),
      ];
      const shapes = tiles.map((t) => shape(t.file)).sort((a, b) => a - b);
      const of = Math.sqrt(Math.min(2.5, Math.max(0.4, shapes[shapes.length >> 1]))); // phone screens side by side get the room a square would leave empty
      for (const f of await contact(browser, tiles, Math.round(700 * of), Math.round(700 / of), 0.35, file('sheet.png')))
        console.log(`${f}  ${pictures.length} pictures from ${o.target}: ${tiles.slice(o.refs.length).map((t) => t.label).join(', ')}`);
      return 0;
    }
    const bench = await browser.newPage();
    const LIGHT_ONLY = 'no dark version: the page looks the same when the phone is set to dark; if a button of the page changes it, reach that with a "click" step';
    const kinds = o.wide ? ['phone', 'wide'] : ['phone'];
    const themes = o.dark ? ['dark'] : ['light', 'dark'];
    // Every size and both lights at the same time, each in a browser of its own: one after the other they took a minute, and whoever builds waits
    // for this a dozen times. What one needs from another it waits for; the lists are put together at the end, in the order below.
    const doors = later(); // the pages behind the first one, found once and then opened at every size
    if (o.steps.length || o.alone) doors.done([]);
    const shared = Object.fromEntries(kinds.map((k) => [k, { look: later(), opening: later(), counted: Array.from({ length: BEHIND }, later) }]));
    const run = async (kind, theme) => {
      const got = { ...lists(), tiles: [], back: [], lines: [], wides: [], hasty: [], dots: [], wordy: [], places: [], unfinished: new Set(), notes: new Set(), habits: null, failed: null };
      const { faults, notes, unfinished, dots, hasty, wordy, crossed, near, places, soft, tiny, wides, lines, tiles, back } = got;
      // tiles and back: the first page's pictures, and those of the pages behind it on a sheet of their own, or the opening would be a stamp on it
      const phone = kind === 'phone';
      const [vw, vh] = phone ? o.size || [390, 844] : [1440, 900];
      const { look: lookOf, opening, counted } = shared[kind];
      const leads = theme === themes[0]; // the first light of a size: the other one is held against it
      const stem = `${kind}${theme === 'dark' ? '-dark' : ''}`;
      const fault = (f, where = '') => {
        const key = `${f.kind}|${f.who || ''}|${f.what}`;
        if (!faults.has(key)) faults.set(key, { ...f, where });
      };
      const heard = [];
      const desks = [];
      let count = 0;
      let photo = '';
      let inside = false;
      let early = '';
      const open = async (quiet) => {
        const d = await desk(browser, { width: vw, height: vh, phone, dark: theme === 'dark', at: o.at, zone: o.zone, url, heard, early: (why) => quiet || (early = why) });
        desks.push(d);
        return d;
      };
      let bench; // each run weighs its own pictures
      let page;
      let ask;
      let rest;
      let settle;
      let enter;
      const take = async (name, last, about) => {
        count += 1;
        photo = file(
          `${stem}-${count}${
            name
              ? `-${name
                  .toLowerCase()
                  .replace(/[^\p{L}\p{N}]+/gu, '-')
                  .replace(/^-|-$/g, '')
                  .slice(0, 40)}`
              : ''
          }.png`,
        );
        await shoot(page, photo);
        if (early) hasty.push([path.basename(photo, '.png'), early]);
        if (theme === 'light')
          for (const { key, b, part } of await ask(() => window.__proof.small()))
            if (!tiny.has(key) || tiny.get(key).part < part - 0.01) tiny.set(key, { b, part, k: vw, photo });
        const got = await bared(page, photo, ask, last, phone);
        const { scan, shown, bare } = got;
        const seen = await weighed(bench, got);
        const z = (vw * (phone ? 2 : 1)) / scan.k;
        const base = path.basename(photo).replace(/png$/, o.webp ? 'webp' : 'png');
        const whole = await ask(() => window.__proof.page()); // again in each state: an open form may be what is too wide
        whole.faults.forEach((f) => fault(f, base));
        whole.notes.forEach((n) => notes.add(n));
        whole.unfinished.forEach((t) => unfinished.add(t));
        if (!got.habits) got.habits = whole.habits;
        for (const f of [...scan.faults, ...seen.low]) fault(f, `${base} at ${Math.round(f.x * z)}, ${Math.round(f.y * z)}`);
        meets({ places, crossed, near }, scan, seen, photo, base);
        for (const s of await ask((n) => window.__proof.soft(n), phone ? 3 : 2)) {
          const key = `${kind}|${s.flat ? 'flat' : s.bent ? 'bent' : 'few'}|${s.name}`;
          if (!soft.has(key) || soft.get(key).k > s.k) soft.set(key, { ...s, where: base });
        }
        if (seen.flat) fault({ kind: 'blank', what: 'the whole screen is one colour' }, base);
        const strip = phone && (await ask(() => window.__proof.strip()));
        const line = strip && (await bench.evaluate(stripe, [shown, strip]));
        if (line) fault({ kind: 'strip', what: line }, base);
        if (scan.art)
          notes.add('a canvas fills most of the screen: what is drawn in it, words included, only your eye can judge');
        if (scan.dots) dots.push(base);
        (inside ? back : tiles).push({ file: photo, label: path.basename(photo, '.png').replace(/-/g, ' '), of: inside });
        lines.push([photo, about]);
        if (phone && theme === 'light') wordy.push([lines[lines.length - 1], await bench.evaluate(drawnOn, bare || shown)]);
      };
      const screens = async (name, about, most = MAX_SCREENS) => {
        // from the top to the end, each screen starting where the last one ended
        await ask(() => window.__proof.go(0));
        await rest(8000);
        const from = lines.length;
        let skipped = false;
        for (let n = 1; ; n += 1) {
          const w = await ask(() => window.__proof.where());
          await take(name, w.end, about);
          if (w.end) break;
          const skip = n === most - 1 && w.y + w.step < w.far;
          if (skip) skipped = true;
          if (skip && !inside) {
            notes.add(
              `long page: after its first ${n} screens only the last one was photographed; reach the others with a "scroll" step`,
            );
          }
          await ask((y) => window.__proof.go(y), skip || n >= most ? 'end' : w.y + w.step);
          await rest(6000);
          const now = await ask(() => window.__proof.where());
          if (now.y <= w.y + 1 || n >= most) break;
        }
        const all = lines.slice(from);
        all.forEach((l, i) => {
          l[1] = `${about}${all.length > 1 ? `, screen ${i + 1} of ${all.length}${skipped ? ' photographed' : ''}` : ''}`;
        });
      };
      // One page of each kind behind the first: makers looked at their opening and never at these, and there the readers found the
      // word with a line through it and the computer's half-empty screen. Three doors are tried at a time, never longer than twenty
      // seconds, while the first page is photographed.
      const walk = async (start, built, all) => {
        const found = [];
        const seen = [built];
        const tried = all.slice(0, 12).map(later);
        const till = Date.now() + 20000;
        let next = 0;
        let enough = false;
        const scout = async () => {
          const desk = await open(true);
          const own = await browser.newPage();
          while (next < tried.length && !enough && Date.now() < till) {
            const i = (next += 1) - 1;
            let what = null;
            try {
              if (await desk.enter(all[i])) {
                await desk.ask(() => window.__proof.go(0));
                if ((await own.evaluate(apart, [start, (await desk.page.screenshot()).toString('base64')])) >= 0.2) what = await desk.ask(() => window.__proof.built());
              }
            } catch (e) {} // a door that does not open is no page
            tried[i].done(what);
          }
          await own.close();
        };
        const scouts = Promise.all([0, 1, 2].slice(0, tried.length).map(() => scout().catch(() => {}))).then(() => tried.forEach((t) => t.done(null)));
        for (const [i, d] of all.slice(0, 12).entries()) {
          if (found.length === BEHIND) break;
          const that = await tried[i];
          const alike = (a) => a.filter((x) => that.includes(x)).length / new Set([...a, ...that]).size;
          // The first page with another thing on it is the first page, and a second bird's page is the first bird's again. Measured on six
          // apps: 0.97 and more, 0.63 to 1; two different pages of one app 0.51 at most.
          if (!that || seen.some((a, n) => alike(a) > (n ? 0.6 : 0.95))) continue;
          seen.push(that);
          found.push({ ...d, name: d.text || decodeURIComponent(d.to.split(/[/#=]/).pop() || '').replace(/\.html?$/, '') || `view ${found.length + 1}` });
        }
        enough = true;
        doors.done(found);
        await scouts;
      };
      try {
        bench = await browser.newPage();
        ({ page, ask, rest, settle, enter } = await open());
        await page.goto(url, { waitUntil: 'commit', timeout: 30000 }).catch((e) => stop(`could not open ${url}: ${first(e)}`));
        await page.waitForLoadState('load', { timeout: 8000 }).catch(() => {});
        await settle();
        const look = await ask(() => window.__proof.look());
        if (leads) lookOf.done(look);
        else if (look === (await lookOf)) {
          if (phone) notes.add(LIGHT_ONLY);
          return got;
        }
        let walked;
        if (leads && kind === kinds[0] && !doors.known) {
          const ways = (await ask(() => window.__proof.doors())).filter((d, i, all) => !d.to || all.findIndex((x) => x.to === d.to) === i);
          walked = walk((await page.screenshot()).toString('base64'), await ask(() => window.__proof.built()), ways).catch(() => doors.done([]));
        }
        await screens('', theme);
        if (leads) opening.done(true);
        else await opening;
        // Only the colour of a field or a link was another one, and no picture shows it: the rest would be the same pictures twice.
        const night = leads ? [] : lines.map((l) => l[0]);
        const twin = (f) => f.replace(`${kind}-dark-`, `${kind}-`);
        if (night.length && night.every((f) => fs.existsSync(twin(f)) && fs.readFileSync(f).equals(fs.readFileSync(twin(f))))) {
          night.forEach((f) => fs.unlinkSync(f));
          for (const list of [lines, tiles, hasty, dots, places]) list.length = 0;
          for (const f of faults.values()) f.where = twin(f.where || '');
          for (const list of [crossed, near]) for (const [t, where] of list) list.set(t, twin(where));
          if (phone) notes.add(LIGHT_ONLY);
          return got;
        }
        if (!phone && theme === 'light') wides.push(["The computer's opening screen", lines.map((l) => l[0])]);
        const behind = await doors;
        for (const [i, d] of behind.entries()) {
          // whoever calls this waits a minute, not longer: on a slow machine the later pages are left out
          if (Date.now() - began > 60000) {
            notes.add(`no time left at ${vw} px${theme === 'dark' ? ' in the dark' : ''} for ${behind.slice(i).map((x) => `“${x.name}”`).join(', ')}: open what matters there with --steps`);
            break;
          }
          inside = d;
          const n = count + 1;
          try {
            if (await enter(d)) {
              if (leads) {
                await screens(d.name, `${theme}, behind it: ${d.name}`, phone ? 4 : 2);
                if (!phone && theme === 'light') wides.push([`The computer's page “${d.name}”`, lines.slice(n - 1 - count).map((l) => l[0])]);
              } else {
                await ask(() => window.__proof.go(0));
                await rest(3000);
                await take(d.name, false, `${theme}, behind it: ${d.name}`);
              }
            }
          } catch (e) {
            notes.add(`“${d.name}” did not open at this size (${kind}, ${theme}): ${first(e).slice(0, 120)}`);
          }
          if (leads) counted[i].done(count + 1 - n);
          else if (count >= n) count += Math.max(1, await counted[i]) - 1; // the same number for the same screen by day and by night
          inside = false;
        }
        await walked;
        if (o.steps.length) await ask(() => window.__proof.go(0));
        for (const [i, s] of o.steps.entries()) {
          try {
            await act({ page, ask }, s, url);
            await settle(s.click || s.type || s.press || s.swipe);
            if (s.name) {
              if (s.all) await screens(s.name, `${theme}, ${s.name}`);
              else await take(s.name, false, `${theme}, ${s.name}`);
            }
          } catch (e) {
            const f = file(`${stem}-${count + 1}-step-${i + 1}-failed.png`);
            await shoot(page, f).catch(() => {});
            stop(
              `step ${i + 1} ${JSON.stringify(s)} failed: ${/Timeout/.test(e.message) ? 'nothing visible matches it, or something lies over it' : first(e)}. ${f} shows where it stood`,
            );
          }
        }
      } catch (e) {
        got.failed = `${stem}: ${first(e)}`;
      } finally {
        if (leads) [lookOf, opening, ...counted].forEach((x) => x.done(null)); // nobody waits for what will not come
        if (leads && kind === kinds[0]) doors.done([]);
        heard.forEach((h) => fault(h));
        await within(5000, '', Promise.all([...desks.map((d) => d.close()), bench && bench.close()])).catch(() => {});
      }
      return got;
    };
    const runs = await Promise.all(kinds.flatMap((kind) => themes.map(async (theme) => ({ kind, ...(await run(kind, theme)) }))));
    const cut = runs.findIndex((r) => r.failed);
    for (const r of cut < 0 ? [] : runs.splice(cut + 1)) r.lines.forEach(([f]) => fs.rmSync(f, { force: true })); // as if they had not begun
    const { faults, crossed, near, soft, tiny } = lists();
    const places = []; // where on which picture
    const notes = new Set();
    const unfinished = new Set();
    for (const r of runs) {
      for (const [all, more] of [[faults, r.faults], [crossed, r.crossed], [near, r.near]]) for (const [k, v] of more) if (!all.has(k)) all.set(k, v);
      for (const p of r.places) if (!places.some((x) => (p.of ? x.of === p.of : x.what === p.what && x.word === p.word))) places.push(p);
      for (const [k, v] of r.soft) if (!soft.has(k) || soft.get(k).k > v.k) soft.set(k, v);
      for (const [k, v] of r.tiny) if (!tiny.has(k) || tiny.get(k).part < v.part - 0.01) tiny.set(k, v);
      r.notes.forEach((n) => notes.add(n));
      r.unfinished.forEach((n) => unfinished.add(n));
    }
    const [lines, wides, hasty, dots, wordy] = ['lines', 'wides', 'hasty', 'dots', 'wordy'].map((k) => runs.flatMap((r) => r[k]));
    const { habits } = runs[0];
    const failed = cut < 0 ? null : runs[cut].failed;
    const behind = await doors;
    const sheets = [];
    for (const kind of kinds) {
      const phone = kind === 'phone';
      const [vw, vh] = phone ? o.size || [390, 844] : [1440, 900];
      const [tiles, back] = ['tiles', 'back'].map((k) => runs.filter((r) => r.kind === kind).flatMap((r) => r[k]));
      if (tiles.length && tiles.length + o.refs.length > 1) {
        const refs = o.refs.map((r) => ({ file: r, label: `source: ${path.basename(r)}` }));
        for (const f of await contact(browser, [...refs, ...tiles], vw, vh, phone ? 0.6 : 0.4, file(`sheet-${kind}.png`)))
          sheets.push([f, back.length ? `the first page, ${kind}` : `all ${kind} pictures on one sheet`]);
      }
      if (back.length)
        for (const f of await contact(browser, back, vw, vh, phone ? 0.6 : 0.4, file(`sheet-${kind}-behind.png`)))
          sheets.push([f, `the pages behind it, ${kind}: ${behind.filter((d) => back.some((t) => t.of === d)).map((d) => `“${d.name}”`).join(', ')}`]);
    }
    const calm = fs.existsSync(file('phone-1.png')) && (await bench.evaluate(even, fs.readFileSync(file('phone-1.png')).toString('base64')).catch(() => null));
    const bare = [];
    for (const [what, shots] of wides) {
      const all = [];
      for (const [k, f] of shots.entries()) {
        const b = fs.existsSync(f) && (await bench.evaluate(bareOf, fs.readFileSync(f).toString('base64')).catch(() => null));
        if (b && b.share >= 0.13) all.push([k ? `${what.replace('opening screen', 'opening page')}, screen ${k + 1}` : what, b]);
      }
      bare.push(...all.sort((x, y) => y[1].share - x[1].share).slice(0, 1));
    }
    if (await enlarged(bench, places, file('words.png'))) sheets.push([file('words.png'), wordsSay(places)]);
    if (tiny.size > 3 && (await laid(bench, { list: [...tiny.values()].slice(0, TINY), w: 144, h: 144, bar: 26, most: 10, alone: true }, file('small.png')))) sheets.push([file('small.png'), tinySay(tiny.size)]);
    if (o.webp)
      for (const l of [...sheets, ...lines]) {
        const small = l[0].replace(/\.png$/, '.webp');
        fs.writeFileSync(small, Buffer.from(await bench.evaluate(pack, fs.readFileSync(l[0]).toString('base64')), 'base64'));
        fs.unlinkSync(l[0]);
        l[0] = small;
      }
    if (sheets.length) {
      for (const [f, about] of sheets) console.log(`LOOK AT  ${f}  ${about}`);
      console.log(`singly   ${path.dirname(lines[0][0])}/: ${lines.map(([f, about]) => `${path.basename(f)} (${about})`).join(', ')}`);
    } else for (const [f, about] of lines) console.log(`LOOK AT  ${f}  ${about}`);
    softOf(soft, faults);
    // the same missing file is heard on the network and seen in the page: once is enough
    for (const [k, f] of faults)
      if (
        f.kind === 'request' &&
        [...faults.values()].some((x) => x.kind === 'image' && f.what.includes(x.what.replace(/^[^:]*: /, '')))
      )
        faults.delete(k);
    if (faults.size || !failed)
      console.log(
        faults.size
          ? `\n${faults.size} fault${faults.size > 1 ? 's' : ''} a machine can prove:`
          : '\nNo fault a machine can prove.',
      );
    listed(faults);
    if (unfinished.size)
      notes.add(
        `reads as unfinished: ${[...unfinished].slice(0, 8).join(', ')}${unfinished.size > 8 ? ` and ${unfinished.size - 8} more` : ''}. Look at each: such a part is left out until it has content, unless it is a fact of its own (“artist unknown”) or he fills the app in himself`,
      );
    if (dots.length) notes.add(`text ends in an ellipsis in ${dots.join(', ')}: is what is missing worth more room?`);
    metWords(crossed, near).forEach((n) => notes.add(n));
    if (hasty.length)
      notes.add(
        `taken while the page was still loading or drawing (${hasty[0][1]}): ${hasty.map((h) => h[0]).slice(0, 6).join(', ')}${hasty.length > 6 ? ` and ${hasty.length - 6} more` : ''}. Before you believe such a picture, take it again with a "wait" step`,
      );
    if (habits && habits.length) console.log(`\nHabits of generated pages, for your eye: ${habits.join(', ')}.`);
    if (calm)
      console.log(
        `\nThe opening screen, for your eye: detail ${calm.middle.toFixed(0)} in the middle (rich from 12 on), its calmest third ${(100 * calm.still).toFixed(0)}% still. Strangers called screens calm from 70% on; under that, take something away there or gather the words, and leave the rich part rich.`,
      );
    sayBare(bare);
    sayWordy(wordy.map(([line, share]) => [line[1].replace(/^light, behind it: (.*?)(?=, screen \d|$)/, 'the page “$1”').replace(/^light(?=,|$)(, (?!screen \d))?/, (m, more) => (more ? '' : 'the first page')), share]));
    for (const n of notes) console.log(`Note: ${n}.`);
    if (failed) {
      console.error(`\nproof: stopped. ${failed}`);
      return 1;
    }
    console.log(
      sheets.length
        ? '\nNow look at the sheet, and at a single picture only where the sheet leaves a doubt: nothing above says whether it is good.'
        : '\nNow look: nothing above says whether it is good.',
    );
    if (o.wide && (o.steps.length || behind.length))
      console.log(
        'If these are all views of an app you have just built yourself: a fresh `eye` gets about ten of them; you repair its whole list, the first points drawn anew; a second one sees the result, once, and then you stop.',
      );
    return 0;
  } finally {
    await within(8000, '', browser.close()).catch(() => {});
    if (server) server.close();
  }
}

module.exports = { launch, serve, base, aside, shot, told, desk, act, ready, contact, moment };
if (require.main === module)
  main().then(
    (code) => process.exit(code),
    (e) => {
      console.error(`proof: ${first(e)}`);
      process.exit(1);
    },
  );
