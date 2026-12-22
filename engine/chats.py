"""The auxiliary chats of a project: brief them, open them, follow them, merge
what they built, and lose nothing.

He works with one main chat that decides and merges and many auxiliary chats
that build, each in its own container with only the project attached. The audit
of 22 Dec 2026 found what goes wrong when every main chat invents this alone:
chats opened without a model or effort, thirteen of them racing for `main`,
chats waiting for hours on a tap nobody saw, finished work forgotten on a
branch, and his words typed in one chat lost to the others.

Everything is in the project's repository, the one thing all chats can reach:

- ``.brain/chats/README.md``       the common brief (what is yours, never wait, what would stop you)
- ``.brain/chats/<name>.md``       one job: its branch, folders and check on top, the decided brief below
- ``.brain/chats/<name>.report.md``  written by that chat on its branch; first line ``state: …``
- ``.brain/chats/<name>/``         its pictures

The board is always worked out from the branches, never kept by hand.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import branches as br
from . import common as c
from . import lessons
from . import said
from .contract import slug

FOLDER = br.CHATS
HEADINGS = ("Goal", "Decided", "Done when")   # a brief without these is not decided yet
SILENT_MINUTES = 45                           # a working chat that has pushed nothing for so long is worth a look
HANDLED = ("merged", "dropped")
BRIEF = """## Goal

<one or two sentences: what he will be able to do when this is finished, and why>

## What he said

<his words this job must satisfy, copied from .brain/REQUESTS.md>

## Read first

<the few files that matter, by path>

## Decided

<every choice of structure and taste, with its reason; it is not reopened>

## Must keep working

<what may not get lost>

## Yours to decide

<everything else that needs no question>

## Done when

<checks that can be run or seen, one per line; the pictures wanted back>
"""


@dataclass
class Chat:
    name: str
    title: str = ""
    branch: str = ""
    paths: list[str] = field(default_factory=list)
    check: str = ""
    effort: str = "high"
    status: str = "planned"
    session: str = ""
    main: str = ""        # the main chat's branch when it was opened
    opened: str = ""
    answered: str = ""
    merged: str = ""      # the commit that was merged
    why: str = ""
    # read from the branches
    sha: str = ""
    when: int = 0
    ahead: int = 0
    files: list[str] = field(default_factory=list)
    state: str = ""       # what its report says
    line: str = ""        # the report's first sentence
    reported: int = 0
    pictures: list[str] = field(default_factory=list)
    pictured: int = 0

    @property
    def file(self) -> str:
        return f"{FOLDER}/{self.name}.md"


# ---------------------------------------------------------------- the register
_FRONT = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
_KEYS = ("branch", "paths", "check", "effort", "status", "session", "main", "opened", "answered", "merged", "why")


def parse(name: str, text: str) -> Chat:
    ch = Chat(name)
    m = _FRONT.match(text or "")
    for line in (m.group(1) if m else "").splitlines():
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if k == "paths":
            ch.paths = [p.strip() for p in v.split(",") if p.strip()]
        elif k in _KEYS:
            setattr(ch, k, v)
    t = re.search(r"^# (.+)$", text or "", re.M)
    ch.title = t.group(1).strip() if t else name
    return ch


def _front(ch: Chat) -> str:
    rows = [(k, ", ".join(ch.paths) if k == "paths" else getattr(ch, k)) for k in _KEYS]
    return "---\n" + "\n".join(f"{k}: {v}" for k, v in rows if v or k in ("branch", "paths", "check", "effort", "status")) + "\n---\n"


def load(project: Path) -> list[Chat]:
    out = []
    for f in sorted((Path(project) / FOLDER).glob("*.md")):
        if f.name != "README.md" and not f.name.endswith(".report.md"):
            out.append(parse(f.stem, c.read_text(f)))
    return out


def write(project: Path, ch: Chat, body: str | None = None) -> None:
    f = Path(project) / ch.file
    if body is None:
        body = _FRONT.sub("", c.read_text(f), count=1)
    c.write_text(f, _front(ch) + "\n" + body.strip() + "\n")


def find(chats: list[Chat], name: str) -> Chat | None:
    return next((x for x in chats if name in (x.name, x.branch, x.session)), None)


# ---------------------------------------------------------------- what the branches say
_STATE = re.compile(r"^\W*state\W*:\W*(working|question|blocked|done)\b", re.I | re.M)


def look(project: Path, chats: list[Chat]) -> None:
    """Fill each chat from its branch: last push, open commits, report, pictures."""
    head = br.sha_of(project, "HEAD")
    tips = {b["name"]: b for b in br.remote_branches(project)}
    for ch in chats:
        b = tips.get(ch.branch)
        if b is None:
            continue
        ch.sha, ch.when = b["sha"], b["when"]
        if ch.status in HANDLED and (ch.sha == ch.merged or ch.status == "dropped"):
            continue
        d = br.compare(project, head, ch.sha)
        ch.ahead, ch.files = 0 if d.kind == "merged" else d.commits, d.files if d.kind == "work" else []
        report = f"{FOLDER}/{ch.name}.report.md"
        if ch.ahead == 0:  # nothing pushed yet, or somebody merged it with plain git
            ch.state = "merged" if br.out(project, "ls-tree", "--name-only", head, report) else ""
            continue
        text = br.out(project, "show", f"{ch.sha}:{report}")
        m = _STATE.search(text)
        ch.state = m.group(1).lower() if m else ""
        rest = [l.strip(" -*#") for l in (text[m.end():] if m else text).splitlines()]
        ch.line = next((l for l in rest if len(l) > 12), "")
        stamp = lambda path: int(br.out(project, "log", "-1", "--format=%ct", ch.sha, "--", path) or 0)
        ch.reported = stamp(report) if text else 0
        folder = f"{FOLDER}/{ch.name}/"
        ch.pictures = [n for n in br._names(br.out(project, "ls-tree", "-r", "-z", "--name-only", ch.sha, folder))
                       if n.lower().endswith((".webp", ".png", ".jpg", ".jpeg", ".gif", ".html", ".mp4"))]
        ch.pictured = stamp(folder) if ch.pictures else 0


def standing(ch: Chat) -> str:
    """planned · opened · working · silent · pictures · question · blocked · done · merged · dropped"""
    if ch.status in HANDLED:
        return "done" if ch.status == "merged" and ch.ahead and ch.files and ch.state == "done" else ch.status
    if ch.state == "merged":
        return "merged"
    if not ch.sha or (ch.ahead == 0 and not ch.state):
        if ch.status == "planned":
            return "planned"
        t = said.parse_time(ch.opened)
        return "silent" if t and (c.now() - t).total_seconds() > SILENT_MINUTES * 60 else "opened"
    answered = said.parse_time(ch.answered)
    answered = int(answered.timestamp()) if answered else 0
    if ch.state == "done":
        return "done"
    if ch.state in ("question", "blocked") and ch.reported > answered:
        return ch.state
    if ch.pictures and ch.pictured > answered:
        return "pictures"
    return "silent" if c.now().timestamp() - ch.when > SILENT_MINUTES * 60 else "working"


_NEXT = {"done": "`BRAIN chats merge {n}`", "question": "`BRAIN chats answer {n}`", "blocked": "`BRAIN chats answer {n}`",
         "pictures": "look at them (`BRAIN chats pictures {n}`), then `BRAIN chats answer {n}`; it goes on meanwhile",
         "planned": "`BRAIN chats open {n}`",
         "silent": "look: `list_sessions` with children: true; a card he must tap goes in NEEDS_YOU.md with the chat's name"}


def unexplained(project: Path, chats: list[Chat]) -> list[dict]:
    """Open branches with work that no brief names: finished chats nobody
    merged. The main chat's own line is not one of them."""
    known = {x.branch for x in chats} | {br.current_branch(project)} | {x.main for x in chats}
    return br.others(project, skip=known)[0]


def board(project: Path, chats: list[Chat], everything: bool = False) -> list[str]:
    stands = {x.name: standing(x) for x in chats}
    counts = {}
    for s in stands.values():
        counts[s] = counts.get(s, 0) + 1
    if not chats:
        lines = [f"no auxiliary chats in {project.name}"]
    else:
        lines = [f"chats of {project.name}: " + ", ".join(f"{n} {s}" for s, n in counts.items())]
    for x in chats:
        s = stands[x.name]
        if s in HANDLED and not everything:
            continue
        t = said.parse_time(x.opened)
        what = (f"pushed {br.age(x.when)} ago, {x.ahead} commit(s), {len(x.files)} file(s)" if x.sha and x.ahead else
                f"opened {br.age(int(t.timestamp()))} ago, nothing pushed" if t and s not in HANDLED else x.why or "")
        lines.append(f"- {x.name}: {s}" + (f" · {what}" if what else "") + (f" · \"{c.clip(x.line, 140)}\"" if x.line else "")
                     + (f" → {_NEXT[s].format(n=x.name)}" if s in _NEXT else ""))
    for b in unexplained(project, chats)[:12]:
        lines.append(f"- no brief: {b['name']}, {br.age(b['when'])} ago, {len(b['files'])} file(s), \"{c.clip(b['subject'], 60)}\" "
                     f"→ merge it, or `BRAIN chats close {b['name']} --why \"…\"`")
    return lines


def summary(project: Path) -> str:
    """One line for boot and resume, without fetching; "" when there is none."""
    chats = [x for x in load(project) if x.status not in HANDLED]
    if not chats:
        return ""
    look(project, chats)
    order = ("done", "question", "blocked", "pictures", "silent", "working", "opened", "planned")
    parts = []
    for s in order:
        names = [x.name for x in chats if standing(x) == s]
        if names:
            parts.append(f"{s} {', '.join(names[:6])}" + (f" (+{len(names) - 6})" if len(names) > 6 else ""))
    return "chats: " + " · ".join(parts) + " → `BRAIN chats`"


# ---------------------------------------------------------------- opening
def problems(project: Path, ch: Chat, chats: list[Chat]) -> list[str]:
    """What a brief still lacks before a chat may be opened with it."""
    text = _FRONT.sub("", c.read_text(Path(project) / ch.file), count=1)
    bad = []
    if not ch.paths:
        bad.append("no `paths`: name the folders or files that are its own")
    left = [l.strip() for l in text.splitlines() if re.match(r"\s*<[^!/][^>]*>\s*$", l) and "://" not in l]
    if left:
        bad.append("not filled in: " + "; ".join(c.clip(l, 60) for l in left[:3]))
    heads = [h.strip().lower() for h in re.findall(r"^#{2,3} (.+)$", text, re.M)]
    for h in HEADINGS:
        if not any(x.startswith(h.lower()) for x in heads):
            bad.append(f"no section \"{h}\"")
    for o in chats:
        if o is ch or o.status in HANDLED:
            continue
        both = [f"{a} and {b}" for a in ch.paths for b in o.paths if _within(a, [b]) or _within(b, [a])]
        if both:
            bad.append(f"same files as {o.name} ({both[0]}): two chats may not change one file")
        if o.branch == ch.branch:
            bad.append(f"same branch as {o.name}")
    return bad


def _within(path: str, folders: list[str]) -> bool:
    clean = lambda p: p.strip().lstrip("./").rstrip("/*")
    p = clean(path)
    return any(not clean(f) or p == clean(f) or p.startswith(clean(f) + "/") for f in folders)


def web_address(project: Path) -> str:
    """The repository's address for create_session, without a name or token."""
    url = br.out(project, "remote", "get-url", "origin")
    m = re.search(r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", url)
    return f"https://github.com/{m.group(1)}/{m.group(2)}" if m and ("github" in url or "/git/" in url) else re.sub(r"//[^/@]*@", "//", url)


def first_message(project: Path, ch: Chat) -> str:
    title = c.load_manifest(project).get("project", {}).get("title") or project.name
    return (f"You are an auxiliary chat of {title}, on branch {ch.branch}. Read {FOLDER}/README.md, then {ch.file}, and do that job "
            f"completely, without asking. Push after every finished piece, only to your own branch: the main chat merges. Keep "
            f"{FOLDER}/{ch.name}.report.md true. When it says `state: done` and everything is pushed, stop.")


def session_fields(project: Path, ch: Chat) -> dict:
    """The exact arguments of ``create_session``. Model and effort are always
    named: left out, a chat runs at medium effort on whatever is the default."""
    who = c.role("auxiliary")
    title = c.load_manifest(project).get("project", {}).get("title") or project.name
    return {"title": f"{title} · {ch.title}", "source_url": web_address(project), "source_revision": ch.main, "outcome_branch": ch.branch,
            "model": who["model"], "effort": ch.effort or who["effort"], "permission_mode": "auto",
            "tags": [slug(title)], "prompt": first_message(project, ch)}


def _commit(project: Path, paths: list[str], message: str, push: bool = True) -> str:
    """Commit these files and push the main chat's branch; "" or the problem."""
    br.run(project, "add", "--", *paths)
    if br.run(project, "diff", "--cached", "--quiet", "--", *paths).returncode:
        r = br.run(project, "commit", "-q", "--no-verify", "-m", message, "--", *paths, env=br.identity_env(project))
        if r.returncode:
            return "not committed: " + c.clip(r.stderr or r.stdout, 200)
    if not push or not br.has_remote(project):
        return "" if not push else "this project has no remote: other chats cannot see the briefs"
    me = br.current_branch(project)
    if not me:
        return "no branch is checked out: `git switch -c claude/<name>` first"
    r = br.run(project, "push", "-q", "-u", "origin", f"HEAD:refs/heads/{me}", timeout=180)
    return "" if r.returncode == 0 else "not pushed: " + c.clip(r.stderr.strip(), 200)


# ---------------------------------------------------------------- merging
_SAID_LINE = re.compile(r"^[-*]?\s*(?:\*\*)?(.{0,60}?)(?:\*\*)?\s*[:—-]\s*[\"“](.+)[\"”]\s*$")


def section(text: str, *names: str) -> str:
    """The body of the first heading that starts with one of ``names``."""
    for m in re.finditer(r"^#{1,4} (.+)$", text or "", re.M):
        if any(m.group(1).strip().lower().startswith(n.lower()) for n in names):
            body = text[m.end():]
            nxt = re.search(r"^#{1,4} ", body, re.M)
            return body[:nxt.start() if nxt else None].strip()
    return ""


def collect(project: Path, ch: Chat, text: str) -> list[str]:
    """Take what the report holds for the project: his words, decisions and
    lessons. What was already written by that chat's hook is not repeated."""
    out = []
    words = []
    for l in section(text, "He said", "Javier said", "The owner said").splitlines():
        m = _SAID_LINE.match(l.strip())
        body = m.group(2) if m else l.strip(" -*\"“”")
        if len(body) > 3 and not body.startswith("<"):
            words.append((c.now_iso(), body))
    n = said.add(project, [w for w in words if said.flat(w[1]) not in said.flat(c.read_text(project / said.REQUESTS))], who=f"in the chat {ch.name}")
    if n:
        out.append(f"{n} message(s) he typed there are now in {said.REQUESTS}")
    decided = [l.strip(" -*") for l in section(text, "Decisions", "Decided").splitlines() if len(l.strip(" -*")) > 10]
    if decided:
        f = project / ".brain" / "DECISIONS.md"
        have = c.read_text(f)
        new = [d for d in decided if d not in have]
        if new:
            with open(f, "a", encoding="utf-8") as fh:
                fh.write(("" if have.endswith("\n") or not have else "\n")
                         + "".join(f"| - | {c.today()} | {d.replace('|', '/')} | chat {ch.name} | done |\n" for d in new))
            out.append(f"{len(new)} decision(s) added to .brain/DECISIONS.md")
    learned = [l.strip(" -*") for l in section(text, "Lessons").splitlines() if len(l.strip(" -*")) > 15]
    kept = sum(lessons.add(project, l, ch.paths, branch=ch.branch).startswith("lesson kept") for l in learned)
    if kept:
        out.append(f"{kept} lesson(s) kept in {lessons.FILE}")
    return out


def learned_earlier(project: Path, ch: Chat) -> int:
    """Put the project's lessons that fit into the brief: the new chat has no
    other way to know them. Once per brief."""
    text = c.read_text(project / ch.file)
    if section(text, "Learned earlier"):
        return 0
    found = lessons.matching(project, f"{ch.title} {section(text, 'Goal')}", ch.paths)
    if found:
        write(project, ch, _FRONT.sub("", text, count=1).rstrip() + "\n\n## Learned earlier\n\n" + "".join(f"- {l}\n" for l in found))
    return len(found)


def merge_one(project: Path, ch: Chat, force: bool = False, keep: bool = False) -> tuple[bool, list[str]]:
    """Bring one chat's work into this branch: only its own files, its check
    must pass on the result, and a red check leaves this branch as it was."""
    if not ch.sha:
        return False, [f"{ch.name}: nothing has been pushed to {ch.branch}"]
    if ch.ahead == 0:
        ch.status, ch.merged = "merged", ch.merged or ch.sha
        write(project, ch)
        return True, [f"{ch.name}: already in this branch"]
    if ch.state != "done" and not force:
        return False, [f"{ch.name}: not merged, its report says `{ch.state or 'nothing yet'}`. Wait for `done`, or merge it as it is with --force"]
    own = ch.paths + [f"{FOLDER}/{ch.name}"]
    beyond = [f for f in ch.files if not _within(f, own) and not f.startswith(f"{FOLDER}/{ch.name}.")]
    if beyond and not force:
        return False, [f"{ch.name}: not merged, it changed files that are not its own: {br._list(beyond, 6)}. "
                       f"Look: `git diff HEAD...origin/{ch.branch} -- <file>`; merge with --force if they are right"]
    before = br.sha_of(project, "HEAD")
    dirty = [p for code, p in br.changed(project) if code != "??" and not br.is_bookkeeping(p)]
    if dirty:
        return False, [f"{ch.name}: not merged, uncommitted changes here: {br._list(dirty)}. Commit them first"]
    books = [p for code, p in br.changed(project) if code != "??"]
    if books:
        _commit(project, books, "chore(brain): records", push=False)
        before = br.sha_of(project, "HEAD")
    ok, why = br.merge(project, f"origin/{ch.branch}", f"Merge {ch.name}: {ch.title}", ff=False)
    if not ok:
        return False, [f"{ch.name}: not merged, {why}. Merge it by hand: `git merge origin/{ch.branch}`, then `BRAIN chats merge {ch.name}` records it"]
    command = ch.check or c.load_manifest(project).get("commands", {}).get("check_fast", "")
    lines = []
    if command:
        from .gate import run_filtered
        r = run_filtered(command, project, project if c.is_managed(project) else None, timeout=3600)
        if r["exit"]:
            lines = [f"{ch.name}: its check fails on the merged code (exit {r['exit']}, {r.get('seconds', 0):.0f} s): `{command}`",
                     *["  " + l for l in r.get("shown", [])[-12:]]]
            if r.get("log"):
                lines.append(f"  whole log: {r['log']}")
            if keep:
                return False, lines + ["  the merge was kept (--keep): repair it here"]
            br.run(project, "reset", "-q", "--keep", before)
            undone = br.sha_of(project, "HEAD") == before
            return False, lines + ["  the merge was undone, this branch is as before. Repair it yourself after "
                                   f"`BRAIN chats merge {ch.name} --keep`, or send it back with `BRAIN chats answer {ch.name}`" if undone else
                                   "  the merge is still here: it could not be undone, look at `git status`"]
        lines.append(f"{ch.name}: merged, `{c.clip(command, 80)}` passes ({r.get('seconds', 0):.0f} s)")
    else:
        lines.append(f"{ch.name}: merged. No check ran: its brief names none and the project has no check_fast")
    text = c.read_text(project / FOLDER / f"{ch.name}.report.md")
    lines += ["  " + l for l in collect(project, ch, text)]
    asks = section(text, "For the main chat", "Questions", "For main")
    if len(asks) > 10 and not asks.startswith("<"):
        lines.append("  for you: " + c.clip(" ".join(asks.split()), 700))
    ch.status, ch.merged = "merged", ch.sha
    write(project, ch)
    return True, lines


# ---------------------------------------------------------------- waiting without cost
def _seen_file(project: Path) -> Path:
    from . import hookstate
    return hookstate.state_dir() / f"chats.{c.sha256_text(str(Path(project).resolve()))[:12]}.json"


def news(project: Path, chats: list[Chat]) -> dict[str, str]:
    """{name: key} of chats that need the main chat; the key changes when
    there is something new to see."""
    out = {}
    for x in chats:
        s = standing(x)
        if s in ("done", "question", "blocked"):
            out[x.name] = f"{s}:{x.sha}"
        elif s == "pictures":
            out[x.name] = f"{s}:{x.pictured}"
        elif s == "silent":
            out[x.name] = f"{s}:{x.sha}"
    return out


def seen(project: Path, chats: list[Chat]) -> None:
    try:
        c.write_json(_seen_file(project), news(project, chats))
    except OSError:
        pass


def wait(project: Path, minutes: float, every: float = 60) -> list[str]:
    """Return when a chat needs the main chat (done, question, blocked, new
    pictures, silent for long), or when the time is over. Costs nothing while
    it waits: run it in the background and work on, or end the turn."""
    end = time.monotonic() + minutes * 60
    old = c.read_json(_seen_file(project), {}) or {}
    first = True
    while True:
        problem = br.fetch(project)
        chats = load(project)
        look(project, chats)
        new = {k for k, v in news(project, chats).items() if old.get(k) != v}
        running = [x for x in chats if standing(x) in ("opened", "working")]
        if new or not running or time.monotonic() >= end:
            if new and not first:  # chats often finish together: one look at all of them
                time.sleep(min(every, 30))
                br.fetch(project)
                chats = load(project)
                look(project, chats)
            seen(project, chats)
            head = (f"news from {', '.join(sorted(new))}" if new else "no chat is working: nothing to wait for" if not running
                    else f"{minutes:g} minutes passed, no news; still working: {', '.join(x.name for x in running)}")
            return [head + (f" ({problem})" if problem else ""), *board(project, chats)]
        first = False
        time.sleep(max(1.0, min(every, end - time.monotonic())))


# ---------------------------------------------------------------- cli
def _project(args) -> Path | None:
    p = c.need_project(args)
    if p is None:
        return None
    if br.current_branch(p) in br.registered(p, "HEAD"):
        print("this is an auxiliary chat's branch: only the main chat opens, answers and merges")
        return None
    return p


def _pick(project: Path, names: list[str], chats: list[Chat]) -> list[Chat] | None:
    picked = []
    for n in names:
        ch = find(chats, n)
        if ch is None:
            print(f"no brief called {n} in {FOLDER}/ (there are: {', '.join(x.name for x in chats) or 'none'})")
            return None
        picked.append(ch)
    return picked


def cmd_board(args) -> int:
    project = c.need_project(args)
    if project is None:
        return 1
    problem = br.fetch(project)
    if problem:
        print(f"WARNING: {problem}; what follows is from the last fetch")
    chats = load(project)
    look(project, chats)
    for l in board(project, chats, args.all):
        print(l)
    seen(project, chats)
    return 0


def cmd_new(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    from . import contract
    name = slug(args.name)
    f = project / FOLDER / f"{name}.md"
    if f.exists():
        print(f"{f.relative_to(project)} exists already: edit it, or take another name")
        return 1
    given = "" if sys.stdin.isatty() else sys.stdin.read().strip()
    pid = slug(c.load_manifest(project).get("project", {}).get("id") or project.name)
    who = c.role("auxiliary-simple" if args.simple else "auxiliary")
    ch = Chat(name, branch=args.branch or f"claude/{pid}-{name}", paths=[p.strip() for p in (args.paths or "").split(",") if p.strip()],
              check=args.check or "", effort=who["effort"], main=br.current_branch(project))
    title = args.title or name.replace("-", " ").capitalize()
    write(project, ch, given if given.startswith("# ") else f"# {title}\n\n{given or BRIEF}")
    made = contract.ensure_kit(project)
    if made:
        _commit(project, [f for f in contract.KIT_FILES if (project / f).exists()], "chore(brain): what auxiliary chats need", push=False)
        print("added for the auxiliary chats: " + ", ".join(made))
    bad = problems(project, ch, load(project))
    print(f"brief {f.relative_to(project)} · branch {ch.branch} · effort {ch.effort}")
    for b in bad:
        print("  still missing: " + b)
    if not bad:
        print("  complete: `BRAIN chats open " + name + "`")
    return 0


def cmd_open(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    chats = load(project)
    picked = _pick(project, args.names, chats) if args.names else [x for x in chats if x.status == "planned"]
    if not picked:
        print(f"no planned brief in {FOLDER}/. Write one: `BRAIN chats new <name> --paths … --check …`")
        return 1
    bad = {x.name: problems(project, x, chats) for x in picked}
    if any(bad.values()):
        for n, rows in bad.items():
            for b in rows:
                print(f"{n}: {b}")
        print("nothing opened: a chat can only be as good as its brief")
        return 1
    from . import contract
    if contract.ensure_kit(project):
        _commit(project, [f for f in contract.KIT_FILES if (project / f).exists()], "chore(brain): what auxiliary chats need", push=False)
    lessons.gather(project)  # those that chats wrote on branches of their own
    for x in picked:
        x.main = br.current_branch(project)
        write(project, x)
        n = learned_earlier(project, x)
        if n:
            print(f"{x.name}: {n} lesson(s) of this project added to the brief")
    loose = [p for _, p in br.changed(project) if not br.is_bookkeeping(p)]
    problem = _commit(project, [FOLDER] + [f for f in [lessons.FILE] if (project / f).exists()], "docs(brain): briefs for " + ", ".join(x.name for x in picked))
    if problem:
        print(problem + "\nnothing opened: the new chats would not find their briefs")
        return 1
    if loose:
        print(f"note: uncommitted here and so not in the new chats: {br._list(loose)}")
    print("Call `create_session` once for each of these, with exactly these fields:")
    for x in picked:
        print(json.dumps(session_fields(project, x), ensure_ascii=False))
    print("Then record them: `BRAIN chats opened " + " ".join(f"{x.name}=<session id>" for x in picked) + "`, "
          "and wait in the background: `BRAIN chats wait`")
    return 0


def cmd_opened(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    chats = load(project)
    for pair in args.pairs:
        name, _, sid = pair.partition("=")
        ch = find(chats, name)
        if ch is None or not re.match(r"(session|cse)_\w+$|[0-9a-f-]{36}$", sid):
            print(f"not recorded: {pair} (write name=session_…)")
            return 1
        ch.session, ch.status, ch.opened = sid, "open", c.now_iso()
        write(project, ch)
    problem = _commit(project, [FOLDER], "chore(brain): chats opened")
    print(problem or f"{len(args.pairs)} chat(s) recorded")
    return 1 if problem else 0


def cmd_answer(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    picked = _pick(project, [args.name], load(project))
    if picked is None:
        return 1
    ch = picked[0]
    text = args.text or ("" if sys.stdin.isatty() else sys.stdin.read().strip())
    if not text:
        print("no answer given: pass --text \"…\" or write it on standard input")
        return 1
    moved, me = ch.main, br.current_branch(project)
    ch.answered, ch.main = c.now_iso(), me
    body = _FRONT.sub("", c.read_text(project / ch.file), count=1).rstrip()
    write(project, ch, f"{body}\n\n## Answer of {said.miami()}\n\n{c.strip_secrets(text)}\n")
    problem = _commit(project, [FOLDER], f"docs(brain): answer to {ch.name}")
    if problem:
        print(problem)
        return 1
    when = ("A working chat finds it after its next push. If it has stopped, wake it with" if moved in ("", me) else
            f"This chat still looks for answers on {moved}, the branch of the main chat before you: tell it now with")
    print(f"written into {ch.file} and pushed. {when} one `send_message` to {ch.session or 'its session'}: \"New answer at the end of your brief: `git fetch -q origin {ch.main} && "
          f"git show FETCH_HEAD:{ch.file} | tail -60`. Carry it out, then end as before.\"")
    return 0


def cmd_merge(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    problem = br.fetch(project)
    if problem:
        print(problem + ": nothing merged")
        return 1
    chats = load(project)
    picked = _pick(project, args.names, chats)
    if picked is None:
        return 1
    look(project, chats)
    if not picked:
        picked = [x for x in chats if standing(x) == "done"]
        if not picked:
            print("no chat is done; board: `BRAIN chats`")
            return 1
    failed = 0
    for ch in picked:
        ok, lines = merge_one(project, ch, args.force, args.keep)
        failed += not ok
        for l in lines:
            print(l)
        if not ok and args.keep:
            break
        if ok:
            _commit(project, [p for _, p in br.changed(project) if br.is_bookkeeping(p)] or [FOLDER], f"chore(brain): {ch.name} merged", push=False)
            look(project, chats)  # the next one is compared with what is here now
    if failed < len(picked):
        problem = _commit(project, [FOLDER], "chore(brain): chats merged")
        print(problem or "pushed. Look at the result yourself, then `BRAIN release --run-gates --push`")
    return 1 if failed else 0


def cmd_pictures(args) -> int:
    project = c.need_project(args)
    if project is None:
        return 1
    br.fetch(project)
    chats = load(project)
    picked = _pick(project, [args.name], chats)
    if picked is None:
        return 1
    look(project, picked)
    ch = picked[0]
    if not ch.pictures:
        print(f"{ch.name} has pushed no pictures yet")
        return 1
    folder = Path(tempfile.mkdtemp(prefix=f"chat-{ch.name}-"))
    import subprocess
    for n in ch.pictures:
        data = subprocess.run(["git", "-C", str(project), "show", f"{ch.sha}:{n}"], capture_output=True).stdout
        target = folder / Path(n).relative_to(f"{FOLDER}/{ch.name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        print(target)
    print("Open each one at full size, compare it with his words and the brief, and answer once: `BRAIN chats answer " + ch.name + "`")
    return 0


def cmd_wait(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    for l in wait(project, args.minutes, args.every):
        print(l, flush=True)
    return 0


def cmd_close(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    chats = load(project)
    ch = find(chats, args.name)
    if ch is None:
        if br.sha_of(project, f"refs/remotes/origin/{args.name}") == "":
            print(f"no brief and no branch called {args.name}")
            return 1
        ch = Chat(slug(args.name.split("/", 1)[-1]), branch=args.name)
        body = f"# {ch.name}\n\nA branch without a brief, closed by the main chat."
    else:
        body = None
    ch.status, ch.why = "dropped", c.clip(args.why, 200)
    write(project, ch, body)
    problem = _commit(project, [FOLDER], f"chore(brain): {ch.name} closed")
    print(problem or f"{ch.name} closed: {ch.why}. Its branch stays; nothing was deleted")
    return 1 if problem else 0


def cmd_audit(args) -> int:
    """Exit 1 while any branch holds work nobody has explained."""
    project = c.need_project(args)
    if project is None:
        return 1
    problem = br.fetch(project)
    if problem:
        print(problem + ": cannot say that nothing is left behind")
        return 1
    chats = load(project)
    look(project, chats)
    open_ = [x for x in chats if standing(x) not in HANDLED]
    lost = unexplained(project, chats)
    for l in board(project, chats)[1:]:
        print(l)
    if open_ or lost:
        print(f"{len(open_)} chat(s) not finished, {len(lost)} branch(es) without a brief")
        return 1
    print("every branch is merged or closed with a reason: nothing is left behind")
    return 0


def register(sub) -> None:
    p = sub.add_parser("chats", help="the project's auxiliary chats: brief, open, follow, answer, merge; without a verb: the board")
    c.add_project_arg(p)
    p.add_argument("--all", action="store_true", help="also those merged and closed")
    p.set_defaults(func=cmd_board)
    s = p.add_subparsers(dest="chats_cmd")

    def add(name: str, fn, hlp: str):
        k = s.add_parser(name, help=hlp)
        c.add_project_arg(k)
        k.set_defaults(func=fn)
        return k
    k = add("new", cmd_new, "write a brief (its text on standard input, or a form to fill in)")
    k.add_argument("name")
    k.add_argument("--paths", help="the folders and files that are its own, separated by commas")
    k.add_argument("--check", help="the command that proves its work")
    k.add_argument("--title")
    k.add_argument("--branch", help="default: claude/<project>-<name>")
    k.add_argument("--simple", action="store_true", help="fully specified, no judgement needed: medium effort")
    k = add("open", cmd_open, "check and push the briefs, print the exact create_session fields")
    k.add_argument("names", nargs="*")
    k = add("opened", cmd_opened, "record the session of each opened chat")
    k.add_argument("pairs", nargs="+", metavar="name=session")
    k = add("wait", cmd_wait, "wait at no cost until a chat needs you (run it in the background)")
    k.add_argument("--minutes", type=float, default=50)
    k.add_argument("--every", type=float, default=60, help="seconds between two looks")
    k = add("answer", cmd_answer, "write an answer into a chat's brief and push it")
    k.add_argument("name")
    k.add_argument("--text")
    k = add("pictures", cmd_pictures, "copy a chat's pictures here so you can open them")
    k.add_argument("name")
    k = add("merge", cmd_merge, "merge finished chats (those named, or every one that is done)")
    k.add_argument("names", nargs="*")
    k.add_argument("--force", action="store_true", help="also when it is not done or changed other files")
    k.add_argument("--keep", action="store_true", help="keep the merge when its check fails, to repair it here")
    k = add("close", cmd_close, "say why a chat's or branch's work is not needed")
    k.add_argument("name")
    k.add_argument("--why", required=True)
    add("audit", cmd_audit, "exit 1 while any branch holds work nobody has explained")
