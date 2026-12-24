#!/usr/bin/env node
/* eslint-disable */
// Which of several pictures of the same screen would he take? Two at a time, side by side at the size of a phone, for eyes that know nothing of them.
//
//   node rivals.js <a> <b> [<c> …] --out <folder>        each a folder with phone.png (and desk.png), or one picture
//        writes one sheet for each pair, 1.png, 2.png …, sides drawn by lot, and key.json, which stays with you
//   node rivals.js --read <folder> "1 left, 2 right, 3 equal" ["1 left, 2 left, 3 right" …]        one answer for each eye that looked
//        says who was taken how often, and the order
//
// Give the sheets to two or three fresh `eye`s with the words "two of the same side by side", his request word for word, who holds it, and nothing else:
// not who made which, not which is new, not what you think. Marks from 0 to 10 for one screen alone did not find what he saw; this did, five times of five.
const fs = require('fs');
const path = require('path');
const { launch, contact } = require('./proof.js');

const stop = (s) => {
  console.error(`rivals.js: ${s}`);
  process.exit(2);
};

function pictures(p) {
  if (!fs.existsSync(p)) stop(`no such folder or picture: ${p}`);
  if (fs.statSync(p).isFile()) return { name: path.basename(p).replace(/\.\w+$/, ''), phone: p };
  const one = (...names) => names.map((n) => path.join(p, n)).find((f) => fs.existsSync(f));
  const phone = one('phone.png', 'phone.webp', 'phone.jpg', 'phone-1.png', 'opening/phone.png');
  if (!phone) stop(`${p} holds no phone.png`);
  return { name: path.basename(path.resolve(p)), phone, desk: one('desk.png', 'desk.webp', 'desk.jpg', 'wide-1.png', 'opening/desk.png') };
}

function read(dir, answers) {
  const file = path.join(dir, 'key.json');
  if (!fs.existsSync(file)) stop(`${dir} holds no key.json: was it made by this tool?`);
  if (!answers.length) stop('no answer given: "1 left, 2 right, 3 equal", one for each eye');
  const key = JSON.parse(fs.readFileSync(file, 'utf8'));
  const won = {}, met = {};
  for (const { left, right } of Object.values(key)) for (const n of [left, right]) (won[n] = 0), (met[n] = 0);
  for (const a of answers) {
    const said = [...a.matchAll(/(\d+)\D{0,3}?\s*(left|right|equal)/gi)];
    const missing = Object.keys(key).filter((n) => !said.some((m) => m[1] === n));
    if (missing.length) stop(`"${a}" says nothing about sheet ${missing.join(', ')}`);
    for (const [, n, side] of said) {
      const pair = key[n];
      if (!pair) stop(`there is no sheet ${n}`);
      met[pair.left] += 1;
      met[pair.right] += 1;
      if (/equal/i.test(side)) (won[pair.left] += 0.5), (won[pair.right] += 0.5);
      else won[pair[side.toLowerCase()]] += 1;
    }
  }
  const order = Object.keys(won).sort((a, b) => won[b] / met[b] - won[a] / met[a]);
  for (const n of order) console.log(`${n}: taken ${won[n]} of ${met[n]} times`);
  const [first, second] = order;
  console.log(won[first] / met[first] - (second ? won[second] / met[second] : 0) < 0.2 ? `Close: ${first} or ${second}. One more eye decides, or your own.` : `${first} goes on.`);
}

async function main() {
  const args = process.argv.slice(2);
  if (args[0] === '--read') return read(args[1] || stop('--read needs the folder'), args.slice(2));
  const at = args.indexOf('--out');
  const out = at >= 0 ? args.splice(at, 2)[1] : '';
  if (args.length < 2 || !out || args.some((a) => a.startsWith('--'))) stop('usage: node rivals.js <a> <b> [<c> …] --out <folder>, or --read <folder> "1 left, 2 right"');
  const all = args.map(pictures);
  if (new Set(all.map((x) => x.name)).size < all.length) all.forEach((x, i) => (x.name = `${x.name}-${i + 1}`));
  fs.mkdirSync(out, { recursive: true });
  for (const f of fs.readdirSync(out)) if (/^\d+(-desk)?\.png$/.test(f)) fs.unlinkSync(path.join(out, f)); // an old sheet beside a new key would lie
  const key = {}, browser = await launch(), made = [];
  try {
    let n = 0;
    for (let i = 0; i < all.length; i += 1)
      for (let j = i + 1; j < all.length; j += 1) {
        n += 1;
        const [l, r] = Math.random() < 0.5 ? [all[i], all[j]] : [all[j], all[i]];
        key[n] = { left: l.name, right: r.name };
        const sheet = (k, w, h, least, file) => contact(browser, [{ file: l[k], label: 'left' }, { file: r[k], label: 'right' }], w, h, least, path.join(out, file), true);
        made.push(...(await sheet('phone', 693, 1500, 0.9, `${n}.png`))); // nearly two pixels for each point: what one sees when one looks closely
        if (l.desk && r.desk) made.push(...(await sheet('desk', 1440, 900, 0.5, `${n}-desk.png`)));
      }
  } finally {
    await browser.close();
  }
  fs.writeFileSync(path.join(out, 'key.json'), JSON.stringify(key, null, 1));
  console.log(made.join('\n'));
  console.log(`key.json says who is where: it stays with you. Then: node rivals.js --read ${out} "1 left, 2 right${n(key)}"`);
}
const n = (key) => (Object.keys(key).length > 2 ? ', …' : '');
if (require.main === module) main().catch((e) => stop(String((e && e.message) || e)));
module.exports = { pictures };
