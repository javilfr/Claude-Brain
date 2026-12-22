"""Put files on the brain's ``main`` without touching the checkout.

A chat's brain checkout sits on a branch of its own, so whatever it committed
there stayed there: by 22 Dec 2026, 54 sessions, 134 notes and 126 lessons had
never reached ``main``. Here one commit is built on top of the newest
``main`` with an index of its own and pushed without force. The working
folder, the index and the checked-out branch are never changed.

Many chats do this at once. The one that loses the race fetches and builds
again after a short random wait. Of 12 chats at the same moment 6 landed with
6 tries, and all 12 with up to 30, none needing more than 5.
"""
from __future__ import annotations

import os
import random
import re
import tempfile
import time
from pathlib import Path

from . import branches as br
from . import common as c

MAIN = "refs/remotes/origin/main"
TRIES = 30
WAIT = 0.4   # seconds; the wait before try n is random, up to n (at most 8) times this
INBOX = "learning/inbox"
# Seconds. A command of a chat ends after two minutes, and a close has more to do than this.
FETCH_LIMIT = 40
PUSH_LIMIT = 60


def _commit(root: Path, base: str, files: dict[str, str | bytes], message: str) -> str:
    """A commit on ``base`` that adds or replaces ``files``; ``base`` itself
    when that changes nothing. Raises OSError when git cannot build it."""
    with tempfile.TemporaryDirectory() as td:
        env = dict(br.identity_env(root), GIT_INDEX_FILE=str(Path(td) / "index"))

        def git(*args: str, text_in: str | None = None) -> str:
            r = br.run(root, *args, env=env, text_in=text_in)
            if r.returncode != 0:
                raise OSError(f"git {args[0]}: {c.clip(r.stderr, 120)}")
            return r.stdout.strip()

        git("read-tree", base)
        modes = {row.partition("\t")[2]: row.split(" ", 1)[0]
                 for row in git("ls-tree", "-r", "-z", base, "--", *files).split("\0") if row}
        rows, blob = "", Path(td) / "blob"
        for path, content in files.items():
            blob.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
            rows += f"{modes.get(path, '100644')} {git('hash-object', '-w', '--no-filters', str(blob))}\t{path}\0"
        git("update-index", "-z", "--index-info", text_in=rows)
        tree = git("write-tree")
        if tree == git("rev-parse", f"{base}^{{tree}}"):
            return base
        return git("commit-tree", tree, "-p", base, text_in=message.rstrip() + "\n")


def onto_main(root: Path, make, message: str) -> tuple[str, str]:
    """Land what ``make(commit)`` returns, {path: content}, for the newest
    ``main``. It is called again for every newer ``main``, so a result that
    depends on what others landed is never stale. Returns (outcome, words):

    landed · same (``main`` holds it already) · none (no remote) ·
    offline · refused (the service said no) · busy (every try lost)."""
    root = Path(root)
    if not br.has_remote(root):
        return "none", "this checkout has no remote"
    made = seen = said = ""
    offline = 0
    for n in range(TRIES):
        if n:
            time.sleep(random.random() * min(n, 8) * WAIT)
        got = br.run(root, "fetch", "-q", "origin", f"+refs/heads/main:{MAIN}", timeout=FETCH_LIMIT)
        if got.returncode != 0:
            offline += 1
            if offline == 3 or got.returncode == 124 or "couldn't find remote ref" in got.stderr:
                return "offline", "could not fetch main: " + c.clip(got.stderr, 120)
            continue
        offline = 0
        base = br.sha_of(root, MAIN)
        if made and br.contains(root, base, made):
            return "landed", "on main"  # the push arrived and only its answer was lost
        if made and base == seen and "lock ref" not in said:
            return "refused", "main did not take it: " + c.clip(said, 160)  # nobody else pushed: not a race
        files = make(base)
        made = _commit(root, base, files, message) if files else base
        if made == base:
            return "same", "already on main"
        push = br.run(root, "push", "-q", "--no-verify", "origin", f"{made}:refs/heads/main", timeout=PUSH_LIMIT)
        if push.returncode == 0:
            return "landed", "on main"
        seen, said = base, push.stderr
    return "busy", f"other chats kept pushing to main ({TRIES} tries)"


def lines_of(text: str | None) -> list[str]:
    return [x for x in (text or "").splitlines() if x.strip()]


def files(root: Path, files: dict[str, str | bytes], message: str, *, union=()) -> tuple[bool, str]:
    """Add or replace only these paths on the brain's ``main``: (done, one
    line). A path in ``union`` gets the lines it lacks appended instead of
    being replaced. Quiet, (False, ""), for a checkout without a remote."""
    root = Path(root)

    def make(base: str) -> dict:
        out = dict(files)
        for path, old in zip(union, br._cat(root, [f"{base}:{p}" for p in union])):
            text = files[path].decode("utf-8", "replace") if isinstance(files[path], bytes) else files[path]
            have = lines_of(old)
            new = [x for x in dict.fromkeys(lines_of(text)) if x not in set(have)]
            out[path] = "".join(x + "\n" for x in have + new) if new or old is None else old
        return out
    try:
        how, note = onto_main(root, make, message)
    except OSError as e:
        how, note = "refused", str(e)
    if how == "none":
        return False, ""
    if how in ("landed", "same"):
        return True, note
    return False, f"NOT on main ({note}); still in this checkout: {br._list(sorted(files), 3)}"


# ---------------------------------------------------------------- this chat's records
def _stem(path: str) -> str:
    """The name all inbox files of one session and day share."""
    return re.sub(r"-n\d+$", "", Path(path).stem)


def _record_files(root: Path) -> list[str]:
    """Inbox files this checkout wrote: untracked (hidden ones too), changed,
    or named after this session."""
    from . import learn
    names = set(br._names(br.out(root, "ls-files", "-z", "--others", "--", INBOX)))
    names |= set(br._names(br.out(root, "diff", "--name-only", "-z", "HEAD", "--", INBOX)))
    names |= {f.relative_to(root).as_posix() for f in learn._session_files(root, c.session_id())}
    return sorted(n for n in names if learn.INBOX_FILE_RE.match(n) and (root / n).is_file())


def _record_changes(root: Path, base: str, mine: dict[str, str]) -> dict[str, str]:
    """What ``main`` lacks of this checkout's inbox files.

    A record recorded again (the same id: a session's cost grows) replaces
    its older line; lines only ``main`` has are kept. Once a file has been
    consolidated on ``main`` nobody reads it again, so what came later goes
    to the session's next file. The checkout cannot know that it was."""
    from . import learn
    listing = br._names(br.out(root, "ls-tree", "-r", "-z", "--name-only", base, f"{INBOX}/"))
    stems = {_stem(p) for p in mine}
    family = [p for p in listing if _stem(p) in stems]
    texts = br._cat(root, [f"{base}:{p}" for p in [learn.MANIFEST, *family]])
    done = {f for line in lines_of(texts[0]) for f in learn.as_row(line).get("inbox_files") or []}
    there = {p: lines_of(t) for p, t in zip(family, texts[1:])}
    out: dict[str, str] = {}
    for path, text in mine.items():
        same = [p for p in there if _stem(p) == _stem(path)]
        landed = {x for p in same for x in there[p]}
        new = [x for x in lines_of(text) if x not in landed]
        if not new:
            continue
        target = path
        if path in done:
            target = next((p for p in same if p not in done), "") or next(
                p for i in range(2, 999) if (p := f"{INBOX}/{_stem(path)}-n{i}.jsonl") not in there)
        ids = {learn.line_id(x) for x in new}
        there[target] = [x for x in there.get(target, []) if learn.line_id(x) not in ids] + new
        out[target] = "".join(x + "\n" for x in there[target])
    return out


def _through_the_gate(root: Path, names: list[str]) -> tuple[dict[str, str], list[str]]:
    """The text of each file as it may become public, and what was taken out.
    A command checks what it writes; this catches what came another way (an
    import, an older engine, a hand). The file is changed too, because it is
    pushed on this chat's own branch when ``main`` refuses."""
    from . import learn, rules
    projects = rules.project_names(root)
    mine, held = {}, []
    for n in names:
        old = (root / n).read_text(encoding="utf-8", errors="replace")
        new = []
        for line in old.splitlines(keepends=True):
            row = learn.as_row(line)
            rec, found = learn.for_public(row, projects)
            held += [rules.refusal(found)] if found else []
            # The id is taken from the record as it was: a copy of it elsewhere still counts as the same.
            new += [] if found else [line if rec == row else c.dump_jsonl([{**rec, "id": learn.with_id(row)["id"]}])]
        mine[n] = "".join(new)
        if mine[n] != old:
            c.write_text(root / n, mine[n])
    return mine, held


def hide(root: Path, landed: list[str], pending: list[str] = ()) -> None:
    """Records that are on ``main`` are nobody's unsaved work: keep them out
    of this checkout's ``git status`` (they stay on disk, for the next close).
    Those that did not land are shown again."""
    path = Path(br.out(root, "rev-parse", "--git-path", "info/exclude"))
    path = path if path.is_absolute() else root / path
    old = c.read_text(path).splitlines()
    new = [x for x in old if x not in {f"/{n}" for n in pending}]
    new += [f"/{n}" for n in landed if f"/{n}" not in new]
    if new != old:
        c.write_text(path, "\n".join(new) + "\n")


def _keep_on_branch(root: Path, names: list[str]) -> str:
    """Second best: commit only these files on this chat's own branch and push
    it, where ``brain learn collect`` finds them. "" when done, else why not."""
    branch = br.current_branch(root)
    if not branch or branch == "main":
        return "this checkout is on no branch of its own"
    br.run(root, "add", "-f", "--", *names)
    if br.run(root, "diff", "--cached", "--quiet", "--", *names).returncode:
        made = br.run(root, "commit", "-q", "--no-verify", "-m", "learn: session records", "--", *names, env=br.identity_env(root))
        if made.returncode != 0:
            return "not committed: " + c.clip(made.stderr or made.stdout, 100)
    push = br.run(root, "push", "-q", "--no-verify", "-u", "origin", branch, timeout=PUSH_LIMIT)
    return "" if push.returncode == 0 else c.clip(push.stderr, 120)


def records(root: Path) -> str:
    """Land the inbox files this checkout wrote on ``main``: one line for the
    chat, "" when there was nothing to land or no remote to land it on."""
    root = Path(root)
    if not (root / ".git").exists() or not br.has_remote(root) or os.environ.get("BRAIN_HANDS_OFF") == str(root.resolve()):  # set by the tests
        return ""
    names = _record_files(root)
    mine, held = _through_the_gate(root, names)
    keyed = [n for n in names if c.secret_shapes(mine[n])]
    for n in keyed:  # the repository is public
        del mine[n]
    note, how = "", "same"
    known = br.sha_of(root, MAIN)
    if mine and (not known or _record_changes(root, known, mine)):
        try:
            how, why = onto_main(root, lambda base: _record_changes(root, base, mine), "learn: session records")
        except OSError as e:
            how, why = "refused", str(e)
        if how == "landed":
            note = f"recorded in the brain ({len(mine)} file{'s' if len(mine) > 1 else ''})"
        elif how != "same":
            hide(root, [], list(mine))
    left = []
    if how in ("landed", "same"):
        tracked = set(br._names(br.out(root, "ls-files", "-z", "--", INBOX)))
        hide(root, [n for n in mine if n not in tracked])
        # a file this branch already carries, and the radar's own bookkeeping
        left = br._names(br.out(root, "diff", "--name-only", "-z", "HEAD", "--", *sorted(set(mine) & tracked), "learning/radar"))
        left += br._names(br.out(root, "ls-files", "-z", "--others", "--exclude-standard", "--", "learning/radar"))
        if left:
            _keep_on_branch(root, left)
    elif how == "offline":
        note = f"brain records PUSH FAILED: {why}; they stay in this checkout: {br._list(sorted(mine), 3)}"
    else:
        bad = _keep_on_branch(root, sorted(mine))
        note = (f"brain records PUSH FAILED: {why}; own branch: {bad}; they stay in this checkout: {br._list(sorted(mine), 3)}" if bad else
                f"brain records are not on main ({why}); saved on {br.current_branch(root)}, and `BRAIN learn collect` brings them in")
    if keyed:
        note += ("; " if note else "") + f"brain records PUSH FAILED: {br._list(keyed, 3)} may hold a key or password; take it out"
    if held:
        note += ("; " if note else "") + f"{len(held)} record(s) taken out: {held[0]}"
    return note
