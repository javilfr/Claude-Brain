"""Project state: one checkpoint file, the owner's status page, and handover.

``.brain/STATE.md`` is the only place a project's position is recorded. An
earlier project kept status in five files that ended up contradicting each
other; here everything else (``STATUS.md``, the handover note) is generated
from this file.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from . import common as c

FIELDS = ("contract", "stage", "tier", "item", "last_done", "next", "blockers", "session", "updated")
STAGES = ("intake", "requirements", "research", "plan", "build", "verify", "deliver", "learn", "done")
LEASE_MINUTES = 120  # another session that checkpointed this recently is probably still working
LOG_KEEP = 30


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
    """A line of warning when a different session checkpointed recently."""
    other = st.get("session", "")
    if not other or other in ("none", c.session_id()):
        return ""
    try:
        import datetime as dt
        then = dt.datetime.fromisoformat(st.get("updated", "").replace("Z", "+00:00"))
        mins = (c.now() - then).total_seconds() / 60
    except ValueError:
        return ""
    if mins < LEASE_MINUTES:
        return f"another session ({other[:8]}) checkpointed {int(mins)} min ago: two chats on one project cause conflicts; continue in one"
    return ""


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
        st["item"] = c.clip(item, 160)
    if nxt is not None:
        st["next"] = "; ".join(c.clip(n, 100).replace(";", ",") for n in nxt[:3])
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
        st["notes"] = (st["notes"] + "\n" if st["notes"] else "") + f"- {c.clip(note, 300)}"
    st["session"] = c.session_id()
    st["updated"] = c.now_iso()
    write_state(project, st)
    return st


def is_bookkeeping(path: str) -> bool:
    """Contract files that record the work but are not the work. The manifest
    and the project's own tools are excluded: changing a gate command or a
    project tool changes what "green" means, so it must not ride along as
    bookkeeping."""
    path = path.strip().strip('"')
    if path == ".brain/project.json" or path.startswith(".brain/ext/"):
        return False
    return path.startswith(".brain/") or path in ("STATUS.md", "NEEDS_YOU.md")


def release_branch_block(project: Path, branch: str) -> str:
    """Why a plain push of this branch is not allowed, or "".

    On the branch a project releases from, work reaches the remote only
    through `brain release` (which requires a green gate). A checkpoint may
    still push there when everything not yet on the remote is bookkeeping."""
    rel = c.load_manifest(project).get("release", {}) or {}
    if rel.get("rule") != "main-on-green" or branch != rel.get("branch", "main"):
        return ""
    if not git(project, "rev-parse", "--verify", "--quiet", f"origin/{branch}"):
        return f"this is the release branch ({branch}) and it has never been released: use `brain release`"
    ahead = [l for l in git(project, "diff", "--name-only", f"origin/{branch}", "HEAD").splitlines() if l.strip()]
    work = [f for f in ahead if not is_bookkeeping(f)]
    if work:
        return f"this is the release branch ({branch}) and {len(work)} changed file(s) are not released yet (e.g. {work[0]}): use `brain release`, which pushes only on a green gate"
    return ""


def write_checklist(project: Path) -> list[str]:
    """Open work as a short checklist file. An unattended run keeps going while
    this has open items and no blocker, so a progress report is never mistaken
    for completion."""
    st = read_state(project)
    items = []
    if st.get("item") and st["item"] != "none":
        items.append(f"[ ] in progress: {st['item']}")
    items += [f"[ ] next: {n}" for n in st["next_list"]]
    for r in c.read_jsonl(Path(project) / ".brain" / "requirements.jsonl"):
        if r.get("status", "open") == "open":
            items.append(f"[ ] {r.get('id')}: {c.clip(r.get('quote', ''), 90)}")
    text = "# Checklist\n\nGenerated by `brain checkpoint`. Work continues while any line is open and nothing blocks it.\n\n" + ("\n".join(f"- {i}" for i in items) if items else "- nothing open") + "\n"
    c.write_text(Path(project) / ".brain" / "CHECKLIST.md", text)
    return items


def push_bookkeeping(project: Path) -> str:
    """Commit and push the contract's bookkeeping files so the next cloud
    session can see them (unpushed work is invisible to a new container).
    Only bookkeeping is committed here; real work is committed by its author."""
    project = Path(project)
    if not (project / ".git").exists():
        return "not pushed: the project is not a git repository"
    changed = [l[3:] for l in git(project, "status", "--porcelain").splitlines() if l.strip()]
    others = [f for f in changed if not is_bookkeeping(f)]
    books = [f for f in changed if is_bookkeeping(f)]
    if books:
        # only paths that exist or are tracked: git rejects a pathspec that matches nothing
        paths = [p for p in (".brain", "STATUS.md", "NEEDS_YOU.md")
                 if (project / p).exists() or git(project, "ls-files", "--", p)]
        subprocess.run(["git", "-C", str(project), "add", "--", *paths], capture_output=True)
        made = subprocess.run(["git", "-C", str(project), "commit", "-q", "-m", "chore(brain): checkpoint", "--", *paths], capture_output=True, text=True)
        if made.returncode != 0:
            return "not pushed: could not commit the checkpoint (" + c.clip(made.stderr or made.stdout, 100) + ")"
    if not git(project, "remote"):
        return ("checkpoint committed; " if books else "") + "not pushed: the project has no remote"
    branch = git(project, "rev-parse", "--abbrev-ref", "HEAD")
    blocked = release_branch_block(project, branch)
    # Work that is not on the remote is lost when the container is reclaimed:
    # unreleased commits on the release branch, and uncommitted changes. A
    # snapshot of the whole working folder goes to a private side branch, so
    # the next session can restore it (boot points to it).
    snap = snapshot_to_wip(project) if (blocked or others) else ""
    snap = f"; {snap}" if snap else ""
    if blocked:
        return "checkpoint committed; not pushed: " + blocked + snap
    pushed = subprocess.run(["git", "-C", str(project), "push", "-q", "-u", "origin", branch], capture_output=True, text=True, timeout=120)
    if pushed.returncode != 0:
        return "checkpoint committed; PUSH FAILED: " + c.clip(pushed.stderr, 140) + snap
    note = f"; {len(others)} other uncommitted change(s) left for their author" if others else ""
    return f"checkpoint pushed to {branch}{note}{snap}"


WIP_PREFIX = "brain/wip/"


def wip_ref(sid: str | None = None) -> str:
    sid = "".join(ch for ch in (sid or c.session_id()) if ch.isalnum() or ch in "-_")[-24:] or "local"
    return WIP_PREFIX + sid


def snapshot_to_wip(project: Path, sid: str | None = None) -> str:
    """Push a snapshot of the whole working folder (tracked and untracked files,
    .gitignore respected) to ``brain/wip/<session>`` without touching HEAD, the
    index or any real branch. Each snapshot's parents are the previous snapshot
    of this session (so the push is always a fast-forward, never forced) and
    the current HEAD (so `git diff HEAD <ref>` shows exactly the unsaved work).
    Returns a short note, or "" when nothing needed saving."""
    project = Path(project)
    import os
    import tempfile
    ref = wip_ref(sid)
    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(td) / "index"))
        if not git(project, "config", "user.email"):
            # No identity configured (a fresh container or HOME): the snapshot
            # must still be saved, so it is signed by the brain itself.
            for k in ("GIT_AUTHOR", "GIT_COMMITTER"):
                env.setdefault(f"{k}_NAME", "Claude Brain")
                env.setdefault(f"{k}_EMAIL", "brain@localhost")
        def g(*a, input_text=None):
            return subprocess.run(["git", "-C", str(project), *a], capture_output=True, text=True, env=env,
                                  input=input_text, timeout=60)
        head = git(project, "rev-parse", "--verify", "--quiet", "HEAD")
        if head:
            g("read-tree", "HEAD")
        if g("add", "-A").returncode != 0:
            return "snapshot not saved (git add failed)"
        tree = g("write-tree").stdout.strip()
        if not tree:
            return "snapshot not saved (no tree)"
        on_remote = bool(head) and bool(git(project, "branch", "-r", "--contains", head))
        if head and on_remote and tree == git(project, "rev-parse", "HEAD^{tree}"):
            return ""  # nothing beyond HEAD, and HEAD is already on the remote
        prev = git(project, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{ref}") or \
            git(project, "rev-parse", "--verify", "--quiet", f"refs/heads/{ref}")
        parents = [x for x in (prev, head) if x]
        args = ["commit-tree", tree] + [y for p in dict.fromkeys(parents) for y in ("-p", p)]
        made = g(*args, input_text=f"brain: work-in-progress snapshot ({c.now_iso()})\n")
        commit = made.stdout.strip()
        if made.returncode != 0 or not commit:
            return "snapshot not saved (" + c.clip(made.stderr, 80) + ")"
    subprocess.run(["git", "-C", str(project), "update-ref", f"refs/heads/{ref}", commit], capture_output=True)
    if not git(project, "remote"):
        return f"work saved locally as {ref} (no remote)"
    pushed = subprocess.run(["git", "-C", str(project), "push", "-q", "origin", f"{commit}:refs/heads/{ref}"],
                            capture_output=True, text=True, timeout=120)
    if pushed.returncode != 0:
        return f"work snapshot NOT pushed ({c.clip(pushed.stderr, 100)})"
    subprocess.run(["git", "-C", str(project), "update-ref", f"refs/remotes/origin/{ref}", commit], capture_output=True)
    return f"unsaved work pushed as a snapshot to {ref}"


def _work_repos(brain_root: Path | None = None) -> list[Path]:
    """Git working folders beside the brain that have a remote: the projects
    a session may have changed, managed by the brain or not. Bare repositories
    and folders without a remote are left out."""
    out = []
    for p in c.sibling_dirs(brain_root):
        try:
            if (p / ".git").exists() and git(p, "remote"):
                out.append(p)
        except OSError:
            continue
    return out


def autosave(brain_root: Path | None = None, sid: str | None = None) -> list[str]:
    """Save every changed project beside the brain to its private side branch
    ``brain/wip/<session>``, by script, at the end of every turn (Stop hook).

    The overnight container-loss test (5 Dec) showed why: asked to build a
    new app, the brain never ran boot or checkpoint, so when the container
    was lost the next chat found nothing, exactly like plain Claude Code.
    Remembering a rule is not enough; a script must do it. Only the side
    branch is pushed (never a real branch, never forced), so nothing the
    owner sees changes until a chat restores it."""
    notes = []
    for p in _work_repos(brain_root):
        try:
            dirty = bool(git(p, "status", "--porcelain"))
            head = git(p, "rev-parse", "--verify", "--quiet", "HEAD")
            unpushed = bool(head) and not git(p, "branch", "-r", "--contains", head)
            if dirty or unpushed:
                n = snapshot_to_wip(p, sid)
                if n:
                    notes.append(f"{p.name}: {n}")
        except (OSError, subprocess.SubprocessError) as e:
            notes.append(f"{p.name}: snapshot failed ({type(e).__name__})")
    return notes


def restore_hints(brain_root: Path | None = None, skip: set[str] | None = None) -> list[str]:
    """Lines for the start of a chat: saved work in a project beside the
    brain that its checked-out branch does not have, with the commands to
    look at it and restore it. Projects in ``skip`` (resolved paths) already
    got boot's continue block, which names their chat branches."""
    out = []
    for p in _work_repos(brain_root):
        named = str(p.resolve()) in (skip or set())
        for b in ([] if named else chat_branches(p)):
            ref = b.split(" ")[0]
            out.append(f"Work from an earlier chat is in {p.name} on branch {b}. "
                       f"See it with `git -C {p} log --oneline HEAD..{ref}`; bring it in with "
                       f"`git -C {p} merge {ref}` before doing anything else.")
        snaps = wip_snapshots(p)
        if snaps:
            ref = snaps[0].split(" ")[0]
            out.append(f"Unsaved work from an earlier chat is in {p.name} on {', '.join(snaps)}. "
                       f"See it with `git -C {p} diff HEAD {ref} --stat`; restore it with "
                       f"`git -C {p} checkout {ref} -- .` before doing anything else, then commit.")
    return out


def wip_snapshots(project: Path, fetch: bool = True) -> list[str]:
    """Snapshot branches on the remote whose content is not in HEAD: lines for
    boot, newest first. A fetch of only those refs, with a short timeout."""
    project = Path(project)
    if fetch and git(project, "remote"):
        try:
            subprocess.run(["git", "-C", str(project), "fetch", "-q", "origin", f"+refs/heads/{WIP_PREFIX}*:refs/remotes/origin/{WIP_PREFIX}*"],
                           capture_output=True, timeout=15)
        except (OSError, subprocess.SubprocessError):
            pass
    refs = git(project, "for-each-ref", "--sort=-committerdate", "--format=%(refname:short) %(committerdate:iso-strict)",
               f"refs/remotes/origin/{WIP_PREFIX}", f"refs/heads/{WIP_PREFIX}").splitlines()
    head_tree = git(project, "rev-parse", "--verify", "--quiet", "HEAD^{tree}")
    out, seen = [], set()
    for line in refs:
        name, _, when = line.partition(" ")
        short = name.split(WIP_PREFIX, 1)[-1]
        if short in seen or short == wip_ref().split(WIP_PREFIX, 1)[-1]:
            continue
        seen.add(short)
        if git(project, "rev-parse", f"{name}^{{tree}}") == head_tree:
            continue
        if git(project, "merge-base", "--is-ancestor", name, "HEAD") or subprocess.run(
                ["git", "-C", str(project), "merge-base", "--is-ancestor", name, "HEAD"], capture_output=True).returncode == 0:
            continue
        if head_tree:
            # Only bookkeeping the snapshot adds or changes (the request boot
            # saved before the work began) is not unsaved work: pointing a
            # chat at it invites `git checkout <ref> -- .` over newer files.
            extra = git(project, "diff", "--name-only", "--diff-filter=AM", "HEAD", name).splitlines()
            if all(is_bookkeeping(x) for x in extra if x.strip()):
                continue
        out.append(f"{name} ({when[:16]})")
    return out[:3]


def chat_branches(project: Path, fetch: bool = True) -> list[str]:
    """Branches on the remote with commits the checked-out branch lacks, other
    than wip snapshots: an earlier cloud chat pushes its work to its own branch
    (claude/...), and the next chat starts on another one and does not look
    (container-loss test with the cloud instruction, 5 Dec). Newest first."""
    project = Path(project)
    if fetch and git(project, "remote"):
        try:
            subprocess.run(["git", "-C", str(project), "fetch", "-q", "origin"], capture_output=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            pass
    born = bool(git(project, "rev-parse", "--verify", "--quiet", "HEAD"))
    current = git(project, "rev-parse", "--abbrev-ref", "HEAD") if born else git(project, "symbolic-ref", "--short", "HEAD")
    refs = git(project, "for-each-ref", "--sort=-committerdate",
               "--format=%(refname:short) %(committerdate:iso-strict)", "refs/remotes/origin/").splitlines()
    out = []
    for line in refs:
        name, _, when = line.partition(" ")
        short = name.split("/", 1)[-1] if "/" in name else name
        if short in ("HEAD", current) or name.endswith("/HEAD") or short.startswith(WIP_PREFIX) or name == "origin":
            continue
        # An unborn branch (a fresh clone of a new repository whose main does
        # not exist yet) lacks every commit of the earlier chats' branches.
        ahead = git(project, "rev-list", "--count", f"HEAD..{name}" if born else name)
        if not ahead or ahead == "0":
            continue
        out.append(f"{name} ({when[:16]}, {ahead} commit(s) not in {current or 'HEAD'})")
    return out[:3]


def push_brain_records(brain_root: Path | None = None) -> str:
    """Commit and push what this session recorded in the brain (inbox records
    and the radar's state) on the brain's current branch. Only those paths:
    a working session never commits anything else in the brain."""
    root = Path(brain_root or c.BRAIN_ROOT)
    if not (root / ".git").exists():
        return ""
    paths = [p for p in ("learning/inbox", "learning/radar") if (root / p).exists()]  # git rejects a pathspec that matches nothing
    if not paths:
        return ""
    changed = [l for l in git(root, "status", "--porcelain", "--", *paths).splitlines() if l.strip()]
    if not changed:
        return ""
    subprocess.run(["git", "-C", str(root), "add", "--", *paths], capture_output=True)
    made = subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "learn: session records", "--", *paths], capture_output=True, text=True)
    if made.returncode != 0:
        return "brain records not committed (" + c.clip(made.stderr or made.stdout, 100) + ")"
    if not git(root, "remote"):
        return "brain records committed; no remote to push to"
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    pushed = subprocess.run(["git", "-C", str(root), "push", "-q", "-u", "origin", branch], capture_output=True, text=True, timeout=120)
    return f"brain records pushed to {branch}" if pushed.returncode == 0 else "brain records committed; PUSH FAILED: " + c.clip(pushed.stderr, 120)


def last_gate(project: Path) -> str:
    rows = c.read_jsonl(Path(project) / ".brain" / "log" / "gates.jsonl")
    if not rows:
        return "no gate has run"
    r = rows[-1]
    if r.get("exit") is None:
        return f"gate {r.get('gate')}: {r.get('note') or 'not run'}"
    where = f" on {str(r.get('commit'))[:7]}" if r.get("commit") else ""
    return f"gate {r.get('gate')} exit {r.get('exit')} at {str(r.get('at', ''))[:16]}{where}"


def resume_lines(project: Path) -> list[str]:
    """What a session needs to carry on after its context was compacted: at
    most twelve lines, all read from disk."""
    project = Path(project)
    st = read_state(project)
    lines = [f"stage {st.get('stage')} · size {st.get('tier')} · item: {st.get('item') or 'none'} · last done: {st.get('last_done') or 'none'}"]
    if st["next_list"]:
        lines.append("next: " + "; ".join(st["next_list"]))
    if st.get("blockers") and st["blockers"] != "none":
        lines.append("blockers: " + st["blockers"])
    if st.get("notes"):
        lines.append("notes: " + c.clip(st["notes"], 240))
    open_reqs = [r for r in c.read_jsonl(project / ".brain" / "requirements.jsonl") if r.get("status", "open") == "open"]
    for r in open_reqs[:4]:
        lines.append(f"open {r.get('id')}: {c.clip(r.get('quote', ''), 80)}" + (f" → {c.clip(r['passes_when'], 60)}" if r.get("passes_when") else ""))
    if len(open_reqs) > 4:
        lines.append(f"… {len(open_reqs) - 4} more open requirement(s): brain req list --open")
    flight = [l[3:] for l in git(project, "status", "--porcelain").splitlines() if l.strip() and not is_bookkeeping(l[3:])]
    if flight:
        lines.append("uncommitted work: " + ", ".join(flight[:5]) + (f" (+{len(flight) - 5})" if len(flight) > 5 else ""))
    lines.append(last_gate(project))
    return lines[:12]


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
    logs = sorted((Path(project) / ".brain" / "log").glob("*-*.json"))
    return c.read_json(logs[-1], {}) if logs else {}


def project_cost(project: Path) -> tuple[float, int]:
    total, n = 0.0, 0
    for f in (Path(project) / ".brain" / "log").glob("*-*.json"):
        rec = c.read_json(f, {}) or {}
        cost = (rec.get("totals") or {}).get("cost")
        if isinstance(cost, (int, float)):
            total += cost
            n += 1
    return total, n


def write_status(project: Path) -> str:
    """Generate the owner's STATUS.md (at most 40 lines) from state and logs."""
    project = Path(project)
    m, st = c.load_manifest(project), read_state(project)
    title = m.get("project", {}).get("title", project.name)
    rq, needs, run = req_counts(project), open_needs(project), last_run(project)
    cost, sessions = project_cost(project)
    lines = [f"# Status: {title}", "", f"Updated {st.get('updated') or c.now_iso()} · stage: {st.get('stage') or m.get('stage', 'intake')}", ""]
    lines += ["## Where things stand", "", f"- Working on: {st.get('item') or 'nothing yet'}", f"- Last finished: {st.get('last_done') or 'nothing yet'}"]
    if st["next_list"]:
        lines.append("- Next: " + "; ".join(st["next_list"]))
    if st.get("blockers") and st["blockers"] != "none":
        lines.append(f"- Blocked: {st['blockers']}")
    if rq["total"]:
        lines.append(f"- Requirements: {rq['done']} of {rq['total']} done with evidence, {rq['open']} open" + (f", {rq['dropped']} dropped" if rq["dropped"] else ""))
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
    """Output of a read-only git command. Only trailing whitespace is removed:
    porcelain status lines begin with a significant space."""
    try:
        return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, timeout=15).stdout.rstrip()
    except (OSError, subprocess.SubprocessError):
        return ""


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
        problems.append(f"branch {branch} has never been pushed" if branch and branch != "HEAD" else "no commit has been pushed yet")
    else:
        ahead = git(path, "rev-list", "--count", f"{upstream}..HEAD")
        if ahead and ahead != "0":
            problems.append(f"{ahead} commit(s) not pushed")
    return problems


def handover(project: Path, brain_root: Path | None = None) -> tuple[list[str], str]:
    """Write .brain/HANDOVER.md and return (problems, text). The note is what a
    fresh chat needs; the problems are what must be fixed before leaving."""
    project = Path(project)
    st, m = read_state(project), c.load_manifest(project)
    rq, needs = req_counts(project), open_needs(project)
    branch = git(project, "rev-parse", "--abbrev-ref", "HEAD")
    lines = [
        f"# Handover: {m.get('project', {}).get('title', project.name)}", "",
        f"Written at the checkpoint of {st.get('updated') or c.now_iso()}. A new chat needs both repositories attached and one message: **Continue**", "",
        f"- Stage: {st.get('stage')} · size: {st.get('tier')}", f"- In progress: {st.get('item') or 'none'}",
        f"- Last finished: {st.get('last_done') or 'none'}", "- Next: " + ("; ".join(st["next_list"]) or "see .brain/PLAN.md"),
        f"- Blockers: {st.get('blockers') or 'none'}", f"- Branch with the work: {branch or 'unknown'}",
        f"- Requirements: {rq['done']}/{rq['total']} done, {rq['open']} open", f"- Waiting on the owner: {len(needs)} item(s)",
    ]
    if st.get("notes"):
        lines += ["", "## Half-finished work and where it lives", "", st["notes"]]
    text = "\n".join(lines) + "\n"
    c.write_text(project / ".brain" / "HANDOVER.md", text)
    write_status(project)
    write_checklist(project)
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
    st = checkpoint(project, args.item, args.done, args.next, args.stage, args.tier, args.note, args.blockers, args.clear_notes)
    write_status(project)
    write_checklist(project)
    print(f"checkpoint: stage {st['stage']} · item: {st['item'] or 'none'} · next: {st['next'] or '-'}")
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
    if refused and refused.startswith("REFUSED"):
        return 1
    return 0


def learned_zone_hand_edits(brain_root: Path | None = None) -> list[str]:
    """Uncommitted or unpushed changes to the brain's learned zone that the
    learning pipeline did not make: `brain learn verify` replays the recorded
    deltas and these files do not match. The backstop for the PreToolUse guard,
    which does not run where hooks do not load (two-repository chats)."""
    from . import learn
    from .guard import zone_of
    root = Path(brain_root or c.BRAIN_ROOT)
    if not (root / ".git").exists():
        return []
    upstream = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    base = upstream or "HEAD"
    names = set(git(root, "diff", "--name-only", base, "--", *learn.ZONE_DIRS).splitlines())
    names |= set(git(root, "ls-files", "--others", "--exclude-standard", "--", *learn.ZONE_DIRS).splitlines())
    names = sorted(n for n in names if n and zone_of(n) == "learned")
    if not names:
        return []
    ok, lines = learn.verify(root, base)
    # While the zone is unlocked verify passes and lists mismatches as warnings.
    mismatched = not ok or any(l.startswith("warning: ") for l in lines)
    return names if mismatched else []


def learned_zone_refusal(brain_root: Path | None = None) -> str:
    """One line when the learned zone holds hand edits, else "". Checkpoints
    never commit these files (only inbox records are committed); once the zone
    is locked the line starts with REFUSED and the checkpoint exits 1."""
    try:
        names = learned_zone_hand_edits(brain_root)
    except Exception:
        return ""
    if not names:
        return ""
    from .guard import locked
    shown = ", ".join(names[:3]) + (f" (+{len(names) - 3})" if len(names) > 3 else "")
    word = "REFUSED" if locked(brain_root) else "WARNING"
    return (f"{word}: hand edits to the brain's learned zone ({shown}) did not come through `brain learn`; "
            f"they are not committed. Undo with `git -C {Path(brain_root or c.BRAIN_ROOT)} checkout -- <file>` "
            "and record the lesson with `brain learn note`.")


def cmd_resume(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    for l in resume_lines(project):
        print(l)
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
    return 0


def cmd_handover(args) -> int:
    project = c.need_project(args)
    if not project:
        return 1
    problems, _ = handover(project)
    if problems:
        print("not ready to hand over yet (the note was written; fix these, then run handover again):")
        for p in problems:
            print(" -", p)
        return 1
    print("ready: both repositories are committed and pushed; .brain/HANDOVER.md is written")
    print("paste in a new chat with both repositories attached:  Continue")
    return 0


def cmd_save(args) -> int:
    """What the Stop hook does after every turn, as one cheap command: every
    changed project beside the brain gets its unsaved work (committed or not)
    pushed to its private side branch brain/wip/<session>. Works before
    `init`. Without hooks (two-repository chats) nothing else saves work
    between commits: a chat cut right after writing its code lost all of it
    (T1 trial, 5 Dec: 5 features written, cut before the commit)."""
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
    p = sub.add_parser("resume", help="restate where the work stands after the context was compacted (at most 12 lines)")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_resume)
    p = sub.add_parser("status", help="regenerate and print the owner's STATUS.md")
    c.add_project_arg(p)
    p.add_argument("--full", action="store_true", help="print the whole file")
    p.set_defaults(func=cmd_status)
    p = sub.add_parser("handover", help="write the handover note and check both repositories are clean and pushed")
    c.add_project_arg(p)
    p.set_defaults(func=cmd_handover)


# --- the owner's request, saved by script (UserPromptSubmit hook, plan item C2) ---

import re as _re

_SECRET_PATTERNS = [
    _re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_\-]{8,}"),
    _re.compile(r"\b(?:wk|sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{6,}"),
    _re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{10,}"),
    _re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    _re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    _re.compile(r"\b[0-9a-fA-F]{32,}\b"),
    _re.compile(r"(?<![A-Za-z0-9+/=_\-])(?=[A-Za-z0-9+/_\-]*\d)(?=[A-Za-z0-9+/_\-]*[A-Za-z])[A-Za-z0-9+/_\-]{40,}={0,2}"),
]


def strip_secrets(text: str) -> str:
    """Replace anything that looks like a key or token with `[secret removed]`."""
    for pat in _SECRET_PATTERNS:
        text = pat.sub("[secret removed]", text)
    return text


def _request_targets(brain_root: Path | None, since: float | None) -> list[Path]:
    """Git projects beside the brain where the request may be written: managed
    ones (`.brain/`), and new ones (no commits, or none older than `since`, the
    start of this chat). An unmanaged repository with older history is left
    alone, and the brain itself is never a sibling."""
    out = []
    for p in c.sibling_dirs(brain_root):
        try:
            if not (p / ".git").exists():
                continue
            if c.is_managed(p) or (p / ".brain").is_dir():
                out.append(p)
                continue
            first = git(p, "log", "--reverse", "--format=%ct", "--max-parents=0", "HEAD")
            if not first:
                out.append(p)  # no commits yet: a new project
            elif since is not None and min(int(x) for x in first.split()) >= since:
                out.append(p)  # every root commit made during this chat
        except (OSError, ValueError, subprocess.SubprocessError):
            continue
    return out


def _request_bodies(text: str) -> list[str]:
    parts = _re.split(r"^## .+$", text, flags=_re.M)
    return [" ".join(b.split()) for b in parts[1:]]


def save_request(brain_root: Path | None, prompt: str, sid: str | None = None, since: float | None = None,
                 push: bool = True, via: str = "") -> list[Path]:
    """Append the message, timestamped and with secrets stripped, to
    `.brain/REQUESTS.md` of each target project; push its wip snapshot where
    a remote exists. Returns the projects written. A text identical to one of
    the last five saved is not saved again (the hook and `brain boot` may both
    see it). ``via`` marks who saved it when it was not the hook ("boot")."""
    import datetime
    prompt = strip_secrets(str(prompt or "").strip())
    if not prompt:
        return []
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    head = when + (f" · via {via}" if via else "")
    flat = " ".join(prompt.split())
    done = []
    for p in _request_targets(brain_root, since):
        try:
            f = p / ".brain" / "REQUESTS.md"
            f.parent.mkdir(exist_ok=True)
            old = f.read_text(encoding="utf-8") if f.is_file() else "# Requests, as he wrote them\n"
            if flat in _request_bodies(old)[-5:]:
                continue
            f.write_text(old + f"\n## {head}\n\n{prompt}\n", encoding="utf-8")
            done.append(p)
            if push and git(p, "remote"):
                snapshot_to_wip(p, sid)
        except (OSError, subprocess.SubprocessError):
            continue
    return done


def last_request(project: Path, width: int = 160) -> str:
    """The latest saved request as one line, or ""."""
    try:
        text = (Path(project) / ".brain" / "REQUESTS.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    parts = _re.split(r"^## (.+)$", text, flags=_re.M)
    if len(parts) < 3:
        return ""
    entries = [(parts[i].strip(), " ".join(parts[i + 1].split())) for i in range(1, len(parts) - 1, 2)]
    entries = [e for e in entries if e[1]]
    if not entries:
        return ""
    # "Continue." after a cut chat must not hide the request it continues:
    # show the latest message of at least four words, else the latest.
    when, body = next((e for e in reversed(entries) if len(e[1].split()) >= 4), entries[-1])
    return c.clip(f"{when}: {body}", width)
