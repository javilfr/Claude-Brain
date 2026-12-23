"""kits/look/leftovers.js says what nothing in a web project uses any more. People delete by its list, so nearly every test here has a
twin that must stay silent: the same thing, named in one of the ways a name can hide. All projects are invented."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "kits" / "look" / "leftovers.js"
PAGE = '<!doctype html><html><head><link rel="stylesheet" href="style.css"></head><body><main id="app" class="sheet"></main><script type="module" src="app.js"></script></body></html>'
BASE = {"index.html": PAGE, "style.css": ".sheet{margin:0}", "app.js": "document.title = 'Harbour';"}
PICTURE = "a picture of forty bytes or more, or it is too small to be counted twice "


@unittest.skipUnless(shutil.which("node"), "node is needed")
class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)

    def write(self, files, base=True):
        for name, text in {**(BASE if base else {}), **files}.items():
            path = self.dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text if isinstance(text, str) else json.dumps(text))

    def call(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        return subprocess.run(["node", str(TOOL), *map(str, args)], capture_output=True, text=True, timeout=30, env=env)

    def left(self, files=None, base=True, at=""):
        """The findings as a set of (kind, path, name)."""
        self.write(files or {}, base)
        r = self.call(self.dir / at, "--json")
        self.assertIn(r.returncode, (0, 1), r.stderr)
        self.said = json.loads(r.stdout)
        self.assertEqual(r.returncode, 1 if self.said["found"] else 0)
        return {(x["kind"], x["path"], x["name"]) for x in self.said["found"]}

    def why(self, name):
        return next(x["why"] for x in self.said["found"] if x["name"] == name)


class Files(Case):
    def test_a_script_a_style_and_a_page_nobody_reaches(self):
        self.assertEqual(self.left({"old.js": "import './older.js';", "older.js": "1;", "old.css": "main{margin:0}", "draft.html": "<p>Draft</p>"}),
                         {("file", "old.js", "old.js"), ("file", "older.js", "older.js"), ("file", "old.css", "old.css"), ("file", "draft.html", "draft.html")})
        self.assertIn("only old.js takes it", self.why("older.js"))

    def test_everything_somebody_opens_runs_or_loads_is_reached(self):
        self.assertEqual(self.left({
            "app.js": "import './a.js'; const v = 'north'; import(`./views/${v}.js`); new Worker(new URL('./count.js', import.meta.url)); navigator.serviceWorker.register('sw.js'); import('./late.js'); fetch('shown.html');",
            "a.js": "import 'https://example.org/x.js';", "views/north.js": "1;", "count.js": "1;", "sw.js": "1;", "late.js": "require('./older');", "older.js": "1;", "shown.html": "<p>Shown</p>",
            "style.css": "@import './print.css'; .sheet{margin:0}", "print.css": "main{margin:0}", "tool.config.js": "require('./tools/part.js');", "tools/part.js": "1;",
            "package.json": {"private": True, "scripts": {"build": "node tools/build.mjs --out x"}}, "tools/build.mjs": "1;", "tools/hand.mjs": "// Cuts the pictures: node tools/hand.mjs <folder>\n1;",
            "README.md": "Then `node tools/told.mjs` once.", "tools/told.mjs": "1;", "tests/a.test.js": "import '../only.js';", "only.js": "1;", ".github/workflows/ci.yml": "run: node ci/check.mjs", "ci/check.mjs": "1;"}), set())

    def test_folders_it_never_enters(self):
        junk = {f"{d}/junk.js": "export const junk = 1;" for d in ("node_modules/x", ".git/x", "dist", "build", "coverage", ".brain", "sub/node_modules/y")}
        built = {"public/book/index.html": '<script src="assets/index-B7xq2Lk9.js"></script>', "public/book/assets/index-B7xq2Lk9.js": "1;", "public/book/assets/lazy-C81kPq0z.js": "1;", "vendor.min.js": "var a=1;"}
        self.assertEqual(self.left({**junk, **built, "package-lock.json": "{}"}), set())
        self.assertEqual(self.said["built"], ["public/book"])


class Exports(Case):
    def test_a_name_nobody_takes_and_one_only_a_test_takes(self):
        self.assertEqual(self.left({"app.js": "import { used } from './a.js'; used();", "a.js": "export const used = () => near(), spare = 1;\nexport function near() {}\nexport const tried = 2;\nexport default 3;",
                                    "tests/a.test.js": "import { tried } from '../a.js'; same(tried, 2);", "tests/0.test.js": "import { used } from '../a.js'; used();"}),
                         {("export", "a.js", "spare"), ("export", "a.js", "near"), ("export", "a.js", "tried"), ("export", "a.js", "default")})
        self.assertIn("only a test takes it (tests/a.test.js)", self.why("tried"))
        self.assertIn("nobody outside its file takes it", self.why("near"))
        self.assertEqual(self.said["tried"], 0)

    def test_a_name_exported_for_a_test_alone_stays_when_its_own_file_uses_it(self):
        files = {"app.js": "import { used } from './a.js'; used();", "a.js": "export const used = () => near(2);\nexport function near(n) { return n; }", "tests/a.test.js": "import { near } from '../a.js'; same(near(2), 2);"}
        self.assertEqual(self.left(files), set())
        self.assertEqual(self.said["tried"], 1)
        said = self.call(self.dir)
        self.assertEqual(said.returncode, 0)
        self.assertIn("1 name is exported for a test alone", said.stdout)
        self.assertEqual((self.dir / "a.js").read_text(), files["a.js"])
        self.call(self.dir, "--fix")
        self.assertEqual((self.dir / "a.js").read_text(), files["a.js"])

    def test_every_way_to_take_a_name(self):
        many = "export const {0}1 = 1, {0}2: Map<string, number> = new Map(), {0}3 = [1, 2];"
        self.assertEqual(self.left({
            "index.html": PAGE.replace("app.js", "main.tsx"), "app.js": "", "config/app.config.js": "import '../app.js';",
            "main.tsx": "import * as all from './all'; import def, { type Kind, one as uno } from './def'; import { far, Deep } from './door'; const { x1 } = await import('./dyn'); import('./then').then(({ y1 }) => y1);\n"
                        "import whole from './common.cjs'; const word = <p title=\"it's\">Don't {all.g1} {whole.size}</p>; type Q = import('./typed').Asked; export { word as default }; import * as handed from './handed'; send(handed); import { h1 } from '@/short'; send(uno, far, Deep, h1, def as Kind);",
            "all.ts": many.format("g"), "def.ts": "export default 1; export type Kind = 'a'; export const one = 1; export interface Spare {}", "door.ts": "export * from './deep'; export { far } from './far'; export { back } from './far';",
            "deep.ts": "export class Deep {} export enum Shallow { A }", "far.ts": "export const far = 1; export const back = 2;", "dyn.ts": "export const x1 = 1; export const x2 = 1;", "then.ts": "export const y1 = 1; export const y2 = 1;",
            "common.cjs": "module.exports = { size: 1, weight: 2 }; exports.colour = 3;", "typed.ts": "export type Asked = 1; export type Unasked = 1;", "handed.ts": many.format("k"), "src/short.ts": many.format("h"),
            "tsconfig.json": '{ // short names\n "compilerOptions": { "paths": { "@/*": ["./src/*"] }, } }'}),
            {("export", "main.tsx", "default")} | {("export", f, n) for f, l in {"all.ts": ["g2", "g3"], "def.ts": ["Spare"], "door.ts": ["back"], "deep.ts": ["Shallow"], "dyn.ts": ["x2"], "then.ts": ["y2"],
             "common.cjs": ["weight", "colour"], "typed.ts": ["Unasked"], "src/short.ts": ["h2", "h3"]}.items() for n in l})

    def test_words_that_only_look_like_code(self):
        self.assertEqual(self.left({"app.js": "import { a } from './a.js'; a();", "a.js": "// export const no1 = 1;\nconst t = `export const no2 = ${'export const no3'}`, r = /export const no4 = '/;\nexport const a = () => t + r; /* export function no5() {} */"}), set())
        self.assertEqual(self.left({"app.js": "// import { a } from './a.js';\nimport './a.js'; const s = \"import { a } from './a.js'\";"}), {("export", "a.js", "a")})

    def test_globs_aliases_of_the_bundler_and_a_file_read_as_text(self):
        self.assertEqual(self.left({
            "app.js": "const all = import.meta.glob('./parts/*.js', { eager: true }); import { near } from '~lib/near.js'; near(all);", "parts/a.js": "export const title = 'A';", "lib/near.js": "export const near = 1;",
            "vite.config.js": "import { fileURLToPath } from 'node:url'; export default { resolve: { alias: { '~lib': fileURLToPath(new URL('./lib', import.meta.url)) } } };",
            "tests/run.js": "const t = require('fs').readFileSync('plain.js', 'utf8'); eval(t.replace('export', '')); reckon();", "plain.js": "export function reckon() {}"}), set())

    def test_short_names_in_a_list_in_a_page_and_names_taken_apart(self):
        self.assertEqual(self.left({
            "index.html": PAGE.replace("<body>", '<body><script type="importmap">{"imports": {"kit/": "./js/kit/", "one": "./js/one.js"}}</script><script type="module">import { oak } from "kit/oak.js"; import * as o from "one"; oak(o.first);</script>'),
            "js/kit/oak.js": "export const { oak, old: [elm], ...rest } = trees;", "js/one.js": "export const first = 1, second = 2;", "app.js": "import { hook } from '@ui/hooks'; hook();", "src/ui/hooks.js": "export function hook() {}",
            "vite.config.js": "export default { resolve: { alias: [{ find: '@ui', replacement: '/src/ui' }, { find: /^x$/, replacement: 'y' }] } };"}),
            {("export", "js/kit/oak.js", "elm"), ("export", "js/kit/oak.js", "rest"), ("export", "js/one.js", "second")})

    def test_a_workspace(self):
        files = {"pnpm-workspace.yaml": "packages: ['apps/*', 'packages/*']", "package.json": {"private": True}, "apps/one/package.json": {"name": "one", "private": True, "dependencies": {"@inv/kit": "workspace:*"}},
                 "apps/one/index.html": '<link rel="stylesheet" href="./one.css"><p class="same">x</p><script type="module" src="/main.ts"></script>', "apps/one/main.ts": "import { shared } from '@inv/kit'; import leaf from '@inv/kit/oak'; shared(leaf);",
                 "apps/one/one.css": ".same{margin:0}", "apps/two/package.json": {"name": "two", "private": True}, "apps/two/index.html": '<link rel="stylesheet" href="two.css"><p>x</p>', "apps/two/two.css": ".same{margin:0;color:red}",
                 "packages/kit/package.json": {"name": "@inv/kit", "private": True, "exports": {".": "./src/index.ts", "./*": "./src/leaves/*.ts"}}, "packages/kit/src/index.ts": "export const shared = 1; export const alone = 2;",
                 "packages/kit/src/leaves/oak.ts": "export default 1;"}
        both = {("export", "packages/kit/src/index.ts", "alone"), ("style", "apps/two/two.css", ".same")}
        self.assertEqual(self.left(files, base=False), both)
        self.assertEqual(self.left(at="packages/kit"), {("export", "src/index.ts", "alone")})  # who takes `shared` stands outside the folder

    def test_what_a_published_package_offers(self):
        self.assertEqual(self.left({"package.json": {"name": "inv", "main": "lib.js"}, "lib.js": "export const forAll = 1; export * from './more.js';", "more.js": "export const also = 1;"}), set())


class Styles(Case):
    def test_what_no_page_and_no_script_names(self):
        self.assertEqual(self.left({"style.css": ".sheet{color:var(--ink);gap:var(--gone)}.old:hover,#lost{margin:.5em}:root{--ink:#abc;--spare:1px}@keyframes drift{50.5%{opacity:0}}@font-face{font-family:'Inv Sans';src:url(a.woff2)}", "a.woff2": "x",
                                    "index.html": PAGE.replace("</head>", "<style>.inner{margin:0}</style></head>")}),
                         {("style", "style.css", n) for n in (".old", "#lost", "--gone", "--spare", "@keyframes drift", "@font-face Inv Sans")} | {("style", "index.html", ".inner")})
        self.assertEqual(self.why("--gone"), "taken, but never given")

    def test_every_way_to_name_a_style(self):
        self.assertEqual(self.left({
            "style.css": ".sheet{animation:drift 1s;font:12px 'Inv Sans';top:var(--x);left:var(--tone-red)}.is-open,.by-land,.tab,.tab--last,.row.wide,.new,.kind-sea,.lead,.b1,.keyed,#knob,.sm\\:flex{margin:0}@keyframes drift{to{opacity:0}}"
                         "@font-face{font-family:\"Inv Sans\";src:url('a.woff2')}:root{--read:1px;--theme-dark:1}[class*='grid-']{margin:0}.grid-9{margin:0}",
            "a.woff2": "x", "data.json": {"kind": "sea", "place": ["lead"]},
            "app.js": "import d from './data.json'; const el = document.body, by = 'land', last = true, state = { keyed: 1 };\nel.classList.toggle('is-open'); el.className = `by-${by} tab${last ? ' tab--last' : ''}`; el.innerHTML = '<p class=\"kind-' + d.kind + '\"></p>';\n"
                      "const chip = (n) => `<i ${n ? 'class=\"new\"' : ''} class=\"b${n}\">`; document.querySelector('.row.wide'); knob.onclick = chip; el.style.setProperty('--x', 1); el.style.cssText = `--tone-${by}: 1`; getComputedStyle(el).getPropertyValue('--read');\n"
                      "el.innerHTML = '<b class=\"sm:flex\">'; matchMedia(`--theme-${by}`);"}), set())

    def test_prose_does_not_keep_a_style_alive(self):
        self.assertEqual(self.left({"style.css": ".sheet,.show,.nothing{margin:0}", "app.js": "alert('There is nothing to show here.');"}), {("style", "style.css", ".show"), ("style", "style.css", ".nothing")})

    def test_a_class_in_the_markup_nobody_knows(self):
        page = PAGE.replace("</main>", '<p class="ghost hook">x</p></main>')
        self.assertEqual(self.left({"index.html": page, "app.js": "document.querySelector('.hook');"}), {("class", "index.html", "ghost")})
        self.assertEqual(self.left({"package.json": {"private": True, "devDependencies": {"tailwindcss": "1"}}, "tailwind.config.js": "module.exports = {};"}), set())

    def test_no_style_sheet_no_word_about_classes(self):
        self.assertEqual(self.left({"index.html": '<p class="ghost">x</p>'}, base=False), set())


class Things(Case):
    def test_a_picture_nobody_names(self):
        self.assertEqual(self.left({"img/old.webp": "x", "data/old.json": "[]"}), {("picture", "img/old.webp", "old.webp"), ("picture", "data/old.json", "old.json")})

    def test_every_way_to_name_a_picture(self):
        self.assertEqual(self.left({
            "index.html": PAGE.replace("</main>", '<img src="img/a.webp?v=2" srcset="img/a-2.webp 2x"><img src="img/a%20b.png" style="background:url(img/c.png)"></main>').replace("</head>", '<link rel="icon" href="/i.svg"></head>'),
            "app.js": "const id = 'x', dir = 'deep'; const src = `cards/${id}.svg`; const s2 = 'tones/' + id + '-' + (1 ? 'lo' : 'hi') + '.ogg'; fetch('data/list.json'); const f = `${dir}/${id}.pbf`; new URL('./near.glb', import.meta.url);",
            "data/list.json": [{"file": "img/d.jpg"}, {"name": "e.jpg"}], "make.py": "for p in (ROOT / 'raw').glob('*.tsv'): pass", "README.md": "![The opening](img/f.png)",
            **{f: f for f in ("img/a.webp", "img/a-2.webp", "img/a b.png", "img/c.png", "i.svg", "cards/x1.svg", "tones/x-lo.ogg", "deep/x.pbf", "near.glb", "img/d.jpg", "img/e.jpg", "img/f.png", "raw/one.tsv", "favicon.ico")}}), set())

    def test_what_it_cannot_judge_it_says_once_for_the_folder(self):
        self.assertEqual(self.left({"app.js": "show((a, b) => `${a}/${b}.webp`);", "img/qa.webp": "1", "img/qb.webp": "2"}), set())
        self.assertEqual(self.said["unsure"], [{"folder": "img", "files": 2, "by": "app.js", "names": ["qa.webp", "qb.webp"]}])
        self.assertIn("(cannot judge img: 2 files, app.js may mean them: qa.webp, qb.webp)", self.call(self.dir).stdout)

    def test_the_same_content_twice(self):
        page = PAGE.replace("</main>", '<img src="a.png"><img src="b.png"><img src="c.png"></main>')
        self.assertEqual(self.left({"index.html": page, "a.png": PICTURE, "b.png": PICTURE, "c.png": PICTURE.upper()}), {("twice", "b.png", "b.png")})
        self.assertEqual(self.left({"b.png": PICTURE.title(), "x/LICENSE": PICTURE, "y/LICENSE": PICTURE}, base=False), set())

    def test_a_package_nobody_needs(self):
        deps = {n: "1" for n in ("taken", "@inv/scoped", "runner", "@types/taken", "typescript", "in-style", "in-config", "eslint-plugin-inv", "unused-one")}
        self.assertEqual(self.left({"package.json": {"private": True, "scripts": {"go": "runner --fast"}, "dependencies": deps}, "app.js": "import 'taken/part'; import('@inv/scoped/deep');", "a.ts": "1;", "tests/a.ts": "import '../a';",
                                    "style.css": "@import 'in-style/base.css'; .sheet{margin:0}", ".toolrc.json": {"extends": ["in-config"]}}), {("package", "package.json", "unused-one")})

    def test_a_note_that_names_what_is_not_there(self):
        note = "See `src/gone.js` and `src/here.js`.\nThe folder `src/` and `img/none/`, `Node.js`, `text/html`, `npm test`, `a/b`, `/api/list`, `src/*.js`.\nWe removed `src/older.js`.\n"
        self.assertEqual(self.left({"README.md": note, "app.js": "import './src/here.js';", "src/here.js": "1;"}), {("note", "README.md", "src/gone.js")})
        self.assertEqual(self.said["found"][0]["line"], 1)


class Doubts(Case):
    """What two readers found wrong on real projects, in small."""

    def test_a_name_behind_three_dots_is_used(self):
        self.left({"app.js": "import * as all from './b.js'; import './a.js'; send({ ...all }, ...require('./c.cjs').list);", "b.js": "export const one = 1;", "c.cjs": "module.exports = { list: [1] };",
                   "a.js": "export const reds = [1], blues = 2, greens = 3;\nconst all = [...reds, blues, all.greens];"})
        self.assertEqual({x["name"]: "nobody in it does" in x["why"] for x in self.said["found"]}, {"reds": False, "blues": False, "greens": True})

    def test_a_module_loaded_by_a_path_of_its_own_making(self):
        loader = "const from = (file) => vite.ssrLoadModule(`/src/${file}.js`);\nconst { berths } = await from('plan/quay'); draw(berths);"
        files = {"app.js": "import './src/plan/quay.js';", "src/plan/quay.js": "export const berths = 3, cranes = 2;", "package.json": {"private": True, "scripts": {"plan": "node tools/plan.mjs"}}}
        self.assertEqual(self.left({**files, "tools/plan.mjs": loader}), {("export", "src/plan/quay.js", "cranes")})
        self.assertEqual(self.left({"tools/plan.mjs": "const { berths } = await ask('plan/quay'); draw(berths);"}, False), {("export", "src/plan/quay.js", n) for n in ("berths", "cranes")})

    def test_a_note_on_another_repository_and_a_record_of_one_day(self):
        names, src = "It stands in `src/gone.js`.\n", {"app.js": "import './src/here.js';", "src/here.js": "1;"}
        self.assertEqual(self.left({**src, "docs/other.md": "# The old boat\nAll paths are relative to that repo.\n" + names, "docs/BOAT_AUDIT.md": names, "docs/research/ropes.md": names,
                                    "docs/looks.md": "# Looks, 2020-03-04\n" + names, "docs/walk-2020-03-04.md": names}), set())
        self.assertEqual(self.left({"docs/ours.md": "# The boat\nAll paths are relative to the root of this repo.\n" + names}, False), {("note", "docs/ours.md", "src/gone.js")})

    def test_a_class_in_a_page_that_a_script_writes_is_named_in_the_script(self):
        page = PAGE.replace("</main>", '<p class="ghost">x</p></main>')
        self.assertEqual(self.left({"index.html": page, "make.py": "NAME = f'{one_long_name}' + \\\n  who + \\\n  '.'\nPAGE = '<p class=\"ghost\">x</p>'\n"}), {("class", "make.py", "ghost")})
        self.assertEqual(self.said["found"][0]["line"], 4)
        self.assertIn("index.html has it from here", self.why("ghost"))

    def test_the_list_of_a_service_worker_uses_nothing(self):
        worker = "const FILES = [...['app', 'sky'].map((f) => `js/${f}.js`), 'img/old.webp', 'style.css'];\nself.addEventListener('install', (e) => { self.skipWaiting(); });\nself.addEventListener('fetch', (e) => e.respondWith(caches.match('img/no-net.webp')));"
        self.assertEqual(self.left({"index.html": PAGE.replace("app.js", "js/app.js"), "js/app.js": "navigator.serviceWorker.register('sw.js');", "app.js": "", "config/app.config.js": "import '../app.js';",
                                    "sw.js": worker, "js/sky.js": "1;", "img/old.webp": "1", "img/no-net.webp": "2"}), {("file", "js/sky.js", "sky.js"), ("picture", "img/old.webp", "old.webp")})
        self.assertIn("take it off the list in sw.js too", self.why("sky.js"))

    def test_two_dead_files_that_take_each_other(self):
        pair = {"src/wind.js": "import { gust } from './gust.js'; export const wind = () => gust();", "src/gust.js": "import { wind } from './wind.js'; export const gust = () => wind();"}
        self.assertEqual(self.left({**pair, "sw.js": "const FILES = ['src/wind.js', 'src/gust.js']; self.clients.claim();"}), {("file", "src/wind.js", "wind.js"), ("file", "src/gust.js", "gust.js")})
        # One of the two may be meant by a name made of pieces: then neither is on the list, or it would tear them apart.
        self.assertEqual(self.left({"app.js": "load(`src/${pick()}.js`, 'wind');"}, False), set())
        self.assertEqual(self.left({"app.js": "load(`src/w${pick()}.js`);"}, False), set())
        self.assertEqual(sorted(self.said["unsure"][0]["names"]), ["gust.js", "wind.js"])

    def test_a_name_with_holes_in_a_test_means_what_the_test_says(self):
        test = "const read = (f) => readFileSync(`../data/${f}`); read('ports.json');"
        self.assertEqual(self.left({"tests/a.test.js": test, "data/ports.json": "[1]", "data/tides.json": "[2]"}), {("picture", "data/tides.json", "tides.json")})
        self.assertEqual(self.left({"test.mjs": "read(`img/${b}-only.webp`);", "tests/a.test.js": "", "data/ports.json": "[1]", "data/tides.json": "[2]", "img/wren-only.webp": "3"}, False),
                         {("picture", f, f.split("/")[1]) for f in ("data/ports.json", "data/tides.json", "img/wren-only.webp")})

    def test_a_picture_whose_word_nobody_knows_is_in_doubt_and_said_by_name(self):
        self.assertEqual(self.left({"app.js": "import birds from './birds.json'; show(birds.map((b) => `img/${b.slug}-only.webp`));", "birds.json": [{"slug": "wren"}], "img/wren-only.webp": "1", "img/robin-only.webp": "2"}), set())
        self.assertEqual(self.said["unsure"], [{"folder": "img", "files": 1, "by": "app.js", "names": ["robin-only.webp"]}])

    def test_an_ending_is_not_a_name(self):
        tool = "const find = (at) => [`${at}.js`, `${at}.jsx`].find(existsSync); find(join('src', process.argv[2]));"
        self.assertEqual(self.left({"tools/find.config.mjs": tool, "app.js": "import './src/here.js';", "src/here.js": "1;", "src/Ribbon.jsx": "export const Ribbon = () => <p className=\"ribbon\" />;"}), {("file", "src/Ribbon.jsx", "Ribbon.jsx")})

    def test_what_only_a_dead_file_uses_goes_with_it(self):
        files = {"src/Ribbon.jsx": "import end from '../img/end.webp'; import { wide } from './size.js'; export const Ribbon = () => <img className=\"ribbon\" src={end} style={{ width: wide, top: 'var(--rib)' }} />;",
                 "src/size.js": "export const wide = 1, high = 2;", "img/end.webp": "1", "style.css": ".sheet{margin:0}.ribbon{margin:0}:root{--rib:1px}"}
        self.assertEqual(self.left({**files, "app.js": "import { high } from './src/size.js'; import { Ribbon } from './src/Ribbon.jsx'; send(high, Ribbon);"}), set())
        self.assertEqual(self.left({"app.js": "import { high } from './src/size.js'; send(high);"}, False), {("file", "src/Ribbon.jsx", "Ribbon.jsx"), ("export", "src/size.js", "wide"), ("picture", "img/end.webp", "end.webp"),
                                                                                                   ("style", "style.css", ".ribbon"), ("style", "style.css", "--rib")})
        for name in ("wide", "end.webp", ".ribbon", "--rib"):
            self.assertIn("only src/Ribbon.jsx", self.why(name))
        self.call(self.dir, "--fix")
        self.assertIn("export const wide", (self.dir / "src/size.js").read_text())  # the dead file still imports it

    def test_a_name_passed_on_that_nobody_takes_there(self):
        files = {"app.js": "import { hull } from './boat/index.js'; import { FRAME } from './boat/art.js'; hull(FRAME);", "boat/index.js": "export { FRAME } from './art.js';\nexport const hull = () => 1;", "boat/art.js": "export const FRAME = 1;",
                 "package.json": {"private": True, "scripts": {"cut": "node tools/cut.mjs"}}}
        self.assertEqual(self.left({**files, "tools/cut.mjs": "const text = readFileSync('boat/index.js', 'utf8'); run(text);"}), {("export", "boat/index.js", "FRAME")})
        self.assertEqual(self.left({"tools/cut.mjs": "const text = readFileSync('boat/index.js', 'utf8'); run(text); send(FRAME);"}, False), set())

    def test_a_data_file_only_a_note_speaks_of(self):
        self.assertEqual(self.left({"README.md": "- The order comes from `first.json`.\n- [All ports](data/ports.json)\n- Then `node tools/a.mjs data/raw.csv`.\n", "tools/a.mjs": "1;", "data/first.json": "[1]", "data/ports.json": "[2]", "data/raw.csv": "3"}),
                         {("picture", "data/first.json", "first.json")})
        self.assertIn("only a note names it (README.md)", self.why("first.json"))
        self.assertEqual(self.left({"README.md": "", "content/wren.md": "---\ncover: first.json\n---\n", "data/ports.json": "", "data/raw.csv": "", "app.js": "send('data/ports.json', 'data/raw.csv', 'tools/a.mjs');"}, False), set())

    def test_an_import_line_nobody_uses_takes_nothing(self):
        app = "import { soft, hard } from './a.js'; import { useWhole } from './whole.js'; import { side } from './side.js'; import * as kit from './kit.js'; hard(kit.one);"
        self.assertEqual(self.left({"app.js": app, "a.js": "export const soft = 1, hard = 2;", "whole.js": "export function useWhole() {}", "side.js": "export const side = 1;\ncustomElements.define('inv-side', Side);", "kit.js": "export const one = 1;"}),
                         {("export", "a.js", "soft"), ("file", "whole.js", "whole.js"), ("export", "side.js", "side")})
        for name in ("soft", "whole.js", "side"):
            self.assertIn("app.js imports it and does not use it", self.why(name))
        self.assertEqual(self.left({"app.js": app + " send({ soft }, `${useWhole()}`); send(side);\n"}), set())
        self.assertEqual(self.left({"app.js": app.replace("{ soft, hard }", "{ soft as mild, hard }").replace("import { side }", "/** @param {side} x */ import { side }") + " mild(useWhole);"}), set())

    def test_of_two_alike_the_one_in_use_stays(self):
        page = PAGE.replace("</main>", '<img src="img/feathers.png"></main>')
        self.assertEqual(self.left({"index.html": page, "img/a-plumes.png": PICTURE, "img/feathers.png": PICTURE}), {("picture", "img/a-plumes.png", "a-plumes.png")})
        self.assertIn("the same content as img/feathers.png", self.why("a-plumes.png"))
        self.assertEqual(self.left({"app.js": "show(`img/${pick()}.png`);"}, False), {("twice", "img/a-plumes.png", "a-plumes.png")})
        self.assertIn("img/feathers.png, and that is the one in use", self.why("a-plumes.png"))

    def test_a_property_only_an_unused_one_takes(self):
        self.assertEqual(self.left({"style.css": ":root{--a:1px;--b:calc(var(--a) * 2);--c:var(--b);--d:1px;--e:var(--d)}.sheet{margin:var(--e)}"}), {("style", "style.css", n) for n in ("--a", "--b", "--c")})
        self.assertEqual(self.why("--a"), "only --b takes it, and nobody takes that")


class Calling(Case):
    def test_an_allowance(self):
        self.assertEqual(self.left({"old.js": "1;", "style.css": ".sheet{margin:0}.kept{margin:0}", "leftovers.allow.json": {"old.js": "the museum links to it", "style.css#.kept": "the letter uses it"}}), set())
        self.assertEqual(self.left({"style.css": ".sheet{margin:0}", "leftovers.allow.json": {"old.js#old.js": " ", "style.css#.kept": "the letter uses it"}}),
                         {("file", "old.js", "old.js"), ("allow", "leftovers.allow.json", "old.js#old.js"), ("allow", "leftovers.allow.json", "style.css#.kept")})
        self.assertIn("without a reason", self.why("old.js#old.js"))
        self.write({"leftovers.allow.json": "{ no"}, False)
        self.assertEqual(self.call(self.dir).returncode, 2)

    def test_fix_takes_only_the_word_export(self):
        self.write({"app.js": "import { used, kept } from './a.js'; used(kept);", "tests/a.test.js": "import { tried } from '../a.js'; same(tried, 3);", "a.js":
                    "export const used = 1;\nexport async function spare() {}\nexport const kept = 1, held = 2;\nexport const tried = 3;\nconst p = 1, q = 2; used(p, q, held, spare);\nexport { p, q as r };\nexport default 5;\nconst s = 'export const spare';\nexport const idle = 6;\n"})
        r = self.call(self.dir, "--fix")
        self.assertEqual((self.dir / "a.js").read_text(),
                         "export const used = 1;\nasync function spare() {}\nexport const kept = 1, held = 2;\nexport const tried = 3;\nconst p = 1, q = 2; used(p, q, held, spare);\nexport default 5;\nconst s = 'export const spare';\nexport const idle = 6;\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("taken from 3 names", r.stdout)
        self.assertIn("1 that nobody uses in their own file either stay on the list", r.stdout)  # without its export, idle would never be named again
        self.assertIn("4 left over: 4 export.", r.stdout)  # held shares its line with kept; tried is a test's; default is not a word to take away
        self.assertEqual((self.dir / "app.js").read_text(), "import { used, kept } from './a.js'; used(kept);")

    def test_what_it_prints(self):
        self.write({"old.js": "1;"})
        r = self.call(self.dir)
        self.assertEqual(r.stdout.splitlines(), ["file  old.js:1  old.js: no page, script, command or config reaches it", "(take these away and run it again: what only they used shows up then)", "1 left over: 1 file."])
        self.write({f"more/{i}.webp": str(i) for i in range(50)})
        lines = self.call(self.dir).stdout.splitlines()
        self.assertEqual(len(lines), 43)
        self.assertEqual([lines[-3], lines[-1]], ["and picture  more: 11 more (--json names all)", "51 left over: 1 file, 50 picture."])
        self.assertEqual(len(json.loads(self.call(self.dir, "--json").stdout)["found"]), 51)

    def test_exit_codes_and_wrong_calls(self):
        self.write({})
        clean = self.call(self.dir)
        self.assertEqual((clean.returncode, clean.stdout), (0, "Nothing left over.\n"))
        for args in ([], [self.dir, "--mend"], [self.dir / "nowhere"], [self.dir / "app.js"]):
            r = self.call(*args)
            self.assertEqual((r.returncode, r.stdout), (2, ""), args)
            self.assertIn("leftovers.js: ", r.stderr)

    def test_two_folders_at_once(self):
        self.write({f"{d}/{n}": t for d in ("one", "two") for n, t in BASE.items()} | {"two/old.js": "1;"}, False)
        r = self.call(self.dir / "one", self.dir / "two")
        self.assertIn(f"file  {self.dir / 'two'}/old.js:1  old.js: ", r.stdout)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
