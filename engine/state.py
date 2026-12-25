"""Project state: one checkpoint file, the owner's status page, and handover.

``.brain/STATE.md`` is the only place a project's position is recorded. An
earlier project kept status in five files that ended up contradicting each
other; here everything else (``STATUS.md``, the handover note) is generated
from this file.
"""
from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
from pathlib import Path

from . import branches as br
from . import common as c
from . import said
from . import size
from .branches import WIP_PREFIX, is_bookkeeping, wip_ref  # noqa: F401  (used by other modules through here)

FIELDS = ("contract", "stage", "tier", "item", "last_done", "next", "blockers", "session", "branch", "position", "updated")
STAGES = ("intake", "requirements", "research", "plan", "build", "verify", "deliver", "learn", "done")
LEASE_MINUTES = 60  # another chat that checkpointed this recently may still be open
CLOSED = "closed"   # what ``session`` holds after a handover: nobody is on the project
LOG_KEEP = 30
OLD_NOTE = 24 * 3600  # seconds; a position this old, with work after it, is history


def state_path(project: Path) -> Path:
    return Path(project) / ".brain" / "STATE.md"


def read_state(project: Path) -> dict:
    """Parse STATE.md into fields, notes and log lines. Missing file gives defaults."""
    text = c.read_text(state_path(project))
    st = {k: "" for k in FIELDS}
    st.update({"notes": "", "log": []})
    section = "head"
    notes: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if section == "head":
            m = re.match(r"^([a-z_]+):\s?(.*)$", line)
            if m and m.group(1) in FIELDS:
                st[m.group(1)] = m.group(2).strip()
        elif section == "notes":
            notes.append(line)
        elif section == "log" and line.startswith("- "):
            st["log"].append(line[2:])
    st["notes"] = "\n".join(notes).strip()
    st["next_list"] = [x.strip() for x in st["next"].split(";") if x.strip()]
    return st


def write_state(project: Path, st: dict) -> None:
    head = "\n".join(f"{k}: {st.get(k, '')}".rstrip() for k in FIELDS)
    log = "\n".join(f"- {l}" for l in st.get("log", [])[-LOG_KEEP:])
    text = (
        "# State\n\nThe single checkpoint for this project. Written by `brain checkpoint`; read by `brain boot`.\n\n"
        f"{head}\n\n## Notes\n\n{st.get('notes', '').strip()}\n\n## Log\n\n{log}\n"
    )
    c.write_text(state_path(project), text)


def lease_warning(st: dict) -> str:
    """One line when another chat was on this project a moment ago. After a
    handover nobody is, and a chat's own auxiliary chats never write the
    state file, so this means a second main chat."""
    other = st.get("session", "")
    if not other or other in ("none", "local", CLOSED, c.session_id()):
        return ""
    then = said.parse_time(st.get("updated", ""))
    mins = (c.now() - then).total_seconds() / 60 if then else LEASE_MINUTES
    if mins >= LEASE_MINUTES:
        return ""
    return (f"another chat saved here {int(mins)} min ago" + (f" on {st['branch']}" if st.get("branch") else "")
            + ": if he moved from it to this one, carry on; if both are open, only one may merge and release")


def release_lease(project: Path) -> None:
    """This chat is leaving: the next one must not be told to stay away."""
    st = read_state(project)
    if st.get("session") == c.session_id() and state_path(project).is_file():
        text = c.read_text(state_path(project))
        c.write_text(state_path(project), re.sub(r"(?m)^session: .*$", f"session: {CLOSED}", text, count=1))


def checkpoint(project: Path, item: str | None = None, done: str | None = None, nxt: list[str] | None = None,
               stage: str | None = None, tier: int | None = None, note: str | None = None,
               blockers: str | None = None, clear_notes: bool = False) -> dict:
    st = read_state(project)
    st["contract"] = st["contract"] or str(c.CONTRACT_VERSION)
    if done:
        st["last_done"] = done
        st["log"].append(f"{c.today()} done: {c.clip(done, 120)}")
        if not item and st.get("item") == done:
            st["item"] = "none"
    if item is not None:
        st["item"] = c.clip(item, 240)
    if nxt is not None:
        st["next"] = "; ".join(c.clip(n, 160).replace(";", ",") for n in nxt[:5])
    if stage:
        # The stage lives here only. The manifest is configuration (commands,
        # gates, release rule): a checkpoint must not edit it, or every
        # checkpoint would make a green gate look stale.
        st["stage"] = stage
    if tier is not None:
        st["tier"] = str(tier)
    if blockers is not None:
        st["blockers"] = c.clip(blockers, 160) or "none"
    if clear_notes:
        st["notes"] = ""
    if note:
        st["notes"] = (st["notes"] + "\n" if st["notes"] else "") + f"- {c.clip(c.strip_secrets(note), 1000)}"
    # Two dates: the file is written at every save, the position only when
    # somebody states one. With one date, a save made an old position look new.
    if done or note or item is not None or nxt is not None or blockers is not None:
        st["position"] = c.now_iso()
    else:
        st["position"] = noted(st)
    st["session"] = c.session_id()
    st["branch"] = br.current_branch(project)  # says which branch is the main chat's (branches.lead_line)
    st["updated"] = c.now_iso()
    write_state(project, st)
    return st


def noted(st: dict) -> str:
    """When the position was stated (state files before 0.12 have one date)."""
    return st.get("position") or st.get("updated") or ""


def release_branch_block(project: Path, branch: str) -> str:
    """Why a plain push of this branch is not allowed, or "".

    On the branch a project releases from, work reaches the remote only
    through `brain release` (which requires a green gate). A checkpoint may
    still push there when everything not yet on the remote is bookkeeping."""
    rel = c.load_manifest(project).get("release", {}) or {}
    if rel.get("rule") != "main-on-green" or branch != rel.get("branch", "main"):
        return ""
    if not br.sha_of(project, f"origin/{branch}"):
        return f"this is the release branch ({branch}) and it has never been released: use `brain release`"
    # Three dots: only what this side changed, not what other chats released since.
    r = br.run(project, "diff", "--name-only", "-z", "--no-renames", f"origin/{branch}...HEAD")
    if r.returncode != 0:
        return f"this is the release branch ({branch}) and git could not say what is unreleased ({c.clip(r.stderr, 80)}): use `brain release`"
    work = [f for f in r.stdout.split("\0") if f and not is_bookkeeping(f)]
    if work:
        return f"this is the release branch ({branch}) and {len(work)} changed file(s) are not released yet (e.g. {work[0]}): use `brain release`, which pushes only on a green gate"
    return ""


def own_branch_line(project: Path) -> str:
    """What to do first in a checkout that stands on the release branch, as a
    new project and a repository added in the middle of a chat do; or ""."""
    me, rel = br.current_branch(project), c.load_manifest(project).get("release", {}) or {}
    if rel.get("rule") != "main-on-green" or me != rel.get("branch", "main"):
        return ""
    return f"this checkout is on {me}, and only `BRAIN release` writes to {me}: before the first change `git switch -c claude/<short name>`"


def record_test(project: Path):
    """The function that tells a record of the work from the work, for this
    repository: the contract's bookkeeping, and in the brain its inbox."""
    brain = br.is_brain(project)
    return lambda path: is_bookkeeping(path) or (brain and path.startswith(br.BRAIN_RECORDS))


def commit_records(project: Path, message: str = "chore(brain): checkpoint") -> tuple[bool, str]:
    """Commit the changed bookkeeping files and nothing else: (committed
    something, problem). The manifest and the project's own tools are work:
    a changed gate command never rides along under a checkpoint."""
    is_record = record_test(project)
    books = [f for _, f in br.changed(project) if is_record(f)]
    if not books:
        return False, ""
    half = br.under_way(project)
    if half:
        return False, f"{half} is half done here; finish it or end it, `git status` says how"
    spec = "\n".join(f":(literal){f}" for f in dict.fromkeys(books)) + "\n"
    added = br.run(project, "add", "-A", "--pathspec-from-file=-", text_in=spec)
    # No commit hooks: a hook that runs the project's whole suite has nothing to test here.
    made = br.run(project, "commit", "-q", "--no-verify", "-m", message, "--pathspec-from-file=-", text_in=spec,
                  env=br.identity_env(project)) if added.returncode == 0 else added
    if made.returncode != 0:
        return False, c.clip(made.stderr or made.stdout, 160)
    return True, ""


def push_bookkeeping(project: Path) -> str:
    """Commit and push the contract's bookkeeping files so the next cloud
    session can see them (unpushed work is invisible to a new container).
    Only bookkeeping is committed here; real work is committed by its author."""
    project = Path(project)
    if not (project / ".git").exists():
        return "not pushed: the project is not a git repository"
    from . import gate
    if gate.running(project) == gate.MERGE:
        return f"noted here, not pushed: {gate.MERGING}. The merge takes the note along when it ends"
    books, problem = commit_records(project)
    if problem:
        return "not pushed: could not commit the checkpoint (" + problem + ")"
    others = [f for _, f in br.changed(project) if not is_bookkeeping(f)]
    if not br.has_remote(project):
        return ("checkpoint committed; " if books else "") + "not pushed: the project has no remote"
    branch = br.current_branch(project)
    blocked = release_branch_block(project, branch) if branch else br.no_branch(project) + ", then checkpoint again"
    # Work that is not on the remote is lost when the container is reclaimed:
    # unreleased commits on the release branch, and uncommitted changes. A
    # snapshot of the whole working folder goes to a private side branch, so
    # the next session can restore it (boot points to it).
    snap = snapshot_to_wip(project) if (blocked or others) else ""
    snap = f"; {snap}" if snap else ""
    if blocked:
        return "checkpoint committed; not pushed: " + blocked + snap
    for again in (True, False):
        pushed = br.run(project, "push", "-q", "-u", "origin", branch, timeout=180)
        if pushed.returncode == 0:
            break
        # Another chat pushed this branch first: take its commits in, once.
        theirs = again and not br.fetch(project) and br.sha_of(project, f"origin/{branch}")
        if not theirs or br.contains(project, "HEAD", theirs):
            return "checkpoint committed; PUSH FAILED: " + c.clip(pushed.stderr, 140) + snap
        ok, why = br.merge(project, f"origin/{branch}")
        if not ok:
            return f"checkpoint committed; PUSH FAILED: origin/{branch} has other commits: {why}" + snap
    note = f"; {len(others)} other uncommitted change(s) left for their author" if others else ""
    return f"checkpoint pushed to {branch}{note}{snap}"


def snapshot_to_wip(project: Path, sid: str | None = None) -> str:
    """Push the working folder as it is to this chat's side branch."""
    return br.snapshot(project, sid)


def _work_repos(brain_root: Path | None = None) -> list[Path]:
    """Git working folders beside the brain that have a remote: the projects
    a session may have changed, managed by the brain or not. Bare repositories,
    folders without a remote and copies of the brain, which is public, are
    left out."""
    out = []
    for p in c.sibling_dirs(brain_root):
        try:
            if (p / ".git").exists() and not br.is_brain(p) and git(p, "remote"):
                out.append(p)
        except OSError:
            continue
    return out


def _worktrees(project: Path) -> list[Path]:
    """The project's other working folders, where helpers work apart."""
    rows = git(project, "worktree", "list", "--porcelain").split("\n\n")
    folders = [Path(r.splitlines()[0][len("worktree "):]) for r in rows if r.startswith("worktree ") and "\nprunable" not in r]
    return [f for f in folders if f.is_dir() and f.resolve() != Path(project).resolve() and (f / ".git").is_file()]


def autosave(brain_root: Path | None = None, sid: str | None = None) -> list[str]:
    """Save every changed project beside the brain to its private side branch
    ``brain/wip/<session>``: at the end of every turn where hooks run, and at
    every ``brain save`` and checkpoint where they do not. Only the side
    branch is pushed (never a real branch, never forced), so nothing the
    owner sees changes until a chat restores it."""
    notes, folders = [], _work_repos(brain_root)
    known = {p.resolve() for p in folders}
    for p in folders + [w for p in list(folders) for w in _worktrees(p) if w.resolve() not in known]:
        try:
            n = br.snapshot(p, sid)
        except (OSError, subprocess.SubprocessError) as e:
            n = f"snapshot failed ({type(e).__name__})"
        if n:
            notes.append(f"{p.name}: {n}")
    return notes


def restore_hints(brain_root: Path | None = None, skip: set[str] | None = None) -> list[str]:
    """Lines for the start of a chat: work in a project beside the brain that
    its checked-out branch lacks. Projects in ``skip`` (resolved paths)
    already got boot's continue block."""
    lines = []
    for p in _work_repos(brain_root):
        if str(p.resolve()) in (skip or set()):
            continue
        br.fetch(p, timeout=40)
        lines += [f"{p.name}: {l}" for l in unrestored(p)]
    return lines


def unrestored(project: Path) -> list[str]:
    """What this checkout lacks: the main chat's line first, with the one
    command that brings it in, then what others released, unsaved work and
    other open branches."""
    line = br.lead_line(project)
    if line is None:
        main, n = br.behind(project)
        return ([f"{main} has {n} commit(s) that are not here: `BRAIN boot --restore` takes them in"] if n else []) + br.open_lines(project)
    what = "" if br.contains(project, "HEAD", line.sha) else \
        f"{br.out(project, 'rev-list', '--count', f'HEAD..{line.sha}') or 'its'} commit(s)"
    what += (" and " if what and line.snapshot else "") + ("unsaved changes" if line.snapshot else "")
    first = (f"earlier work is not here yet: {line.name or 'a chat that never pushed its branch'}, {what}, "
             f"saved {br.age(line.when)} ago. Bring it in before anything else: `BRAIN boot --restore`")
    return [first, *[l for l in br.open_lines(project, skip={line.name}) if "saved but not here" not in l]]


def push_brain_records(brain_root: Path | None = None) -> str:
    """Land what this chat recorded in the brain (its own inbox files, nothing
    else) on the brain's ``main``, whatever branch is checked out."""
    from . import land
    return land.records(Path(brain_root or c.BRAIN_ROOT))


def last_gate(project: Path) -> str:
    rows = c.read_jsonl(Path(project) / ".brain" / "log" / "gates.jsonl")
    if not rows:
        return "no gate has run"
    r = rows[-1]
    if r.get("exit") is None:
        return f"gate {r.get('gate')}: {r.get('note') or 'not run'}"
    where = f" on {str(r.get('commit'))[:7]}" if r.get("commit") else ""
    return f"gate {r.get('gate')} exit {r.get('exit')} at {str(r.get('at', ''))[:16]}{where}"


RESUME_LIMIT = 3000  # bytes


def since_note(project: Path, st: dict, ref: str = "HEAD") -> str:
    """The commits made after the position was stated, so a stale note is
    never taken for the present."""
    then = said.parse_time(noted(st))
    if then is None:
        return ""
    # Neither what came with the note in the same second nor the brain's own commits (the
    # checkpoint, the texts of a new version) are work done since.
    rows = br.out(project, "log", ref, f"--since={int(then.timestamp()) + 1}", "--no-merges", "--invert-grep", "--grep=^chore(brain)", "--format=%s", "--", ":(top)",
                  ":(top,exclude).brain", ":(top,exclude)STATUS.md").splitlines()
    if not rows:
        return ""
    return (f"since that note ({br.age(int(then.timestamp()))} ago), {len(rows)} commit(s): "
            + "; ".join(c.clip(r, 90) for r in rows[:5]) + (" …" if len(rows) > 5 else ""))


def chats_line(project: Path) -> str:
    """One line about the auxiliary chats this project has open, or ""."""
    try:
        from . import chats
        return chats.summary(project)
    except Exception:
        return ""


def outdated(st: dict, later: str) -> bool:
    """True when the position is more than a day old and work came after it
    (``later``: since_note). It named a task as the present one that had been
    released five days before."""
    then = said.parse_time(noted(st))
    return bool(later) and then is not None and (c.now() - then).total_seconds() > OLD_NOTE


_BRANCH = re.compile(r"\b(?:claude|codex|feature|fix|brain)/[\w./-]*\w")


def _in_already(project: Path, step: str) -> str:
    """A planned step that names a branch which is in this one by now says so: a
    chat that took a project over was told to merge what it had merged half an
    hour before, because nobody had written a new position yet."""
    from . import branches as br
    named = _BRANCH.findall(step)
    for n in named:
        tip = br.sha_of(project, f"refs/remotes/origin/{n}") or br.sha_of(project, f"refs/heads/{n}")
        if n == br.current_branch(project) or not tip or not br.contains(project, "HEAD", tip):
            return step
    return step + (f" (done: {'that branch is' if len(named) == 1 else 'those branches are'} in this one)" if named else "")


def position_lines(project: Path) -> list[str]:
    """Where the project stands, from the state file and what happened since:
    whichever is newer comes first."""
    st = read_state(project)
    later = since_note(project, st)
    old = outdated(st, later)
    lines = [later + ". Where it stands now follows from these and the progress line, not from the old note"] if old else []
    lines.append((f"old note of {said.miami(noted(st))}: " if old else "") + f"item: {st.get('item') or 'none'} · last done: {st.get('last_done') or 'none'}"
                 + (" · planned then: " + "; ".join(st["next_list"]) if old and st["next_list"] else ""))
    if st["next_list"] and not old:
        lines.append("next: " + "; ".join(_in_already(project, x) for x in st["next_list"]))
    if st.get("blockers") and st["blockers"] != "none":
        lines.append("blockers: " + st["blockers"])
    if st.get("notes"):
        note = " ".join(st["notes"].split())
        lines.append("notes: " + (note if len(note) <= 600 else "…" + note[-600:] + " (whole: .brain/STATE.md)"))
    return lines + ([later] if later and not old else [])


def lesson_lines(project: Path, n: int = 5) -> list[str]:
    """The project's own lessons, newest first, whatever field they were
    written in (chats without the brain write them by hand)."""
    out = []
    for r in reversed(c.read_jsonl(Path(project) / ".brain" / "memory" / "lessons.jsonl")):
        text = next((str(r[k]) for k in ("text", "lesson", "rule", "note", "what") if r.get(k)), "")
        if text and r.get("status", "active") not in ("retired", "superseded"):
            out.append("lesson: " + c.clip(text, 200))
        if len(out) == n:
            break
    return out


def resume_lines(project: Path) -> list[str]:
    """What a chat needs to carry on after its context was compacted, all read
    from disk: position, his last messages, the other chats, what is open."""
    project = Path(project)
    st = read_state(project)
    lines = [f"{project.name} on {br.current_branch(project) or 'no branch'} · stage {st.get('stage')} · size {st.get('tier')}"]
    lines += position_lines(project)
    chats = chats_line(project)
    if chats:
        lines.append(chats)
    lines += br.unmerged_lines(project)
    lines += [f"he wrote {m}" for m in said.recent(project, 3, 260)]
    from . import req
    try:
        open_reqs = [r for r in req.load(project) if r.get("status", "open") == "open"]
    except req.LedgerError as e:
        open_reqs = []
        lines.append(f"PROBLEM: {e}; run `brain req check` and repair it first")
    for r in open_reqs[:4]:
        lines.append(f"open {r.get('id')}: {c.clip(r.get('quote', ''), 80)}" + (f" → {c.clip(r['passes_when'], 60)}" if r.get("passes_when") else ""))
    if len(open_reqs) > 4:
        lines.append(f"… {len(open_reqs) - 4} more open requirement(s): brain req list --open")
    flight = [f for _, f in br.changed(project) if not is_bookkeeping(f)]
    if flight:
        lines.append("uncommitted work: " + ", ".join(flight[:5]) + (f" (+{len(flight) - 5})" if len(flight) > 5 else ""))
    lines.append(last_gate(project))
    lines += lesson_lines(project, 3)
    out, size = [], 0
    for l in lines:
        size += len(l.encode()) + 1
        if size > RESUME_LIMIT:
            break
        out.append(l)
    return out


# ---------------------------------------------------------------- owner files
def open_needs(project: Path) -> list[str]:
    """Titles of NEEDS_YOU items that have no RESOLVED line under them."""
    text = c.read_text(Path(project) / "NEEDS_YOU.md")
    out, title, resolved = [], None, False
    for line in text.splitlines() + ["## end"]:
        if line.startswith("## "):
            if title and not resolved:
                out.append(title)
            title, resolved = line[3:].strip(), False
            if title == "end":
                title = None
        elif "RESOLVED" in line.upper():
            resolved = True
    return out


def req_counts(project: Path) -> dict:
    from . import req
    try:
        rows = req.load(project)
    except req.LedgerError:
        return {"total": 0, "done": 0, "open": 0, "dropped": 0, "broken": True}
    out = {"total": len(rows), "done": 0, "open": 0, "dropped": 0}
    for r in rows:
        out[r.get("status", "open") if r.get("status") in ("done", "dropped") else "open"] += 1
    return out


def last_run(project: Path) -> dict:
    logs = sorted((Path(project) / ".brain" / "log").glob("[0-9]*-*.json"))  # not open-session.json
    return c.read_json(logs[-1], {}) if logs else {}


def project_cost(project: Path) -> tuple[float, int]:
    """(list price, sessions) of every session recorded for the project."""
    from . import ledger
    costs = [(r.get("totals") or {}).get("cost") for r in ledger.project_records(project)[0]]
    costs = [x for x in costs if isinstance(x, (int, float))]
    return sum(costs), len(costs)


def write_status(project: Path) -> str:
    """Generate the owner's STATUS.md (at most 40 lines) from state and logs."""
    project = Path(project)
    m, st = c.load_manifest(project), read_state(project)
    title = m.get("project", {}).get("title", project.name)
    rq, needs, run = req_counts(project), open_needs(project), last_run(project)
    cost, sessions = project_cost(project)
    stage = st.get("stage") or m.get("stage") or ""  # most projects never name one: then the page does not say "intake" for ever
    lines = [f"# Status: {title}", "", f"Updated {said.miami(st.get('updated') or None)} (Miami)" + (f" · stage: {stage}" if stage not in ("", "intake") else ""), ""]
    later = since_note(project, st)
    old = outdated(st, later)
    lines += ["## Where things stand", ""] + ([f"- {later[0].upper()}{later[1:]}"] if old else [])
    lines += [f"- {'That note, ' + said.miami(noted(st)) if old else 'Working on'}: {st.get('item') or 'nothing yet'}", f"- Last finished{' then' if old else ''}: {st.get('last_done') or 'nothing yet'}"]
    if st["next_list"]:
        lines.append(f"- {'Planned then' if old else 'Next'}: " + "; ".join(st["next_list"]))
    if st.get("blockers") and st["blockers"] != "none":
        lines.append(f"- Blocked: {st['blockers']}")
    from . import orient
    feats = orient.parse_features(c.read_text(project / orient.FEATURES))
    if feats:
        todo = [f for f in feats if f.get("passes") is not True]
        behind = orient.list_behind(project) if todo else 0
        lines.append(f"- Requirements: {len(feats) - len(todo)} of {len(feats)} pass their check" + (f"; open: {', '.join(c.clip(str(f.get('description') or f.get('id')), 60) for f in todo[:4])}"
                     + (f" and {len(todo) - 4} more" if len(todo) > 4 else "") if todo else "")
                     + (f". Nobody has gone through this list for {behind} changes, so some of the open ones may be finished" if behind else ""))
    if rq["total"]:
        lines.append(f"- {'In the older ledger' if feats else 'Requirements'}: {rq['done']} of {rq['total']} done with evidence, {rq['open']} open" + (f", {rq['dropped']} dropped" if rq["dropped"] else ""))
    lines += ["", "## Needs you", ""]
    lines += [f"- {n}" for n in needs[:8]] if needs else ["- Nothing right now."]
    if needs:
        lines.append("\nDetails and click steps are in `NEEDS_YOU.md`.")
    lines += ["", "## Cost", ""]
    if run.get("totals"):
        t = run["totals"]
        lines.append(f"- Last session: about ${t.get('cost', 0):.2f} at list prices, {int(t.get('out', 0)):,} output tokens, {run.get('helpers', 0)} helper(s)")
    if sessions:
        lines.append(f"- Project to date: about ${cost:.2f} at list prices over {sessions} recorded session(s)")
    if not run.get("totals") and not sessions:
        lines.append("- No session has been recorded yet.")
    lines.append("- On a subscription these are list-price equivalents, not charges.")
    recent = [l for l in st["log"][-5:]]
    if recent:
        lines += ["", "## Recent", ""] + [f"- {l}" for l in recent]
    text = "\n".join(lines[:40]).rstrip() + "\n"
    c.write_text(project / "STATUS.md", text)
    return text


def git(path: Path, *args: str) -> str:
    """Output of a git command, "" when it failed. Only trailing whitespace is
    removed: porcelain status lines begin with a significant space."""
    return br.out(path, *args)


def repo_cleanliness(path: Path) -> list[str]:
    """Reasons a repository is not ready to be left: uncommitted or unpushed work."""
    if not (Path(path) / ".git").exists():
        return []
    problems = []
    dirty = [l for l in git(path, "status", "--porcelain").splitlines() if l.strip()]
    if dirty:
        problems.append(f"{len(dirty)} uncommitted change(s)")
    branch = git(path, "rev-parse", "--abbrev-ref", "HEAD")
    upstream = git(path, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if not upstream:
        alone = git(path, "rev-list", "--count", "HEAD", "--not", "--remotes")
        if alone != "0":  # an empty branch, as every cloud chat starts with, holds nothing to push
            problems.append(f"branch {branch} has never been pushed" if branch and branch != "HEAD" else "no commit has been pushed yet")
    else:
        ahead = git(path, "rev-list", "--count", f"{upstream}..HEAD")
        if ahead and ahead != "0":
            problems.append(f"{ahead} commit(s) not pushed")
    return problems


def open_elsewhere(project: Path) -> list[str]:
    """What the next main chat takes over besides this branch: auxiliary chats
    and branches with work that nobody merged or explained."""
    from . import chats
    crew = chats.summary(project)
    stray = chats.unexplained(project, chats.load(project))
    out = [f"Auxiliary {crew}"] if crew else []
    out += [l[0].upper() + l[1:] for l in br.saved_lines(project)]
    if stray:
        out.append("Branches with work nobody has merged or explained: " + "; ".join(f"{b['name']} ({c.clip(b['subject'], 50)})" for b in stray[:6])
                   + (f" and {len(stray) - 6} more" if len(stray) > 6 else "") + " → `BRAIN chats audit`")
    return out


def handover(project: Path, brain_root: Path | None = None) -> tuple[list[str], str]:
    """Write .brain/HANDOVER.md and return (problems, text). The note is what a
    fresh chat needs; the problems are what must be fixed before leaving."""
    project = Path(project)
    release_lease(project)
    st, m = read_state(project), c.load_manifest(project)
    rq, needs = req_counts(project), open_needs(project)
    from . import orient
    feats = orient.parse_features(c.read_text(project / orient.FEATURES))
    if feats:
        good = sum(f.get("passes") is True for f in feats)
        rq = {"done": good, "total": len(feats), "open": len(feats) - good}
    branch = br.current_branch(project)
    lines = [
        f"# Handover: {m.get('project', {}).get('title', project.name)}", "",
        f"Written {said.miami(st.get('updated') or None)} (Miami). A new chat needs both repositories attached and one message: **Continue**", "",
        f"- Stage: {st.get('stage')} · size: {st.get('tier')}", f"- In progress: {st.get('item') or 'none'}",
        f"- Last finished: {st.get('last_done') or 'none'}", "- Next: " + ("; ".join(st["next_list"]) or "see .brain/PLAN.md"),
        f"- Blockers: {st.get('blockers') or 'none'}", f"- Branch with the work: {branch or 'unknown'}",
        f"- Requirements: {rq['done']}/{rq['total']} done, {rq['open']} open", f"- Waiting on the owner: {len(needs)} item(s)",
    ]
    later = since_note(project, st)
    lines += [f"- {later[0].upper()}{later[1:]}"] if later else []
    lines += [f"- {l}" for l in open_elsewhere(project)]
    if st.get("notes"):
        lines += ["", "## Half-finished work and where it lives", "", st["notes"]]
    text = "\n".join(lines) + "\n"
    c.write_text(project / ".brain" / "HANDOVER.md", text)
    write_status(project)
    # The note itself is bookkeeping: commit and push it here, otherwise writing
    # it would make the repository "not clean" and handover could never pass.
    pushed = push_bookkeeping(project)
    problems = [f"project: {pushed}"] if "FAILED" in pushed or pushed.startswith("not pushed: could not") else []
    problems += [f"project: {p}" for p in repo_cleanliness(project)]
    brain_msg = push_brain_records(brain_root)
    if "FAILED" in brain_msg or "not committed" in brain_msg:
        problems.append(f"brain: {brain_msg}")
    problems += [f"brain: {p}" for p in repo_cleanliness(Path(brain_root or c.BRAIN_ROOT))]
    return problems, text


# ---------------------------------------------------------------- cli
def cmd_checkpoint(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    stop_push()
    said.sync(project)
    st = checkpoint(project, args.item, args.done, args.next, args.stage, args.tier, args.note, args.blockers, args.clear_notes)
    write_status(project)
    print(f"checkpoint: stage {st['stage']} · item: {st['item'] or 'none'} · next: {st['next'] or '-'}")
    if args.item is None and args.next is None and not args.done and since_note(project, st):
        print(f"that position is from {said.miami(noted(st))} and work came after it: say where it stands now with `BRAIN checkpoint --item \"…\" --next \"…\"`")
    refused = learned_zone_refusal()
    if refused:
        print(refused)
    if args.push:
        msg = push_bookkeeping(project)
        print(msg)
        brain_msg = push_brain_records()
        if brain_msg:
            print(brain_msg)
        if "FAILED" in msg or "FAILED" in brain_msg:
            return 1
    # What the Stop hook does after every turn, done here too: hooks do not run
    # in two-repository chats, so every changed project beside the brain gets
    # its unsaved work pushed to its private side branch at each checkpoint.
    try:
        for n in autosave():
            print("wip: " + n)
    except Exception as e:  # saving is a fallback; it must not break the checkpoint
        print(f"wip: snapshot failed ({type(e).__name__})")
    if size.note():
        print(size.note())
    if refused and refused.startswith("REFUSED"):
        return 1
    return 0


def learned_zone_hand_edits(brain_root: Path | None = None) -> list[str]:
    """Changes to the brain's learned zone on this branch or in this folder
    that the learning pipeline did not make: `brain learn verify` replays the
    recorded deltas and these files do not match. The backstop for the
    PreToolUse guard, which does not run where hooks do not load
    (two-repository chats)."""
    from . import learn
    from .guard import zone_of
    root = Path(brain_root or c.BRAIN_ROOT)
    if not (root / ".git").exists():
        return []
    base = learn.default_base(root)
    names = set(git(root, "diff", "--name-only", base, "--", *learn.ZONE_DIRS).splitlines())
    names |= set(git(root, "ls-files", "--others", "--exclude-standard", "--", *learn.ZONE_DIRS).splitlines())
    names = sorted(n for n in names if n and zone_of(n) == "learned")
    return names if names and not learn.verify(root, base, strict=True)[0] else []


def learned_zone_refusal(brain_root: Path | None = None) -> str:
    """One line when the learned zone holds hand edits, else "". Checkpoints
    never commit these files (only inbox records are landed); once the zone
    is locked, and always for his standing rules, the line starts with REFUSED
    and the checkpoint exits 1."""
    try:
        names = learned_zone_hand_edits(brain_root)
    except Exception:
        return ""
    if not names:
        return ""
    from . import rules
    from .guard import locked
    shown = ", ".join(names[:3]) + (f" (+{len(names) - 3})" if len(names) > 3 else "")
    word = "REFUSED" if locked(brain_root) or {rules.PAGE, rules.FILE} & set(names) else "WARNING"
    return (f"{word}: hand edits to the brain's learned zone ({shown}) did not come through `brain learn` or `brain rule add`; "
            f"they are not landed. Undo with `git -C {Path(brain_root or c.BRAIN_ROOT)} checkout -- <file>` "
            "and record a lesson with `brain learn note`, a rule of his with `brain rule add`.")


def cmd_resume(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    said.sync(project)
    from .detect import kit_lines
    for l in resume_lines(project) + kit_lines(None, str(project)) + [l for l in [size.note()] if l]:
        print(l)
    print("Before the next edit read again what you were working from: your brief or .brain/PLAN.md, and the decisions it rests on.")
    return 0


def cmd_status(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    lines = write_status(project).rstrip().splitlines()
    shown = lines if args.full else [l for l in lines if l.strip()][:14]
    print("\n".join(shown))
    if not args.full and len(shown) < len([l for l in lines if l.strip()]):
        print("… the rest is in STATUS.md (or: brain status --full)")
    from . import week
    for l in week.lines(week.read()):
        print(l)
    return 0


def cmd_handover(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    br.fetch(project)  # what other chats pushed meanwhile belongs in the note
    problems, _ = handover(project)
    if problems:
        print("not ready to hand over yet (the note was written; fix these, then run handover again):")
        for p in problems:
            print(" -", p)
        return 1
    print("ready: both repositories are committed and pushed; .brain/HANDOVER.md is written. This chat merges and releases nothing any more")
    for l in open_elsewhere(project):
        print("the next chat takes over: " + l)
    print("paste in a new chat with both repositories attached:  Continue")
    return 0


def cmd_save(args) -> int:
    """What the Stop hook does after every turn, as one cheap command: every
    changed project beside the brain gets its unsaved work (committed or not)
    pushed to its private side branch brain/wip/<session>. Works before
    `init`. Without hooks (two-repository chats) nothing else saves work
    between commits: a chat cut right after writing its code lost all of it
    (T1 trial, 5 Dec: 5 features written, cut before the commit)."""
    save_words()
    try:
        notes = autosave()
    except Exception as e:
        print(f"save failed ({type(e).__name__})")
        return 1
    print("; ".join(notes) if notes else "saved: nothing unsaved")
    return 1 if any("not saved" in n or "NOT pushed" in n or "failed" in n for n in notes) else 0


def register(sub) -> None:
    p = sub.add_parser("save", help="push every changed project's unsaved work to its brain/wip side branch (no hooks needed)")
    p.set_defaults(func=cmd_save)
    p = sub.add_parser("checkpoint", help="record where the project stands (the single state file)")
    c.add_project_arg(p)
    p.add_argument("--item", help="what is in progress now")
    p.add_argument("--done", help="what was just finished")
    p.add_argument("--next", action="append", help="up to three next items (repeat the flag)")
    p.add_argument("--stage", choices=STAGES)
    p.add_argument("--tier", type=int, choices=(1, 2, 3))
    p.add_argument("--note", help="half-finished work and where it lives")
    p.add_argument("--blockers")
    p.add_argument("--clear-notes", action="store_true")
    p.add_argument("--push", action="store_true", help="also commit the bookkeeping files and push the branch, so a new session can see them")
    p.set_defaults(func=cmd_checkpoint)
    p = sub.add_parser("resume", help="where the work stands, right after the context was compacted")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_resume)
    p = sub.add_parser("status", help="regenerate and print the owner's STATUS.md")
    c.add_project_arg(p)
    p.add_argument("--full", action="store_true", help="print the whole file")
    p.set_defaults(func=cmd_status)
    p = sub.add_parser("handover", help="write the handover note and check both repositories are clean and pushed")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_handover)


# --------------------------------------------------- the owner's words, saved by script
strip_secrets = c.strip_secrets


def _request_targets(brain_root: Path | None, since: float | None) -> list[Path]:
    """Git projects beside the brain where this chat's messages belong: the
    managed one (the one boot chose when several are attached), and new ones
    (no commits, or none older than ``since``, the start of this chat). An
    unmanaged repository with older history is left alone, and the brain
    itself, which is public, is never written."""
    out, managed = [], []
    for p in c.sibling_dirs(brain_root):
        try:
            if not (p / ".git").exists():
                continue
            if c.is_managed(p) or (p / ".brain").is_dir():
                (managed if c.is_managed(p) else out).append(p)
                continue
            first = git(p, "log", "--reverse", "--format=%ct", "--max-parents=0", "HEAD")
            if not first or (since is not None and min(int(x) for x in first.split()) >= since):
                out.append(p)  # no commits yet, or every root commit made during this chat
        except (OSError, ValueError, subprocess.SubprocessError):
            continue
    if len(managed) > 1:
        from .detect import detect
        chosen = detect(brain_root).get("project")
        managed = [p for p in managed if chosen and p.resolve() == Path(chosen).resolve()] or managed[:1]
    return managed + out


def save_request(brain_root: Path | None, prompt: str, sid: str | None = None, since: float | None = None,
                 push: bool = True, when: str = "") -> list[Path]:
    """Add one message to `.brain/REQUESTS.md` of each target project and push
    its snapshot where a remote exists. Returns the projects written."""
    done = []
    prompt = str(prompt or "")
    if not prompt.strip() or said.MACHINE.match(prompt):
        return done
    for p in dict.fromkeys(said.home(p, prompt) for p in _request_targets(brain_root, since)):
        try:
            if said.add(p, [(when or c.now_iso(), prompt)]):
                done.append(p)
                if push and git(p, "remote"):
                    snapshot_to_wip(p, sid)
        except (OSError, subprocess.SubprocessError):
            continue
    return done


def _push_note(sid: str | None) -> Path:
    from . import hookstate
    return hookstate.state_dir() / f"{hookstate._safe(sid or c.session_id())}.pushing"


def push_later(projects: list[Path], sid: str | None = None) -> None:
    """Push the snapshots of these projects from a process of its own, so that
    he does not wait for the network. It leaves git's index alone: the chat is
    about to use it."""
    projects = [str(p) for p in projects if git(p, "remote")]
    if not projects:
        return
    stop_push(sid)
    code = "import sys; sys.path.insert(0, sys.argv[1]); from pathlib import Path; from engine import branches\nfor p in sys.argv[3:]: branches.snapshot(Path(p), sys.argv[2])"
    child = subprocess.Popen([sys.executable, "-B", "-c", code, str(Path(__file__).resolve().parents[1]), str(sid or c.session_id()), *projects],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                             env=dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0"))
    c.write_text(_push_note(sid), str(child.pid))


def stop_push(sid: str | None = None) -> bool:
    """End a push that is still waiting for the network before a newer
    snapshot is made: finishing later, it would lay the older state on top.
    What git has already sent stays, and the next snapshot builds on it. True
    when one was ended: whoever did it makes that next snapshot."""
    note, ended = _push_note(sid), False
    pid = c.read_text(note).strip()
    if pid.isdigit():
        try:
            if b"branches.snapshot" in Path(f"/proc/{pid}/cmdline").read_bytes():
                os.killpg(int(pid), signal.SIGTERM)   # with the git it started: left alone, that one holds the branch on the server
                ended = True
        except OSError:
            pass
    if pid:
        note.unlink(missing_ok=True)
    return ended


def save_words(brain_root: Path | None = None, sid: str | None = None, since: float | None = None) -> list[Path]:
    """Every message he has sent in this chat so far, added to the project it
    is about. Called by each command that saves the work, before it does."""
    try:
        stop_push(sid)
        return [p for p in _request_targets(brain_root, since) if said.sync(p, sid)]
    except Exception:
        return []


def last_request(project: Path, width: int = 160) -> str:
    """The latest saved request as one line, or ""."""
    rows = said.recent(project, 1, width)
    return rows[0] if rows else ""
