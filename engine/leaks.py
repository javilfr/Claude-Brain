"""What must not go out with a release: live keys and files that hold one.

A refusal stops finished work, so only shapes count that can be nothing else.
Public keys (Stripe's pk_, Google's AIza, Supabase's anon) belong in an app.
A made-up key in a test: its file is named in ``release.harmless`` of the
manifest. What this returns names files, never a value."""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

from . import branches as br
from . import common as c

# As git and Python both read it; the last one counts only with a key behind it.
KEYS = (r"[sr]k_live_[0-9A-Za-z]{20,}|gh[pousr]_[0-9A-Za-z]{36}|github_pat_[0-9A-Za-z_]{40,}|(AKIA|ASIA)[0-9A-Z]{16}|"
        r"sk-(ant|proj)-[0-9A-Za-z_-]{40,}|xox[abprs]-[0-9A-Za-z-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
_KEY = re.compile(KEYS + r"(\\n|\s)*[0-9A-Za-z+/=]{40}")
KEY_FILE = re.compile(r"(^|/)(id_(rsa|dsa|ecdsa|ed25519)|(?!debug)[^/]+\.(p12|pfx|jks|keystore))$", re.I)
ENV_FILE = re.compile(r"(^|/)([\w.-]+)?\.env(\.[\w.-]+)?$")
_LINE = re.compile(r"^[ \t]*(?:export[ \t]+)?([A-Z][A-Z0-9_]*)[ \t]*=[ \t]*[\"']?([^\s\"'#]{8,})", re.M)
_PRIVATE = re.compile(r"KEY|SECRET|TOKEN|PASS|PWD|CREDENTIAL")
_PUBLIC = re.compile(r"^(NEXT_|NUXT_|EXPO_)?PUBLIC_|^(VITE|REACT_APP)_|PUBLIC_KEY|PUBLISHABLE|ANON_KEY")
_LOGIN = re.compile(r"://[^/@\s:]*:[^/@\s]+@(?!localhost|127\.)")  # a database address with its password
_BLANK = re.compile(r"your|change|example|placeholder|xxx|dummy|test|<|\$\{|\.\.\.", re.I)
NOTHING = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # git's empty tree
TEXT = 1_000_000  # bytes; keys stand in code, settings and data. In what is larger git looks for the plainest shapes only


def _for_everybody(key: str) -> bool:
    """A shape that may stand in an app: Google's key for the browser, a key
    of a test mode, and a token made for all visitors, run out, or copied from
    a manual."""
    if key.startswith("AIza") or re.match(r"[wsr]k_test_", key):
        return True
    if not key.startswith("eyJ"):
        return False
    part = key.split(".")[1]
    try:
        says = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    except ValueError:
        return True  # no token at all
    ends = says.get("exp") if isinstance(says, dict) else 0
    return not isinstance(says, dict) or says.get("role") == "anon" or str(says.get("sub")) == "1234567890" or \
        (isinstance(ends, (int, float)) and ends < c.now().timestamp())


def keys_in(text: str) -> set[str]:
    return {m.group(0) for m in _KEY.finditer(text) if "EXAMPLE" not in m.group(0)} | \
        {m.group(0) for p in c.KEYS for m in p.finditer(text) if not _for_everybody(m.group(0))}


def env_secrets(text: str) -> set[str]:
    return {v for n, v in _LINE.findall(text) if not _BLANK.search(v) and not _PUBLIC.search(n) and (_PRIVATE.search(n) or _LOGIN.search(v))}


def _with_keys(project: Path, rows: list[tuple[str, str, str]]) -> list[str]:
    """Of (name, "commit:path", the same before) the names of those that hold
    a key which was not there before. The save of unfinished work knows many
    more kinds of keys than git can look for: a mail, database or hosting key
    went out with a release that said it stops keys."""
    rows, out = [r for r in rows if "\n" not in r[1]], []
    br.bring(project, [r[1].partition(":")[0] for r in rows], [r[1].partition(":")[2] for r in rows])
    sizes = br.run(project, "cat-file", "--batch-check=%(objectsize)", text_in="".join(r[1] + "\n" for r in rows), timeout=300).stdout.splitlines()
    small = [r for r, size in zip(rows, sizes) if size.isdigit() and int(size) < TEXT]
    for i in range(0, len(small), 400):
        part = small[i:i + 400]
        for (name, _, before), text in zip(part, br._cat(project, [r[1] for r in part])):
            keys = keys_in(text) if text and "\0" not in text[:8000] else set()
            if keys and keys - keys_in(br._cat(project, [before])[0] or "" if before else ""):
                out.append(name)
    return out


def found(project: Path, tip: str, sha: str) -> list[str]:
    """The files through which ``sha`` would bring a key that is not on
    ``tip`` yet, then those of commits that are on no branch of the remote
    ("file (commit id)"): a key taken out again still goes out with them.
    What another branch already carried out cannot be held back here."""
    show = lambda ref, path: br.run(project, "show", f"{ref}:{path}").stdout if ref else ""
    small = ("-c", "core.bigFileThreshold=3m", "-c", "core.quotepath=off")  # larger ones are pictures and models: git need not read them
    names = lambda *how: br._names(br.out(project, *small, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=d", *how, tip or NOTHING, sha))
    harmless = (c.load_manifest(project).get("release") or {}).get("harmless") or []
    harmless = {str(h) for h in (harmless if isinstance(harmless, list) else [harmless])}
    out = []
    for f in names():
        if KEY_FILE.search(f):
            out.append(f)
        elif (ENV_FILE.search(f) or br.SECRET_FILE.match(f.rpartition("/")[2])) and not br.SAMPLE_FILE.search(f) and env_secrets(show(sha, f)) - env_secrets(show(tip, f)):
            out.append(f)
    out += [f for f in names("-G", KEYS) if f not in out and keys_in(show(sha, f)) - keys_in(show(tip, f))]
    out += [f for f in _with_keys(project, [(f, f"{sha}:{f}", f"{tip}:{f}" if tip else "") for f in names()]) if f not in out]
    # What stood in a commit on the way and is gone or changed by now; a file as it is at the end was read above.
    now, rows, commit = {l.split()[2] for l in br.out(project, "ls-tree", "-r", sha).splitlines()}, [], ""
    for l in br.out(project, *small, "log", "--format=@%H", "--raw", "--no-abbrev", "--no-renames", "--diff-filter=d", sha,
                    "--not", "--exclude=origin/brain/*", "--remotes=origin").splitlines():
        if l.startswith("@"):
            commit = l[1:10]
        elif l.startswith(":") and l.split()[3] not in now:
            path = l.partition("\t")[2]
            rows.append((f"{path} (commit {commit})", f"{commit}:{path}", f"{commit}^:{path}"))
    out += [n for n in _with_keys(project, rows) if n.rpartition(" (commit ")[0] not in {*out, *harmless}]
    commit = ""
    for row in br.out(project, *small, "log", "--format=@%H", "--name-only", "--no-renames", "-G", KEYS, sha,
                      "--not", "--exclude=origin/brain/*", "--remotes=origin").splitlines():
        if row.startswith("@"):
            commit = row[1:10]
        elif row and row not in out and row not in harmless and f"{row} (commit {commit})" not in out and keys_in(show(commit, row)) - keys_in(show(f"{commit}^", row)):
            out.append(f"{row} (commit {commit})")
    return [f for f in out if f not in harmless]
