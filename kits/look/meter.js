#!/usr/bin/env node
/* eslint-disable */
// How much code stands in what is being made, and for how long: what one writes is most of a build's price and most of its minutes.
//
//   node meter.js <folder of the app>        at the end of every call that writes code; see.js prints the same line
//
// Nobody keeps to a limit he cannot see: told only in words, 80,000 characters became 150,000. It counts what the last commit does not
// have yet, in this folder: whole new files and added lines, code, styles, pages and data written by hand; not what a program made.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const FIRST = 80000; // the first version of everything
const ALL = 130000; // with all repairs
const LOOKS = 6; // at all views together: two before the first stranger, two after each of the two
const HAND = /\.(m?js|cjs|jsx|tsx?|css|html?|py|svg|json|sh|vue|svelte)$/i;
const NOT = /(^|\/)(\.brain|node_modules|dist|build|vendor|\.git)\/|lock\.(json|yaml)$|\.min\.|(^|\/)leaf\.js$/; // leaf.js is copied out of this kit
const byHand = (name, text) => HAND.test(name) && !NOT.test(name) && text.length <= (/\.json$/i.test(name) ? 40000 : 120000) && text.length / (text.split('\n').length || 1) < 3000;

function count(folder) {
  const git = (...a) => execFileSync('git', ['-C', folder, ...a], { encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] });
  const found = new Map();
  let begun = true;
  try {
    git('rev-parse', '--verify', 'HEAD');
  } catch {
    begun = false; // nothing was ever committed here
  }
  for (const f of git('ls-files', ...(begun ? ['--others'] : ['--others', '--cached']), '--exclude-standard', '-z', '--', '.').split('\0').filter(Boolean)) {
    if (!HAND.test(f) || NOT.test(f)) continue;
    let text = '';
    try {
      text = fs.readFileSync(path.join(folder, f), 'utf8');
    } catch {
      continue;
    }
    if (byHand(f, text)) found.set(f, text.length);
  }
  if (begun) {
    for (const part of git('diff', 'HEAD', '--unified=0', '--no-color', '--no-ext-diff', '--no-renames', '--relative', '--', '.').split(/^diff --git /m).slice(1)) {
      const name = (part.match(/^\+\+\+ b\/(.*)$/m) || [])[1];
      const lines = part.split('\n').filter((l) => l[0] === '+' && !l.startsWith('+++')).map((l) => l.slice(1));
      if (name && byHand(name.trim(), lines.join('\n'))) found.set(name.trim(), lines.join('\n').length);
    }
  }
  const pages = [...found.keys()].filter((f) => /\.html?$/i.test(f));
  if (pages.length > 3) for (const f of pages) found.delete(f); // so many pages are written by a program
  return [...found.values()].reduce((a, b) => a + b, 0);
}

// When the counting began, and how often all views were looked at. A commit begins both anew, as it does with the characters.
function kept(folder, what, first) {
  const at = path.join(os.tmpdir(), 'claude-brain-meter');
  let head = '';
  try {
    head = execFileSync('git', ['-C', folder, 'rev-parse', '--short', '--verify', 'HEAD'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {} // nothing was ever committed here
  const f = path.join(at, `${path.resolve(folder).replace(/[^\p{L}\p{N}]+/gu, '-').slice(-120)}-${head}.${what}`);
  fs.mkdirSync(at, { recursive: true });
  if (!fs.existsSync(f)) fs.writeFileSync(f, String(first));
  return { f, n: Number(fs.readFileSync(f, 'utf8')) };
}
const minutes = (folder) => Math.round((Date.now() - kept(folder, 'since', Date.now()).n) / 60000);
function looked(folder) {
  const { f, n } = kept(folder, 'looks', 0);
  fs.writeFileSync(f, String(n + 1));
}

function meter(folder) {
  try {
    const n = count(folder);
    if (!n) return '';
    const k = Math.round(n / 1000);
    const at = minutes(folder);
    const since = at ? `, ${at} minutes since the first count` : '';
    const seen = kept(folder, 'looks', 0).n;
    const looks = seen ? `\nLooks at all views: ${seen} of ${LOOKS}, two before the first stranger and two after each` : '';
    if (n <= FIRST) return `Code: ${k} of ${FIRST / 1000} thousand characters for the first version of everything${since}${looks}`;
    return `Code: ${k} thousand characters stand here${since}. The first version of everything gets ${FIRST / 1000}, a guide or a collection with a drawing for each of many places a third more; ${ALL / 1000} is all of it, repairs too${looks}`;
  } catch {
    return ''; // no repository, no count: never in the way
  }
}

module.exports = { meter, count, looked };
if (require.main === module) {
  const folder = process.argv[2];
  if (!folder || !fs.existsSync(folder)) {
    console.error('usage: node meter.js <folder of the app>');
    process.exit(2);
  }
  console.log(meter(folder) || 'Code: nothing new stands here yet');
}
