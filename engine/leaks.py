"""What must not go out with a release: live keys and files that hold one.

A refusal stops finished work, so only shapes count that can be nothing else.
Public keys (Stripe's pk_, Google's AIza, Supabase's anon) belong in an app.
A made-up key in a test: its file is named in ``release.harmless`` of the
manifest. What this returns names files, never a value."""
from __future__ import annotations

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


def keys_in(text: str) -> set[str]:
    return {m.group(0) for m in _KEY.finditer(text) if "EXAMPLE" not in m.group(0)}


def env_secrets(text: str) -> set[str]:
    return {v for n, v in _LINE.findall(text) if not _BLANK.search(v) and not _PUBLIC.search(n) and (_PRIVATE.search(n) or _LOGIN.search(v))}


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
        elif ENV_FILE.search(f) and not br.SAMPLE_FILE.search(f) and env_secrets(show(sha, f)) - env_secrets(show(tip, f)):
            out.append(f)
    out += [f for f in names("-G", KEYS) if f not in out and keys_in(show(sha, f)) - keys_in(show(tip, f))]
    commit = ""
    for row in br.out(project, *small, "log", "--format=@%h", "--name-only", "--no-renames", "-G", KEYS, sha,
                      "--not", "--exclude=origin/brain/*", "--remotes=origin").splitlines():
        if row.startswith("@"):
            commit = row[1:]
        elif row and row not in out and row not in harmless and keys_in(show(commit, row)) - keys_in(show(f"{commit}^", row)):
            out.append(f"{row} (commit {commit})")
    return [f for f in out if f not in harmless]
