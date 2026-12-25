#!/usr/bin/env python3
"""Hooks for chats that have only this repository attached (managed by Claude
Brain; needs nothing but this file).

- UserPromptSubmit: what he types is added, word for word and without keys or
  passwords, to `.brain/REQUESTS.md`, so the main chat has it after the merge.
  The file is committed and pushed alone where that cannot disturb the chat's
  own work: left uncommitted it would cost the chat a round at the end of its turn.
- PreCompact: says how short the summary has to be.
- SessionStart after a compaction: says what to read again.

It never blocks and always exits 0.
"""
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUESTS = ROOT / ".brain" / "REQUESTS.md"
# How a text begins that looks typed but was put in by Claude Code or by another chat. Only the beginning counts: he
# may quote any of these. One shows at its end alone: what a schedule sends. The same pattern stands in the brain,
# engine/said.py (a test compares them).
MACHINE = re.compile(
    r"\s*(?:(?:\[[^\]\n]{1,80}\][ \t]*)?<(?:wake|relay|system-reminder|system-note|task-notification|cross-session-message|agent-message"
    r"|child-session-event|webhook-payload|routine-fire-payload|github-trigger-context|command-\w+|local-command-\w+|bash-\w+|user-memory-\w+)(?:[\s>]|$)"
    r"|\[(?:SYSTEM NOTIFICATION|Subagent hand-back|Request interrupted by user)|Another Claude session sent a message\b[^\n]{0,40}:|Stop hook feedback:"
    r"|This session is being continued from (?:a previous conversation|another machine)|Caveat: The messages below|(?:(?i:ultra ?code|ultrathink)\b[.:,!]?\s+)?You are an auxiliary chat of "
    r"|Claude Code restarted (?:in the middle of your last turn|while this )|Continue from where you left off\. (?:Note: this session|This session moved)"
    r"|(?:Tool loaded\.|Continue from where you left off\.)\s*$|(?s:.*?)<system-reminder>\s*This task fired at )")


# ---- what no file may hold: the same lines in engine/common.py and in .brain/hooks/chat.py, which runs without the brain (a test compares them)
GONE = "[secret removed]"
_REAL = r"(?![\w/\-]*(?i:your|example|xxxx|placeholder|change-?me))"  # "sk-ant-your-key-here" is no key
_DIGIT, _CODE = r"(?=[A-Za-z]*\d)[A-Za-z0-9]", r"(?=[a-z]*[A-Z\d])[A-Za-z0-9]"  # letters and digits, with at least one digit (or capital)
# Keys that show by their shape, whatever stands around them. A name is not a key: `npm_package_version`,
# `sk-circle10`, `npm-run-all2`. A key made to be public (pk_live_, sb_publishable_) is none either.
KEYS = [re.compile(p) for p in (
    r"(?:\b|(?<=\\[nrt]))(?:" + "|".join((  # at the start of a word, also after a line break written as \n
        rf"[sr]k-(?:ant|proj|or|svcacct|admin|lf)-{_REAL}[\w\-]{{16,}}",
        rf"sk-{_REAL}(?:{_DIGIT}{{16,}}|[A-Za-z]{{24,}})",
        r"(?:gh[opusr]|vc[aikpr]|npm|hf|gsk|ntn|r8|napi|lin_(?:api|oauth)|sbp(?:_v0)?|do[op]_v1|shp(?:at|ca|pa|ss)|cf(?:ut|at|ast|k)|[wsr]k|re)_"
        rf"{_REAL}(?:{_DIGIT}{{20,}}|[A-Za-z]{{30,}})[\w\-]*",
        rf"[wsr]k_(?:live|test|prod)_{_REAL}{_DIGIT}{{8,}}", rf"re_[A-Za-z0-9]{{6,12}}_{_REAL}{_CODE}{{18,}}",
        rf"npg_(?!(?i:x+)\b){_CODE}{{12,}}", r"pk_\d{5,}_[A-Z0-9]{20,}",
        r"(?:github_pat_|sb_secret_|figd_|dckr_[op]at_|gls?[ac]_|sntry[su]_|whsec_|gl(?:pat|dt|rt|ft|soat|oas|agent|ptt|cbt|imt)-|GOCSPX-|hvs\.|AQ\.)"
        rf"{_REAL}(?=[\w\-]*[A-Z\d])[\w\-]{{20,}}[\w+/\-]*=*",
        r"pypi-AgE[\w\-]{40,}", rf"tvly-(?:dev-|prod-)?{_DIGIT}{{20,}}", rf"(?:xai|pplx)-{_DIGIT}{{40,}}", r"fc-[0-9a-f]{32}\b",
        r"AGE-SECRET-KEY-1[A-Z0-9]{50,}", r"fm[12]_[\w+/=\-]{40,}", r"SK[0-9a-f]{32}\b", r"dapi[0-9a-f]{32}\b",
        r"xox[a-z]-(?=[\w\-]*\d)[\w\-]{10,}", r"xapp-\d-[\w\-]{20,}",
        r"A[KS]IA(?![0-9A-Z]*EXAMPLE)[0-9A-Z]{16}\b", r"AIza[\w\-]{30,}", r"ya29\.[\w\-]{30,}", r"(?<![+/=])1//0[\w\-]{40,}",
        r"eyJ[\w\-]{10,}\.[\w\-]{10,}\.[\w\-]{5,}", r"sk\.eyJ[\w\-]{20,}[\w\-.]*", r"pat[A-Za-z0-9]{14}\.[0-9a-f]{64}",
        r"\d{8,10}:AA[\w\-]{32,}", r"SG\.(?=[\w\-.]*\d)[\w\-]{16,}\.[\w\-]{20,}", r"[MNO][\w\-]{22,27}\.[\w\-]{6}\.(?=[\w\-]*\d)[\w\-]{27,}")) + ")",
    r"(?:hooks\.slack\.com/(?:services|workflows|triggers)|discord(?:app)?\.com/api/webhooks/\d+)/(?!\S*(?i:xxxx|your))[\w+/\-]{20,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----[\s\S]{0,200}?[A-Za-z0-9+/]{40,}[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY(?: BLOCK)?-----|\Z)",
    # user:password@host, but not the usual stand-ins, in his languages too, and not a database on the same machine
    r"\b[a-z][a-z0-9+.\-]{0,20}://[^\s/:@\"'`<>{}]*:"
    r"(?!(?i:pass(?:word|wd)?|pw|pwd|secret|postgres|mysql|root|admin|guest|redis|default|user|test|example|change-?me|(?:npg_)?x+|\*+|\.+|your[\w\-]*|"
    r"my[_\-]?(?:pass(?:word|wd)?|secret)|(?:mi[_\-]?)?(?:clave|contrase[\u00f1n]a)|usuario|benutzer|passwort|kennwort)@)"
    r"(?!\$[A-Za-z_({]|%[^0-9A-F]|[\[(*])[^\s/@\"'`<>{}?]{3,}@"
    r"(?!localhost|127\.|0\.0\.0\.0|\[::1|host\.docker\.internal|(?:db|database|postgres(?:ql)?|mysql|mariadb|mongo(?:db)?|redis|rabbitmq|cache)(?![\w.\-])|[\w.\-]*example\.)",
)]
_LINK = re.compile(r"(?i)[a-z][a-z0-9+.\-]*://|www\.|(?:[\w\-]+\.)+[a-z]{2,}/")
_IN_LINK = re.compile(r"(?i)([?&#](?:[\w\-]*(?:token|secret|passw|signature|auth)[\w\-]*|[\w\-]*key)=)[^&#\s]{8,}")
_SAID = re.compile(
    r"(?i)(?<![\[\w])((?:[\w\-]{0,40}[_\-])?(pass(?:word|code|phrase|wd)|contrase[\u00f1n]a|clave|pin(?: code)?|auth code|(?:api|access|secret|private)[ _\-]?key|secret|token|key|pass)\b)"
    r"((?:(?!pass|contrase|clave|secret|token|key\b|pin\b)[^\n.,;:=|`\"]){0,24}?)(\bis\b|\bes\b|:|=|->|\u2192|\s[\u2014\u2013\-](?=\s))(\s*)"
    r"(?:[\"'`\u201c]([^\"'`\u201d\n]{4,80})[\"'`\u201d]|([^\s\"'`\u201c\u201d,;]{4,}))")
# "the password page is…", "the token count is…": about a screen or a number, not the word itself
_ABOUT = re.compile(r"(?i)\b(page|field|box|label|title|button|screen|form|input|message|error|hint|icon|text|count|limit|length|size|budget|price|cost|usage|rule|check)s?\b")
_PLAIN = frozenset(
    "about after again already also always blank both broken checked correct different displayed done easy empty enough entered fine for from gone good "
    "hashed here hidden incorrect insecure invalid just kept left like long missing must needed never none not nothing now null only optional over "
    "read removed required right safe same saved sent set short shown simple somewhere still stored strong that the there this too true false typed "
    "under unknown unset used useless valid visible weak what when where which with without working wrong yours falta igual larga corta mala "
    "necesaria necesario correcta incorrecta para que una".split())


def _density(s):
    """How often the kind of character changes inside a word: about 0.1 in names, 0.45 in random text."""
    return (len(re.findall(r"[A-Z]?[a-z]+|[A-Z]+|\d+", s)) - len(re.findall(r"[A-Za-z0-9]+", s))) / max(1, sum(ch.isalnum() for ch in s))


def _random(m):
    """One piece of text without spaces: is it a long random string, so a key without a known shape? A link, a
    path, a file name and a git commit (40 hexadecimal digits) are not; what a link carries as key= is."""
    word = m.group(0)
    if _LINK.match(word):
        return _IN_LINK.sub(r"\1" + GONE, word)
    if re.search(r"\.[a-z][a-z0-9]{0,4}$", word) or (word[0] in "/~." and len(word) != 40):
        return word

    def one(r):
        s = re.sub(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", "", r.group(0))
        if re.fullmatch(r"[0-9a-f]{40}", s) or not re.search(r"\d", s) or not re.search(r"[A-Za-z]", s):
            return r.group(0)
        sure = re.fullmatch(r"[0-9a-fA-F]{32,}", s) or (len(s) >= 40 and _density(s) >= 0.25) or (
            s == word.strip(".:!?*") and s.isalnum() and re.search("[a-z]", s) and re.search("[A-Z]", s) and _density(s) >= 0.33)
        return GONE if sure else r.group(0)
    return re.sub(r"[A-Za-z0-9+/_\-]{20,}={0,2}", one, word)


def _said(m):
    """A password or key told in a sentence: "the password is Tiger", `DB_PASSWORD=…`."""
    kind, middle, sep = m.group(2).lower(), m.group(3), m.group(4).strip().lower()
    quoted = m.group(6) is not None
    value = m.group(6) if quoted else m.group(7).rstrip(".:!?)*")
    after = m.string[m.end():]
    if _ABOUT.search(middle) or value.lower() in _PLAIN or re.match(r"\[secret|process\.env|os\.environ|import\.meta|\$|https?:|~?/|\.\.?/|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$", value):
        return m.group(0)
    digit = re.search(r"\d", value)
    if kind.startswith(("pin", "auth")):
        yes = re.fullmatch(r"\d[\d\-]{2,9}", value)
    elif kind.startswith(("passw", "passc", "passp", "contrase", "clave")):
        ends = re.match(r"\s*(?:$|[.,;!?)\n]|(?:and|but|for|y|pero|para)\b)", after) or m.group(0)[-1] in ".!?)"
        yes = re.search(r"\w", value) if not value.isalpha() else (
            quoted or (value != value.lower() and sep in ("is", "es")) or (ends and not value.endswith("ed")))
    elif " " in value or not digit:
        yes = len(value) >= 16 and " " not in value and _density(value) >= 0.33
    elif re.fullmatch(r"[\d.,%:/\-]+", value) or ("/" in value and len(value) < 20) or (kind == "pass" and middle):
        yes = False
    elif kind == "key":
        yes = len(value) >= 16 and _density(value) >= 0.25
    else:  # "the token is space-4" names a step of a scale
        yes = kind not in ("token", "pass") or not re.fullmatch(r"[a-z]+(?:[\-_.][a-z]+)*[\-_.]?\d{1,3}[a-z%]{0,2}", value)
    if not yes:
        return m.group(0)
    whole = m.group(0)
    return whole[:m.start(6) - 1 - m.start()] + GONE if quoted else whole[:m.start(7) - m.start()] + GONE + m.group(7)[len(value):]


def strip_secrets(text):
    """The text without keys, tokens and passwords; everything else word for word."""
    for p in KEYS:
        text = p.sub(GONE, text)
    return _SAID.sub(_said, re.sub(r"[^\s\"'`<>()\[\]{},;|]+", _random, text))
# ---- end of the same lines


def miami(d):
    first = lambda month: dt.datetime(d.year, month, 1, tzinfo=dt.timezone.utc)
    sunday = lambda x, n: x + dt.timedelta(days=(6 - x.weekday()) % 7 + 7 * (n - 1))
    summer = sunday(first(3), 2) + dt.timedelta(hours=7) <= d < sunday(first(11), 1) + dt.timedelta(hours=6)
    e = d - dt.timedelta(hours=4 if summer else 5)
    return f"{e.hour % 12 or 12}:{e:%M} {'am' if e.hour < 12 else 'pm'}"


def git(*args, seconds=3):
    """The output of a git command, or None when it failed. Out of time it is asked to
    stop, not killed: a killed git leaves a lock that would block the chat."""
    p = subprocess.Popen(["git", "-C", str(ROOT), *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        out = p.communicate(timeout=seconds)[0]
    except subprocess.TimeoutExpired:
        p.terminate()
        p.wait()
        return None
    return out.strip() if p.returncode == 0 else None


def from_a_timer(data):
    """What a timer inside the chat sends is not his: newer versions name it, else the same words stand in the call that set it."""
    if data.get("source") in ("loop_wakeup", "schedule_wakeup"):
        return True
    words = b'"prompt":' + json.dumps(str(data.get("prompt") or ""), ensure_ascii=False).encode("utf-8", "replace")
    try:
        with open(data["transcript_path"], "rb") as f:
            return any(words in l and (b'"name":"CronCreate"' in l or b'"name":"ScheduleWakeup"' in l) for l in f)
    except (KeyError, TypeError, OSError):
        return False


def keep(prompt, pictures=0):
    if MACHINE.match(prompt):
        return
    text = strip_secrets(prompt.strip())
    if pictures:
        text += f"\n[+{pictures} picture{'s' if pictures > 1 else ''} or file]"
    if not text.strip():
        return
    now = dt.datetime.now(dt.timezone.utc)
    old = REQUESTS.read_text(encoding="utf-8", errors="replace") if REQUESTS.is_file() else "# Requests, as he wrote them\n"
    REQUESTS.parent.mkdir(exist_ok=True)
    if len(text) > 6000:  # the whole of it in a file of its own, the beginning in the list
        whole = f".brain/requests/{now:%Y-%m-%d-%H%M}-{hashlib.sha256(text.encode('utf-8', 'replace')).hexdigest()[:6]}.md"
        (ROOT / whole).parent.mkdir(exist_ok=True)
        (ROOT / whole).write_text(text + "\n", encoding="utf-8", errors="replace")
        text = f"{text[:1500].rstrip()} …\n\n[{len(text):,} characters; the whole text is in {whole}]"
    text = re.sub(r"(?m)^## (?=(?:\d+\. )?\d{4}-)", " ## ", text)
    branch = git("branch", "--show-current")
    head = f"## {now:%Y-%m-%d %H:%M} UTC ({miami(now)} Miami, in the chat on {branch or 'no branch'})"
    REQUESTS.write_text(old.rstrip("\n") + f"\n\n{head}\n\n{text.strip()}\n", encoding="utf-8", errors="replace")
    if branch:
        commit(branch)


def commit(branch):
    """Commit his words alone, on the chat's own branch, and push them if nothing else waits there."""
    try:
        release = json.loads((ROOT / ".brain" / "project.json").read_text(encoding="utf-8"))["release"].get("branch")
    except (OSError, ValueError, KeyError, AttributeError):
        release = None
    default = (git("symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD") or "").partition("/")[2]
    if branch in ("main", "master", release, default) or not git("rev-parse", "-q", "--verify", "HEAD"):
        return
    folder = Path(ROOT, git("rev-parse", "--git-dir") or ".git")
    # In the middle of a merge, rebase, cherry-pick or revert, or while git is at work: the chat's next commit takes the file along.
    if any((folder / n).exists() for n in ("index.lock", "MERGE_HEAD", "MERGE_MSG", "SQUASH_MSG", "CHERRY_PICK_HEAD", "REVERT_HEAD",
                                           "rebase-merge", "rebase-apply", "sequencer", "BISECT_LOG")):
        return
    # His last message may still be on its way: a commit of his words alone is no work of the chat's.
    subjects = git("log", "-50", "--format=%s", "HEAD", "--not", "--remotes=origin")
    own = subjects is None or any(not s.startswith("chore(brain): his message") for s in subjects.splitlines())
    files = [f for f in (".brain/REQUESTS.md", ".brain/requests") if (ROOT / f).exists()]
    who = [] if git("config", "user.email") else ["-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com"]
    quiet = ["-c", "core.hooksPath=/dev/null", "-c", "gc.auto=0", "-c", "maintenance.auto=false"]
    if git("add", "--", *files) is None:
        return
    # --only: what the chat has already staged stays staged and out of this commit. Pushed alone, it needs no automatic run.
    message = "chore(brain): his message" + ("" if own else " [skip ci]")
    if git(*quiet, *who, "commit", "-q", "--only", "-m", message, "--", *files, seconds=5) is None or own:
        return  # commits of the chat's own are not pushed for it
    made = git("rev-parse", "HEAD")  # this commit, also when the chat has changed the branch before the second try
    if not made:
        return
    # Two messages within a second or two: the second push may meet the first one at the server and has to come again.
    subprocess.Popen(["sh", "-c", 'for i in 1 2 3; do "$@" && exit; sleep 2; done', "push", "git", "-C", str(ROOT), *quiet, "push", "-q", "origin", f"{made}:refs/heads/{branch}"], start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))


def remind():
    me, brief = git("branch", "--show-current") or "", ""
    for f in sorted((ROOT / ".brain" / "chats").glob("*.md")):
        if me and re.search(rf"(?m)^branch:\s*{re.escape(me)}\s*$", f.read_text(encoding="utf-8", errors="replace")[:1000]):
            brief = str(f.relative_to(ROOT))
    print("Your context was just compacted. Before the next edit read again: "
          + (f"`.brain/chats/README.md`, your brief `{brief}` and your report, if you have written one; `.brain/look/README.md` too while anything is still to be drawn. Beyond that only what the next edit needs." if brief else "`.brain/STATE.md` and the end of `.brain/REQUESTS.md`.")
          + f" Last commits on {me or 'no branch'}:\n" + (git("log", "--oneline", "-5") or ""))


# the same words as in the brain's .claude/hooks/short_summary.py
SHORT = (
    "Write at most 1,200 words in all, whatever list of sections is asked for, and leave out a section without news. What "
    "stands in files is named by its path, not repeated: his words are in .brain/REQUESTS.md, choices in "
    ".brain/DECISIONS.md, the position in .brain/STATE.md, the parts and their chats in .brain/chats/. Keep: his newest "
    "request word for word; a limit of his that no file holds; what runs in the background, with its id; what is half done "
    "and in which files; the exact next step. No code, no list of finished work, no older messages."
)


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
        event = data.get("hook_event_name")
        if event == "UserPromptSubmit" and not from_a_timer(data):
            pictures = data.get("attachments")
            keep(str(data.get("prompt") or ""), len(pictures) if isinstance(pictures, list) else 0)
        elif event == "PreCompact":
            print(SHORT)
        elif event == "SessionStart" and data.get("source") == "compact":
            remind()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
