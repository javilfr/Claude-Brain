#!/usr/bin/env node
/* eslint-disable */
// What the making of this has cost so far, against what it may cost: dollars, minutes, rounds, characters written.
//
//   node meter.js <folder of the app>        at the end of every call that writes code; see.js prints the same line
//
// Nobody keeps to a limit he cannot see: told only in words, 80,000 characters became 150,000. And who is shown only what stands in the
// folder forgets what was written twice: 130,000 were meant, 100,000 shown, 217,000 written. So the numbers come out of the chat's own
// record of itself, from its first call about this folder after the last commit. Where there is none, the code is counted that the last
// commit does not have yet: whole new files and added lines, code, styles, pages and data written by hand; not what a program made.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const FIRST = 80000; // the first version of everything
const ALL = 120000; // with all repairs
const MAY = { usd: 4, minutes: 25 }; // all of it, by one maker: with the strangers and the chat around it, what the same work costs without the brain
const SMALL = { usd: 1.5, minutes: 6 }; // one or two screens with one use, made in the chat itself
const LOOKS = 4; // at all views together: two before the strangers, two after
// Dollars for a million tokens: new, written, read again, kept for five minutes, kept for an hour (memory/models.json; a test compares them).
const PRICE = { opus: [4, 20, 0.2, 5, 8], sonnet: [2, 10, 0.1, 2.5, 4], haiku: [0.1, 0.5, 0.01, 0.125, 0.2], fable: [8, 40, 0.2, 10, 16] };
const HAND = /\.(m?js|cjs|jsx|tsx?|css|html?|py|svg|json|sh|vue|svelte)$/i;
const NOT = /(^|\/)(\.brain|node_modules|dist|build|vendor|\.git)\/|lock\.(json|yaml)$|\.min\.|(^|\/)leaf\.js$/; // leaf.js is copied out of this kit
const byHand = (name, text) => HAND.test(name) && !NOT.test(name) && text.length <= (/\.json$/i.test(name) ? 40000 : 120000) && text.length / (text.split('\n').length || 1) < 3000;

const parts = (x) => (x.message && Array.isArray(x.message.content) ? x.message.content : []);
const calls = (x) => parts(x).filter((b) => b.type === 'tool_use').map((b) => Object.values(b.input || {}).filter((v) => typeof v === 'string').join('\n'));
const stamp = (folder) => {
  try {
    return 1000 * Number(execFileSync('git', ['-C', folder, 'log', '-1', '--format=%ct'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }));
  } catch {
    return 0; // nothing was ever committed here
  }
};

// The record of whoever calls this, a chat or one of its helpers: the one whose newest message holds this very call.
function record(name) {
  const id = process.env.CLAUDE_CODE_SESSION_ID || '';
  if (!/^[\w-]{8,}$/.test(id)) return { all: [] };
  const all = path.join(process.env.CLAUDE_CONFIG_DIR || path.join(os.homedir(), '.claude'), 'projects');
  const files = [];
  const helpers = (dir) => {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
      if (e.isDirectory()) helpers(path.join(dir, e.name));
      else if (/^agent-.*\.jsonl$/.test(e.name)) files.push(path.join(dir, e.name));
    }
  };
  for (const p of fs.readdirSync(all)) {
    if (fs.existsSync(path.join(all, p, `${id}.jsonl`))) files.push(path.join(all, p, `${id}.jsonl`));
    if (fs.existsSync(path.join(all, p, id, 'subagents'))) helpers(path.join(all, p, id, 'subagents'));
  }
  // A call that has only just begun stands in the record a moment later.
  for (let n = 0; n < 5; n += 1) {
    if (n) Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 300);
    const calling = whoCalls(files, name);
    const own = calling.length > 1 ? calling.filter((c) => c.named) : calling;
    if (own.length === 1) return { all: said(own[0].f, 200e6), helper: /(^|[\\/])agent-[^\\/]*$/.test(own[0].f) };
  }
  return { all: [] }; // nobody, or two that cannot be told apart: rather no number than another's
}

function whoCalls(files, name) {
  const calling = [];
  for (const f of files) {
    if (Date.now() - fs.statSync(f).mtimeMs > 15 * 60000) continue;
    const late = said(f, 16e6); // pictures that came back in the same moment lie behind the call
    const newest = late.length ? late[late.length - 1].message.id : '';
    const now = late.filter((x) => x.message.id === newest).flatMap(calls).filter((c) => /\b(meter|see)\.js\b/.test(c));
    if (now.length) calling.push({ f, named: now.some((c) => c.includes(name)) });
  }
  return calling;
}

// What was said last in a record; that of a chat which has run for days is a hundred megabytes and more.
function said(f, most) {
  const size = fs.statSync(f).size;
  const n = Math.min(size, most);
  const b = Buffer.alloc(n);
  const fd = fs.openSync(f, 'r');
  fs.readSync(fd, b, 0, n, size - n);
  fs.closeSync(fd);
  const all = [];
  all.back = new Map(); // when each call was answered; the answers hold pictures, so they are not read as a whole
  for (const line of b.toString('utf8').split('\n')) {
    const at = line.includes('"tool_result"') && (line.match(/"timestamp":\s*"([^"]+)"/) || [])[1];
    if (at) for (const [, id] of line.matchAll(/"tool_use_id":\s*"([^"]+)"/g)) all.back.set(id, Date.parse(at));
    if (!line.includes('"assistant"')) continue;
    try {
      const x = JSON.parse(line);
      if (x.type === 'assistant' && x.timestamp && x.message && x.message.usage) all.push(x);
    } catch {} // the line that is just being written, or the first one, cut in two
  }
  return all;
}

function spent(folder) {
  const name = path.basename(path.resolve(folder));
  const since = stamp(folder);
  const its = record(name);
  const all = its.all.filter((x) => Date.parse(x.timestamp) >= since);
  const from = all.findIndex((x) => calls(x).some((c) => c.includes(name)));
  if (from < 0) return null;
  const work = all.filter((x, i) => i >= from || x.message.id === all[from].message.id);
  const rounds = new Map(); // one message stands in several lines, each with the count so far
  for (const x of work) {
    const was = rounds.get(x.message.id);
    if (!was || (x.message.usage.output_tokens || 0) >= (was.usage.output_tokens || 0)) rounds.set(x.message.id, x.message);
  }
  let usd = 0;
  for (const { model, usage: u } of rounds.values()) {
    const kind = Object.keys(PRICE).find((k) => String(model).includes(k));
    if (!kind) return null;
    const [fresh, out, again, five, hour] = PRICE[kind];
    const long = (u.cache_creation && u.cache_creation.ephemeral_1h_input_tokens) || 0;
    usd += ((u.input_tokens || 0) * fresh + (u.output_tokens || 0) * out + (u.cache_read_input_tokens || 0) * again + ((u.cache_creation_input_tokens || 0) - long) * five + long * hour) / 1e6;
  }
  const held = new Map(); // seconds for which each round waited for its commands; those of the newest one still run
  const newest = work[work.length - 1].message.id;
  for (const x of work) {
    for (const b of parts(x)) {
      const end = b.type === 'tool_use' && b.name === 'Bash' && (its.all.back.get(b.id) || (x.message.id === newest && Date.now()));
      if (end) held.set(x.message.id, Math.max(held.get(x.message.id) || 0, (end - Date.parse(x.timestamp)) / 1000));
    }
  }
  return {
    helper: its.helper,
    usd,
    minutes: (Date.now() - Date.parse(work[0].timestamp)) / 60000,
    waited: [...held.values()].filter((t) => t > 20).reduce((a, t) => a + t, 0) / 60,
    now: held.get(newest) || 0,
    rounds: rounds.size,
    written: work.flatMap(calls).reduce((a, c) => a + c.length, 0),
    strangers: work.some((x) => parts(x).some((b) => (b.type === 'text' && /^STRANGER /m.test(b.text || '')) || (b.type === 'tool_use' && b.input && b.input.subagent_type === 'eye'))),
  };
}

function cost(folder) {
  const s = spent(folder);
  if (!s) return '';
  const waited = s.waited >= 1 ? ` (${Math.round(s.waited)} of them waiting for calls)` : '';
  const now = `So far: $${s.usd.toFixed(2)}, ${Math.round(s.minutes)} minutes${waited}, ${s.rounds} rounds, ${Math.round(s.written / 1000)} thousand characters written`;
  // A chat that has its whole project in its head and works on many things is not told to stop.
  if (!s.helper) return `${now}. A small thing made in the chat itself may cost $${SMALL.usd.toFixed(2)} and ${SMALL.minutes} minutes`;
  const over = (share) => s.usd > share * MAY.usd || s.minutes > share * MAY.minutes;
  let next = s.now > 90 ? `\nThis call held you up for ${Math.round(s.now)} seconds: what takes that long runs in the background while you write the next piece` : '';
  if (over(1)) next += '\nThat is over. What is broken gets repaired, nothing else, and then it ends';
  else if (s.strangers && over(0.8)) next += '\nThis round is the last';
  else if (!s.strangers && over(0.6)) next += '\nThe first version has had its share: once nothing in it is broken it goes to the strangers as it stands';
  return `${now}. All of it may cost $${MAY.usd} and ${MAY.minutes} minutes, a guide or a collection with a drawing for each of many places a third more${next}`;
}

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
  let real = '';
  try {
    real = cost(folder);
  } catch {} // no record of itself that can be read: then the code is counted
  try {
    const n = real ? 0 : count(folder);
    if (!real && !n) return '';
    const seen = kept(folder, 'looks', 0).n;
    const looks = seen ? `\nLooks at all views: ${seen} of ${LOOKS}, two before the strangers and two after` : '';
    if (real) return real + looks;
    const k = Math.round(n / 1000);
    const at = minutes(folder);
    const since = at ? `, ${at} minutes since the first count` : '';
    if (n <= FIRST) return `Code: ${k} of ${FIRST / 1000} thousand characters for the first version of everything${since}${looks}`;
    return `Code: ${k} thousand characters stand here${since}. The first version of everything gets ${FIRST / 1000}, a guide or a collection with a drawing for each of many places a third more; ${ALL / 1000} is all of it, repairs too${looks}`;
  } catch {
    return real; // no repository, no count: never in the way
  }
}

module.exports = { meter, count, looked, PRICE };
if (require.main === module) {
  const folder = process.argv[2];
  if (!folder || !fs.existsSync(folder)) {
    console.error('usage: node meter.js <folder of the app>');
    process.exit(2);
  }
  console.log(meter(folder) || 'Code: nothing new stands here yet');
}
