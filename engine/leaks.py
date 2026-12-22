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
# Settings that no one can use: a number, an address without a password, a host, a database on the same machine.
_SETTING = re.compile(r"\d+|(\d+\.){3}\d+(:\d+)?|postgres|[a-z][a-z0-9+.\-]*://[\w.\-]+(:\d+)?(/[\w./~%\-]*)?|localhost(:\d+)?|([a-z0-9\-]+\.)+[a-z]{2,}(:\d+)?|"
                      r"[a-z][a-z0-9+.\-]*://[^/@\s]*@(localhost|127\.0\.0\.1|host\.docker\.internal|db|database|postgres|mysql|mariadb|mongo|redis|cache)([:/]\S*)?")
# But a password can look like a number or a host.
_SECRET_NAME, _ANY_WORD = re.compile(r"(KEY|SECRET|TOKEN|PASS|PASSWORD|PWD)\Z"), re.compile(r"\d+|([a-z0-9\-]+\.)+[a-z]{2,}")
_BLANK = re.compile(r"your|change|example|placeholder|xxx|dummy|test|<|\$\{|\.\.\.", re.I)
NOTHING = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # git's empty tree
TEXT = 1_000_000  # bytes; keys stand in code, settings and data. In what is larger git looks for the plainest shapes only


class Unsure(RuntimeError):
    """The search did not get to its end, so nobody can say what would go out."""


def _git(project: Path, *args: str, text_in: str | None = None) -> str:
    r = br.run(project, *args, timeout=900, text_in=text_in)
    if r.returncode:  # an empty answer here would read as "no key"
        raise Unsure(c.clip(r.stderr.strip() or f"git {args[0]} ended with {r.returncode}", 200))
    return r.stdout


def _name(path: str) -> str:
    """A path as it is: git writes one with a quote mark, a backslash or a tab in it between quotes."""
    if not path.startswith('"'):
        return path
    return re.sub(r"\\([0-7]{3}|.)", lambda m: chr(int(m[1], 8)) if m[1].isdigit() else {"n": "\n", "t": "\t", "r": "\r"}.get(m[1], m[1]), path[1:-1])


def _says(token: str) -> dict:
    """What a token says of itself, {} when it is none."""
    try:
        part = token.split(".")[1] if token.startswith("eyJ") else ""
        says = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    except (ValueError, IndexError):
        return {}
    return says if isinstance(says, dict) else {}


def _for_everybody(key: str) -> bool:
    """A shape that may stand in an app: Google's key for the browser, a key
    of a test mode, one made to be public, and a token made for all visitors,
    run out, or copied from a manual or from Supabase's own local database."""
    if key.startswith("AIza") or re.match(r"[pwsr]k_test_|pk_live_|sb_publishable_|phc_", key):
        return True
    if not key.startswith("eyJ") or "." not in key:
        return False
    says = _says(key)
    ends = says.get("exp")
    return not says or says.get("role") == "anon" or says.get("iss") == "supabase-demo" or str(says.get("sub")) == "1234567890" or \
        (isinstance(ends, (int, float)) and ends < c.now().timestamp())


def _given(text: str) -> set[str]:
    """Keys without a shape of their own, told by the name they are given to:
    FINNHUB_API_KEY = "…". A name or a value that is public by design is none."""
    out = set()
    for m in c._ASSIGNED.finditer(text):
        name, value = re.split(r"[:=]", m.group(0), maxsplit=1)
        name = re.search(r"[\w\-]*\Z", text[max(0, m.start() - 80):m.start()]).group(0) + name.strip().removeprefix("export").strip(" \t\"'")
        value = value.strip(" \t\n\"'")
        if not _PUBLIC.search(name) and not _BLANK.search(value) and not _for_everybody(value):
            out.add(value)
    return out


def keys_in(text: str) -> set[str]:
    return {m.group(0) for m in _KEY.finditer(text) if "EXAMPLE" not in m.group(0)} | _given(text) | \
        {m.group(0) for p in c.KEYS for m in p.finditer(text) if not _for_everybody(m.group(0))}


def env_secrets(text: str) -> set[str]:
    setting = lambda n, v: _SETTING.fullmatch(v) and not (_SECRET_NAME.search(n) and _ANY_WORD.fullmatch(v))
    return {v for n, v in _LINE.findall(text) if not _BLANK.search(v) and not setting(n, v) and _says(v).get("iss") != "supabase-demo"
            and not _PUBLIC.search(n) and (_PRIVATE.search(n) or _LOGIN.search(v))}


def _with_keys(project: Path, rows: list[tuple[str, str, str]]) -> list[str]:
    """Of (name, "commit:path", the same before) the names of those that hold
    a key which was not there before. The save of unfinished work knows many
    more kinds of keys than git can look for: a mail, database or hosting key
    went out with a release that said it stops keys."""
    rows, out = [r for r in rows if "\n" not in r[1]], []
    br.bring(project, [r[1].partition(":")[0] for r in rows], [r[1].partition(":")[2] for r in rows])
    sizes = _git(project, "cat-file", "--batch-check=%(objectsize)", text_in="".join(r[1] + "\n" for r in rows)).splitlines() if rows else []
    gone = [r[0] for r, size in zip(rows, sizes) if not size.isdigit()]
    if gone or len(sizes) != len(rows):
        raise Unsure(f"{gone[0] if gone else 'a file'} could not be read from this copy of the repository")
    small = [r for r, size in zip(rows, sizes) if int(size) < TEXT]
    for i in range(0, len(small), 200):
        part = small[i:i + 200]
        for (name, _, before), text in zip(part, br._cat(project, [r[1] for r in part], timeout=600)):
            if text is None:
                raise Unsure(f"{name} could not be read in time")
            keys = keys_in(text) if "\0" not in text[:8000] else set()
            if keys and keys - keys_in(br._cat(project, [before])[0] or "" if before else ""):
                out.append(name)
    return out


def found(project: Path, tip: str, sha: str) -> list[str]:
    """The files through which ``sha`` would bring a key that is not on
    ``tip`` yet, then those of commits that are on no branch of the remote
    ("file (commit id)"): a key taken out again still goes out with them.
    What another branch already carried out cannot be held back here. Raises
    ``Unsure`` when git could not answer."""
    show = lambda ref, path: _git(project, "show", f"{ref}:{path}")
    before = lambda ref, path: br.run(project, "show", f"{ref}:{path}").stdout if ref else ""
    small = ("-c", "core.bigFileThreshold=3m", "-c", "core.quotepath=off")  # larger ones are pictures and models: git need not read them
    plain = ("-M100%", "--diff-filter=dr", "--ignore-submodules=all")  # a file that was only moved brings nothing new
    names = lambda *how: br._names(_git(project, *small, "diff", "--name-only", "-z", *plain, *how, tip or NOTHING, sha))
    harmless = (c.load_manifest(project).get("release") or {}).get("harmless") or []
    harmless = {str(h) for h in (harmless if isinstance(harmless, list) else [harmless])}
    out = []
    for f in names():
        if KEY_FILE.search(f):
            out.append(f)
        elif (ENV_FILE.search(f) or br.SECRET_FILE.match(f.rpartition("/")[2])) and not br.SAMPLE_FILE.search(f) and env_secrets(show(sha, f)) - env_secrets(before(tip, f)):
            out.append(f)
    out += [f for f in names("-G", KEYS) if f not in out and keys_in(show(sha, f)) - keys_in(before(tip, f))]
    out += [f for f in _with_keys(project, [(f, f"{sha}:{f}", f"{tip}:{f}" if tip else "") for f in names()]) if f not in out]
    # What stood in a commit on the way and is gone or changed by now; a file as it is at the end was read above.
    now, rows, commit = {l.split()[2] for l in _git(project, "ls-tree", "-r", sha).splitlines()}, [], ""
    for l in _git(project, *small, "log", "--format=@%H", "--raw", "--no-abbrev", *plain, sha,
                  "--not", "--exclude=origin/brain/*", "--remotes=origin").splitlines():
        if l.startswith("@"):
            commit = l[1:10]
        elif l.startswith(":") and l.split()[3] not in now:
            path = _name(l.partition("\t")[2])
            rows.append((f"{path} (commit {commit})", f"{commit}:{path}", f"{commit}^:{path}"))
    out += [n for n in _with_keys(project, rows) if n.rpartition(" (commit ")[0] not in {*out, *harmless}]
    commit = ""
    for row in _git(project, *small, "log", "--format=@%H", "--name-only", *plain, "-G", KEYS, sha,
                    "--not", "--exclude=origin/brain/*", "--remotes=origin").splitlines():
        if row.startswith("@"):
            commit = row[1:10]
            continue
        row = _name(row)
        if row and row not in out and row not in harmless and f"{row} (commit {commit})" not in out and keys_in(show(commit, row)) - keys_in(before(f"{commit}^", row)):
            out.append(f"{row} (commit {commit})")
    return [f for f in out if f not in harmless]
