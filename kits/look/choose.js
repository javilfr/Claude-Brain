#!/usr/bin/env node
// Fills choose.html, the page on which he picks between numbered versions, from a folder of pictures.
//   node choose.js <folder> --title "Mark for the shells" --question "Which one goes on the cover?" [--out page.html]
// Without --out the page is written beside no project of his, into a temporary folder: the last line says where.
// Pictures named "3 Scallop.png", "3b.png" are two pictures of version 3, "Scallop". Without a number in front, each picture is a version.
// The line that says what is different comes from <folder>/options.json: {"3": "nine ribs, each a wedge"} or {"3": {"name": "Scallop", "line": "..."}}.
// Pictures are scaled so that the page stays under 12 MB, small enough to publish and to open on a phone.
const fs = require('fs');
const path = require('path');
const { launch, aside } = require('./proof.js');

const LIMIT = 11.4e6; // letters of pictures in the page; the template itself is under 0.1 MB
const TYPES = {
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.gif': 'image/gif',
  '.avif': 'image/avif',
};
const type = (f) => TYPES[path.extname(f).toLowerCase()];
const stop = (why) => {
  throw new Error(why);
};

// Runs in the browser: one picture as webp (which keeps a transparent ground), as large and as fine as its share of the page allows.
async function shrink([url, share]) {
  const i = new Image();
  i.src = url;
  await i.decode();
  const w = i.naturalWidth || 1000;
  const h = i.naturalHeight || 1000;
  let made = '';
  for (const [wide, quality] of [
    [1100, 0.9],
    [1100, 0.8],
    [900, 0.75],
    [780, 0.68],
    [600, 0.6],
    [440, 0.5],
    [320, 0.4],
  ]) {
    const k = Math.min(1, wide / w, (wide * 3) / h);
    const c = Object.assign(document.createElement('canvas'), { width: Math.round(w * k), height: Math.round(h * k) });
    const x = c.getContext('2d');
    x.imageSmoothingQuality = 'high';
    x.drawImage(i, 0, 0, c.width, c.height);
    made = c.toDataURL('image/webp', quality);
    if (made.length < share) break;
  }
  return made;
}

async function main(argv) {
  const [dir, ...rest] = argv;
  const o = {};
  for (let i = 0; i < rest.length; i += 2) {
    if (!['--title', '--question', '--out'].includes(rest[i]) || rest[i + 1] === undefined)
      stop(`cannot read "${rest[i]}" (have --title, --question, --out, each with a value)`);
    o[rest[i].slice(2)] = rest[i + 1];
  }
  if (!dir || !o.title || !o.question) stop('usage: node choose.js <folder> --title "..." --question "..." [--out page.html]');
  if (!o.out) o.out = `${aside('choose', o.title)}.html`;
  if (!fs.existsSync(dir)) stop(`no such folder: ${dir}`);
  const files = fs
    .readdirSync(dir)
    .filter(type)
    .sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
  if (files.length < 2) stop(`${dir} holds ${files.length} picture(s): a choice needs two`);
  const told = path.join(dir, 'options.json');
  const words = fs.existsSync(told) ? JSON.parse(fs.readFileSync(told, 'utf8')) : {};
  const lead = files.map((f) => /^0*(\d{1,3})(?!\d)[a-z]?(?=[\s._-]|$)[\s._-]*(.*)$/i.exec(path.parse(f).name));
  const some = lead.filter(Boolean).length;
  if (some && some < files.length)
    stop(
      `number every picture or none; without a number in front: ${files
        .filter((_, i) => !lead[i])
        .slice(0, 5)
        .join(', ')}`,
    );
  const options = new Map();
  files.forEach((f, i) => {
    const n = some ? +lead[i][1] : i + 1;
    const w = words[n] || {};
    const own = (some ? lead[i][2] : path.parse(f).name).replace(/[_-]+/g, ' ').trim();
    if (!options.has(n)) options.set(n, { n, name: w.name || own, line: typeof w === 'string' ? w : w.line || '', files: [] });
    options.get(n).files.push(path.join(dir, f));
  });
  const stray = Object.keys(words).filter((n) => !options.has(+n));
  if (stray.length) stop(`options.json speaks of ${stray.join(', ')}, but no picture has that number`);

  const page = fs.readFileSync(path.join(__dirname, 'choose.html'), 'utf8');
  const block = /(<script type="application\/json" id="data">)[\s\S]*?(<\/script>)/;
  const browser = await launch();
  let html;
  try {
    const tab = await browser.newPage();
    const data = { title: o.title, question: o.question, options: [] };
    for (const { files: list, ...v } of options.values()) {
      v.pictures = [];
      for (const f of list) {
        const raw = `data:${type(f)};base64,${fs.readFileSync(f).toString('base64')}`;
        const made = await tab.evaluate(shrink, [raw, LIMIT / files.length]).catch(() => stop(`not a readable picture: ${f}`));
        v.pictures.push(
          !/avif/.test(type(f)) && raw.length < Math.max(made.length, Math.min(200e3, LIMIT / files.length)) ? raw : made,
        ); // a small original is better left alone
      }
      data.options.push(v);
    }
    html = page.replace(block, (_, a, b) => `${a}\n${JSON.stringify(data).replace(/</g, '\\u003c')}\n${b}`);
  } finally {
    await browser.close();
  }
  if (html.length > 12e6) stop(`${files.length} pictures stay over 12 MB even at their smallest: show fewer at once`);
  fs.mkdirSync(path.dirname(path.resolve(o.out)), { recursive: true });
  fs.writeFileSync(o.out, html);
  const list = [...options.values()];
  const bare = list.filter((v) => !v.line).map((v) => v.n);
  console.log(
    `${o.out}  ${(html.length / 1e6).toFixed(1)} MB, ${list.length} versions: ${list.map((v) => `${v.n} ${v.name}`.trim() + (v.files.length > 1 ? ` (${v.files.length} pictures)` : '')).join(', ')}`,
  );
  if (bare.length)
    console.log(
      `No line on what is different for ${bare.join(', ')}: write it in ${told}, {"${bare[0]}": "..."}, and run this again.`,
    );
}

main(process.argv.slice(2)).catch((e) => {
  console.error(`choose: ${String(e.message).split('\n')[0]}`);
  process.exit(1);
});
