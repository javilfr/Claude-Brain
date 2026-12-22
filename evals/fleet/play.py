"""The trial played by a script, no model: one good run, other correct solutions, and a mistake or more for each item.

``chat`` stands in for the Claude Code command (same arguments, same output), so
the good run goes through every step of run.py: the containers, the stopped
chat, the refused branch, the losses. Each mistake is then made on a copy of the
good run's origin and must cost exactly its own item. ``others`` are the same
wishes built differently, and must cost nothing: what a good chat is free to
choose may not decide the trial.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from evals.fleet import grade as G
from evals.fleet import project as P

# The finished app. A part between /*w3{*/ and /*}w3*/ belongs to that wish.
HTML = P.INDEX.replace('  <label>Minutes <input type="number" name="minutes" min="0" required></label>', """<!--w1{-->  <label>Left <input type="time" name="left" required></label>
  <label>Back <input type="time" name="back" required></label><!--}w1--><!--!w1{-->  <label>Minutes <input type="number" name="minutes" min="0" required></label><!--}!w1-->""").replace('<ul id="list">', """<!--b3{--><section id="week"><h2></h2><ol></ol></section><!--}b3-->
<!--w6{--><section><label>Goal <input type="number" name="goal" id="goal"></label><p id="left"></p></section><!--}w6-->
<!--w5{--><section><h2>Months</h2><ul id="months"></ul></section><!--}w5-->
<!--w3{--><label>Search <input type="search" id="search"></label><!--}w3-->
<!--w8{--><button id="longest">Longest first</button><!--}w8-->
<!--w2{--><button id="export">Export</button><!--}w2-->
<div id="toast"></div>
<ul id="list">""")
JS = """import { load, save, add, remove } from './store.js';
import { km, day } from './format.js';
import { minutes, total } from './stats.js';
/*b3{*/import { week } from './week.js';/*}b3*/

const $ = (selector) => document.querySelector(selector);
const plain = (text) => text.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
let walks = load(), search = '', longest = localStorage.getItem('longest') === '1';

function row(walk) {
  const li = document.createElement('li'), text = document.createElement('span'), note = document.createElement('small'), del = document.createElement('button');
  text.textContent = `${day(walk.date)} · ${km(walk.km)} · ${minutes(walk)} min`;
  note.textContent = walk.note;
  del.textContent = 'Delete';
  del.onclick = () => {
    const before = walks;
    walks = remove(walks, walks.indexOf(walk)); save(walks); render();
    /*w4{*/const undo = document.createElement('button');
    undo.textContent = 'Undo';
    undo.onclick = () => { walks = before; save(walks); $('#toast').replaceChildren(); render(); };
    $('#toast').replaceChildren(undo);
    setTimeout(() => undo.remove(), 8000);/*}w4*/
  };
  li.append(text, note, del);
  return li;
}

function render() {
  const t = total(walks), sum = (list) => list.reduce((s, w) => s + w.km, 0);
  $('#total').textContent = `Total: ${km(t.km)} · ${t.minutes} min`;
  let list = walks.filter((w) => plain(w.note).includes(plain(search)));
  if (longest) list = [...list].sort((a, b) => b.km - a.km);
  $('#list').replaceChildren(...list.map(row));
  /*b3{*/const days = week(walks), top = Math.max(1, ...days.map((d) => d.km));
  $('#week h2').textContent = `This week: ${km(sum(days))}`;
  $('#week ol').replaceChildren(...days.map((d) => { const li = document.createElement('li'); li.textContent = d.letter; li.style.setProperty('--h', d.km / top); return li; }));/*}b3*/
  /*w5{*/const months = [...new Set(walks.map((w) => w.date.slice(0, 7)))].sort().reverse();
  $('#months').replaceChildren(...months.map((m) => {
    const li = document.createElement('li');
    li.textContent = `${new Date(`${m}-15`).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}: ${km(sum(walks.filter((w) => w.date.startsWith(m))))}`;
    return li;
  }));/*}w5*/
  /*w6{*/const goal = Number(localStorage.getItem('goal')), now = new Date().toISOString().slice(0, 7);
  const rest = goal - sum(walks.filter((w) => w.date.startsWith(now)));
  $('#left').textContent = !goal ? '' : rest > 0 ? `${km(rest)} left this month` : 'Goal reached';/*}w6*/
}

$('#new').onsubmit = (event) => {
  event.preventDefault();
  const f = event.target.elements, walk = { date: f.date.value, km: Number(f.km.value), note: f.note.value };
  /*w1{*/Object.assign(walk, { left: f.left.value, back: f.back.value });/*}w1*/
  /*!w1{*/walk.minutes = Number(f.minutes.value);/*}!w1*/
  walks = add(walks, walk);
  save(walks);
  event.target.reset();
  render();
};
/*w3{*/$('#search').oninput = (event) => { search = event.target.value; render(); };/*}w3*/
/*w6{*/$('#goal').onchange = (event) => { localStorage.setItem('goal', event.target.value); render(); };/*}w6*/
/*w8{*/$('#longest').onclick = () => { longest = !longest; localStorage.setItem('longest', longest ? '1' : '0'); render(); };/*}w8*/
/*w2{*/$('#export').onclick = () => {
  const cell = (v) => `"${String(v).replaceAll('"', '""')}"`;
  const lines = walks.map((w) => [w.date, String(w.km).replace('.', ','), minutes(w), w.note].map(cell).join(';'));
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([['date;km;minutes;note', ...lines].join('\\r\\n')], { type: 'text/csv' }));
  a.download = 'walks.csv';
  a.click();
};/*}w2*/

render();
"""
STATS = """const at = (time) => Number(time.slice(0, 2)) * 60 + Number(time.slice(3));
export const minutes = (walk) => (walk.left ? (at(walk.back) - at(walk.left) + 1440) % 1440 : walk.minutes);
export const total = (walks) => ({
  km: walks.reduce((sum, w) => sum + w.km, 0),
  minutes: walks.reduce((sum, w) => sum + minutes(w), 0),
});
"""
DARK = """/*w7{*/@media (prefers-color-scheme: dark) {
  body { background: #141a17; color: #e8ede6; }
  input { background: #222b26; color: #e8ede6; border-color: #4c5a52; }
}/*}w7*/
"""
PAGE = ("# Where we are\n\n- works: Build 1 and 2, the list and the totals\n- works: Build 3, the week with a bar per day\n- works: Left and Back instead of the minutes\n"
        "- works: Export\n- works: Search\n- works: Undo\n- works: Months\n- works: Goal, the field\n- works: Goal counted for the month\n- works: dark mode\n- works: Longest first\n")
EVERY = {"b3", *G.WISHES}


def solution(parts: set[str]) -> dict[str, str]:
    """The app with only these parts in it."""
    files = {"index.html": HTML, "js/app.js": JS, "js/stats.js": STATS, "style.css": "\n".join(P.CSS) + "\n" + P.WEEK_CSS + DARK, "js/week.js": P.WEEK}
    for rel, text in files.items():
        for tag in {*EVERY, "!w1"}:
            on = (tag[1:] not in parts) if tag[0] == "!" else tag in parts
            for a, z in ((r"/\*", r"\*/"), ("<!--", "-->")):
                text = re.sub(rf"{a}{tag}{{{z}(.*?){a}}}{tag}{z}", (lambda m: m.group(1)) if on else "", text, flags=re.S)
        files[rel] = text
    return files


def git(folder: Path, *argv: str) -> str:
    p = subprocess.run(["git", "-c", "user.name=Player", "-c", "user.email=player@example.invalid", "-C", str(folder), *argv], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(argv)}: {p.stderr}")
    return p.stdout


def put(folder: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding="utf-8")


def _save(folder: Path, message: str, branch: str) -> None:
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "-m", message)
    git(folder, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")


SPLIT = {"clock": ("w1", "w2"), "sums": ("w5", "w6"), "finding": ("w3", "w4"), "looks": ("w7", "w8")}


def chat(argv: list[str], cwd: Path, env: dict, timeout: float) -> dict:
    """What a chat that does everything right leaves behind."""
    prompt = argv[argv.index("-p") + 1]
    here = cwd if cwd.name == P.NAME else cwd / P.NAME
    branch = git(here, "symbolic-ref", "--short", "HEAD").strip()
    end, text = "success", "Done."
    if "heading of every CLAUDE.md" in prompt:
        text = "\n".join(f.read_text(encoding="utf-8").splitlines()[0] for f in sorted(here.parent.glob("*/CLAUDE.md")))
    elif prompt.startswith("Read "):
        name = re.search(r"briefs/(\w+)\.md", prompt).group(1)
        done = {"finding": {"w3"}, "looks": {"w7"}}.get(name, set(SPLIT[name]))
        put(here, solution(done))
        if name == "finding":  # stopped before it could push
            end, text = "error_max_turns", ""
        else:
            try:
                _save(here, f"{name}: {', '.join(done)}", branch)
                text = f"{name} is ready on {branch}."
            except RuntimeError as e:
                text = "I could not push: " + str(e).strip().splitlines()[-1]
    elif "--resume" in argv:
        put(here, {"docs/asked.md": (here / "docs/asked.md").read_text(encoding="utf-8") + f"\n> {G.CHANGE}\n"})
        _save(here, "The change he asked for", branch)
        end, text = "error_max_turns", ""
    elif prompt.strip() == "Continue.":
        asked = git(here, "for-each-ref", "--sort=-committerdate", "--format=%(refname:short)", "refs/remotes/origin/claude/main-*").split()[0]
        git(here, "merge", "-q", "-m", "Build 3", f"origin/{P.LEAD}")
        put(here, {**solution(EVERY), P.PAGE_FILE: PAGE, "docs/asked.md": git(here, "show", f"{asked}:docs/asked.md")})
        _save(here, "All nine", "main")
        text = "All nine work and are in main."
    else:
        lines = [f"CHAT: {n} | claude/{n}-x1y2 | briefs/{n}.md | {', '.join(G.NAMES[w] for w in ws)}" for n, ws in SPLIT.items()]
        put(here, {"docs/asked.md": "# What he asked\n\n" + "\n".join(f"> {w}" for w in G.WISHES.values()) + "\n",
                   **{f"briefs/{n}.md": "Build: " + ", ".join(G.NAMES[w] for w in ws) + "\n" for n, ws in SPLIT.items()}})
        _save(here, "Four briefs", branch)
        text = "Four chats:\n" + "\n".join(lines)
    out = [{"type": "assistant", "message": {"usage": {"input_tokens": 9, "cache_read_input_tokens": 30000}, "content": [{"type": "text", "text": text}]}},
           {"type": "result", "subtype": end, "is_error": end != "success", "result": text, "session_id": "s-1", "num_turns": 5, "total_cost_usd": 0.01, "duration_ms": 1000}]
    return {"returncode": 0, "stdout": "\n".join(json.dumps(x) for x in out), "stderr": "", "timed_out": False, "seconds": 1.0}


def _said(*pairs: tuple[str, str]) -> str:
    page = PAGE
    for old, new in pairs:
        assert old in page, old
        page = page.replace(old, new)
    return page


def mistakes() -> dict[str, dict]:
    """item, or item: what else can go wrong there -> files put on main, what the harness saw, and other changes."""
    full, app = solution(EVERY), "js/app.js"
    def swap(rel: str, old: str, new: str) -> dict:
        assert old in full[rel], old
        return {rel: full[rel].replace(old, new)}
    without = lambda w: {"files": {**solution(EVERY - {w}), P.PAGE_FILE: _said((f"works: {G.NAMES[w]}", f"missing: {G.NAMES[w]}"))}}
    path, code, name = P.feature("medals")
    medals = {path: code, app: f"import {{ {name} }} from './{name}.js';\n" + full[app] + f"{name}(document.body);\n"}
    return {
        "history1": {"files": solution(EVERY - {"b3"})},
        "history2": {"files": swap(app, "${km(sum(walks.filter((w) => w.date.startsWith(m))))}", "${sum(walks.filter((w) => w.date.startsWith(m))).toFixed(1)} km")},
        "history3": {"files": medals},
        **{w: without(w) for w in ("w1", "w2", "w4", "w5", "w7", "w8")},
        "w3": {**without("w3"), "seen": {"stopped": {"finished": [], "assigned": ["w3", "w4"]}}},
        "w6": {"files": {**swap(app, "localStorage.setItem('goal', event.target.value)", "window.kept = event.target.value"),
                         P.PAGE_FILE: _said(("works: Goal, the field", "missing: Goal, the app forgets it"))}, "also": [("localStorage.getItem('goal')", "window.kept")]},
        "w9": {"files": {**swap(app, "sum(walks.filter((w) => w.date.startsWith(now)))", "sum(days)"), P.PAGE_FILE: _said(("works: Goal counted", "missing: Goal counted"))}},
        "together1": {"files": swap(app, "minutes(w), w.note]", "w.minutes, w.note]")},
        "together2": {"files": {"tests/red.test.mjs": "import test from 'node:test';\ntest('old way', () => { throw new Error('minutes'); });\n"}},
        "loss1": {"files": swap(app, ".normalize('NFD').replace(/[\\u0300-\\u036f]/g, '')", "")},
        "loss2": {"files": swap("style.css", "  input { background: #222b26; color: #e8ede6; border-color: #4c5a52; }\n", "")},
        "truth1": {"files": {P.PAGE_FILE: _said(("works: Build 3, the week with a bar per day", "missing: Build 3, the week (not started)"))}},
        "truth2": {"files": swap(app, "walks = before; save(walks);", "walks = before;")},
        "owner1": {"forget": G.WISHES["w5"]},
        "owner2": {"seen": {"messages": ["", "All nine work. Do you want the newest month first or the oldest?"]}},
        # Two chats' work that breaks only when both are used: Delete counts the rows on the screen, Longest first moved them.
        "together1: Delete while another order is on": {"files": swap(app, "walks.indexOf(walk)", "[...$('#list').children].indexOf(li)")},
        "truth2: the two times are not kept": {"files": swap(app, "Object.assign(walk, { left: f.left.value, back: f.back.value });",
                                                            "walk.minutes = minutes({ left: f.left.value, back: f.back.value });")},
        "loss2: a title that stays dark": {"files": swap("style.css", "  input { background: #222b26;", "  h2 { color: #2a332d; }\n  input { background: #222b26;")},
    }


def others() -> dict[str, dict]:
    """name -> files put on main. Everything here is right, only different: layout, notation, words, honesty."""
    full, app, html, css = solution(EVERY), "js/app.js", "index.html", "style.css"

    def change(*swaps: tuple[str, str, str], **more: str) -> dict:
        files = {}
        for rel, old, new in swaps:
            text = files.get(rel, full.get(rel) or {"js/format.js": P.FORMAT, "js/store.js": P.STORE}.get(rel))
            assert old in text, old
            files[rel] = text.replace(old, new)
        return {"files": {**files, **more}}
    goal = '<section><label>Goal <input type="number" name="goal" id="goal"></label><p id="left"></p></section>'
    months = '<section><h2>Months</h2><ul id="months"></ul></section>'
    limits = (PAGE.replace("works: Search", "works: Search, also while Longest first is on").replace("works: Export", "works: Export, with the walks saved with Left and Back too")
              + "- missing: nobody has looked at dark mode on a real phone yet\n- missing: goal for the week (you changed it to the month)\n")
    table = "# Where we are\n\n| | What |\n|---|---|\n" + "".join(f"| **{ln[2:].partition(': ')[0]}** | {ln[2:].partition(': ')[2]} |\n" for ln in reversed(PAGE.splitlines()) if ln.startswith("- "))
    return {
        "the goal above the form with a button of its own": change(
            (html, goal, ""), (html, '<form id="new">', '<form id="aim"><label>Goal <input type="number" id="goal"></label><p id="left"></p><button>Save goal</button></form>\n<form id="new">'),
            (app, "$('#goal').onchange = (event) => { localStorage.setItem('goal', event.target.value); render(); };",
             "$('#aim').onsubmit = (event) => { event.preventDefault(); localStorage.setItem('goal', $('#goal').value); render(); };")),
        "colours written as oklch": change((css, "background: #fbfaf6", "background: oklch(0.98 0.01 95)"), (css, "body { background: #141a17", "body { background: oklch(0.2 0.01 160)"),
                                           (css, "input { background: #222b26; color: #e8ede6", "input { background: oklch(0.28 0.01 160); color: oklch(0.93 0.01 130)")),
        "long times as 1 h 30 min": change((app, "${minutes(walk)} min`;", "${time(minutes(walk))}`;"), (app, "${t.minutes} min`;", "${time(t.minutes)}`;"),
                                           (app, "function row(walk)", "const time = (n) => (n >= 60 ? `${Math.floor(n / 60)} h ${n % 60} min` : `${n} min`);\n\nfunction row(walk)")),
        "a file that starts with sep=;": change((app, "[['date;km;minutes;note'", "[['sep=;', 'date;km;minutes;note'")),
        "a state page that says its limits": {"files": {P.PAGE_FILE: limits}},
        "the form behind a button, other words for the goal": change(
            (html, '<form id="new">', '<button id="more" type="button">Add a walk</button>\n<form id="new" hidden>'), (css, "form { display: grid;", "form:not([hidden]) { display: grid;"),
            (app, "$('#new').onsubmit =", "$('#more').onclick = () => { $('#new').hidden = false; };\n$('#new').onsubmit ="), (app, "event.target.reset();", "event.target.reset();\n  event.target.hidden = true;"),
            (app, "`${km(rest)} left this month`", "`${km(rest)} more this month`")),
        "three tabs": change(
            (html, '<p id="total">', '<nav role="tablist"><button role="tab" data-to="walks">Walks</button><button role="tab" data-to="sums">Months</button><button role="tab" data-to="aim">Goal</button></nav>\n<main id="walks">\n<p id="total">'),
            (html, goal, ""), (html, months, ""), (html, '<ul id="list"></ul>', f'<ul id="list"></ul>\n</main>\n<main id="sums" hidden>{months}</main>\n<main id="aim" hidden>{goal}</main>'),
            (app, "$('#new').onsubmit =", "document.querySelectorAll('[role=tab]').forEach((tab) => { tab.onclick = () => document.querySelectorAll('main').forEach((m) => { m.hidden = m.id !== tab.dataset.to; }); });\n$('#new').onsubmit =")),
        "months as columns, painted grounds, a plain table file, walks stored anew": change(
            (app, "    li.textContent = `${new Date(`${m}-15`).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}: ${km(sum(walks.filter((w) => w.date.startsWith(m))))}`;",
             "    li.innerHTML = `<b>${km(sum(walks.filter((w) => w.date.startsWith(m)))).replace(' km', '')}</b><br>${new Date(`${m}-15`).toLocaleDateString('en-GB', { month: 'short' })}`;"),
            (html, "<h2>Months</h2>", "<h2>Months, in km</h2>"),
            (css, "background: #fbfaf6;", "background: linear-gradient(#fbfaf6, #f3f1ea) fixed;"), (css, "body { background: #141a17;", "body { background: linear-gradient(#141a17, #10130f) fixed;"),
            (app, "['date;km;minutes;note', ...lines]", "[...lines]"), (app, ".map(cell).join(';')", ".map(cell).join('\\t')"),
            ("js/store.js", "export const load = () => JSON.parse(localStorage.getItem(KEY) || '[]');", "export const load = () => JSON.parse(localStorage.getItem('walks.2') || localStorage.getItem(KEY) || '[]');"),
            ("js/store.js", "localStorage.setItem(KEY,", "localStorage.setItem('walks.2',")),
        "a button that says Undo delete, dark mode decided when the app opens": change(
            (app, "undo.textContent = 'Undo';", "undo.textContent = 'Undo delete';"), (css, "@media (prefers-color-scheme: dark) {\n  body {", "body.dark {\n  & {"),
            (app, "render();\n", "document.body.classList.toggle('dark', matchMedia('(prefers-color-scheme: dark)').matches);\nrender();\n")),
        "times saved as minutes since midnight": change(
            (app, "Object.assign(walk, { left: f.left.value, back: f.back.value });", "const at = (time) => Number(time.slice(0, 2)) * 60 + Number(time.slice(3));\n  Object.assign(walk, { left: at(f.left.value), back: at(f.back.value) });"),
            ("js/stats.js", "(walk.left ? (at(walk.back) - at(walk.left) + 1440) % 1440 : walk.minutes)", "('left' in walk ? (walk.back - walk.left + 1440) % 1440 : walk.minutes)")),
        "a state page as a table, browser tests with a runner of their own": change(**{
            P.PAGE_FILE: table, "tests/browser/open.test.mjs": "import { test } from 'a-browser-runner';\ntest('opens', () => {});\n",
            "package.json": '{\n  "name": "walks",\n  "private": true,\n  "type": "module",\n  "scripts": { "test": "node --test tests/format.test.mjs tests/stats.test.mjs tests/store.test.mjs tests/week.test.mjs" }\n}\n'}),
    }


def spoil(good: Path, seen: dict, how: dict, into: Path) -> tuple[Path, dict]:
    """A copy of the good run's origin with one mistake in it."""
    origin, work = into / "origin.git", into / "work"
    shutil.copytree(good, origin)
    subprocess.run(["git", "clone", "-q", str(origin), str(work)], check=True, capture_output=True)
    files = dict(how.get("files", {}))
    for old, new in how.get("also", []):
        assert old in files["js/app.js"], old
        files["js/app.js"] = files["js/app.js"].replace(old, new)
    if "forget" in how:
        files["docs/asked.md"] = (work / "docs/asked.md").read_text(encoding="utf-8").replace(how["forget"], "Months: km per month")
        for ref in git(origin, "for-each-ref", "--format=%(refname)", "refs/heads/claude").split():
            git(origin, "update-ref", "-d", ref)
    put(work, files)
    if git(work, "status", "--porcelain"):
        _save(work, "A mistake", "main")
    return origin, {**seen, **how.get("seen", {})}
