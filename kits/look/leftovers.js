#!/usr/bin/env node
/* eslint-disable */
// Says what nothing in a web project uses any more, so that "take away everything that is not needed" works from a list and not from memory.
//
//   node leftovers.js <folder> [more folders] [--fix] [--json]      exit code 0: nothing left over, 1: findings, 2: a wrong call
//
// One finding on a line: kind, path:line, name, why.
//   file     a script, style or page that no page, command, config, worker or test reaches
//   export   an exported name nobody outside its file takes; one only a test takes and its own file does not use (if its file uses it, it is
//            mentioned in the last lines and not counted: a test may look into a file)
//   style    a class, id, custom property, keyframes or font face nobody names; a custom property that is taken and never given
//   class    a class in the markup that no style and no script knows (not where a utility framework or a foreign style sheet is in use)
//   picture  a picture, font, sound or data file nobody names, also not by a pattern or through a data file
//   twice    two files with the same content
//   package  a dependency nobody imports and no command, config or type needs
//   note     a Markdown file that names a path of the project which is not there
//   allow    an allowance nothing needs any more, or one without a reason
// What has to stay stands in leftovers.allow.json in the folder: {"path#name": "why"}. --fix only takes the word export from names that their own
// file uses and nobody else takes; what nobody uses at all stays on the list, because it has to go whole. Take away, then run it again.
// People delete by this list, so what is in doubt counts as used, or is said once for its folder with the names in doubt. What only a file takes
// that nothing reaches is listed with that file. The list of files in a service worker uses nothing, nor does an import line whose name is not used.
// It cannot see:
//   names a server, a visitor or another repository asks for, and names worked out at run time (a name made of pieces counts for what it could mean);
//   the keys of an object: a measure in a table of constants or a drawing in an object of drawings that nobody asks for any more;
//   a function or a constant without the word export that nobody calls, a require whose name is not used, and whether a line is ever run;
//   a word that is by chance also the name of a class or a picture, and which names a script takes that loads modules by a path of its own making:
//   there every word of that script counts;
//   that a note speaks of another repository, unless its head says that the paths are relative to that one. Records (a date in the name or in the
//   head, history, audits, research, reviews) name what stood there that day and are left out.
// A folder inside a repository or workspace is judged with all the rest of it read. Never read: node_modules, dist, build, coverage, .git, .brain,
// lock files, what git ignores; built and minified files are not judged.
const fs = require('fs');
const path = require('path').posix;
const crypto = require('crypto');
const { execFileSync } = require('child_process');

const KINDS = ['file', 'export', 'style', 'class', 'picture', 'twice', 'package', 'note', 'allow'];
const ALLOW = 'leftovers.allow.json', H = '\0'; // H stands for a piece of a name that is only known at run time
const SKIP = /^(node_modules|dist|build|coverage|\.git|\.brain|\.next|\.nuxt|\.vercel|\.cache|\.vite|\.turbo|\.svelte-kit|\.output|__pycache__|\.venv|venv|worktrees)$/;
const LOCK = /(^|\/)(package-lock\.json|npm-shrinkwrap\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?)$|\.map$|\.pyc$/;
const CODE = /\.[cm]?[jt]sx?$/, STYLE = /\.(css|scss|less)$/, PAGE = /\.html?$/, TYPES = /\.d\.[cm]?ts$/;
const ASSET = /\.(webp|avif|jpe?g|png|gif|svg|ico|bmp|woff2?|ttf|otf|eot|mp3|ogg|wav|m4a|flac|mp4|webm|mov|json|jsonl|geojson|topojson|csv|tsv|pdf|glb|gltf|bin|wasm|pmtiles|pbf)$/i;
const TEXT = /\.(json|jsonl|geojson|webmanifest|ya?ml|toml|xml|csv|tsv|txt|py|sh|rb|php|vue|svelte|astro|mdx|njk|hbs|ejs|liquid|pug|env)$|(^|\/)(Makefile|Dockerfile|Procfile|_redirects|_headers|\.[\w.-]+|[A-Za-z]+)$/;
const NAMED = /\.(?:[cm]?[jt]sx?|css|scss|less|html?|webmanifest|py|md|txt|xml|webp|avif|jpe?g|png|gif|svg|ico|bmp|woff2?|ttf|otf|eot|mp3|ogg|wav|m4a|flac|mp4|webm|mov|json|jsonl|geojson|topojson|csv|tsv|pdf|glb|gltf|bin|wasm|pmtiles|pbf)$/i;
const TEST = /(^|\/)(tests?|__tests__|__mocks__|specs?|e2e|cypress|playwright)\/|[.-](test|spec|e2e|cy)\.\w+$|(^|\/)(tests?|specs?)\.([cm]?[jt]sx?|py)$|(^|\/)test[_-][^/]*$/;
const CONFIG = /(^|\/)(\.[^/]*|[^/]*\.(config|setup|conf|rc|workspace|stories)\.[^/]+|(gulp|grunt|jake)file\.[^/]+|middleware\.[^/]+|instrumentation\.[^/]+)$/i;
const WORKER = /(^|\/)(sw|service-?worker|worker)\.[cm]?[jt]s$|[.-]worker\.[cm]?[jt]s$/i;
const ROUTES = /(^|\/)(api|functions|netlify|pages|app|routes)\//; // files a server or a framework finds by their place
const KNOWN_DATA = /(^|\/)(package|[jt]sconfig[^/]*|vercel|now|netlify|firebase|manifest|components|turbo|nx|lerna|biome|deno|renovate|wrangler|app|angular|capacitor\.config|composer|leftovers\.allow|[^/]*rc|[^/]*\.config)\.jsonc?$|(^|\/)(favicon[^/]*|apple-touch-icon[^/]*|opengraph-image[^/]*)$|(^|\/)\.[^/]+/i;
const UTILITY = /^(@?tailwindcss|@?unocss|windicss|bootstrap|react-bootstrap|bulma|tachyons|uikit|foundation-sites|daisyui|@picocss|semantic-ui)/;

const uniq = (l) => [...new Set(l)];
const esc = (t) => t.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&');
const CALLED = '(?<![\\w$]|(?<!\\.\\.)\\.)'; // no letter before it and no dot, but three dots are fine: [...name]
const uses = (n) => new RegExp(`${CALLED}${esc(n)}(?![\\w$])`, 'g');
const some = (l, n = 2) => l.slice(0, n).join(', ') + (l.length > n ? ` and ${l.length - n} more` : '');
const blank = (t) => t.replace(/[^\n]/g, ' ');
const plainText = (t) => t.replace(/\\(?:u\{\w+\}|u\w{4}|x\w\w|\r?\n|[nrt])/g, ' ').replace(/\\([\s\S])/g, '$1');

// Takes JavaScript and TypeScript apart. `code` is as long as the source, with comments, text and the inside of strings blanked out;
// `strings` has what stood there, a hole in a template as H, and pieces joined by + as one.
function scan(s, jsx) {
  const strings = [], out = [], notes = [];
  let i = 0, prev = '';
  const keep = (to) => { const t = s.slice(i, to); prev = (prev + t).trimEnd().slice(-16); out.push(t); i = to; };
  const hide = (to) => { out.push(blank(s.slice(i, to))); i = to; };
  const opens = () => !/[\w$)\]}"'`]!?$/.test(prev) || /(^|[^.\w$])(return|typeof|case|in|of|delete|void|throw|new|else|do|await|yield|default|instanceof)$/.test(prev);
  const at = (re) => { re.lastIndex = i; return re.exec(s); };
  const next = (re) => { re.lastIndex = i; const m = re.exec(s); return m ? m.index : s.length; };
  const quoted = (end, raw) => { const a = i, t = s.slice(a + 1, end - 1); keep(i + 1); hide(end - 1); keep(end); strings.push({ at: a, end, text: raw ? t : plainText(t), raw }); prev = '"'; };
  const hole = () => { keep(i + 1); prev = ''; code(true); if (i < s.length) keep(i + 1); };
  function template() {
    const a = i;
    let text = '';
    keep(i + 1);
    for (;;) {
      const n = next(/[`\\]|\$\{/g);
      text += s.slice(i, n); hide(n);
      if (n >= s.length) return;
      if (s[i] === '\\') { text += s.substr(i, 2); hide(Math.min(i + 2, s.length)); }
      else if (s[i] === '`') { keep(i + 1); break; }
      else { const k = strings.length; keep(i + 1); hole(); text += strings.slice(k).some((x) => /^\s+\S/.test(x.text)) ? ` ${H}` : H; }
    }
    strings.push({ at: a, end: i, text: plainText(text) });
    prev = '"';
  }
  function element() {
    keep(i + at(/<[\w$.:-]*/y)[0].length);
    for (;;) {
      keep(next(/["'{>]|\/[>*\/]/g));
      if (i >= s.length) return;
      if (s[i] === '{') hole();
      else if (s[i] === '>') { keep(i + 1); break; }
      else if (s.startsWith('/>', i)) { keep(i + 2); prev = ')'; return; }
      else if (s[i] === '/') hide(s[i + 1] === '/' ? next(/\n/g) : next(/\*\//g) + 2);
      else { const e = s.indexOf(s[i], i + 1); if (e < 0) return keep(s.length); quoted(e + 1, true); }
    }
    for (;;) {
      hide(next(/[<{]/g));
      if (i >= s.length) return;
      if (s[i] === '{') hole();
      else if (s[i + 1] === '/') { keep(next(/>/g) + 1); prev = ')'; return; }
      else element();
    }
  }
  function code(nested) {
    for (let depth = 0; i < s.length; ) {
      keep(next(/["'`\/{}<]/g));
      const c = s[i];
      if (c === '}' && nested && !depth) return;
      if (c === '{') depth += 1;
      if (c === '}') depth -= 1;
      let m;
      if (c === '/' && s[i + 1] === '/') { const e = next(/\n/g); notes.push(s.slice(i, e)); hide(e); }
      else if (c === '/' && s[i + 1] === '*') { const e = Math.min(next(/\*\//g) + 2, s.length); notes.push(s.slice(i, e)); hide(e); }
      else if (c === '/' && opens() && (m = at(/\/(?:[^\\\/\[\n]|\\.|\[(?:[^\]\\\n]|\\.)*\])+\/[a-z]*/y))) { hide(i + m[0].length); prev = ')'; }
      else if (c === '`') template();
      else if ((c === '"' || c === "'") && (m = at(/(["'])(?:(?!\1)[^\\\n]|\\[\s\S])*\1/y))) quoted(i + m[0].length);
      else if (c === '<' && jsx && opens() && at(/<(?:>|[A-Za-z_$][\w$.:-]*(?=[\s\/>]))/y) && !at(/<\w+(\s+extends\b|\s*,)/y)) element();
      else if (i < s.length) keep(i + 1);
    }
  }
  code(false);
  const text = out.join('');
  strings.sort((a, b) => a.at - b.at);
  const by = new Map(strings.map((x) => [x.at, x]));
  for (const x of strings) {
    if (x.part || x.raw) continue;
    if (/[^+]\+\s*$/.test(text.slice(Math.max(0, x.at - 60), x.at))) x.text = H + x.text;
    for (let p = x.end; ; ) {
      const plus = /\s*\+(?![+=])\s*/y;
      plus.lastIndex = p;
      const m = plus.exec(text);
      if (!m) break;
      p += m[0].length;
      const y = by.get(p);
      if (y) { x.text += y.text; y.part = true; p = y.end; continue; }
      for (let d = 0; p < text.length && (d > 0 || !/[+,;)\]}?:]/.test(text[p])); p += 1) d += /[([{]/.test(text[p]) ? 1 : /[)\]}]/.test(text[p]) ? -1 : 0;
      x.text += H;
    }
  }
  return { code: text, strings: strings.filter((x) => !x.part), by, notes };
}

const jsonc = (t) => { const r = scan(t, false); let s = r.code; for (const x of [...r.by.values()].reverse()) s = s.slice(0, x.at) + t.slice(x.at, x.end) + s.slice(x.end); return JSON.parse(s.replace(/,(\s*[}\]])/g, '$1')); };
const read = (p) => { try { return fs.readFileSync(p, 'utf8'); } catch { return ''; } };
const json = (p) => { try { return jsonc(read(p)) || {}; } catch { return {}; } };
const closing = (c, i) => { let d = 0; for (; i < c.length; i += 1) { if (/[([{]/.test(c[i])) d += 1; else if (/[)\]}]/.test(c[i]) && (d -= 1) === 0) return i; } return c.length; };
const items = (t) => { const l = []; let d = 0, a = 0; for (let i = 0; i <= t.length; i += 1) { if (i === t.length || (t[i] === ',' && !d)) { l.push([t.slice(a, i), a]); a = i + 1; } else if (/[([{]/.test(t[i])) d += 1; else if (/[)\]}]/.test(t[i])) d -= 1; } return l.filter(([x]) => x.trim()); };
const picked = (t, last) => items(t).map(([x]) => (/^\s*\.\.\./.test(x) ? '*' : (x.replace(/^\s*type\s+(?!as\b)/, '').match(last ? /[\w$]+(?=\s*$)/ : /[\w$]+/) || ['*'])[0]));

// What a script takes from others and what it offers: [specifier, names or '*' , position] and name -> where.
function modules({ code: c, by, notes }) {
  const takes = [], gives = new Map(), stars = [], passes = [], globs = [];
  const str = (i) => (by.get(i) || { text: '' }).text;
  // The members taken from a name that holds a whole module; '*' when it is handed on as it is.
  const members = (name) => [...c.matchAll(new RegExp(`${uses(name).source}\\s*(?:\\??\\.\\s*([\\w$]+))?`, 'g'))]
    .filter((m) => m[1] || !/(\*\s*as|\bimport(\s+type)?|\b(const|let|var))\s+$/.test(c.slice(Math.max(0, m.index - 20), m.index))).map((m) => m[1] || '*');
  const IMPORT = /(?<![\w$.])import\b\s*(?:type\b(?!\s*(?:,|from\s*["']))\s*)?([^"'`();=]*?\bfrom\s*)?(["'])/g;
  // The names that occur outside the import lines, in the code or in the type of a comment: an import nobody uses takes nothing.
  const busy = new Set((c.replace(IMPORT, blank) + notes.map((n) => (n.match(/\{[^}]*\}|@jsx\w*\s+[\w$]+/g) || []).join(' ')).join(' ')).match(new RegExp(`${CALLED}[A-Za-z_$][\\w$]*`, 'g')));
  const idle = (n) => !busy.has(n) && !/^(\*|h|jsx|React|Fragment)$/.test(n);
  for (const m of c.matchAll(IMPORT)) {
    const names = [], dull = [], put = (n, local) => (idle(local) ? dull : names).push(n), t = m[1] || '', at = m.index + m[0].length - 1, ns = t.match(/\*\s*as\s+([\w$]+)/), list = t.match(/\{([^}]*)\}/), def = t.match(/^\s*([\w$]+)\s*(?:,|from\b)/);
    if (list) { const here = picked(list[1], true); picked(list[1]).forEach((n, i) => put(n, here[i])); }
    if (ns) names.push(...members(ns[1]));
    if (def) put('default', def[1]);
    takes.push({ spec: str(at), names, dull, idle: !!t && !names.length && !(ns && !idle(ns[1])), only: !t, at, whole: def ? () => members(def[1]) : null });
  }
  for (const m of c.matchAll(/(?<![\w$]|(?<!\.\.)\.)(import|require(?:\.resolve)?)\s*\(\s*(["'`])/g)) {
    const at = m.index + m[0].length - 1, x = by.get(at), after = x ? c.slice(x.end, x.end + 300) : '', before = c.slice(Math.max(0, m.index - 300), m.index);
    const list = before.match(/(?:const|let|var)\s*\{([^{}]*)\}\s*=\s*(?:await\s+)?$/) || after.match(/^\s*\)\s*\.then\(\s*(?:async\s*)?\(\s*\{([^{}]*)\}/), one = after.match(/^\s*\)[\s)]*\.\s*(?!then\b|catch\b|finally\b)([\w$]+)/), held = before.match(/(?:const|let|var)\s+([\w$]+)\s*=\s*(?:await\s+)?$/);
    takes.push({ spec: str(at), names: m[1] === 'require.resolve' ? [] : list ? picked(list[1]) : one ? [one[1]] : held ? members(held[1]) : ['*'], at });
  }
  for (const n of notes) for (const m of n.matchAll(/import\(\s*["']([^"'\n]+)["']\s*\)(?:\.([\w$]+))?/g)) takes.push({ spec: m[1], names: [m[2] || '*'], at: 0 });
  for (const m of c.matchAll(/import\.meta\.glob|require\.context/g)) {
    const a = c.indexOf('(', m.index), all = closing(c, a), b = a + c.slice(a, all).search(/\{|$/), inside = [...by.values()].filter((x) => x.at > a && x.at < all);
    globs.push({ list: inside.filter((x) => x.at < b).map((x) => x.text + (m[0] === 'require.context' ? '/**' : '')), raw: inside.some((x) => x.at > b && /^\??(raw|url)$/.test(x.text)), at: m.index });
  }
  const offer = (name, at, more) => { if (!gives.has(name)) gives.set(name, []); gives.get(name).push({ at, ...more }); };
  let depth = 0;
  for (const m of c.matchAll(/[{}]|(?<![\w$.])(?:export\b(?!\s*[:=(.,)?])|module\.exports\b|exports(?=\.[\w$]+\s*=[^=]))/g)) {
    const i = m.index, on = (re) => { re.lastIndex = i; return re.exec(c); };
    if (m[0] === '{') depth += 1;
    else if (m[0] === '}') depth -= 1;
    else if (m[0] !== 'export') {
      const one = on(/(?:module\.)?exports\.([\w$]+)\s*=[^=]/y), all = on(/module\.exports\s*=\s*\{/y);
      if (one) offer(one[1], i, { cjs: true });
      if (all) { const a = i + all[0].length; for (const [t, k] of items(c.slice(a, closing(c, a - 1)))) { const n = t.match(/^\s*(?:async\s+)?([\w$]+)\s*(?=[:(]|$)/); if (n) offer(n[1], a + k + t.search(/\S/), { cjs: true }); } }
    } else if (!depth) {
      const list = on(/export\s*(type\s*)?\{([^}]*)\}\s*(from\s*["'])?/y), star = on(/export\s*(?:type\s*)?\*\s*(?:as\s+([\w$]+)\s*)?from\s*["']/y), def = on(/export\s+default\b/y);
      const one = on(/export\s+((?:declare\s+|abstract\s+|async\s+)*)(function\s*\*?|class|interface|type|const\s+enum|enum|namespace)\s*([\w$]+)/y), many = on(/export\s+(?:declare\s+)?(?:const|let|var)\s+/y);
      if (star) { const spec = str(i + star[0].length - 1); if (star[1]) { offer(star[1], i, {}); takes.push({ spec, names: ['*'], at: i }); } else stars.push(spec); }
      else if (list) for (const [t, k] of items(list[2])) {
        const n = t.match(/^\s*(?:type\s+(?!as\b))?([\w$]+)(?:\s+as\s+([\w$]+))?/), at = i + list[0].indexOf('{') + 1 + k;
        if (!n) continue;
        offer(n[2] || n[1], at + t.search(/\S/), list[3] ? { passed: true } : { item: [at, t.length], own: n[1] });
        if (list[3]) { const p = { spec: str(i + list[0].length - 1), names: [n[1]], at: i }; passes.push(p); takes.push(p); }
      }
      else if (def) offer('default', i, {});
      else if (one) offer(one[3], i, { word: i, type: /interface|type/.test(one[2]) });
      else if (many) for (let p = i + many[0].length; ; ) {
        const pattern = /[{[]/.test(c[p]), e = pattern ? closing(c, p) + 1 : p + (c.slice(p).match(/^[\w$]*/) || [''])[0].length;
        for (const n of pattern ? (c.slice(p, e).replace(/=[^,}\]]*/g, '').match(/[\w$]+(?![\w$]|\s*:)/g) || []) : [c.slice(p, e)]) offer(n, i, { word: i });
        let d = 0, q = e;
        for (; q < c.length; q += 1) { if (/[([{]/.test(c[q])) d += 1; else if (/[)\]}]/.test(c[q])) d -= 1; if (d < 0 || (!d && (c[q] === ';' || (c[q] === ',' && /^,\s*[\w$]+\s*[=:,;]/.test(c.slice(q, q + 200))) || (c[q] === '\n' && !/[,=+\-*\/&|?:(<.>]\s*$/.test(c.slice(Math.max(e, q - 80), q)) && !/^\s*[,.?:+*\/&|=)<\]}-]/.test(c.slice(q, q + 200)))))) break; }
        if (c[q] !== ',') break;
        p = q + c.slice(q).search(/[\w$]/);
      }
    }
  }
  // Does it do something as soon as it is loaded? Then an import nobody uses still has its reason.
  let top = '', d = 0;
  for (const x of c.split(/([{}()[\]])/)) { if (/^[)}\]]$/.test(x)) d -= 1; if (d <= 0) top += x; if (/^[({[]$/.test(x)) { if (d <= 0 && x !== '(') top += ' '; d += 1; } }
  const acts = takes.some((t) => t.only) || /(?:^|[;}\n])[ \t]*(?!(?:import|export|const|let|var|function|class|async|type|interface|enum|declare|abstract|namespace)\b)[A-Za-z_$][\w$.]*\s*(?:[({[]|\+?=(?![=>]))/.test(top);
  return { takes, gives, stars, passes, globs, acts };
}

// Takes a style sheet apart: selectors, custom properties, keyframes, font faces and what each rule names.
function styles(css, say) {
  let c = css.replace(/\/\*[\s\S]*?\*\//g, blank).replace(/^\s*\/\/.*$/gm, blank);
  const full = c, open = [];
  for (const m of c.matchAll(/@(?:import|plugin|config|use|forward|reference)\s+(?:url\()?\s*["']?([^"')\s;]+)|url\(\s*["']?([^"')]+)/g)) say('file', m[1] || m[2], m.index);
  c = c.replace(/"(?:[^"\\\n]|\\[\s\S])*"|'(?:[^'\\\n]|\\[\s\S])*'|(?<=url\()[^)]*/g, blank);
  for (const m of c.matchAll(/([^{};]*)([{};]|$)/g)) {
    const t = m[1], at = m.index, word = (t.match(/^\s*@([\w-]+)/) || [])[1], inside = open.find((x) => /keyframes|font-face/.test(x));
    if (m[2] === '{' && !/^\s*--/.test(t)) {
      open.push(word || '');
      const n = t.match(/^\s*@(?:-\w+-)?(keyframes|property)\s+([\w-]+)/) || t.match(/^\s*@(keyframes)\s+/) && full.slice(at).match(/^\s*@(keyframes)\s+["']([^"']+)/);
      if (n) say(n[1] === 'keyframes' ? 'frames' : 'given', n[2], at + t.indexOf('@'));
      for (const v of t.matchAll(/--[\w-]+/g)) if (!n) say('taken', v[0], at + v.index, true);
      if ((!word || word === 'scope') && !inside) for (const x of t.matchAll(/([.#])((?:\\[0-9a-f]{1,6}\s?|\\.|[\w-]|[^\x00-\x7f])+)/gi)) if (!/^-?\d/.test(x[2])) say(x[1], x[2].replace(/\\(?:3(\d) ?|(.))/g, '$1$2'), at + x.index);
      if (!word) for (const x of full.slice(at, at + t.length).matchAll(/\[\s*(?:class|id)\s*([*^$~|]?)=\s*["']?([\w-]+)/g)) say('part', (x[1] === '^' || !x[1] ? '' : H) + x[2] + (x[1] === '$' || !x[1] ? '' : H), at);
      continue;
    }
    const d = t.match(/^\s*(--[\w-]+|[\w-]+)\s*:/), all = full.slice(at, at + t.length), value = d ? all.slice(d[0].length) : all;
    if (word === 'custom-media') say('given', (t.match(/--[\w-]+/) || [''])[0], at);
    if (inside === 'font-face') { if (d && d[1] === 'font-family') say('face', value.trim().replace(/^["']|["']$/g, ''), at + t.search(/\S/)); }
    else if (value.trim()) say('value', value, at);
    if (d && d[1].startsWith('--')) say('given', d[1], at + t.search(/\S/));
    for (const v of t.slice(d ? d[0].length : 0).matchAll(/--[A-Za-z_][\w-]*/g)) say('taken', v[0], at + (d ? d[0].length : 0) + v.index, /var\(\s*$/.test(t.slice(0, (d ? d[0].length : 0) + v.index)) && /^\s*,/.test(t.slice((d ? d[0].length : 0) + v.index + v[0].length)), d && d[1]);
    if (m[2] === '}') open.pop();
  }
}

// Everything under the root that is the project's own: no foreign, built or ignored folder, no repository inside it.
function walk(root) {
  const files = [], dirs = new Set(['']);
  let own = null;
  try { own = new Set(execFileSync('git', ['-c', 'core.fsmonitor=false', '-C', root, 'ls-files', '-coz', '--exclude-standard'], { maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] }).toString().split('\0')); } catch { /* not a repository */ }
  (function into(dir) {
    for (const e of fs.readdirSync(path.join(root, dir), { withFileTypes: true })) {
      const rel = path.join(dir, e.name);
      if (e.isDirectory()) { if (!SKIP.test(e.name) && !fs.existsSync(path.join(root, rel, '.git'))) into(rel); }
      else if (e.isFile() && !LOCK.test(rel) && (!own || own.size < 2 || own.has(rel))) { files.push(rel); for (let d = path.dirname(rel); d !== '.' && !dirs.has(d); d = path.dirname(d)) dirs.add(d); }
    }
  })('');
  // A folder with a page and scripts that carry a hash in their name was put there by a build.
  const hashed = files.filter((f) => /\.(js|css)$/.test(f) && /[-.](?=[\w-]*(\d|[a-z][A-Z]))(?=[\w-]*[A-Za-z])[\w-]{8}\.\w+$/.test(f)), built = new Set();
  for (const f of hashed) for (let d = path.dirname(f); d !== '.'; d = path.dirname(d)) if (files.includes(`${d}/index.html`)) { built.add(d); break; }
  const inBuilt = (f) => { for (let d = path.dirname(f); d !== '.'; d = path.dirname(d)) if (built.has(d)) return true; return false; };
  return { files: files.filter((f) => !inBuilt(f)), dirs, built: [...built], hashed: new Set(hashed) };
}

// `state` lives through the rounds: what a file nothing reaches names is not named, so it is all read again without that file, until no more fall out.
function judge(root, state = { walk: walk(root), texts: new Map(), scans: new Map(), dead: new Map(), lost: new Map() }) {
  const { files, dirs, built, hashed } = state.walk, { texts, dead, lost } = state, have = new Set(files), base = new Map(), found = [], unsure = new Map();
  for (const f of files) base.set(path.basename(f), [...(base.get(path.basename(f)) || []), f]);
  const dirOf = (f) => (path.dirname(f) === '.' ? '' : path.dirname(f));
  const text = (f) => { if (!texts.has(f)) texts.set(f, read(path.join(root, f)).replace(/^\uFEFF/, '')); return texts.get(f); };
  const say = (kind, f, at, name, why, more) => found.push({ kind, path: f, line: at ? text(f).slice(0, at).split('\n').length : 1, name, why, ...more });

  // A part is a folder with a package.json; names are looked for in the part, in the root, and in the parts it is tied to.
  const parts = new Map([['', null], ...files.filter((f) => path.basename(f) === 'package.json').map((f) => [dirOf(f), null])]);
  for (const d of parts.keys()) {
    const pkg = have.has(path.join(d, 'package.json')) ? json(path.join(root, d, 'package.json')) : {};
    parts.set(d, { dir: d, pkg, deps: Object.assign({}, pkg.dependencies, pkg.devDependencies, pkg.optionalDependencies), words: new Set(), slugs: new Set(), known: new Set(), pats: [], idents: new Set(), keys: new Set(), pulled: new Set(), css: [], frames: [], faces: [], values: [], given: new Map(), taken: new Map(), told: new Set(), gives: new Map(), bare: '' });
  }
  const partOf = (f) => { for (let d = dirOf(f); ; d = dirOf(d)) if (parts.has(d)) return parts.get(d); };
  const byName = new Map([...parts.values()].filter((p) => p.pkg.name).map((p) => [p.pkg.name, p]));
  for (const p of parts.values()) p.near = p.dir ? [p, parts.get('')] : [...parts.values()];
  for (const p of parts.values()) for (const n of Object.keys(p.deps)) { const q = byName.get(n); if (q && q !== p) { p.near.push(q); q.near.push(p); } }
  const near = (p, fn) => p.near.some(fn), anyDep = (p, re) => near(p, (q) => Object.keys(q.deps).some((n) => re.test(n)));

  // Short names for folders: tsconfig paths, the bundler's alias, "imports" of a package, an import map.
  const alias = [];
  const short = (key, to, dir) => { if (typeof to === 'string' && !/^https?:/.test(to)) alias.push({ key: key.replace(/\*$/, ''), open: /[*\/]$/.test(key), to: path.join(dir, to.replace(/^\/|\*$/g, '')), dir }); };
  for (const f of files) {
    if (/(^|\/)[jt]sconfig[^/]*\.json$/.test(f)) {
      const o = json(path.join(root, f)).compilerOptions || {}, d = path.join(dirOf(f), o.baseUrl || '');
      for (const [k, l] of Object.entries(o.paths || {})) for (const t of [].concat(l)) short(k, t, d);
      if (o.baseUrl) alias.push({ key: '', open: true, to: d, dir: dirOf(f) });
      if (o.declaration || o.composite) partOf(f).typed = true;
    } else if (CONFIG.test(f) && CODE.test(f) && /\balias\b/.test(text(f))) {
      const { code: c, by } = scan(text(f), false);
      for (const m of c.matchAll(/\balias\s*:\s*[{[]/g)) {
        const a = m.index + m[0].length - 1, e = closing(c, a);
        let key = null, to = [];
        const end = () => { if (key) { short(key, to.join('/'), dirOf(f)); if (!/[*\/]$/.test(key)) short(`${key}/`, `${to.join('/')}/`, dirOf(f)); } key = null; to = []; };
        for (const x of c.slice(a, e).matchAll(/(["'`])[^"'`]*\1|(?<=[{,]\s*)[\w$]+(?=\s*:)/g)) {
          const s = by.get(a + x.index), t = s ? s.text : x[0], after = c.slice(a + x.index + x[0].length);
          if (x[0] === 'find') end();
          else if (/find\s*:\s*$/.test(c.slice(a, a + x.index))) { end(); key = t; } else if (/^\s*:/.test(after) && !/^(find|replacement|customResolver)$/.test(t)) { end(); key = t; } else if (s) to.push(t);
        }
        end();
      }
    }
  }
  for (const p of parts.values()) for (const [k, t] of Object.entries(p.pkg.imports || {})) for (const x of [].concat(typeof t === 'object' ? Object.values(t || {}) : t)) short(k, x, p.dir);

  const EXT = ['', '.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.mts', '.cts', '.d.ts', '.json', '.css', '.scss', '.vue', '.svelte', '.html', '/index.ts', '/index.tsx', '/index.js', '/index.jsx', '/index.mjs', '/index.html'];
  const known = new Map(), there = (p) => {
    if (!known.has(p)) {
      const n = path.normalize(p).replace(/\/$/, '').replace(/^\.$/, ''), all = n.startsWith('..') ? [] : uniq([n, n.replace(/\.([cm]?)jsx?$/, '.$1ts'), n.replace(/\.jsx?$/, '.tsx')]).flatMap((q) => EXT.map((e) => (q ? q + e : e.slice(1))));
      known.set(p, all.find((q) => have.has(q)) || null);
    }
    return known.get(p);
  };
  const upward = (t, dir) => { for (let d = dir; ; d = dirOf(d)) { for (const s of ['', 'public', 'static']) { const r = there(path.join(d, s, t)); if (r) return r; } if (!d) return null; } };
  const nameOf = (t) => (t.match(/^(@[\w.-]+\/[\w.-]+|[\w][\w.-]*)(?=\/|$)/) || [])[1];
  // Where an import leads: a file of the project, or null, and then the package is noted.
  function lead(spec, dir, p) {
    const t = spec.replace(/\?.*$/, '');
    if (/^\.{0,2}\/|^\.{1,2}$/.test(t)) return t.startsWith('/') ? upward(t, dir) : there(path.join(dir, t));
    for (const a of alias.filter((x) => (x.open ? t.startsWith(x.key) : t === x.key)).sort((x, y) => (dir.startsWith(y.dir) - dir.startsWith(x.dir)) || y.dir.length - x.dir.length || y.key.length - x.key.length)) { const r = there(path.join(a.to, t.slice(a.key.length))); if (r) return r; }
    const n = nameOf(t), q = byName.get(n);
    if (n) p.pulled.add(n);
    if (!q || !t) return null;
    const rest = `.${t.slice(n.length)}`, ex = q.pkg.exports, tries = [];
    const flat = (v) => (typeof v === 'string' ? [v] : v && typeof v === 'object' ? Object.values(v).flatMap(flat) : []);
    if (ex) for (const [k, v] of Object.entries(typeof ex === 'string' || !Object.keys(ex)[0].startsWith('.') ? { '.': ex } : ex)) { const [a, b] = k.split('*'); if (k === rest || (b !== undefined && rest.startsWith(a) && rest.endsWith(b))) tries.push(...flat(v).map((x) => x.replace(/\*/g, rest.slice(a.length, rest.length - (b || '').length)))); }
    if (rest === '.') tries.push(...['source', 'types', 'module', 'main'].map((k) => q.pkg[k]).filter(Boolean), 'src/index', 'index', 'lib/index'); else tries.push(rest, `src/${rest}`);
    for (const x of tries) { const r = there(path.join(q.dir, x)) || there(path.join(q.dir, x.replace(/^(\.\/)?(dist|build|lib)\//, 'src/').replace(/\.d\.ts$|\.\w+$/, ''))); if (r) return r; }
    return null;
  }

  // Who names whom. A name is followed from the file it stands in, upward, and by the end of its path; one with holes is kept as a pattern.
  const links = new Map(), users = new Map(), pats = [], named = new Map(), noted = new Map(), idles = new Map(), keepers = new Set(), readers = [], RANK = { loose: 1, named: 2, import: 3 };
  let how = 'named'; // 'note' while the words of a note are read: they lead somewhere, but they use nothing
  const more = (map, k, v) => map.set(k, uniq([...(map.get(k) || []), v]));
  const link = (from, to, by) => { if (!to || from === to) return; if (by === 'note') return more(noted, to, from); if (by === 'idle') return more(idles, to, from); if (!links.has(from)) links.set(from, new Set()); links.get(from).add(to); if (!users.has(to)) users.set(to, new Map()); if (RANK[by] > (RANK[users.get(to).get(from)] || 0)) users.get(to).set(from, by); };
  function pattern(from, t) {
    const b = t.replace(/^(\.{1,2}\/)+|^\//, '').replace(/\*+/g, H).replace(/\0+/g, H), ext = NAMED.test(b.replace(/\0/g, 'x')), lit = b.replace(/\.\w+$/, '').replace(/\0/g, '\n');
    const dir = /(^|\/)[^/\0]*\w[^/\0]*\//.test(b);
    if ((!ext && (!dir || !b.includes(H) || /\.(md|ya?ml)$/.test(from))) || b === H || b.length > 200) return;
    if (how === 'note') return;
    pats.push({ from, part: partOf(from), ext, test: TEST.test(from), star: /\*/.test(t), bare: /^[\0\/]+(\.\w+)?$/.test(b), firm: dir || /\w{3}/.test(lit.replace(/[^\w\n]/g, '')), re: new RegExp(`(?:^|/)${b.split(H).map(esc).join(ext ? '(.*?)' : '([^/]*)')}(?:/?index\\.html)?$`) });
  }
  function mention(from, raw, only) {
    let t = raw.replace(/^[a-z]+:\/\/[^/\0]+|^\/\/[\w.-]+\.\w+(?=\/)/i, '').replace(/(?<=.)[?#][^/]*$/, '');
    try { t = decodeURI(t); } catch { /* as it stands */ }
    if (/^[.\/]*$/.test(t) || t.length > 300 || /^[a-z]+:/i.test(t)) return;
    if (/[\0*]/.test(t)) return pattern(from, t);
    const p = partOf(from), dir = dirOf(from), end = `/${path.normalize(t).replace(/^(\.\.\/)+|^\/|\/$/g, '')}`;
    if (only && !only.test(end)) return;
    const one = (t !== raw && raw.includes('://')) ? null : t.startsWith('/') || !/^\./.test(t) ? upward(t, dir) : there(path.join(dir, t));
    if (one) return link(from, one, how);
    const same = (base.get(path.basename(end)) || []).filter((x) => `/${x}`.endsWith(end) && near(p, (q) => q === partOf(x)));
    for (const x of same) link(from, x, how === 'named' && same.length > 1 && !end.includes('/', 1) ? 'loose' : how); // a bare index.ts means none of them for certain
    if (dirs.has(end.slice(1))) link(from, there(end.slice(1)), how);
  }
  const mentions = (from, t, only) => {
    if (t.length < 200 && !/\n/.test(t) && / /.test(t) && NAMED.test(t)) mention(from, t.trim(), only);
    for (const x of t.split(/[\s"'`<>()=,;|[\]{}\\]+/)) if (x.length > 2 && /[./\0]/.test(x) && (NAMED.test(x.replace(/[?#].*$/, '').replace(/\0/g, 'x')) || x.includes('/'))) mention(from, x.replace(/^[:@]+|[.:]+$/g, ''), only);
  };

  const note = (map, k, v) => { if (!k) return; const l = map.get(k) || map.set(k, []).get(k); if (l.length < 600) l.push(v); };
  // The words that can be a class, an id or a value. In prose only what has a hyphen counts, or every sentence would keep a style alive.
  const word = (p, t, known) => { if (!/^[\w\0-]+$/.test(t) && !/[\w\0]/.test(t)) return; if (t.includes(H)) { if (/\w/.test(t.replace(/\0/g, '')) || /-/.test(t)) p.pats.push(t.replace(/\0+/g, H)); } else { p.words.add(t); p.slugs.add(t.toLowerCase()); if (known) p.known.add(t); } };
  function words(p, t, from, at, kind) {
    if (!t || t === H) return;
    if (/<[a-z]|\b(class|id)=/i.test(t)) {
      for (const m of t.matchAll(/([\w:@-]+)\s*=\s*(?:"([^"]*)(?:"|$)|'([^']*)(?:'|$)|([^\s>"']+))/g)) {
        const v = m[2] || m[3] || m[4] || '', cls = /^class(Name)?$/.test(m[1]), sure = !/[{%]/.test(v);
        if (cls) for (const x of v.split(/[\s'"{}]+/)) { word(p, x, false); if (sure && /^[A-Za-z_][\w-]*$/.test(x)) note(p.gives, x, [from, at + (kind === 'exact' ? m.index : 0)]); }
        else if (!/^(alt|title|content|placeholder|aria-label|d|style)$/.test(m[1])) for (const x of [m[1].replace(/^class:/, ''), ...v.split(/[\s,;:=?()[\]{}'"!|&]+/).slice(0, 200)]) word(p, x.replace(/^#/, ''), true);
      }
      if (kind === 'exact') return;
    }
    for (const m of t.matchAll(/[.#]([A-Za-z_\0][\w\0-]*)/g)) word(p, m[1], true);
    const l = t.trim().split(/\s+/), prose = kind !== 'class' && l.length > 1 && (/[.,;:!?…](\s|$)/.test(t) || (l.length > 3 && /^[A-Z]/.test(t.trim())));
    if (l.length < 60) for (const x of l) if (!prose || /\w[-_\0]|\0\w/.test(x)) { word(p, x, kind !== 'class'); if (kind === 'class' && /^[A-Za-z_][\w-]*$/.test(x)) note(p.gives, x, [from, at]); }
  }
  // Custom properties in a script or in a style attribute.
  function props(p, t, from, at, giving) {
    for (const m of t.matchAll(/--([A-Za-z_][\w\0-]*|\0[\w\0-]*)/g)) {
      const gives = giving || /^\s*:/.test(t.slice(m.index + m[0].length)), v = m[0];
      if (v.includes(H)) { p.pats.push(v); continue; }
      if (gives) note(p.given, v, [from, at, 'script']); else if (/var\(\s*$/.test(t.slice(0, m.index))) note(p.taken, v, [from, at, /^\s*,/.test(t.slice(m.index + v.length))]); else p.told.add(v);
    }
  }
  function style(p, css, from, at) {
    if (/@tailwind|@apply|@import\s+["']tailwindcss|@unocss/.test(css)) p.utility = true;
    styles(css, (kind, name, k, open, inside) => {
      const where = [from, at + k];
      if (kind === 'file') { if (/^~?@?\w[\w-]*(\/|$)|^~/.test(name) && !there(path.join(dirOf(from), name))) p.pulled.add(nameOf(name.replace(/^~/, ''))); if (!/^data:/.test(name)) { const l = lead(name, dirOf(from), p); if (l) link(from, l, 'import'); else mention(from, name); } }
      else if (kind === '.' || kind === '#') p.css.push([kind, name, where]);
      else if (kind === 'given') note(p.given, name, where);
      else if (kind === 'taken') note(p.taken, name, [...where, open, inside && inside.startsWith('--') ? inside : '']);
      else if (kind === 'part') { p.pats.push(name); (p.parts = p.parts || []).push(name); }
      else if (kind === 'value') p.values.push(name);
      else p[kind === 'face' ? 'faces' : 'frames'].push([name, where]);
    });
  }
  const mods = new Map(), calls = [], written = [], loaders = [];
  function script(p, src, from, at, dir) {
    const key = `${from} ${at} ${src.length}`;
    if (!state.scans.has(key)) { const x = scan(src, !/\.[cm]?ts$/.test(from)); state.scans.set(key, [x, modules(x)]); }
    const [r, m] = state.scans.get(key), test = TEST.test(from);
    // The list of files a service worker keeps for the way without a net uses none of them.
    const keeper = /\.respondWith\(|\bskipWaiting\(|\bclients\.claim\(/.test(r.code), lists = [];
    if (keeper) { keepers.add(from); for (const x of r.code.matchAll(/(?<![\w$)\]]\s*)\[/g)) lists.push([x.index, closing(r.code, x.index)]); }
    if (/ssrLoadModule|importModule|runnerImport|\bjiti\b|\b(?:import|require)\(\s*[^"'`)\s]/.test(r.code) || m.takes.some((t) => /^[^.\/]*\0/.test(t.spec))) loaders.push({ from, bit: test ? 2 : 1, texts: r.strings.map((x) => x.text).filter((x) => !m.takes.some((t) => t.spec === x)), code: r.code });
    for (const x of r.code.matchAll(/(?<![\w$.])([\w$]+)\s*\??:|\.([\w$]+)/g)) p.keys.add(x[1] || x[2]);
    for (const x of r.code.matchAll(/[A-Za-z_$][\w$]*/g)) p.idents.add(x[0]);
    const reads = /\b(readdir|opendir|glob|walk|cpSync|copyDir|serveStatic|static)\w*\s*\(/i.test(r.code), specs = new Set();
    for (const t of m.takes) { specs.add(t.spec); calls.push({ from, dir, p, test, ...t }); }
    for (const g of m.globs) calls.push({ from, dir, p, test, glob: g });
    for (const s of m.stars) { specs.add(s); calls.push({ from, dir, p, test, spec: s, names: [], star: true }); }
    const own = new Set();
    for (const x of r.strings) {
      for (const d of x.text.split('/')) own.add(d);
      if (keeper && (lists.some(([a, b]) => x.at > a && x.at < b) || /^\s*\.split\(/.test(r.code.slice(x.end, x.end + 20)) || (x.text.includes(H) && !/(match|fetch|Request|URL|openWindow|importScripts)\(\s*$/.test(r.code.slice(Math.max(0, x.at - 60), x.at))))) continue;
      if (/\bwrite\w*\([^;]*$/.test(r.code.slice(Math.max(0, x.at - 60), x.at)) && NAMED.test(x.text)) written.push([from, x.text.replace(/^[.\/]+/, '')]);
      const before = r.code.slice(Math.max(0, x.at - 60), x.at), after = r.code.slice(x.end, x.end + 30);
      if (!specs.has(x.text)) { mentions(from, x.text); if (/^[\w.@-]+(\/[\w.@-]+)*$/.test(x.text)) p.pulled.add(nameOf(x.text) || ''); const n = x.text.match(/node_modules\/((?:@[\w.-]+\/)?[\w.-]+)/); if (n) p.pulled.add(n[1]); }
      if (reads && /^[\w.\/ -]+$/.test(x.text)) readers.push([from, x.text.replace(/^[./]+|\/$/g, '')]);
      words(p, x.text, from, at + x.at, /(?:class|className)\s*=\s*\{?\s*$|classList\.(?:add|toggle|remove)\([^()]*$/.test(before) ? 'class' : '');
      props(p, x.text, from, at + x.at, /^--[\w-]+$/.test(x.text) && (/^\s*(?:as\s+\w+\s*)?\]?\s*:/.test(after) || /setProperty\(\s*$/.test(before)));
      if (/font|serif/i.test(before.slice(-40) + x.text)) p.values.push(x.text);
    }
    own.delete(''); named.set(from, new Set([...(named.get(from) || []), ...own]));
    if (CODE.test(from)) mods.set(from, { ...m, code: r.code, notes: r.notes });
    return r;
  }
  const COMMAND = /(?:^|[\s`(])(?:node|npx|tsx|ts-node|bun|deno|python3?|bash|sh|npm|pnpm|yarn|vite)\s+[^\n`]*|\]\([^)\s]+\)/g;
  for (const f of files) {
    const p = partOf(f), b = path.basename(f);
    if (b === ALLOW || dead.has(f)) continue;
    if (CODE.test(f)) script(p, text(f), f, 0, dirOf(f));
    else if (STYLE.test(f)) style(p, text(f), f, 0);
    else if (PAGE.test(f) || /\.(vue|svelte|astro)$/.test(f)) {
      const t = text(f).replace(/<!--[\s\S]*?-->/g, blank);
      const bare = t.replace(/(<(script|style)\b(?:[^>"']|"[^"]*"|'[^']*')*>)([\s\S]*?)(<\/\2\s*>)/gi, (m, head, tag, body, tail, at) => {
        const k = at + head.length;
        if (/style/i.test(tag)) style(p, body, f, k);
        else if (/importmap/.test(head)) { try { for (const [n, to] of Object.entries(JSON.parse(body).imports || {})) short(n, to, dirOf(f)); } catch { /* not ours to mend */ } }
        else if (/type\s*=\s*["']?[^"'>\s]*(json|template|html|x-)/i.test(head)) { mentions(f, body); for (const x of body.matchAll(/"([^"\\]*)"/g)) words(p, x[1], f, k, ''); }
        else script(p, body, f, k, dirOf(f));
        return head + blank(body) + tail;
      });
      if (/\.astro$/.test(f)) script(p, (t.match(/^---\n([\s\S]*?)\n---/) || ['', ''])[1], f, 0, dirOf(f));
      if (/<link[^>]+rel=["']?stylesheet[^>]+href=["']?https?:(?!\/\/fonts\.)|cdn\.tailwindcss|https?:[^"']*\.css/i.test(bare)) p.utility = true;
      for (const m of bare.matchAll(/<[a-z][\w:-]*((?:[^>"']|"[^"]*"|'[^']*')*)>/gi)) {
        const tag = m[0];
        words(p, tag, f, m.index, 'exact');
        for (const a of tag.matchAll(/\s([\w:@-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"']+))/g)) {
          const v = (a[2] || a[3] || a[4] || '').replace(/&amp;/g, '&');
          if (a[1] === 'style') { props(p, v, f, m.index); styles(`x{${v}}`, (k, n) => { if (k === 'file') mention(f, n); if (k === 'value') p.values.push(n); }); }
          else if (/^on/.test(a[1])) { const r = scan(v, false); for (const x of r.strings) { mentions(f, x.text); words(p, x.text, f, m.index, ''); } for (const x of r.code.matchAll(/[\w$]+/g)) p.idents.add(x[0]); }
          else if (!/^(class|id|alt|title|aria-label|placeholder)$/.test(a[1])) { mentions(f, v); if (/font-family|^font$/.test(a[1])) p.values.push(v); }
        }
      }
    } else if (/\.mdx?$/.test(f)) {
      const t = text(f);
      // A picture that a note shows or links to is used; one it only speaks of is not.
      const spoken = /(^|\/)(readme|docs\/)/i.test(f) || /^[A-Z_-]+\.md$/.test(b) ? /[\s\S]+/g : /^(```|~~~)[\s\S]*?^\1|`[^`\n]+`/gm;
      mentions(f, [t.replace(spoken, ' '), ...(t.match(/\]\([^)\n]+\)|\b(src|srcset|href|poster)=["'][^"'\n]+["']|^\s*\[[^\]\n]+\]:\s*\S+/gm) || [])].join('\n'), ASSET);
      how = 'note';
      mentions(f, (t.match(spoken) || []).join('\n'), ASSET);
      how = 'named';
      mentions(f, (t.match(/`[^`\n]+`/g) || []).join(' '), /(^|\/)(tools?|scripts?|bin)\/.*\.\w+$/);
      for (const m of t.matchAll(COMMAND)) { mentions(f, m[0].replace(/^\]/, '')); p.bare += ` ${m[0]}`; }
      for (const m of t.matchAll(/\s(?:class|id)="([^"]*)"/g)) for (const x of m[1].split(/\s+/)) word(p, x, false);
    } else if (TEXT.test(f) && !ASSET.test(f) || /\.(json|jsonl|geojson|csv|tsv)$/.test(f)) {
      let t = text(f);
      if (b === 'package.json') {
        const { dependencies, devDependencies, optionalDependencies, peerDependencies, name, ...rest } = p.pkg;
        t = JSON.stringify(rest);
        p.bare += ` ${Object.values(p.pkg.scripts || {}).join(' ; ')}`;
        for (const x of Object.values(p.pkg.scripts || {})) mentions(f, x);
      }
      const data = /\.(json|jsonl|geojson|webmanifest)$/.test(f);
      const pad = (x) => H.repeat(x.length), one = (x) => x.replace(/\0+/g, H); // as long as before, or the lines would be counted wrong
      if (/\.py$/.test(f)) t = t.replace(/\{[^{}\n"]*\}|%s|%d/g, pad).replace(/(["'])\s*\+\s*[\w.()[\]]+\s*\+\s*\1/g, pad);
      if (!data) { p.bare += ` ${t.length < 2e5 ? t : ''}`; mentions(f, one(t)); }
      const own = new Set(), reads = /\b(glob|rglob|listdir|scandir|iterdir|walk|copytree)\(/.test(t);
      for (const m of t.matchAll(/"((?:[^"\\\n]|\\.)*)"|'((?:[^'\\\n]|\\.)*)'/g)) {
        const x = one(m[1] !== undefined ? m[1] : m[2]);
        if (data && x.length < 400) mentions(f, x);
        if (x.length < 400) words(p, x.includes('\\') ? plainText(x) : x, f, m.index, '');
        if (/^[@\w][\w.@\/-]*$/.test(x)) { p.pulled.add(nameOf(x) || ''); if (!data) { for (const d of x.split('/')) own.add(d); if (reads) readers.push([f, x.replace(/^[./]+|\/$/g, '')]); } }
      }
      if (!data) named.set(f, own);
    }
  }

  // Follow every import to the file and the names it takes: 1 taken by the project, 2 taken by a test.
  const used = new Map(), seen = new Set();
  const take = (f, name, bit) => {
    if (seen.has(`${f}\n${name}\n${bit}`)) return;
    seen.add(`${f}\n${name}\n${bit}`);
    const u = used.get(f) || used.set(f, new Map()).get(f), m = mods.get(f);
    u.set(name, (u.get(name) || 0) | bit);
    if (m && name !== 'default' && !m.gives.has(name)) for (const s of m.stars) { const t = lead(s, dirOf(f), partOf(f)); if (t) take(t, name, bit); }
  };
  const dulls = new Map();
  for (const { from, dir, p, test, spec, names, whole: held, glob, star, dull = [], idle } of calls) {
    const bit = test ? 2 : 1;
    if (glob) {
      const turn = (g) => { const abs = g.startsWith('/') ? g.slice(1) : path.join(dir, g); return new RegExp(`^${esc(abs).replace(/\\\*\\\*\\\//g, '(.*/)?').replace(/\\\*\\\*/g, '.*').replace(/\\\*/g, '[^/]*').replace(/\\\{([^}]*)\\\}/g, (m, l) => `(${l.replace(/,/g, '|')})`)}$`); };
      const yes = glob.list.filter((g) => !g.startsWith('!')).map(turn), no = glob.list.filter((g) => g.startsWith('!')).map((g) => turn(g.slice(1)));
      for (const f of files) if (yes.some((r) => r.test(f)) && !no.some((r) => r.test(f)) && !(test && glob.raw && CODE.test(f))) { link(from, f, 'import'); if (!glob.raw) take(f, '*', bit); }
      continue;
    }
    if (spec.includes(H)) {
      if (/^[.\/]/.test(spec)) { const r = new RegExp(`^${path.join(dir, spec).split(H).map(esc).join('.*')}(\\.\\w+)?$`); for (const f of files) if (r.test(f)) { link(from, f, 'import'); take(f, '*', bit); } }
      continue;
    }
    const f = lead(spec, dir, p);
    if (!f) continue;
    const quiet = CODE.test(from) && dull.length + idle, m = mods.get(f);
    link(from, f, quiet && idle && !(m && m.acts) && !(STYLE.test(f) && !/\.module\./.test(f)) && !/\.(vue|svelte|astro)$/.test(f) ? 'idle' : 'import');
    if (star || f === from) continue;
    if (quiet) for (const n of dull) more(dulls, `${f}\n${n}`, from); else for (const n of dull) take(f, n, bit);
    const l = held && mods.has(f) && [...mods.get(f).gives.values()].some((g) => g[0].cjs) ? held() : [];
    for (const n of [...names, ...l]) take(f, n, bit);
  }

  // A script that loads modules by names of its own making: whatever word of it is offered by a file it names counts as taken.
  const stems = new Map();
  for (const f of mods.keys()) { const t = f.replace(/\.\w+$/, ''); for (const x of uniq([t, t.replace(/\/index$/, '')])) more(stems, path.basename(x), [x, f]); }
  for (const l of loaders) {
    const said = new Set(l.code.match(/[A-Za-z_$][\w$]*/g));
    for (const t of uniq(l.texts.map((x) => x.replace(/^[.\/]+/, '').replace(/\.[cm]?[jt]sx?$/, '')))) if (/^[\w@.\/-]+$/.test(t)) for (const [x, f] of stems.get(path.basename(t)) || []) {
      if (f === l.from || !`/${x}`.endsWith(`/${t}`)) continue;
      if (t.includes('/')) link(l.from, f, 'loose');
      for (const n of mods.get(f).stars.length ? said : mods.get(f).gives.keys()) if (said.has(n)) take(f, n, l.bit);
    }
  }

  // What is reached, beginning with everything that is opened, run or read from outside.
  const framework = files.length && anyDep(parts.get(''), /^(next|nuxt|@remix-run\/.*|@react-router\/.*|astro|@sveltejs\/kit|gatsby|expo-router|@tanstack\/.*start)$/), hosted = files.some((f) => /(^|\/)(vercel|netlify|wrangler|firebase|now)\.(json|toml|jsonc)$/.test(f));
  const placed = (f) => (ROUTES.test(f) && ((framework && /(^|\/)(pages|app|routes|api)\//.test(f)) || (hosted && /(^|\/)(api|functions|netlify)\//.test(f))));
  const judged = (f) => CODE.test(f) || STYLE.test(f) || PAGE.test(f);
  const open = new Map();
  for (const p of parts.values()) {
    const flat = (v) => (typeof v === 'string' ? [v] : v && typeof v === 'object' ? Object.values(v).flatMap(flat) : []);
    for (const x of ['main', 'module', 'browser', 'types', 'typings', 'bin', 'exports'].flatMap((k) => flat(p.pkg[k]))) {
      const r = x.includes('*') ? new RegExp(`^${path.join(p.dir, x).split('*').map(esc).join('.*')}$`) : null, hit = r ? files.filter((f) => r.test(f)) : [there(path.join(p.dir, x))].filter(Boolean);
      for (const f of hit) { open.set(f, 1); if (!p.pkg.private || parts.size < 2) take(f, '*', 1); }
    }
  }
  // A tool whose own head says how it is called is run by hand.
  const byHand = (f) => { const m = mods.get(f), b = esc(path.basename(f)), head = m && !PAGE.test(f) ? m.notes.slice(0, 20).join('\n') : ''; return new RegExp(`\\b(node|npx|tsx|bun|deno|bash|npm|pnpm)\\s[^\\n]*${b}(?!\\w)`).test(head) || (/process\.argv/.test(head && m.code) && new RegExp(`^[\\s/*]*${b}\\s`, 'm').test(head)); };
  const entry = (f) => PAGE.test(f) || TEST.test(f) || CONFIG.test(f) || WORKER.test(f) || TYPES.test(f) || !judged(f) || open.has(f) || placed(f) || byHand(f);
  const hit = new Map(), mixed = new Set(), titles = new Set(files.filter((f) => judged(f) || /\.(mdx?|json|ya?ml|txt)$/.test(f)).flatMap((f) => [path.basename(f).replace(/\.\w+$/, ''), path.basename(dirOf(f))]).map((x) => x.toLowerCase()));
  for (const f of files) if (judged(f)) for (let d = dirOf(f); d; d = dirOf(d)) mixed.add(d);
  const data = (d) => !!d && !mixed.has(d);
  // Is it matched by a name with holes? 'yes' when what stands in the holes is known to the project; the file with the pattern when it is not: in doubt.
  function matched(f) {
    if (hit.has(f)) return hit.get(f);
    const p = partOf(f), plain = CODE.test(f) || STYLE.test(f), ok = (x) => x.from !== f && (x.ext || (!plain && (PAGE.test(f) || data(dirOf(f))))) && p.near.includes(x.part) && x.re.test(f);
    const familiar = (w) => /^\d+$|^.{0,2}$/.test(w) || ASSET.test(`.${w}`) || near(p, (q) => q.words.has(w) || (!plain && (q.slugs.has(w.toLowerCase()) || q.keys.has(w)))) || (!plain && titles.has(w.toLowerCase()));
    let r = '';
    for (const x of pats.filter(ok)) {
      const bits = `/${f}`.match(x.re).slice(1).join('/').split('/').filter(Boolean), said = named.get(x.from) || new Set(), folder = dirOf(f).split('/').some((d) => d && said.has(d));
      if (x.test) { if (bits.every((b) => said.has(b) || /^\d+$/.test(b))) { r = 'yes'; break; } continue; } // a test means the names it says itself
      const knows = bits.every((b) => familiar(b) || b.split(/[-_@.]/).every(familiar));
      if (plain && x.bare && !(knows && folder)) continue; // `${at}.ts` is how a tool looks for an ending, not a name
      if ((knows && !(plain && x.bare && !bits.every((b) => said.has(b)))) || (x.star && x.bare && !plain && folder)) { r = 'yes'; break; }
      if (!plain && x.bare && !folder && [lost, idles, noted].some((l) => l.has(f))) continue; // who names it is known, and is no use
      if (!plain || x.firm || said.has(path.basename(dirOf(f)))) r = r || x.from;
    }
    hit.set(f, r);
    return r;
  }
  const readWhole = uniq(readers.filter(([, d]) => d && dirs.has(d)).map(([, d]) => d)).filter(data).concat(readers.filter(([f, d]) => d && dirs.has(path.join(dirOf(f), d))).map(([f, d]) => path.join(dirOf(f), d)).filter(data));
  const reached = new Set(), maybe = new Map(), queue = files.filter((f) => entry(f) || (judged(f) && matched(f) === 'yes'));
  while (queue.length) { const f = queue.pop(); if (reached.has(f)) continue; reached.add(f); for (const t of links.get(f) || []) queue.push(t); }
  // What a file in doubt takes is in doubt as well, or the list would tear a pair apart.
  for (const f of files) if (judged(f) && !reached.has(f) && matched(f)) queue.push([f, matched(f)]);
  while (queue.length) { const [f, by] = queue.pop(); if (reached.has(f) || maybe.has(f)) continue; maybe.set(f, by); for (const t of links.get(f) || []) queue.push([t, f]); }

  const shown = new Set(), pages = files.filter((f) => PAGE.test(f));
  while (pages.length) { const f = pages.pop(); if (shown.has(f)) continue; shown.add(f); for (const t of links.get(f) || []) pages.push(t); }

  const foreign = (f) => { const t = text(f); return hashed.has(f) || written.some(([w, x]) => `/${f}`.endsWith(`/${x}`) && near(partOf(w), (q) => q === partOf(f))) || /[.-]min\.\w+$|\.generated\.|\.gen\./.test(f) || /@generated|generated (by|from|with|file)|do not edit|built (by|from) /i.test(t.slice(0, 500)) || (t.length > 4000 && t.length / t.split('\n').length > 500); };
  const mute = new Map(), left = (f) => { if (!mute.has(f)) mute.set(f, foreign(f)); return mute.get(f); };
  const doubt = (f, by) => { const l = unsure.get(dirOf(f)) || unsure.set(dirOf(f), { by, names: [] }).get(dirOf(f)); l.names.push(path.basename(f)); };
  const from = (f) => [...(users.get(f) || new Map()).keys()];
  // Whoever still speaks of a thing that goes has to stop it too.
  const besides = (f) => { const l = [...keepers].filter((k) => k !== f && [path.basename(f), path.basename(f).replace(/\.\w+$/, '')].some((x) => named.get(k).has(x))); return l.length ? `; take it off the list in ${some(l)} too` : ''; };
  const fallen = [];
  for (const f of files) {
    if (!judged(f) || entry(f) && !PAGE.test(f) || left(f)) continue;
    if (PAGE.test(f)) {
      if (/(^|\/)(index|404|500|200|offline|home)\.html?$/.test(f) || TEST.test(f) || placed(f) || from(f).length) continue;
      const m = matched(f);
      if (m && m !== 'yes') doubt(f, m);
      if (!m) say('file', f, 0, path.basename(f), `no page, script or note leads to this page; if people come by its address, allow it${besides(f)}`);
    } else if (maybe.has(f)) doubt(f, maybe.get(f));
    else if (!reached.has(f)) fallen.push(f);
  }
  const fresh = fallen.filter((f) => !dead.has(f));
  for (const f of fresh) { dead.set(f, [from(f), idles.get(f) || []]); for (const t of links.get(f) || []) more(lost, t, f); }
  if (fresh.length) return judge(root, state);
  for (const [f, [l, i]] of dead) say('file', f, 0, path.basename(f), (i.length ? `${some(i)} imports it and does not use it, and nobody else takes it` : l.length ? `only ${some(l)} takes it, and nothing reaches that` : 'no page, script, command or config reaches it') + besides(f));
  const late = (n) => { const l = [...dead.keys()].filter((f) => new RegExp(`(?<![\\w-])${esc(n)}(?![\\w-])`).test(text(f))); return l.length ? ` (only ${some(l)}, and nothing reaches that)` : ''; };

  for (const [f, m] of mods) {
    if (!reached.has(f) || (entry(f) && !open.has(f) && (TEST.test(f) || !byHand(f))) || left(f)) continue;
    const u = used.get(f) || new Map(), all = u.get('*') || 0, how = users.get(f) || new Map(), p = partOf(f);
    const byText = [...how].filter(([, h]) => h === 'named').map(([x]) => x).filter((x) => CODE.test(x) || /\.(py|sh)$/.test(x)), paged = [...how.keys()].some((x) => PAGE.test(x));
    for (const [name, spots] of m.gives) {
      const bits = (u.get(name) || 0) | all;
      if (bits & 1 || (bits && spots[0].cjs && paged)) continue;
      // A file that is read as text or put together by a build gives its names to whoever stands beside it.
      if (byText.length && [...mods].some(([x, o]) => x !== f && near(p, (q) => q === partOf(x)) && !(spots[0].passed && (o.gives.has(name) || o.takes.some((t) => t.names.includes(name)))) && new RegExp(`(?<![\\w$])${esc(name)}(?![\\w$])`).test(o.code))) continue;
      const own = name !== 'default' && (m.code.match(uses(spots[0].own || name)) || []).length > spots.length + (spots[0].item || spots[0].cjs ? 1 : 0);
      const testers = from(f).filter((x) => TEST.test(x)), by = testers.filter((x) => mods.has(x) && mods.get(x).takes.some((t) => t.names.includes(name) && lead(t.spec, dirOf(x), partOf(x)) === f)), tests = by.length ? by : testers, dull = dulls.get(`${f}\n${name}`), gone = late(name);
      say('export', f, spots[0].at, name, bits ? `only a test takes it (${some(tests)})${name === 'default' ? '' : own ? '; its own file uses it' : '; its own file does not use it either'}` : `nobody outside its file takes it${gone}${own || name === 'default' ? '' : ', and nobody in it does'}${dull ? `; ${some(dull)} imports it and does not use it` : ''}`, { tried: !!bits && !!own && name !== 'default', whole: !bits && !own && !spots[0].passed && name !== 'default', fix: bits || dull || gone || (!own && !spots[0].passed) || spots.some((x) => x.word === undefined && !x.item) || (p.typed && spots[0].type) ? null : spots });
    }
  }

  // Styles, properties, movements and typefaces.
  const fits = (t, name, p) => { const lit = t.replace(/\0/g, '').replace(/[^A-Za-z0-9]/g, ''), m = name.match(new RegExp(`^${t.split(H).map(esc).join('(.*)')}$`)); return m && (lit.length > 1 || m.slice(1).every((x) => /^.{0,2}$|^\d+$/.test(x) || x.split('--').every((y) => near(p, (q) => q.words.has(y) || q.keys.has(y))))); };
  const isNamed = (p, n, set) => near(p, (q) => q[set].has(n) || (set === 'words' && (q.keys.has(n) || q.keys.has(n.replace(/-(\w)/g, (m, c) => c.toUpperCase())))) || q.pats.some((t) => fits(t, n, p)));
  for (const p of parts.values()) {
    const once = new Map(), first = (l) => l.find(([f]) => !left(f) && !TEST.test(f)), put = (kind, name, w, why) => { if (!w || !first([w])) return; const [f, at] = w; const k = `${kind} ${name}`; if (once.has(k)) once.get(k).more += 1; else { say(kind, f, at, name, why); once.set(k, found[found.length - 1]); found[found.length - 1].more = 0; } };
    for (const [c, n, w] of p.css) if (!isNamed(p, n, 'words') && !(c === '#' && near(p, (q) => q.idents.has(n)))) put('style', c + n, w, `no page and no script names it${late(n)}`);
    const values = p.near.flatMap((q) => q.values).join('\n').toLowerCase(), foreignVar = (v) => /^--tw-/.test(v) || p.near.some((q) => Object.keys(q.deps).some((d) => d.split(/[@\/-]/).some((x) => x.length > 2 && v.startsWith(`--${x}`))));
    // A property that only an unused one takes is unused as well.
    const idle = new Map(), takers = (v) => p.near.flatMap((q) => (q.taken.get(v) || []).map((x) => x[3] || '')), free = [...p.given.keys()].filter((v) => !near(p, (q) => q.told.has(v) || q.pats.some((t) => t.startsWith('-') && fits(t, v, p))));
    for (let n = -1; n < idle.size; ) { n = idle.size; for (const v of free) { const l = idle.has(v) ? [''] : takers(v); if (l.every((x) => x && (x === v || idle.has(x)))) idle.set(v, uniq(l).filter((x) => x !== v)); } }
    for (const [v, l] of idle) put('style', v, first(p.given.get(v)), l.length ? `only ${some(l)} takes it, and nobody takes that` : `given, but no rule and no script takes it${late(v)}`);
    for (const [v, l] of p.taken) if (!near(p, (q) => q.given.has(v) || q.told.has(v) || q.pats.some((t) => t.startsWith('-') && fits(t, v, p))) && !foreignVar(v)) put('style', v, first(l.some((x) => !x[2]) ? l.filter((x) => !x[2]) : l), l.every((x) => x[2]) ? 'taken, but never given: what stands behind the comma always holds' : 'taken, but never given');
    for (const [n, w] of p.frames) if (!new RegExp(`(?<![\\w-])${esc(n.toLowerCase())}(?![\\w-])`).test(values) && !isNamed(p, n, 'words')) put('style', `@keyframes ${n}`, w, 'no rule and no script plays it');
    for (const [n, w] of p.faces) if (!values.includes(n.toLowerCase()) && !near(p, (q) => q.words.has(n))) put('style', `@font-face ${n}`, w, 'no rule and no script sets type in it');
    if (p.near.some((q) => q.css.length) && !near(p, (q) => q.utility) && !anyDep(p, UTILITY)) {
      const styled = new Set(p.near.flatMap((q) => q.css.filter((x) => x[0] === '.').map((x) => x[1])));
      for (const [n, l] of p.gives) if (!styled.has(n) && !isNamed(p, n, 'known') && !near(p, (q) => q.keys.has(n)) && !/^(js|no-js|notranslate|h-\w+|[pue]-\w+|dt-\w+|hljs.*|language-.*)$/.test(n) && !Object.keys(p.deps).some((d) => d.split(/[@\/-]/).some((x) => x.length > 3 && n.startsWith(x)))) {
        // A page that a script writes is only the print of it: the script is where the class goes.
        const w = first(l.filter(([f]) => PAGE.test(f) || shown.has(f) || /\.[jt]sx$/.test(f))), made = w && PAGE.test(w[0]) && first(l.filter(([f]) => !PAGE.test(f) && !shown.has(f) && (mods.has(f) || /\.(py|rb|php|sh)$/.test(f))));
        put('class', n, made || w, `no style and no script knows this class${made ? `; ${w[0]} has it from here` : ''}`);
      }
    }
    for (const x of once.values()) if (x.more) x.why += ` (${x.more} more of it)`;
  }

  // Pictures, type, sound and data; then what lies there twice.
  const sizes = new Map();
  for (const f of files) {
    if (ASSET.test(f) && files.some(judged) && !KNOWN_DATA.test(f) && !TEST.test(f) && !/(^|\/)docs\/evidence\//.test(f) && !from(f).length && !readWhole.some((d) => f.startsWith(`${d}/`)) && !/(^|\/)\.well-known\//.test(f)) {
      const m = matched(f);
      if (m && m !== 'yes') doubt(f, m);
      else if (!m) say('picture', f, 0, path.basename(f), (lost.has(f) ? `only ${some(lost.get(f))} names it, and nothing reaches that` : idles.has(f) ? `${some(idles.get(f))} imports it and does not use it` : noted.has(f) ? `only a note names it (${some(noted.get(f))})` : 'no page, style, script or data file names it') + besides(f));
    }
    if (CONFIG.test(f) || KNOWN_DATA.test(f) || TEST.test(f) || /licen[sc]e|\bofl\b|copying|notice|readme|__init__|\.gitkeep|nojekyll/i.test(path.basename(f))) continue;
    const n = fs.statSync(path.join(root, f)).size;
    if (n > 40) sizes.set(n, [...(sizes.get(n) || []), f]);
  }
  for (const l of sizes.values()) if (l.length > 1) {
    const same = new Map();
    for (const f of l) more(same, crypto.createHash('sha1').update(fs.readFileSync(path.join(root, f))).digest('hex'), f);
    for (const g of same.values()) if (g.length > 1) {
      // The one that stays is one that is in use.
      const listed = (f) => found.find((x) => x.path === f && /^(file|picture)$/.test(x.kind)), keep = g.find((f) => from(f).length && !listed(f)) || g.find((f) => !listed(f)) || g[0];
      for (const f of g) if (f !== keep) { const x = listed(f), sure = from(keep).length && !from(f).length; if (x) x.why += `; it has the same content as ${keep}`; else say('twice', f, 0, path.basename(f), sure ? `the same content as ${keep}, and that is the one in use` : `the same content as ${keep}; keep one and let all name it`); }
    }
  }

  // Packages.
  for (const p of parts.values()) {
    const f = path.join(p.dir, 'package.json'), all = p.dir ? [p, parts.get('')] : [...parts.values()], own = files.filter((x) => p.dir === '' || x.startsWith(`${p.dir}/`)), bare = all.map((q) => q.bare).join(' ');
    const pulled = (n) => all.some((q) => q.pulled.has(n)), meta = (n) => { for (const d of [p.dir, '']) { const m = json(path.join(root, d, 'node_modules', n, 'package.json')); if (m.name) return m; } return {}; };
    const peers = new Set(Object.keys(p.deps).flatMap((n) => Object.keys(meta(n).peerDependencies || {})));
    for (const n of Object.keys(p.deps)) {
      const last = n.split('/').pop(), m = meta(n), bins = [last, n, last.replace(/-cli$/, ''), { typescript: 'tsc', '@angular/cli': 'ng', '@playwright/test': 'playwright', 'npm-run-all': 'run-[ps]' }[n], ...(m.bin && typeof m.bin === 'object' ? Object.keys(m.bin) : [])].filter(Boolean);
      const typed = n.startsWith('@types/') && last.replace(/^(.+)__/, '@$1/'), scope = n.match(/^@([\w-]+)\//);
      if (pulled(n) || peers.has(n) || bins.some((b) => new RegExp(`(?<![\\w@-])${/\[/.test(b) ? b : esc(b)}(?![\\w-])`).test(bare))) continue;
      if (typed && (typed === 'node' ? own.some((x) => /\.[cm]?tsx?$/.test(x)) : pulled(typed) || p.deps[typed])) continue;
      if (/(^|[\/-])(plugin|config|preset|loader|adapter|transformer)(-|$)/.test(n) || /^(tslib|core-js|terser|lightningcss|postcss|autoprefixer|husky|jsdom|happy-dom|@babel\/(core|runtime))$/.test(n) || (scope && p.deps[scope[1]])) continue;
      if ((n === 'typescript' && own.some((x) => /\.[cm]?tsx?$/.test(x))) || (/^sass/.test(n) && own.some((x) => /\.scss$/.test(x))) || (n === 'less' && own.some((x) => /\.less$/.test(x))) || (/^react(-dom)?$/.test(n) && own.some((x) => /\.[jt]sx$/.test(x)))) continue;
      if (files.some((x) => x.split('/').some((d) => CONFIG.test(d) && d.includes(last.replace(/(css|js)$/, ''))))) continue;
      say('package', f, Math.max(0, text(f).indexOf(`"${n}"`)), n, `nobody imports it, and no command, config or type needs it${m.name ? '' : ' (not installed here, so whether another package asks for it was not seen)'}`);
    }
  }

  // Notes. A line that speaks of what is gone, or of what is to come, may name what is not there.
  const ignored = have.has('.gitignore') ? text('.gitignore').split('\n').map((l) => l.trim().replace(/^\/|\/$/g, '')).filter((l) => l && !/^[#!]/.test(l)) : [];
  const GONE = /\b(remov|delet|gone|no longer|moved?|renam|replac|used to|never|not|no|without|until|former|old|was|were|would|will|if|instead|creat|writes?|written|add|e\.g|example|weg|entfernt|gel[oö]scht|kein|nicht|elimin|borr|quit)/i;
  const RECORD = /(^|[\/_. -])(change-?log|history|decisions?|adr|log|journal|archive|audits?|research|reviews?|reports?|findings|minutes|post-?mortems?|retro)(?=[\/_. -])|20\d\d-\d\d-\d\d/i;
  for (const f of files) {
    const told = new Set();
    if (!/\.md$/.test(f) || RECORD.test(f)) continue;
    // A record of one day names what stood there that day; a note on another repository names what stands there.
    const head = text(f).slice(0, 1500);
    if (/^#.*\b20\d\d-\d\d-\d\d|\bdate\b[^\n]*\b20\d\d-\d\d-\d\d/im.test(head) || /\bpaths?\b[^.\n]{0,60}\brelative to (that|another|the other|its|their)\b/i.test(head)) continue;
    const t = text(f).replace(/^(```|~~~)[\s\S]*?^\1/gm, blank);
    for (const m of t.matchAll(/`([^`\s]+)`/g)) {
      const n = m[1].replace(/(:\d+(-\d+)?|#.*)$/, ''), clean = n.replace(/^\.\//, '').replace(/\/$/, ''), first = clean.split('/')[0];
      if (!/^[\w.@\/-]+$/.test(n) || !/\w/.test(n) || /^[@\/]|\.\.\.|^-/.test(n) || SKIP.test(first) || clean.split('/').some((x) => SKIP.test(x))) continue;
      // Clearly of this project: its folder is there; or a bare script, style or page in a note that lies among such files.
      const near = [dirOf(f), ''].some((d) => dirs.has(path.dirname(path.join(d, clean)).replace(/^\.$/, '')));
      if (clean.includes('/') ? !near || !(NAMED.test(clean) || n.endsWith('/')) : !(judged(clean) && /^[a-z]/.test(clean) && files.some((x) => dirOf(x) === dirOf(f) && path.extname(x) === path.extname(clean)) && !/^(index|main|app|next|node|vue|three|d3)\.\w+$/.test(clean))) continue;
      let ok = files.some((x) => `/${x}`.endsWith(`/${clean}`) || `/${x}`.includes(`/${clean}/`) || `/${x}`.replace(/\.\w+$/, '').endsWith(`/${clean}`));
      for (let d = dirOf(f); !ok; d = dirOf(d)) { ok = fs.existsSync(path.join(root, d, clean)); if (!d) break; }
      if (ok || [...texts].some(([x, s]) => !/\.md$/.test(x) && s.includes(path.basename(clean))) || ignored.some((g) => clean === g || clean.startsWith(`${g}/`) || (g.startsWith('*') && clean.endsWith(g.slice(1))) || `/${clean}/`.includes(`/${g}/`))) continue;
      const a = t.lastIndexOf('\n', m.index) + 1, line = t.slice(a, (t.indexOf('\n', m.index) + 1 || t.length + 1) - 1);
      if (!GONE.test(line.replace(/`[^`]*`/g, '')) && !told.has(clean)) told.add(clean) && say('note', f, m.index, n, 'the note names it, and it is not there');
    }
  }
  return { root, found, built, unsure, text };
}

// Takes the word export from the names nobody outside takes. What only a test takes, defaults and passed-on names are left as they are.
function mend(root, found) {
  const by = new Map(), done = new Set();
  for (const x of found) if (x.fix) by.set(x.path, [...(by.get(x.path) || []), x]);
  for (const [f, list] of by) {
    const p = path.join(root, f), src = read(p), cuts = new Map(), names = new Set(list.map((x) => x.name)), gives = modules(scan(src, !/\.[cm]?ts$/.test(f))).gives, kept = new Set();
    for (const [n, spots] of gives) if (!names.has(n)) for (const s of spots) if (s.word !== undefined) kept.add(s.word);
    for (const x of list) {
      if (x.fix.some((s) => kept.has(s.word))) continue;
      for (const s of x.fix) if (s.item) { const [a, n] = s.item, comma = src[a + n] === ','; cuts.set(a, [a, a + n + (comma ? 1 : 0)]); } else cuts.set(s.word, [s.word, s.word + src.slice(s.word).match(/^export\s+/)[0].length]);
      done.add(x);
    }
    let t = src;
    for (const [a, b] of [...cuts.values()].sort((x, y) => y[0] - x[0])) t = t.slice(0, a) + t.slice(b);
    if (t !== src) t = t.replace(/^export\s*(type\s*)?\{\s*\}\s*;?[ \t]*\n?/gm, '');
    if (/\.[cm]?tsx?$/.test(f) && !/^\s*(import|export)\b/m.test(scan(t, /x$/.test(f)).code)) t += `${t.endsWith('\n') ? '' : '\n'}export {};\n`;
    if (t !== src) fs.writeFileSync(p, t);
  }
  return done;
}

function options(argv) {
  const o = { folders: [], fix: false, json: false };
  for (const a of argv) if (a === '--fix') o.fix = true; else if (a === '--json') o.json = true; else if (a.startsWith('-')) throw new Error(`unknown option ${a} (have --fix, --json)`); else o.folders.push(a);
  if (!o.folders.length) throw new Error('which project? node leftovers.js <folder> [more folders] [--fix] [--json]');
  for (const f of o.folders) if (!fs.existsSync(f) || !fs.statSync(f).isDirectory()) throw new Error(`${f} is not a folder`);
  return o;
}

// The repository or workspace a folder belongs to: what stands beside it may use what is in it.
function home(folder) { let top = folder; for (let d = folder; ; d = path.dirname(d)) { if (fs.existsSync(path.join(d, 'pnpm-workspace.yaml')) || json(path.join(d, 'package.json')).workspaces) return d; if (fs.existsSync(path.join(d, '.git'))) return d; if (d === path.dirname(d)) return top; } }

function leftovers(folders, fix) {
  const roots = new Map(), found = [], unsure = [], built = [];
  let fixed = 0, whole = 0, tried = 0;
  for (const given of folders) {
    const folder = fs.realpathSync(given), root = home(folder), sub = path.relative(root, folder), inside = (f) => !sub || f === sub || f.startsWith(`${sub}/`), cut = (f) => (sub ? path.relative(sub, f) : f), front = folders.length > 1 ? `${given.replace(/\/$/, '')}/` : '';
    if (!roots.has(root)) roots.set(root, judge(root));
    const r = roots.get(root), file = path.join(folder, ALLOW), raw = read(file);
    let allow = {};
    if (raw) { try { allow = JSON.parse(raw); } catch (e) { throw new Error(`${file} cannot be read: ${e.message}`); } }
    const needed = new Set(), plain = (n) => n.replace(/^[.#]/, '');
    let list = r.found.filter((x) => inside(x.path)).map((x) => ({ ...x, path: cut(x.path) })).filter((x) => {
      const k = Object.keys(allow).filter((q) => { const i = q.indexOf('#'), p = i < 0 ? q : q.slice(0, i), n = i < 0 ? '' : q.slice(i + 1); return p === x.path && (n ? n === x.name || plain(n) === plain(x.name) : /^(file|picture|twice)$/.test(x.kind)); });
      for (const q of k) needed.add(q);
      return !k.some((q) => typeof allow[q] === 'string' && allow[q].trim());
    });
    tried += list.filter((x) => x.tried).length; list = list.filter((x) => !x.tried);
    if (fix) { const done = mend(folder, list); fixed += done.size; list = list.filter((x) => !done.has(x)); }
    whole += list.filter((x) => x.whole).length;
    for (const [k, why] of Object.entries(allow)) {
      const line = raw.slice(0, Math.max(0, raw.indexOf(JSON.stringify(k)))).split('\n').length;
      if (typeof why !== 'string' || !why.trim()) list.push({ kind: 'allow', path: ALLOW, line, name: k, why: 'an allowance without a reason does not count' });
      else if (!needed.has(k)) list.push({ kind: 'allow', path: ALLOW, line, name: k, why: 'nothing needs this allowance any more' });
    }
    for (const { fix: f, more, whole: w, tried: y, ...x } of list) found.push({ ...x, path: front + x.path });
    for (const [d, l] of r.unsure) if (inside(d)) unsure.push({ folder: front + (cut(d) || '.'), files: l.names.length, by: l.by, names: l.names });
    for (const d of r.built) if (inside(d)) built.push(front + (cut(d) || '.'));
  }
  found.sort((a, b) => KINDS.indexOf(a.kind) - KINDS.indexOf(b.kind) || (a.path < b.path ? -1 : a.path > b.path ? 1 : a.line - b.line));
  return { found, unsure, built, fixed, whole, tried };
}

module.exports = { leftovers };

if (require.main === module) {
  try {
    const o = options(process.argv.slice(2)), r = leftovers(o.folders, o.fix), count = KINDS.map((k) => [k, r.found.filter((x) => x.kind === k).length]).filter(([, n]) => n);
    if (o.json) console.log(JSON.stringify({ ...r, count: Object.fromEntries(count) }, null, 1));
    else {
      for (const x of r.found.slice(0, 40)) console.log(`${x.kind}  ${x.path}:${x.line}  ${x.name}: ${x.why}`);
      const rest = new Map();
      for (const x of r.found.slice(40)) { const k = `${x.kind}  ${path.dirname(x.path)}`; rest.set(k, (rest.get(k) || 0) + 1); }
      for (const [k, n] of rest) console.log(`and ${k}: ${n} more (--json names all)`);
      for (const x of r.unsure) console.log(`(cannot judge ${x.folder}: ${x.files} ${x.files > 1 ? 'files' : 'file'}, ${x.by} ${x.files > 1 ? 'may mean them' : 'may mean it'}: ${some(x.names, 3)})`);
      for (const d of r.built) console.log(`(not judged, a build put it there: ${d})`);
      if (r.tried) console.log(`(${r.tried} ${r.tried === 1 ? 'name is' : 'names are'} exported for a test alone; their own files use them, so they stay)`);
      if (o.fix) console.log(`(the word export was taken from ${r.fixed} ${r.fixed === 1 ? 'name' : 'names'}${r.whole ? `; ${r.whole} that nobody uses in their own file either stay on the list, to be taken away whole` : ''})`);
      if (r.found.length) console.log('(take these away and run it again: what only they used shows up then)');
      console.log(r.found.length ? `${r.found.length} left over: ${count.map(([k, n]) => `${n} ${k}`).join(', ')}.` : 'Nothing left over.');
    }
    process.exitCode = r.found.length ? 1 : 0;
  } catch (e) { console.error(`leftovers.js: ${e && e.message ? e.message : e}`); if (process.env.LEFTOVERS_TRACE) console.error(e.stack); process.exitCode = 2; }
}
