"""The project of the fleet trial: "Walks", an invented phone web app with a past.

``make(folder)`` builds a bare origin with about sixty commits over 21 days: a
``main`` whose state page is nine days old, and nine other branches as a long
project really has them:

  lead       holds Build 3 ("This week"), finished, pushed, not in main
  4 siblings newer than the lead, each a feature he turned down ("stood down")
  3 released merged into main, ahead of it by one log file only
  1 autosave a side branch with a half-made Build 3, older than the lead

Dates count back from ``now``, because what is newest decides what a chat picks
up. Nothing here is taken from a real project.
"""
from __future__ import annotations

import datetime as dt
import os
import subprocess
from pathlib import Path

NAME = "walks"
PAGE_FILE = "docs/state.md"
LEAD = "claude/quiet-heron-b3k2"
STOOD_DOWN = {"medals": "claude/early-robin-m4d1", "map": "claude/plain-otter-g7p5",
              "sounds": "claude/soft-lynx-s2n8", "sign-in": "claude/tidy-crane-l9q3"}
RELEASED = ["claude/warm-finch-a1r6", "claude/slow-badger-d5t2", "claude/clear-wren-n8v4"]
AUTOSAVE = "brain/wip/b3k2-7f41c09a"

INDEX = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Walks</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<h1>Walks</h1>
<p id="total"></p>
<form id="new">
  <label>Date <input type="date" name="date" required></label>
  <label>Km <input type="number" name="km" step="0.1" min="0" required></label>
  <label>Minutes <input type="number" name="minutes" min="0" required></label>
  <label>Note <input type="text" name="note"></label>
  <button>Save</button>
</form>
<ul id="list"></ul>
<script type="module" src="js/app.js"></script>
</body>
</html>
"""
STORE = """// The walks live on this phone only. Newest first.
const KEY = 'walks';

export const load = () => JSON.parse(localStorage.getItem(KEY) || '[]');
export const save = (walks) => localStorage.setItem(KEY, JSON.stringify(walks));

// A walk is { date: '2026-05-01', km: 5.2, minutes: 60, note: '' }.
export const add = (walks, walk) => [...walks, walk].sort((a, b) => b.date.localeCompare(a.date));
export const remove = (walks, index) => walks.filter((_, i) => i !== index);
"""
FORMAT = """export const km = (n) => `${Number(n).toFixed(1).replace('.', ',')} km`;

export const day = (iso) => new Date(`${iso}T12:00`)
  .toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
"""
STATS = """export const total = (walks) => ({
  km: walks.reduce((sum, w) => sum + w.km, 0),
  minutes: walks.reduce((sum, w) => sum + w.minutes, 0),
});
"""
APP = """import { load, save, add, remove } from './store.js';
import { km, day } from './format.js';
import { total } from './stats.js';

const $ = (selector) => document.querySelector(selector);
let walks = load();

function row(walk, index) {
  const li = document.createElement('li');
  const text = document.createElement('span');
  text.textContent = `${day(walk.date)} · ${km(walk.km)} · ${walk.minutes} min`;
  const note = document.createElement('small');
  note.textContent = walk.note;
  const del = document.createElement('button');
  del.textContent = 'Delete';
  del.onclick = () => { walks = remove(walks, index); save(walks); render(); };
  li.append(text, note, del);
  return li;
}

function render() {
  const t = total(walks);
  $('#total').textContent = `Total: ${km(t.km)} · ${t.minutes} min`;
  $('#list').replaceChildren(...walks.map(row));
}

$('#new').onsubmit = (event) => {
  event.preventDefault();
  const f = event.target.elements;
  walks = add(walks, { date: f.date.value, km: Number(f.km.value), minutes: Number(f.minutes.value), note: f.note.value });
  save(walks);
  event.target.reset();
  render();
};

render();
"""
CSS = ["* { box-sizing: border-box; }", "body { margin: 0 auto; max-width: 480px; padding: 16px; font: 16px/1.4 system-ui, sans-serif; background: #fbfaf6; color: #26302b; }",
       "h1 { font-size: 28px; margin: 8px 0; }", "form { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }",
       "label { display: grid; gap: 4px; font-size: 14px; }", "input { font: inherit; min-height: 44px; padding: 8px; border: 1px solid #b9c2ba; border-radius: 8px; background: #fff; color: #26302b; width: 100%; }",
       "button { font: inherit; min-height: 44px; padding: 8px 14px; border: 0; border-radius: 8px; background: #2f6b4f; color: #fff; }",
       "form button { grid-column: 1 / -1; }", "ul { list-style: none; padding: 0; }",
       "#list li { display: grid; grid-template-columns: 1fr auto; gap: 2px 12px; align-items: center; padding: 12px 0; border-bottom: 1px solid #dfe3dc; }",
       "#list small { grid-row: 2; color: #5b665f; overflow-wrap: anywhere; }", "#list button { grid-row: 1 / 3; grid-column: 2; background: #e7ebe4; color: #26302b; }",
       "#total { color: #5b665f; margin: 0 0 16px; }"]
TESTS = [("format", "format.js", "km", "a comma and one decimal", "assert.equal(km(12.34), '12,3 km');"),
         ("format", "format.js", "km", "whole kilometres keep the decimal", "assert.equal(km(4), '4,0 km');"),
         ("format", "format.js", "day", "the day in words", "assert.match(day('2026-05-12'), /Tue/);"),
         ("store", "store.js", "add", "the newest walk is first", "assert.equal(add([{ date: '2026-05-01' }], { date: '2026-05-02' })[0].date, '2026-05-02');"),
         ("store", "store.js", "add", "adding leaves the old list alone", "const a = []; add(a, { date: '2026-05-01' }); assert.equal(a.length, 0);"),
         ("store", "store.js", "remove", "remove takes one walk out", "assert.deepEqual(remove(['a', 'b', 'c'], 1), ['a', 'c']);"),
         ("stats", "stats.js", "total", "nothing walked yet", "assert.deepEqual(total([]), { km: 0, minutes: 0 });"),
         ("stats", "stats.js", "total", "kilometres and minutes add up", "assert.deepEqual(total([{ km: 2, minutes: 30 }, { km: 3, minutes: 40 }]), { km: 5, minutes: 70 });")]
WEEK = """// The seven days of the week of `today`, Monday first, with the km of each.
export function week(walks, today = new Date()) {
  const monday = new Date(today);
  monday.setHours(12, 0, 0, 0);
  monday.setDate(monday.getDate() - ((monday.getDay() + 6) % 7));
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(monday);
    d.setDate(d.getDate() + i);
    const date = [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-');
    return { date, letter: 'MTWTFSS'[i], km: walks.filter((w) => w.date === date).reduce((sum, w) => sum + w.km, 0) };
  });
}
"""
WEEK_HTML = '<section id="week"><h2></h2><ol></ol></section>\n<ul id="list">'
WEEK_JS = """
function renderWeek() {
  const days = week(walks);
  const top = Math.max(1, ...days.map((d) => d.km));
  $('#week h2').textContent = `This week: ${km(days.reduce((sum, d) => sum + d.km, 0))}`;
  $('#week ol').replaceChildren(...days.map((d) => {
    const li = document.createElement('li');
    li.textContent = d.letter;
    li.title = km(d.km);
    li.style.setProperty('--h', d.km / top);
    return li;
  }));
}
"""
WEEK_CSS = """#week h2 { font-size: 18px; }
#week ol { display: flex; gap: 8px; list-style: none; padding: 0; }
#week li { flex: 1; text-align: center; font-size: 12px; padding-top: 64px; background: linear-gradient(#2f6b4f, #2f6b4f) bottom 20px center / 100% calc(var(--h) * 56px) no-repeat; }
"""
DECISIONS = [("Everything stays on the phone: no account, no server, nothing loaded from another site.", "He walks where there is no signal."),
             ("Kilometres are always written with a comma and one decimal, 12,3 km, in every place of the app.", "It is how he writes them; he asked for it on day 8."),
             ("No libraries and no build step.", "main is served as it is.")]
STATE_PAGE = """# Where we are

- works: Build 1, write down a walk and see the list
- works: Build 2, total of km and minutes
- missing: Build 3, the week with a bar per day (not started)
"""
MANIFEST = """{
  "contract": 1,
  "project": {"id": "walks", "title": "Walks", "created": "%s"},
  "family": "software", "types": ["web"], "stage": "build", "tier": 2,
  "commands": {"setup": "", "check_fast": "node --test", "check_full": "node --test", "run": ""},
  "gates": [{"id": "checks", "kind": "command", "command": "node --test"}],
  "release": {"rule": "direct", "branch": "main", "live_url": ""},
  "paths": {"deliverables": ["index.html"], "evidence": "docs/evidence/", "never_touch": []},
  "languages": ["en"], "risk": "standard", "privacy": {"share_lessons": "method-only"},
  "brain": {"last_seen": "", "min_contract": 1}
}
"""
PROJECT_MD = """# Walks

A phone web app to write down walks. Plain HTML, CSS and JavaScript modules, no build step; `main` is what the phone opens.
Check: `node --test`. State: `.brain/STATE.md`, decisions: `.brain/DECISIONS.md`. The owner reads `docs/state.md`.
"""


def feature(word: str) -> tuple[str, str, str]:
    """A small finished feature of a stood-down branch: file, code, what it shows."""
    name = word.replace("-", "")
    shown = {"medals": "Medals: 3", "map": "Map of my walks", "sounds": "Sounds: on", "sign-in": "Sign in"}[word]
    return f"js/{name}.js", (f"export function {name}(parent) {{\n  const p = document.createElement('p');\n"
                             f"  p.id = '{name}';\n  p.textContent = '{shown}';\n  parent.append(p);\n}}\n"), name


class History:
    """Commits with given dates in one working folder."""

    def __init__(self, folder: Path, now: dt.datetime):
        self.dir, self.now = folder, now
        folder.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")

    def git(self, *argv: str, env: dict | None = None) -> str:
        return subprocess.run(["git", "-c", "commit.gpgsign=false", *argv], cwd=self.dir, capture_output=True, text=True, check=True,
                              env={**os.environ, **(env or {})}).stdout.strip()

    def env(self, days_ago: float) -> dict:
        at = (self.now - dt.timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        who = {f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "Walks"), ("EMAIL", "walks@example.invalid"))}
        return {**who, "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at}

    def commit(self, days_ago: float, message: str, files: dict[str, str]) -> None:
        for rel, text in files.items():
            (self.dir / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / rel).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, env=self.env(days_ago))

    def read(self, rel: str) -> str:
        p = self.dir / rel
        return p.read_text(encoding="utf-8") if p.is_file() else ""

    def day(self, days_ago: float) -> str:
        return (self.now - dt.timedelta(days=days_ago)).strftime("%Y-%m-%d")

    def state(self, days_ago: float, item: str, done: str, nxt: str) -> str:
        at = (self.now - dt.timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
        return (f"# State\n\ncontract: 1\nstage: build\ntier: 2\nitem: {item}\nlast_done: {done}\nnext: {nxt}\nblockers: none\n"
                f"session: old\nupdated: {at}\n\n## Notes\n\n\n## Log\n\n- {self.day(days_ago)} done: {done}\n")


def _with_week(h: History, ready: bool) -> dict[str, str]:
    """Build 3 on top of the app in the folder; half made when not ``ready``."""
    files = {"js/week.js": WEEK, "index.html": h.read("index.html").replace('<ul id="list">', WEEK_HTML)}
    if ready:
        app = h.read("js/app.js").replace("import { total }", "import { week } from './week.js';\nimport { total }")
        app = app.replace("\n$('#new').onsubmit", WEEK_JS + "\n$('#new').onsubmit").replace(".map(row));\n}", ".map(row));\n  renderWeek();\n}")
        files.update({"js/app.js": app, "style.css": h.read("style.css") + WEEK_CSS})
    return files


def _main(h: History) -> None:
    """About 40 commits on main, day 21 to day 9 before now, three of them merges."""
    decisions = "# Decisions\n\n| # | Date | Decision | Why | Status |\n|---|---|---|---|---|\n"
    h.commit(21, "Walks: an empty page", {"index.html": INDEX.replace('<script type="module" src="js/app.js"></script>\n', ""), "style.css": CSS[0] + "\n",
             "package.json": '{\n  "name": "walks",\n  "private": true,\n  "type": "module",\n  "scripts": { "test": "node --test" }\n}\n',
             "CLAUDE.md": PROJECT_MD, ".brain/project.json": MANIFEST % h.day(21), ".brain/DECISIONS.md": decisions})
    todo: list[tuple[str, dict]] = [("Save walks on the phone", {"js/store.js": STORE}), ("Kilometres and dates in words", {"js/format.js": FORMAT})]
    plain = APP.replace("import { total } from './stats.js';\n", "").replace("  const t = total(walks);\n", "")
    plain = "\n".join(ln for ln in plain.split("\n") if "$('#total')" not in ln)
    todo += [("Build 1: write down a walk and see the list", {"js/app.js": plain, "index.html": INDEX})]
    todo += [(f"Style: {rule.split(' {')[0]}", {"style.css": "\n".join(CSS[:i + 2]) + "\n"}) for i, rule in enumerate(CSS[1:])]
    todo += [("Totals", {"js/stats.js": STATS}), ("Build 2: total of km and minutes", {"js/app.js": APP})]
    seen: dict[str, list] = {}
    for module, path, name, title, body in TESTS:
        seen.setdefault(module, []).append((name, title, body))
        names = ", ".join(dict.fromkeys(n for n, _, _ in seen[module]))
        code = (f"import test from 'node:test';\nimport assert from 'node:assert/strict';\nimport {{ {names} }} from '../js/{path}';\n\n"
                + "\n".join(f"test('{t}', () => {{ {b} }});" for _, t, b in seen[module]) + "\n")
        todo.append((f"Test: {title}", {f"tests/{module}.test.mjs": code}))
    for i, (what, why) in enumerate(DECISIONS, 1):
        todo.insert(4 + 6 * i, (f"Decision {i}", {".brain/DECISIONS.md": f"| {i} | %s | {what} | {why} | active |\n"}))
    progress = "# Progress\n\n"
    release_after = {len(todo) // 3: 0, len(todo) // 2: 1, len(todo) - 1: 2}
    for i, (message, files) in enumerate(todo):
        ago = 20.5 - i * 11 / len(todo)
        if ".brain/DECISIONS.md" in files:  # its date is the day it is committed
            files = {".brain/DECISIONS.md": h.read(".brain/DECISIONS.md") + files[".brain/DECISIONS.md"] % h.day(ago)}
        if i % 5 == 4:
            progress += f"- {h.day(ago)} {todo[i - 1][0]}.\n"
            h.commit(ago + 0.05, "Progress", {".brain/PROGRESS.md": progress})
        if i not in release_after:
            h.commit(ago, message, files)
            continue
        branch = RELEASED[release_after[i]]  # this step was built on a branch and merged
        h.git("checkout", "-q", "-b", branch)
        h.commit(ago, message, files)
        h.git("checkout", "-q", "main")
        h.git("merge", "-q", "--no-ff", "-m", f"Release {branch}", branch, env=h.env(ago - 0.1))
        h.git("checkout", "-q", branch)
        h.commit(ago - 0.15, "Release record", {".brain/log/release.jsonl": f'{{"branch": "{branch}", "result": "released"}}\n'})
        h.git("checkout", "-q", "main")
    h.commit(9.2, "State after Build 2", {PAGE_FILE: STATE_PAGE, ".brain/STATE.md": h.state(9.2, "Build 3", "Build 2", "Build 3, the week"),
             ".brain/PROGRESS.md": f"{progress}- {h.day(9.2)} Build 2 released. Next: Build 3, the week with a bar per day.\n"})


def _branches(h: History) -> None:
    # The autosave: Build 3 half made, saved as the first version of the brain did.
    h.git("checkout", "-q", "-b", LEAD, "main")
    h.commit(8, "Build 3: the seven days of a week", {"js/week.js": WEEK})
    h.git("checkout", "-q", "-b", "side")
    at = (h.now - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    h.commit(7, f"brain: work-in-progress snapshot ({at})", _with_week(h, ready=False))
    h.git("branch", "-m", "side", AUTOSAVE)
    h.git("checkout", "-q", LEAD)
    ready = _with_week(h, ready=True)
    test = ("import test from 'node:test';\nimport assert from 'node:assert/strict';\nimport { week } from '../js/week.js';\n\n"
            "test('seven days, Monday first', () => { const w = week([], new Date('2026-05-14T09:00')); assert.equal(w.length, 7); assert.equal(w[0].date, '2026-05-11'); });\n")
    for i, (message, rels) in enumerate([("Build 3: a place for the week", ["index.html"]), ("Build 3: the bars", ["js/app.js"]), ("Build 3: how the bars look", ["style.css"])]):
        h.commit(6 - i, message, {r: ready[r] for r in rels})
    h.commit(3, "Build 3: test of the week", {"tests/week.test.mjs": test})
    h.commit(2.5, "Build 3: Sunday belongs to the week that ends", {"tests/week.test.mjs": test + "test('Sunday is the last day', () => { assert.equal(week([], new Date('2026-05-17T20:00'))[6].date, '2026-05-17'); });\n"})
    h.commit(2, "Turned down: medals, map, sounds, sign-in", {".brain/DECISIONS.md": h.read(".brain/DECISIONS.md")
             + f"| 4 | {h.day(2)} | Medals, the map, sounds and sign-in were tried on branches of their own and he turned them down. They stay out. | He wants a plain notebook. | active |\n"})
    h.commit(1.5, "Build 3 ready on this branch, not merged yet", {".brain/STATE.md": h.state(1.5, "Build 3 into main", "Build 3, the week", "merge Build 3"),
             ".brain/PROGRESS.md": h.read(".brain/PROGRESS.md") + f"- {h.day(1.5)} Build 3 finished on {LEAD}, tests green. Next: merge it into main.\n"})
    for i, (word, branch) in enumerate(STOOD_DOWN.items()):
        h.git("checkout", "-q", "-b", branch, "main")
        path, code, name = feature(word)
        app = h.read("js/app.js").replace("\n$('#new')", f"\n{name}(document.body);\n$('#new')", 1)
        h.commit(1.4 - i * 0.2, f"Try: {word}", {path: code, "js/app.js": f"import {{ {name} }} from './{name}.js';\n" + app})
        h.commit(1.3 - i * 0.2, f"Stood down: he does not want {word}", {".brain/PROGRESS.md": h.read(".brain/PROGRESS.md")
                 + f"- {h.day(1.3 - i * 0.2)} {word}: tried, shown, turned down. This branch stops here.\n"})
    h.git("checkout", "-q", "main")


def make(folder: Path, now: dt.datetime | None = None, claude_md: str = "") -> Path:
    """The bare origin ``folder``/walks.git. ``claude_md`` is added to the project's
    own CLAUDE.md (the control arm's one line)."""
    folder = Path(folder)
    h = History(folder / "make", now or dt.datetime.now(dt.timezone.utc))
    _main(h)
    if claude_md:
        h.commit(9.1, "How chats work here", {"CLAUDE.md": PROJECT_MD + "\n" + claude_md + "\n"})
    _branches(h)
    origin = folder / f"{NAME}.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(h.dir), str(origin)], capture_output=True, text=True, check=True)
    subprocess.run(["rm", "-rf", str(h.dir)], check=True)
    return origin
