#!/usr/bin/env node
/* eslint-disable */
// The look between two repairs: the views you name, photographed all at once, on one sheet, with what a machine can prove wrong in them.
//
//   node see.js <folder | page.html | url> views.json [name ...] [--out folder]      only the named views, when names are given
//
// views.json, each view once and by its name, the first one the opening on the phone:
//   {"open": {}, "late": {"at": "2026-12-27T07:30", "zone": "Europe/Berlin"},
//    "answer": {"go": "#chart", "memo": {"cards": {"n": 40}}, "do": [{"click": "#hit"}, {"wait": 400}]},
//    "night": {"like": "answer", "dark": true}, "desk": {"wide": true}, "below": {"like": "desk", "do": [{"scroll": 900}]}}
// go: an address or a #view of the app. memo: what the browser remembers already. do: click, type, press, scroll, wait, swipe [[x, y], [x, y], ms] and
// run "a line of script", in turn. like: another view, with these changes. size "402x874": another phone. full: the page to its end, not one screen.
//
// Whoever builds writes this list once and calls it after every repair. Before it existed each wrote a script of his own that opened one view
// after the other: half of a build's minutes went by in waiting for such pictures.
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { launch, serve, base, aside, shot, told, desk, act, contact, moment, ready } = require('./proof.js');
const { meter, looked } = require('./meter.js');

const AT_ONCE = 8; // most of a view's time is waiting, for a page to come to rest or for a stone to land; with more, a game that draws without rest starves
const KEYS = ['go', 'memo', 'do', 'like', 'dark', 'wide', 'size', 'at', 'zone', 'full'];
const first = (e) => String((e && e.message) || e).split('\n')[0];

function options(argv) {
  const o = { out: '', words: [] };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === '--out') o.out = argv[(i += 1)] || '';
    else if (argv[i].startsWith('--')) throw new Error(`unknown option ${argv[i]} (have --out)`);
    else o.words.push(argv[i]);
  }
  const [target, list, ...names] = o.words;
  if (!target || !list) throw new Error('usage: node see.js <folder | page.html | url> views.json [name ...] [--out folder]');
  let all;
  try {
    all = JSON.parse(/^\s*\{/.test(list) ? list : fs.readFileSync(list, 'utf8'));
  } catch (e) {
    throw new Error(`${list.slice(0, 80)}: ${first(e)}`);
  }
  const whole = (name, seen = []) => {
    const v = all[name];
    if (!v || typeof v !== 'object' || Array.isArray(v)) throw new Error(`no view "${name}" in the list (it has ${Object.keys(all).join(', ')})`);
    for (const k of Object.keys(v)) if (!KEYS.includes(k)) throw new Error(`view "${name}": unknown "${k}" (have ${KEYS.join(', ')})`);
    if (!v.like) return v;
    if (seen.includes(name)) throw new Error(`view "${name}" is like itself`);
    return { ...whole(v.like, [...seen, name]), ...v };
  };
  const views = (names.length ? names : Object.keys(all)).map((name) => {
    const v = whole(name);
    const [w, h] = v.size ? String(v.size).split('x').map(Number) : v.wide ? [1440, 900] : [390, 844];
    if (!(w >= 200 && h >= 200 && w <= 2600 && h <= 2600)) throw new Error(`view "${name}": size ${v.size} is not width x height in points, as 402x874`);
    return { ...v, name, w, h, phone: w < 700 || h < 500, do: ready(v.do || [], `view "${name}"`), at: v.at ? moment(v.at, v.zone) : 0 };
  });
  if (!views.length) throw new Error('the list of views is empty');
  return { target, views, whole: views.length > 5 && views.length >= 0.6 * Object.keys(all).length, out: o.out || aside('see', /^(https?|file):/.test(target) ? target : path.resolve(target)) };
}

async function main() {
  const o = options(process.argv.slice(2));
  let url = o.target;
  let server;
  if (!/^(https?|file):/.test(url)) {
    const f = path.resolve(url);
    if (!fs.existsSync(f)) throw new Error(`no such page: ${f}`);
    url = pathToFileURL(f).href;
    if (fs.statSync(f).isDirectory()) {
      const under = base(f);
      server = await serve(f, under);
      url = `http://127.0.0.1:${server.address().port}${under}/`;
    }
  }
  fs.mkdirSync(o.out, { recursive: true });
  const file = (n) => path.join(o.out, `${n}.png`);
  for (const f of fs.readdirSync(o.out)) if (/^(sheet-.*|words)\.png$/.test(f)) fs.unlinkSync(path.join(o.out, f)); // an old sheet beside new pictures misleads
  const names = new Map(); // a name that is no file name gets one
  for (const v of o.views) {
    let f = v.name.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '') || 'view';
    while ([...names.values()].includes(f)) f += '-2';
    names.set(v.name, f);
  }
  const browser = await launch(['--enable-unsafe-swiftshader']);
  const said = [];
  try {
    const left = [...o.views];
    const work = async () => {
      for (let v; (v = left.shift()); ) {
        const heard = [];
        let d;
        try {
          d = await desk(browser, { width: v.w, height: v.h, phone: v.phone, dark: v.dark, at: v.at, zone: v.zone, url, heard, memo: v.memo });
          const to = v.go ? new URL(v.go, url).href : url;
          await d.page.goto(to, { waitUntil: 'commit', timeout: 30000 });
          await d.page.waitForLoadState('load', { timeout: 8000 }).catch(() => {});
          await d.settle();
          for (const [i, s] of v.do.entries()) {
            await act(d, s, url).catch((e) => {
              throw new Error(`step ${i + 1} ${JSON.stringify(s).slice(0, 120)}: ${/Timeout/.test(e.message) ? 'nothing visible matches it, or something lies over it' : first(e)}`);
            });
          }
          if (v.do.length) await d.settle(true);
          await shot(d.page, file(names.get(v.name)), v.full ? { fullPage: true } : {});
          v.taken = true;
        } catch (e) {
          said.push(`${v.name}: ${first(e)}`);
          if (d) v.taken = await d.page.screenshot({ path: file(names.get(v.name)), timeout: 8000 }).then(() => true, () => false);
        }
        for (const h of new Set(heard.map((x) => x.what))) said.push(`${v.name}: ${h}`);
        if (d) await d.close();
      }
    };
    await Promise.all(Array.from({ length: Math.min(AT_ONCE, left.length) }, work));
    const groups = new Map();
    for (const v of o.views) if (v.taken) groups.set(v.phone ? 'phone' : 'wide', [...(groups.get(v.phone ? 'phone' : 'wide') || []), v]);
    for (const [kind, list] of groups) {
      const [w, h] = [Math.max(...list.map((v) => v.w)), Math.max(...list.map((v) => v.h))];
      const sheets = await contact(browser, list.map((v) => ({ file: file(names.get(v.name)), label: v.name })), w, h, kind === 'phone' ? 0.6 : 0.4, path.join(o.out, `sheet-${kind}.png`));
      for (const f of sheets) console.log(`LOOK AT  ${f}  ${sheets.length > 1 ? '' : list.map((v) => v.name).join(', ')}`);
    }
    console.log(`singly   ${o.out}/: ${o.views.filter((v) => v.taken).map((v) => `${names.get(v.name)}.png`).join(', ')}`);
    await told();
    const app = /^(https?|file):/.test(o.target) ? '' : fs.statSync(path.resolve(o.target)).isDirectory() ? path.resolve(o.target) : path.dirname(path.resolve(o.target));
    if (app && o.whole) looked(app);
    const written = app && meter(app);
    if (written) console.log(written);
    if (said.length) console.log(`\nWent wrong:\n  ${said.join('\n  ')}`);
    return said.length ? 1 : 0;
  } finally {
    await browser.close().catch(() => {});
    if (server) server.close();
  }
}

main().then(
  (code) => process.exit(code),
  (e) => {
    console.error(`see: ${first(e)}`);
    process.exit(2);
  },
);
