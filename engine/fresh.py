"""Is this checkout where the work is, and is this chat still cheap to run?

Why (audit of 2026-12-03, docs/review/2026-12-03-catnip-audit.md):
- A new chat reads ``.brain/STATE.md`` from whatever it was cloned at. On the
  first large project a chat started by another chat found its branch a day
  behind the remote and read an old state; the default branch showed a
  checkpoint six days older than the work, which lived on an integration
  branch; and the chat on the owner's own machine kept fetching a branch
  that had been renamed four times. Nothing in ``boot`` said so. These
  checks say it in one line each, before the state is trusted.
- Re-reading the conversation was the largest cost of that project: 43% of
  $2,682 at list prices, with a median context of 273,000 tokens per turn,
  and the eleven chats that ran past 800 turns were 69% of all spend. A turn
  costs what the context weighs, so a chat past ``HANDOVER_CONTEXT`` should
  finish its item and hand over. ``context_line`` gives the number.

Everything here is best effort: a missing remote, a shallow clone or a slow
network must never cost a session its start, so every git call is guarded
and bounded, and a failed check prints nothing.
"""
from __future__ import annotations

import datetime as _dt
import subprocess
from pathlib import Path

from . import common as c

FETCH_SECONDS = 8          # each fetch at boot; a slow remote is skipped, not waited for
STATE_LAG_HOURS = 24       # work this much newer than the checkpoint means the state is old
ELSEWHERE_LAG_HOURS = 1    # a checkpoint this much newer on the integration branch means: work is there
SCAN_BRANCHES = 6          # newest remote branches looked at when no integration branch is registered
HANDOVER_CONTEXT = 200_000  # tokens of context past which a chat hands over at the next item boundary
BOOKKEEPING = (":(exclude).brain", ":(exclude)STATUS.md", ":(exclude)NEEDS_YOU.md")


def _git(project: Path, *args: str, timeout: float = 10) -> str:
    try:
        r = subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def _when(text: str) -> _dt.datetime | None:
    try:
        d = _dt.datetime.fromisoformat(str(text).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)


def _state_updated(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("updated:"):
            return line.split(":", 1)[1].strip()
    return ""


def _fetch(project: Path, branch: str) -> None:
    """Fetch one branch (or ``*``, all of them) into ``origin/<branch>``. The
    refspec is spelled out: a shallow or single-branch clone, which is what a
    cloud chat often gets, otherwise writes only FETCH_HEAD, and then neither
    the integration branch nor a newer branch is ever seen. In a shallow clone
    only the tips are fetched; the state file is all that is read."""
    depth = ["--depth", "1"] if _git(project, "rev-parse", "--is-shallow-repository") == "true" else []
    _git(project, "fetch", "--quiet", *depth, "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}",
         timeout=FETCH_SECONDS)


def integration_branch(project: Path) -> str:
    """The one stable branch every chat merges from, when the project runs
    parallel chats (``.brain/streams.json``, written by ``brain stream``)."""
    data = c.read_json(Path(project) / ".brain" / "streams.json", {})
    name = data.get("integration") if isinstance(data, dict) else ""
    return name if isinstance(name, str) else ""


def lines(project: Path, fetch: bool = True) -> list[str]:
    """Warnings for ``boot``; empty when the checkout is current."""
    project = Path(project)
    if not _git(project, "rev-parse", "--git-dir"):
        return []
    out: list[str] = []
    branch = _git(project, "rev-parse", "--abbrev-ref", "HEAD")
    remote = bool(_git(project, "remote"))
    if fetch and remote and branch and branch != "HEAD":
        _fetch(project, branch)
    if branch and branch != "HEAD" and _git(project, "rev-parse", "--verify", "--quiet", f"origin/{branch}"):
        behind = _git(project, "rev-list", "--count", f"HEAD..origin/{branch}")
        if behind.isdigit() and int(behind) > 0:
            out.append(f"WARNING: this checkout is {behind} commit(s) behind origin/{branch}; the state above is old. "
                       f"Run `git merge --ff-only origin/{branch}`, then boot again")
    mine = _when(_state_updated(c.read_text(project / ".brain" / "STATE.md")))
    integ = integration_branch(project)
    if integ and integ != branch:
        if fetch and remote:
            _fetch(project, integ)
        ref = f"origin/{integ}" if _git(project, "rev-parse", "--verify", "--quiet", f"origin/{integ}") else integ
        theirs = _when(_state_updated(_git(project, "show", f"{ref}:.brain/STATE.md")))
        if theirs and (mine is None or (theirs - mine).total_seconds() > ELSEWHERE_LAG_HOURS * 3600):
            out.append(f"WARNING: the work is integrated on {integ} (checkpointed {theirs:%Y-%m-%d %H:%M}), "
                       f"newer than this checkout ({branch}). Unless you were given this branch, run "
                       f"`git fetch origin {integ} && git checkout {integ}`, then boot again")
    elif not integ:
        # No register here (a default branch that the work left behind does not
        # carry one): look at the remote branches this clone already knows.
        if fetch and remote:
            _fetch(project, "*")
        best, where = mine, ""
        refs = _git(project, "for-each-ref", "--sort=-committerdate", f"--count={SCAN_BRANCHES}",
                    "--format=%(refname:short)", "refs/remotes/origin")
        for ref in refs.splitlines():
            if ref in (f"origin/{branch}", "origin/HEAD", "origin"):
                continue
            theirs = _when(_state_updated(_git(project, "show", f"{ref}:.brain/STATE.md")))
            if theirs and (best is None or theirs > best):
                best, where = theirs, ref
        if where and (mine is None or (best - mine).total_seconds() > STATE_LAG_HOURS * 3600):
            name = where.split("/", 1)[1]
            out.append(f"WARNING: branch {name} holds a newer checkpoint ({best:%Y-%m-%d %H:%M}) than this checkout "
                       f"({branch}). If you were not given this branch, the work is probably there: "
                       f"`git checkout {name}`, then boot again")
    code = _when(_git(project, "log", "-1", "--format=%cI", "--", ".", *BOOKKEEPING))
    if mine and code and (code - mine).total_seconds() > STATE_LAG_HOURS * 3600:
        days = max(1, round((code - mine).total_seconds() / 86400))
        out.append(f"note: the last checkpoint ({mine:%Y-%m-%d}) is {days} day(s) older than the newest work commit "
                   f"({code:%Y-%m-%d}). Trust `git log` over the state above, and checkpoint")
    return out


def context_tokens(transcript: Path | str | None) -> int:
    """Tokens the conversation weighs now: what the last turn sent in (fresh
    input, cache writes and cache reads). 0 when it cannot be read."""
    if transcript is None or not Path(transcript).is_file():
        return 0
    last = 0
    for row in c.iter_jsonl_stream(transcript):
        msg = row.get("message") if isinstance(row.get("message"), dict) else {}
        u = msg.get("usage") if isinstance(msg.get("usage"), dict) else None
        if row.get("type") != "assistant" or u is None or msg.get("model") == "<synthetic>":
            continue
        n = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
                if isinstance(u.get(k), (int, float)) and not isinstance(u.get(k), bool))
        if n:
            last = n
    return last


def context_line(sid: str | None = None, brain_root: Path | None = None) -> str:
    """One line when this chat has grown past the handover mark, else ""."""
    try:
        main, _subs = c.transcript_paths(sid)
        n = context_tokens(main)
        if n < HANDOVER_CONTEXT:
            return ""
        cfg = c.read_json(Path(brain_root or c.BRAIN_ROOT) / "memory" / "models.json", {}) or {}
        rate = float(((cfg.get("fallback_price") or {}).get("cache_read")) or 0.2)
        return (f"context: {n // 1000}K tokens, so every further turn re-reads about ${n * rate / 1e6:.2f} of it. "
                f"Past {HANDOVER_CONTEXT // 1000}K, finish this item and hand over (`brain handover`); "
                "a fresh chat pays for itself within about ten turns")
    except Exception:
        return ""
