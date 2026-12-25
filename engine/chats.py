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
import signal
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import branches as br
from . import common as c
from . import lessons
from . import said
from . import week
from .contract import slug
from .detect import BEST_COMPACTION, WINDOW, window_note

FOLDER = br.CHATS
HEADINGS = ("Goal", "Decided", "Done when")   # a brief without these is not decided yet
SILENT_MINUTES = 45                           # a working chat that has pushed nothing for so long is worth a look
OPENING_SECONDS = 60  # the commit that notes a chat as opened comes a moment after the time it notes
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
    model: str = ""       # only when he named one; else the role's
    effort: str = "high"
    status: str = "planned"
    session: str = ""
    main: str = ""        # the main chat's branch when it was opened
    opened: str = ""
    answered: str = ""
    merged: str = ""      # the commit that was merged
    closed: str = ""      # the commit its branch was at when it was closed
    why: str = ""
    began: str = ""       # opened a second time: the commit an earlier chat had left its branch at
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
    again: bool = False   # merged or closed, and after that it pushed work, or a report with something new for the main chat

    @property
    def file(self) -> str:
        return f"{FOLDER}/{self.name}.md"


# ---------------------------------------------------------------- the register
_FRONT = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
_KEYS = ("branch", "paths", "check", "model", "effort", "status", "session", "main", "opened", "answered", "merged", "closed", "why", "began")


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
        end = {"merged": ch.merged, "dropped": ch.closed}.get(ch.status, "")
        if ch.status in HANDLED and (ch.sha == end or (ch.status == "dropped" and not end)):  # an older brief does not say where it was closed
            continue
        d = br.compare(project, head, ch.sha)
        ch.ahead, ch.files = 0 if d.kind == "merged" else d.commits, d.files if d.kind == "work" else []
        report = f"{FOLDER}/{ch.name}.report.md"
        if ch.ahead == 0:  # nothing pushed since, or somebody merged it with plain git
            ch.state = "merged" if ch.sha != ch.merged and br.out(project, "ls-tree", "--name-only", head, report) else ""
            continue
        text = br.out(project, "show", f"{ch.sha}:{report}")
        m = _STATE.search(text)
        ch.state = m.group(1).lower() if m else ""
        if ch.status in HANDLED:
            was = br.out(project, "show", f"{end}:{report}")
            since = br._names(br.out(project, "diff", "--name-only", "-z", end, ch.sha)) if ch.status == "dropped" else ch.files
            ch.again = _news_in(text) != _news_in(was) or any(not br.is_bookkeeping(f) for f in since)
            if text == was:  # new files under the report from before: it is at work again
                ch.state = "working"
        if ch.began and text and text == br.out(project, "show", f"{ch.began}:{report}"):
            text, m, ch.state = "", None, "working"  # the report of the chat before it, which the new one has not touched
        rest = [l.strip(" -*#") for l in (text[m.end():] if m else text).splitlines()]
        ch.line = next((l for l in rest if len(l) > 12), "")
        stamp = lambda path: int(br.out(project, "log", "-1", "--format=%ct", ch.sha, "--", path) or 0)
        ch.reported = stamp(report) if text else 0
        folder = f"{FOLDER}/{ch.name}/"
        ch.pictures = [n for n in br._names(br.out(project, "ls-tree", "-r", "-z", "--name-only", ch.sha, folder))
                       if n.lower().endswith((".webp", ".png", ".jpg", ".jpeg", ".gif", ".html", ".mp4"))]
        if ch.began and ch.pictures:
            ch.pictures = [n for n in ch.pictures if n in set(br._names(br.out(project, "diff", "--name-only", "-z", ch.began, ch.sha, "--", folder)))]
        ch.pictured = stamp(folder) if ch.pictures else 0


def _news_in(report: str) -> tuple:
    """What a report holds for the main chat: its state while it waits, and the
    parts that are taken in or shown at a merge."""
    m = _STATE.search(report or "")
    waits = m.group(1).lower() if m and m.group(1).lower() in ("question", "blocked") else ""
    return waits, *(section(report, n) for n in ("For the main chat", "Questions", "He said", "Decisions", "Lessons"))


def _time(iso: str) -> int:
    t = said.parse_time(iso)
    return int(t.timestamp()) if t else 0


def standing(ch: Chat) -> str:
    """planned · opened · working · silent · pictures · question · blocked · done · by hand · merged · dropped

    What the main chat said last counts: a chat that was sent back is at work
    again, whatever its old report says. So is one that pushed new files or a
    new report after it was merged or closed: he may have written there.
    ``by hand``: its commits are in this branch, but its check, decisions and
    lessons were never taken in."""
    if ch.status in HANDLED and not ch.again:
        return ch.status
    if ch.state == "merged":
        return "by hand"
    answered, now = _time(ch.answered), c.now().timestamp()
    if not ch.sha or (ch.ahead == 0 and not ch.state) or (ch.status == "open" and ch.sha == ch.began):
        if ch.status == "planned":
            return "planned"
        since = max(_time(ch.opened), answered)
        return "silent" if since and now - since > SILENT_MINUTES * 60 else "opened"
    if ch.state == "done" and ch.reported > answered:
        return "done"
    if ch.state in ("question", "blocked") and ch.reported > answered:
        return ch.state
    if now - max(ch.when, answered) > SILENT_MINUTES * 60:
        return "silent"
    return "pictures" if unseen(ch) else "working"


def unseen(ch: Chat) -> int:
    """How many pictures it holds since the main chat last answered."""
    return len(ch.pictures) if ch.pictures and ch.pictured > _time(ch.answered) else 0


_NEXT = {"done": "`BRAIN chats merge {n}`", "question": "`BRAIN chats answer {n}`",
         "blocked": "`BRAIN chats answer {n}`, or when he stopped it himself: `BRAIN chats close {n} --why \"…\"`",
         "pictures": "look at them (`BRAIN chats pictures {n}`), then `BRAIN chats answer {n}`; it goes on meanwhile",
         "planned": "`BRAIN chats open {n}`",
         "by hand": "`BRAIN chats merge {n}` runs its check and takes in its decisions and lessons",
         "silent": "look: `list_sessions` with children: true; a card he must tap goes in NEEDS_YOU.md with the chat's name"}


def strays(project: Path, chats: list[Chat]) -> tuple[list[dict], list[str]]:
    """(open branches with work that no brief names, lines about open
    branches that are explained: what others released, and the auxiliary chats
    of another main chat). A branch an earlier main chat worked on is named
    like any other: he sometimes writes on there."""
    known, main = {x.branch for x in chats} | {br.current_branch(project)}, br.release_branch(project)
    rows = br.others(project, skip=known)[0]
    named: dict[str, list[str]] = {}  # a brief is also in the auxiliary chat's own branch, and in those of its siblings
    for name in sorted(br.not_in(project, br.sha_of(project, "HEAD"))) if rows else []:
        for branch in br.registered(project, f"origin/{name}"):
            named.setdefault(branch, []).append(name)
    lost, notes = [], []
    for b in rows:
        lead = next((n for n in named.get(b["name"], []) if n not in named), "")
        if b["name"] == main:
            notes.append(f"- {main} has {b['commits']} commit(s) this branch lacks → `git merge origin/{main}` (a release does it too)")
        elif lead:
            when = br.when_of(project, f"origin/{lead}")
            alive = c.now().timestamp() - when < 24 * 3600
            notes.append(f"- {b['name']}: an auxiliary chat of the main chat on {lead}, which last pushed {br.age(when)} ago → "
                         + ("leave it to that one" if alive else f"that chat seems over: bring its line in first (`BRAIN boot --restore --take {lead}`), then this one shows up here with its brief"))
        else:
            lost.append({**b, "earlier": any(b["name"] == x.main for x in chats)})
    where = _named_in(project, [b["name"] for b in lost])
    for b in lost:
        b["named"] = where.get(b["name"], "")
    return lost, notes


def _named_in(project: Path, branches: list[str]) -> dict[str, str]:
    """{branch: "file:line"} where the project's own notes speak of it: older
    projects explained a branch in a document, not in a brief."""
    out: dict[str, str] = {}
    if not branches:
        return out
    for row in br.out(project, "grep", "-n", "-I", "-F", *(x for b in branches for x in ("-e", b)), "--", "*.md").splitlines():
        file, line, text = (row.split(":", 2) + ["", ""])[:3]
        for b in branches:
            if b not in out and re.search(re.escape(b) + r"(?![\w/-])", text):
                out[b] = f"{file}:{line}"
    return out


def unexplained(project: Path, chats: list[Chat]) -> list[dict]:
    """Open branches with work that nobody merged or explained."""
    return strays(project, chats)[0]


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
        new = f" · {unseen(x)} new picture(s): `BRAIN chats pictures {x.name}`" if s in ("done", "question", "blocked", "silent") and unseen(x) else ""
        t = said.parse_time(x.opened)
        what = (f"opened again {br.age(int(t.timestamp()))} ago, nothing pushed since; {x.ahead} commit(s) of the chat before it" if t and x.began and x.sha == x.began and s not in HANDLED else
                f"pushed {br.age(x.when)} ago, {x.ahead} commit(s), {len(x.files)} file(s)" if x.sha and x.ahead else
                "its commits are in this branch" if s == "by hand" else
                f"opened {br.age(int(t.timestamp()))} ago, nothing pushed" if t and s not in HANDLED else x.why or "")
        if x.status == "dropped" and x.again:
            what += f", closed before: {x.why or 'no reason given'}"
        lines.append(f"- {x.name}: {s}" + (f" · {what}" if what else "") + (f" · \"{c.clip(x.line, 140)}\"" if x.line else "") + new
                     + (f" → {_NEXT[s].format(n=x.name)}" if s in _NEXT else ""))
    lost, notes = strays(project, chats)
    for b in lost[:12]:
        lines.append(f"- {'an earlier main chat' if b['earlier'] else 'no brief'}: {b['name']}, {br.age(b['when'])} ago, {len(b['files'])} file(s), "
                     f"\"{c.clip(b['subject'], 60)}\" → " + (f"read {b['named']}, which names it" if b["named"] else "look why it is open")
                     + f"; then merge it, or `BRAIN chats close {b['name']} --why \"…\"`")
    if len(lost) > 12:
        lines.append(f"- and {len(lost) - 12} more without a brief: " + ", ".join(b["name"] for b in lost[12:30]) + (" …" if len(lost) > 30 else ""))
    return lines + notes


def summary(project: Path) -> str:
    """One line for boot and resume, without fetching; "" when there is none."""
    chats = load(project)
    look(project, chats)
    chats = [x for x in chats if standing(x) not in HANDLED]
    if not chats:
        return ""
    order = ("done", "question", "blocked", "by hand", "pictures", "silent", "working", "opened", "planned")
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
    if not ch.check and not c.load_manifest(project).get("commands", {}).get("check_fast"):
        bad.append("no `check`: name the command that proves its work")
    heads = [h.strip().lower() for h in re.findall(r"^#{2,3} (.+)$", text, re.M)]
    for h in HEADINGS:
        if not any(x.startswith(h.lower()) for x in heads):
            bad.append(f"no heading \"## {h}\"")
        elif not section(text, h):
            bad.append(f"nothing under \"{h}\"")
    for o in chats:
        if o.name == ch.name or o.status in HANDLED:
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


SHORT_MEMORY = "FORCE_PROMPT_CACHING_5M"  # Claude Code reads it at the start and whenever its settings change


def new_chats_settings(project: Path, ultracode: bool) -> list[str]:
    """What a chat reads when it starts and does not inherit from the one that
    opens it; the files changed, for the commit the new chats start from.

    - Ultracode, when he wants it: ten chats of a real project had to be opened
      twice for it. Tried on 23 December 2026: the setting switches it on for the
      whole chat; the word in the first message allows workflows for that message
      only.
    - When it summarizes itself, unless the project says so already. Left alone
      an Opus 5.6 chat waits until 784,000 tokens: of six chats of a real
      project two had grown to 690,000, and the six paid 35 to 46% of their
      price for reading themselves again.
    - How long its memory is kept warm between two calls: five minutes cost $5
      for a million tokens, an hour $8, and a building chat never waits. In 1,200
      calls of real ones there were three pauses of more than five minutes, and
      the short kind would have saved about a seventh of their price. A main chat
      waits a lot, and one in ultracode for its workflows: they keep the hour."""
    path = Path(project) / ".claude" / "settings.json"
    now = c.read_json(path) if path.exists() else {}
    if not isinstance(now, dict):
        return []  # nobody can read it: his to repair, not ours to replace
    env = now.get("env", {})
    new = {**now, "ultracode": True} if ultracode else dict(now)
    if isinstance(env, dict):
        kept = {k: v for k, v in env.items() if (k, v) != (SHORT_MEMORY, "1")}
        if env.get(WINDOW, "400000") == "400000" and "autoCompactWindow" not in now:  # until 0.13.13 the brain itself wrote 400000
            kept[WINDOW] = str(BEST_COMPACTION)
        if SHORT_MEMORY not in kept and new.get("ultracode") is not True:
            kept[SHORT_MEMORY] = "1"
        if kept or "env" in now:
            new["env"] = kept
    if new == now:
        return []
    c.write_text(path, json.dumps(new, indent=2, ensure_ascii=False) + "\n")
    return [".claude/settings.json"]


def first_message(project: Path, ch: Chat, goes_on: bool = False) -> str:
    title = c.load_manifest(project).get("project", {}).get("title") or project.name
    return (f"You are an auxiliary chat of {title}, on branch {ch.branch}. Read {FOLDER}/README.md, then {ch.file}, each by itself, and do that job "
            f"completely, without asking. "
            + (f"An earlier chat began this and is gone: its work is on your branch. Read its report and `git log --oneline -15` first, then "
               f"your brief as it is now (`git fetch -q origin {ch.main} && git show FETCH_HEAD:{ch.file}`), and go on from there. " if goes_on else "")
            + f"Push after every finished piece, only to your own branch: the main chat merges. Keep "
            f"{FOLDER}/{ch.name}.report.md true. When it says `state: done` and everything is pushed, stop.")


def session_fields(project: Path, ch: Chat) -> dict:
    """The exact arguments of ``create_session``. Model and effort are always
    named: left out, a chat runs at medium effort on whatever is the default.
    A branch that holds commits of its own belonged to a chat that is gone:
    the new one starts from it, or it would build the part again and could not push."""
    who = c.role("auxiliary")
    title = c.load_manifest(project).get("project", {}).get("title") or project.name
    there = br.sha_of(project, f"refs/remotes/origin/{ch.branch}")
    goes_on = bool(there) and not br.contains(project, "HEAD", there)
    return {"title": f"{title} · {ch.title}", "source_url": web_address(project), "source_revision": ch.branch if goes_on else ch.main,
            "outcome_branch": ch.branch, "model": ch.model or who["model"], "effort": ch.effort or who["effort"], "permission_mode": "auto",
            "tags": [slug(title)], "prompt": first_message(project, ch, goes_on)}


def _half_done(project: Path) -> str:
    half = br.under_way(project)
    return f"{half} is half done here; finish it or end it, `git status` says how, then give this command again" if half else ""


def _commit(project: Path, paths: list[str], message: str, push: bool = True) -> str:
    """Commit these files and push the main chat's branch; "" or the problem."""
    half = _half_done(project)
    if half:
        return "not committed: " + half
    br.run(project, "add", "--", *paths)
    if br.run(project, "diff", "--cached", "--quiet", "--", *paths).returncode:
        r = br.run(project, "commit", "-q", "--no-verify", "-m", message, "--", *paths, env=br.identity_env(project))
        if r.returncode:
            return "not committed: " + c.clip(r.stderr or r.stdout, 200)
    if not push or not br.has_remote(project):
        return "" if not push else "this project has no remote: other chats cannot see the briefs"
    me = br.current_branch(project)
    if not me:
        return br.no_branch(project) + ", then give this command again"
    from . import state
    why = state.release_branch_block(project, me)
    if why:
        return f"not pushed: {why}. Or go on with a branch of your own, `git switch -c claude/<short name>`, and give this command again"
    r = br.run(project, "push", "-q", "-u", "origin", f"HEAD:refs/heads/{me}", timeout=180)
    return "" if r.returncode == 0 else "not pushed: " + c.clip(r.stderr.strip(), 200)


# ---------------------------------------------------------------- merging
_SAID_LINE = re.compile(r"^[-*]?\s*(?:\*\*)?(.{0,60}?)(?:\*\*)?\s*[:—-]\s*[\"“](.+)[\"”]\s*$")


_FENCED = re.compile(r"^[ \t]*(```|~~~).*?(?:^[ \t]*\1|\Z)", re.M | re.S)
_PARTS = tuple(h.lower() for h in (*re.findall(r"^## (.+)$", BRIEF, re.M), "Works", "Left", "Questions", "He said", "Decisions", "Lessons", "For the main chat",
                                   "Learned earlier", "Answer of"))  # the headings of a brief and of a report


def _part(heading: str) -> bool:
    """A heading of the brief or the report itself, not one that only begins with the same word ("Left menu", "Works offline")."""
    h = heading.strip().rstrip(":").lower()
    return h in _PARTS or h.startswith("answer of")


def section(text: str, *names: str) -> str:
    """Everything under the heading that starts with the first of ``names``
    that has one, its own sub-headings included. A line with # inside a code
    block is no heading, and the title of the file ("# Goal and months") is
    taken only when nothing below it has that name."""
    text = text or ""
    code = [m.span() for m in _FENCED.finditer(text)]
    heads = [m for m in re.finditer(r"^(#{1,4}) (.+)$", text, re.M) if not any(a < m.start() < b for a, b in code)]
    for n in names:
        same = [m for m in heads if m.group(2).strip().lower().startswith(n.lower())]
        for m in sorted(same, key=lambda m: m.group(1) == "#"):
            ends = (h.start() for h in heads if h.start() > m.start() and (len(h.group(1)) <= len(m.group(1)) or _part(h.group(2))))
            return text[m.end():next(ends, None)].strip()
    return ""


_NOTHING = re.compile(r"[\W_]*(none|nothing|no|keine?|nichts|ninguna?|nada|n/?a)?[\W_]*", re.I)
_NOTHING_NEW = re.compile(r"[\W_]*(?:none|nothing|nichts|nada|ningun[ao]?|n/?a|(?:no|keine?) (?:new|further|other|more|additional|changes?|weiteren?|neuen?))\b", re.I)


def _empty(line: str) -> bool:
    """"None beyond the brief." says that there is nothing. "Nothing is saved
    before he taps Done, because …" is a decision."""
    return bool(_NOTHING.fullmatch(line) or (_NOTHING_NEW.match(line) and len(line) <= 80 and not re.search(r"\b(?:because|weil|porque|so that)\b", line, re.I)))


def asked(text: str, file: str) -> list[str]:
    """What the report wants from the main chat, line by line as written: the
    exact lines a part needs in shared files stand there."""
    out = []
    for words, name in (("for you", "For the main chat"), ("it asks", "Questions")):
        body = section(text, name)
        if body.startswith("<") or _NOTHING.fullmatch(body):
            continue
        rows = [l.rstrip() for l in body.splitlines() if l.strip()]
        shown = rows[:20]
        out += [f"  {words}:", *["    " + l[:300] for l in shown]]
        if len(rows) > len(shown) or any(len(l) > 300 for l in shown):
            out.append(f"    … all of it: {file}")
    return out


def collect(project: Path, ch: Chat, text: str) -> list[str]:
    """Take what the report holds for the project: his words, decisions and
    lessons. What was already written by that chat's hook is not repeated."""
    out = []
    words = []
    for l in section(text, "He said", "Javier said", "The owner said").splitlines():
        m = _SAID_LINE.match(l.strip())
        when = said.by_hand(m.group(1) if m else l)
        if m:
            body = m.group(2)
        elif when:  # no quotation marks, but the time he said it
            body = re.sub(r"^.{0,40}?\b[ap]\.?m\.?\W*", "", l.strip(), flags=re.I).strip(" \"“”")
        else:
            body = re.sub(r"^[-*•\s]+", "", l)
            body = body.strip("\"“” ") if body[:1] in "\"“" else ""
        if len(body) > 3 and not body.startswith("<") and not (not m and _empty(body)):
            words.append((when or c.now_iso(), body))
    n = said.add(project, [w for w in words if said.flat(w[1]) not in said.flat(c.read_text(project / said.REQUESTS))], who=f"in the chat {ch.name}")
    if n:
        out.append(f"{n} message(s) he typed there are now in {said.REQUESTS}")
    decided = [l.strip(" -*") for l in section(text, "Decisions", "Decided").splitlines() if len(l.strip(" -*")) > 10 and l[:1] != "#" and not _empty(l.strip(" -*"))]
    if decided:
        f = project / ".brain" / "DECISIONS.md"
        have = c.read_text(f)
        new = [d for d in decided if d.replace("|", "/") not in have]
        if new:
            with open(f, "a", encoding="utf-8") as fh:
                fh.write(("" if have.endswith("\n") or not have else "\n")
                         + "".join(f"| - | {c.today()} | {d.replace('|', '/')} | chat {ch.name} | done |\n" for d in new))
            out.append(f"{len(new)} decision(s) added to .brain/DECISIONS.md")
    learned = [l.strip(" -*") for l in section(text, "Lessons").splitlines() if len(l.strip(" -*")) > 15 and l[:1] != "#" and not _empty(l.strip(" -*"))]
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


def reported(project: Path, ch: Chat) -> list[str]:
    """The report of a merged chat: taken in, and what it asks for."""
    file = f"{FOLDER}/{ch.name}.report.md"
    text = c.read_text(project / file)
    return ["  " + l for l in collect(project, ch, text)] + asked(text, file)


def merge_one(project: Path, ch: Chat, force: bool = False, keep: bool = False) -> tuple[bool, list[str]]:
    """Bring one chat's work into this branch: only its own files, its check
    must pass on the result, and a red check leaves this branch as it was."""
    if not ch.sha:
        return False, [f"{ch.name}: nothing has been pushed to {ch.branch}"]
    here = standing(ch) == "by hand"  # merged after a conflict, or kept with a red check: the rest is still to do
    if ch.ahead == 0 and not here:
        if ch.sha != ch.merged and (ch.status == "planned" or ch.status != "merged" and ch.when <= _time(ch.opened) + OPENING_SECONDS):
            return False, [f"{ch.name}: nothing pushed yet, its branch is still where it began"]
        if ch.answered > ch.opened and ch.sha == ch.merged:
            return False, [f"{ch.name}: nothing new since your answer; what it had pushed before is in this branch"]
        took = reported(project, ch) if (ch.status, ch.merged) != ("merged", ch.sha) else []  # merged with plain git, nobody has read it yet
        ch.status, ch.merged = "merged", ch.sha
        write(project, ch)
        return True, [f"{ch.name}: already in this branch" + (", its report is taken in now" if took else ""), *took]
    if not here and not force and ch.state == "done" and standing(ch) != "done":
        return False, [f"{ch.name}: not merged, what it calls done is older than your last answer. Wait for its new report, or merge it as it is with --force"]
    if not here and ch.state != "done" and not force:
        return False, [f"{ch.name}: not merged, its report says `{ch.state or 'nothing yet'}`. Wait for `done`, or merge it as it is with --force"]
    forced = " --force" if force else ""
    own = ch.paths + [f"{FOLDER}/{ch.name}"]
    beyond = [f for f in ch.files if not _within(f, own) and not f.startswith(f"{FOLDER}/{ch.name}.")]
    if beyond and not force:
        return False, [f"{ch.name}: not merged, it changed files that are not its own: {br._list(beyond, 6)}. "
                       f"Look: `git diff HEAD...origin/{ch.branch} -- <file>`; merge with --force if they are right"]
    dirty = [p for code, p in br.changed(project) if code != "??" and not br.is_bookkeeping(p)]
    if dirty:
        return False, [f"{ch.name}: not merged, uncommitted changes here: {br._list(dirty)}. Commit them first"]
    books = [p for code, p in br.changed(project) if code != "??"]
    if books:
        _commit(project, books, "chore(brain): records", push=False)
    br.keep_new_lists(project, f"origin/{ch.branch}")
    before = br.sha_of(project, "HEAD")
    ok, why = (True, "") if here else br.merge(project, f"origin/{ch.branch}", f"Merge {ch.name}: {ch.title}", ff=False)
    merged = br.sha_of(project, "HEAD")
    if not ok:
        return False, [f"{ch.name}: not merged, {why}. Merge it by hand: `git merge origin/{ch.branch}`, settle them, commit, then "
                       f"`BRAIN chats merge {ch.name}` again: it runs the check and takes in its decisions and lessons"]
    command = ch.check or c.load_manifest(project).get("commands", {}).get("check_fast", "")
    lines = []
    if command:
        from .gate import run_filtered
        print(f"{ch.name}: its check runs now on the merged code; until this command ends, change nothing in this folder", flush=True)
        r = run_filtered(command, project, project if c.is_managed(project) else None, timeout=3600)
        if r["exit"]:
            lines = [f"{ch.name}: its check fails on the merged code (exit {r['exit']}, {r.get('seconds', 0):.0f} s): `{command}`",
                     *["  " + l for l in r.get("shown", [])[-12:]]]
            if r.get("log"):
                lines.append(f"  whole log: {r['log']}")
            if keep or here:
                return False, lines + [f"  the merge is in this branch: repair it here, commit, then `BRAIN chats merge {ch.name}` again"]
            if br.sha_of(project, "HEAD") != merged:  # going back now would throw that commit away
                return False, lines + ["  not undone, because you committed on top of it meanwhile: repair it here, commit, then "
                                       f"`BRAIN chats merge {ch.name}` again"]
            br.run(project, "reset", "-q", "--keep", before)
            undone = br.sha_of(project, "HEAD") == before
            return False, lines + ["  the merge was undone, this branch is as before. Repair it yourself after "
                                   f"`BRAIN chats merge {ch.name}{forced} --keep`, or send it back with `BRAIN chats answer {ch.name}`" if undone else
                                   "  the merge is still here: it could not be undone, look at `git status`"]
        lines.append(f"{ch.name}: merged, `{c.clip(command, 80)}` passes ({r.get('seconds', 0):.0f} s)" + _passed(project, command, r))
    else:
        lines.append(f"{ch.name}: merged. No check ran: its brief names none and the project has no check_fast")
    lines += reported(project, ch)
    ch.status, ch.merged = "merged", ch.sha
    write(project, ch)
    return True, lines


def _passed(project: Path, command: str, result: dict) -> str:
    """Features whose check is this very command are finished with it, or the
    next chat would be told to build them."""
    from . import orient
    hits = [str(f.get("id")) for f in orient.parse_features(c.read_text(project / orient.FEATURES))
            if str(f.get("check") or "").strip() == command.strip() and f.get("id")]
    for i in hits:
        orient.record_check(project, i, command, result, commit=False, cwd=".")
    return f"; feature {', '.join(hits)} passes" if hits else ""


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


def typed_there(project: Path, chats: list[Chat]) -> list[str]:
    """What he typed in the auxiliary chats since the last look, now also in
    this project's list: his newest words bind every chat, not only the one he
    typed them in, and not only after its merge."""
    if br.current_branch(project) in {x.branch for x in chats}:
        return []
    got = br.take_words(project, [x.sha for x in chats])
    return [f"- he wrote in the chat {x.name}: {c.clip(' '.join(words.split()), 400)}" for x in chats for _, words in got.get(x.sha, [])]


def seen(project: Path, chats: list[Chat]) -> None:
    try:
        c.write_json(_seen_file(project), news(project, chats))
    except OSError:
        pass


def _say_when_stopped() -> dict:
    """The machine ends a background command after 30 minutes unless it was
    started with a longer ``timeout``, and leaves it about a second: say what
    is known, so that the main chat does not wake up to an empty answer."""
    now = {"since": time.monotonic(), "names": []}

    def stop(signum, _frame):
        print(f"stopped from outside after {(time.monotonic() - now['since']) / 60:.0f} min, no news until then; still working: "
              f"{', '.join(now['names']) or 'not looked yet'}. Start it again in the background with `timeout` 3600000", flush=True)
        raise SystemExit(0)
    signal.signal(signal.SIGTERM, stop)
    return now


def wait(project: Path, minutes: float, every: float = 60, now: dict | None = None) -> list[str]:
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
        typed = typed_there(project, chats)
        new = {k for k, v in news(project, chats).items() if old.get(k) != v}
        running = [x for x in chats if standing(x) in ("opened", "working", "pictures", "silent")]
        if now is not None:
            now["names"] = [x.name for x in running]
        if new or typed or not running or time.monotonic() >= end:
            if new and not first:  # chats often finish together: one look at all of them
                time.sleep(min(every, 30))
                br.fetch(project)
                chats = load(project)
                look(project, chats)
                typed += typed_there(project, chats)
            seen(project, chats)
            head = (f"news from {', '.join(sorted(new))}" if new else "he wrote in another chat" if typed
                    else "no chat is working: nothing to wait for" if not running
                    else f"{minutes:g} minutes passed, no news; still working: {', '.join(x.name for x in running)}")
            return [head + (f" ({problem})" if problem else ""), *typed, *board(project, chats)]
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


def _merging(project: Path) -> bool:
    """True, and said, while the check of a merge runs here: a commit on top of
    it would take it to the server, whatever the check says."""
    from . import gate
    if gate.running(project) != gate.MERGE:
        return False
    print(f"nothing was written: {gate.MERGING}. Give this command again when the merge has ended; what he said waits for nothing, so tell him now that you have it")
    return True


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
    for l in typed_there(project, chats) + board(project, chats, args.all):
        print(l)
    seen(project, chats)
    return 0


def as_headings(text: str) -> str:
    """A brief written as a list of bold words ("- **Goal**: …") with a
    heading for each of them."""
    names = "|".join(re.escape(h) for h in re.findall(r"^## (.+)$", BRIEF, re.M))
    return re.sub(rf"(?im)^\s{{0,3}}(?:[-*+]\s+)?\*\*({names})(?::\*\*|\*\*\s*:?)[ \t]*", lambda m: f"\n## {m.group(1)}\n\n", text).strip()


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
    given = as_headings(c.handed_over())
    pid = slug(c.load_manifest(project).get("project", {}).get("id") or project.name)
    who = c.role("auxiliary-simple" if args.simple else "auxiliary")
    model = c.model_named(args.model) if args.model else ""
    if args.model and not model:
        print(f"no model called {args.model} in memory/models.json: nothing written")
        return 1
    ch = Chat(name, branch=args.branch or f"claude/{pid}-{name}", paths=[p.strip() for p in (args.paths or "").split(",") if p.strip()],
              check=args.check or "", model=model, effort=args.effort or who["effort"], main=br.current_branch(project))
    title = args.title or name.replace("-", " ").capitalize()
    write(project, ch, given if given.startswith("# ") else f"# {title}\n\n{given or BRIEF}")
    made = contract.ensure_kit(project)
    if made:
        _commit(project, contract.kit_files(project), "chore(brain): what auxiliary chats need", push=False)
        print("added for the auxiliary chats: " + ", ".join(made))
        if contract.loud_hosting(project):
            print("note: " + contract.loud_hosting(project))
    bad = problems(project, ch, load(project))
    print(f"brief {f.relative_to(project)} · branch {ch.branch} · effort {ch.effort}" + (f" · model {ch.model}" if ch.model else ""))
    for b in bad:
        print("  still missing: " + b)
    if not bad:
        print("  complete: `BRAIN chats open " + name + "`")
    return 0


def cmd_open(args) -> int:
    project = _project(args)
    if project is None or _merging(project):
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
        _commit(project, contract.kit_files(project), "chore(brain): what auxiliary chats need", push=False)
    switched = new_chats_settings(project, args.ultracode)
    br.fetch(project)
    lessons.gather(project)  # those that chats wrote on branches of their own
    for x in picked:
        x.main = br.current_branch(project)
        there = br.sha_of(project, f"refs/remotes/origin/{x.branch}")
        x.began = there if there and not br.contains(project, "HEAD", there) else ""
        write(project, x)
        n = learned_earlier(project, x)
        if n:
            print(f"{x.name}: {n} lesson(s) of this project added to the brief")
    loose = [p for _, p in br.changed(project) if not br.is_bookkeeping(p) and p not in switched]
    problem = _commit(project, [FOLDER, *switched] + [f for f in (lessons.FILE, contract.LOTS) if (project / f).exists()], "docs(brain): briefs for " + ", ".join(x.name for x in picked))
    if problem:
        print(problem + "\nnothing opened: the new chats would not find their briefs")
        return 1
    if loose:
        print(f"note: uncommitted here and so not in the new chats: {br._list(loose)}")
    for l in week.lines(week.read()) + [n for n in [window_note(project)] if n]:
        print(l)
    print("Call `create_session` once for each of these, with exactly these fields (another model or effort only when he named it: `--model`, `--effort` of `chats new`, or on top of the brief):")
    for x in picked:
        print(json.dumps(session_fields(project, x), ensure_ascii=False))
    print("Then record them: `BRAIN chats opened " + " ".join(f"{x.name}=<session id>" for x in picked) + "`, "
          "and wait in the background, with `timeout` 3600000: `BRAIN chats wait`")
    return 0


def cmd_opened(args) -> int:
    project = _project(args)
    if project is None or _merging(project):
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
    if project is None or _merging(project):
        return 1
    picked = _pick(project, [args.name], load(project))
    if picked is None:
        return 1
    ch = picked[0]
    text = args.text or c.handed_over()
    if not text:
        print("no answer given: pass --text \"…\" or write it on standard input")
        return 1
    half = _half_done(project)
    if half:  # asked before writing: the command given again would put the answer there twice
        print("nothing written: " + half)
        return 1
    br.fetch(project)
    look(project, picked)
    was = standing(ch)
    moved, me = ch.main, br.current_branch(project)
    ch.answered, ch.main = c.now_iso(), me
    if ch.status in HANDLED:  # sent back: it is open again until its next report
        ch.status, ch.why = "open", ""
    body = _FRONT.sub("", c.read_text(project / ch.file), count=1).rstrip()
    write(project, ch, f"{body}\n\n## Answer of {said.miami()}\n\n{c.strip_secrets(text)}\n")
    problem = _commit(project, [FOLDER], f"docs(brain): answer to {ch.name}")
    if problem:
        print(problem)
        return 1
    when = ("A working chat finds it after its next push. If it has stopped, wake it with" if moved in ("", me) else
            f"This chat still looks for answers on {moved}, the branch of the main chat before you: tell it now with")
    print(f"written into {ch.file} and pushed. {when} one `send_message` to {ch.session or 'its session'}: \"New answer at the end of your brief: `git fetch -q origin {ch.main} && "
          f"git show FETCH_HEAD:{ch.file} | tail -60`. Set `state: working` in your report and push it, carry the answer out, then end as before.\"")
    if was == "done":
        print(f"its report said `done`: from now on it counts as at work, until it reports again. If you only approved it, merge it as it is: `BRAIN chats merge {ch.name} --force`")
    return 0


def cmd_merge(args) -> int:
    project = _project(args)
    if project is None:
        return 1
    from . import gate
    with gate.only_one(project, gate.MERGE) as free:
        return _merge(project, args) if free else 3


def _merge(project: Path, args) -> int:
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
        if not ok and br.contains(project, "HEAD", ch.sha):
            rest = [x.name for x in picked[picked.index(ch) + 1:]]
            if rest:  # their checks would run on code that is known to be red
                print(f"not looked at yet: {', '.join(rest)}. First repair what is red here")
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
    for l in wait(project, args.minutes, args.every, _say_when_stopped()):
        print(l, flush=True)
    for l in week.lines(week.read(), only_when_full=True):
        print(l, flush=True)
    return 0


def cmd_close(args) -> int:
    project = _project(args)
    if project is None or _merging(project):
        return 1
    br.fetch(project)  # what it pushed until now is what is closed
    chats = load(project)
    ch = find(chats, args.name)
    if args.name in (br.release_branch(project), br.current_branch(project)):
        print(f"{args.name} is not an auxiliary chat's branch: nothing closed")
        return 1
    if ch is None:
        if not br.sha_of(project, f"refs/remotes/origin/{args.name}"):
            print(f"no brief and no branch called {args.name}")
            return 1
        taken, short, whole = {x.name for x in chats} | {"readme"}, slug(args.name.split("/", 1)[-1]), slug(args.name.replace("/", "-"))
        ch = Chat(next(n for n in (short, whole, *(f"{whole}-{i}" for i in range(2, 999))) if n not in taken), branch=args.name)
        body = f"# {ch.name}\n\nA branch without a brief, closed by the main chat."
    else:
        body = None
    ch.status, ch.why, ch.closed = "dropped", c.clip(args.why, 200), br.sha_of(project, f"refs/remotes/origin/{ch.branch}")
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
    lost = unexplained(project, chats)  # not what others released, nor another main chat's auxiliary chats
    for l in board(project, chats)[1:]:
        print(l)
    saved = br.saved_lines(project, show=6)
    for l in saved:
        print("- " + l)
    if open_ or lost:
        print(f"{len(open_)} chat(s) not finished, {len(lost)} branch(es) without a brief")
        return 1
    print("every branch is merged or closed with a reason" + ("; look at what only a snapshot holds (above)" if saved else ": nothing is left behind"))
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
    k.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"), help="only when he named one")
    k.add_argument("--model", help="only when he named one, as he named it: fable, \"opus 5.5\"")
    k = add("open", cmd_open, "check and push the briefs, print the exact create_session fields")
    k.add_argument("names", nargs="*")
    k.add_argument("--ultracode", action="store_true", help="he wants this project's chats in ultracode; stays on for all that follow")
    k = add("opened", cmd_opened, "record the session of each opened chat")
    k.add_argument("pairs", nargs="+", metavar="name=session")
    k = add("wait", cmd_wait, "wait at no cost until a chat needs you (run it in the background)")
    k.add_argument("--minutes", type=float, default=55, help="default 55: within the hour in which the main chat is still in the cache")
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
