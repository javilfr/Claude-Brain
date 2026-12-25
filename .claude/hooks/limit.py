#!/usr/bin/env python3
"""A price before the first step, and a chat that keeps to it.

His word of 25 December 2026: a chat names what its work may cost before it
starts, and does not pass it. `KINDS` are his numbers.

    limit small|photos|part|drawn [dollars] [--name "..."] [--quote "his words"]
    limit <dollars> [--quote "his words"]    a sum he named himself
    limit more <dollars> --quote "his words"
    limit          what is spent and what is left
    limit done     the piece is finished: its cost, for the last message

`brain limit` in the brain, `python3 .brain/hooks/limit.py` in a chat that has
only the project. As a hook (`limit.py hook`, after every tool) it counts and
says once each, at 70, 90 and 100%, what is to be done now; `named_helpers.py`
asks it before a helper starts.

Counted is from his last message on, at list price: this chat and all its
helpers, every answer once, out of the records Claude Code writes itself. A
helper hears nothing of it before 90%: a maker that has a sum in front of it
takes the cheap way (docs/TRIALS.md). More than his numbers takes words he
typed. It fails open: with any error the work goes on, uncounted.
"""
import contextlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in a project
HERE = Path(__file__).resolve()
BRAIN = HERE.parents[2] if (HERE.parents[2] / "bin" / "brain").is_file() else None
ME = "BRAIN limit" if BRAIN else "python3 .brain/hooks/limit.py"
PRICES = None  # in a project's copy the table of memory/models.json stands here (engine/contract.py, kit_text)
KINDS = {
    "small": (2.0, "something small", "One or two screens, made by you alone, have cost $1.58 to $1.99."),
    "photos": (6.0, "an app with photographs", "The one that was measured cost $5.29: its photographs are the pictures, no illustrator."),
    "part": (7.0, "one part of a project", "The one that was measured cost $6.77."),
    "drawn": (12.0, "a drawn app", "One with a single drawn view cost $9.99; those with several views and two illustrators each about $40. So: the opening by one "
                                   "illustrator, at most two other views, drawn by you out of its program, and the rest named to him with its price."),
}
OWN = (2.0, "this work", "")  # a sum without a kind; above the smallest of his numbers it takes his words like any other
HELPERS = "A helper costs: `eye` $0.12, `guest` $0.32 to $1.33, `reviewer` $1.34, `illustrator` $3.10 to $7.20."
DRAWER = 3.0  # what an illustrator costs at the least


def money(x):
    return f"${x:.2f}".replace(".00", "")


FOUR = ", ".join(f"{k} {money(v[0])}" for k, v in KINDS.items())


def about(kind):
    return KINDS.get(kind, OWN)


# ---------------------------------------------------------------- what an answer costs: as in engine/ledger.py (a test compares them)
def rates(model, table):
    models, current = table["models"], table.get("default", {})
    known = models.get(model) or models.get(current.get(model)) or next(
        (row for name, row in models.items() if re.search(re.escape(name) + r"(?!\d)(?!-\d{1,3}(?!\d))", model)), None)
    return known or next((models[i] for family, i in current.items() if family in model.lower() and i in models), None) or table["fallback_price"]


def dollars(model, usage, table):
    n = lambda v: v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0
    split = usage.get("cache_creation") if isinstance(usage.get("cache_creation"), dict) else {}
    fresh, write, read, out = (n(usage.get(k)) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    hour = min(write, n(split.get("ephemeral_1h_input_tokens")))
    r = rates(model, table)
    if r.get("long_prompt") and fresh + write + read > r["long_prompt"]["over"]:
        r = r["long_prompt"]
    five = r.get("cache_write_5m", r.get("cache_write", 0))
    return (fresh * r["in"] + (write - hour) * five + hour * r.get("cache_write_1h", five) + read * r["cache_read"] + out * r["out"]) / 1e6


def count(state, record):
    """Read what is new in the records and return what the piece has cost: (this chat, its helpers)."""
    piece, table = state["pieces"][-1], PRICES or json.loads((BRAIN / "memory" / "models.json").read_text(encoding="utf-8"))
    chat, helpers = state["chat"], state["helpers"]
    begun = datetime.fromisoformat(piece["since"].replace("Z", "+00:00")).timestamp() if piece["since"] else 0
    for path in [record, *sorted((record.with_suffix("") / "subagents").rglob("agent-*.jsonl"))]:
        mine, at, file = chat if path == record else helpers, state["read"].get(path.name, 0), path.stat()
        size = file.st_size
        at = at if at <= size else 0  # written anew
        if not at and file.st_mtime < begun - 60:  # nobody has written in it since the work began: a long chat has gigabytes of those, minutes to read
            at = state["read"][path.name] = size
        if size == at:
            continue
        with open(path, "rb") as f:
            f.seek(at)
            new = f.read()
        new = new[:new.rfind(b"\n") + 1]  # a line still being written is read the next time
        state["read"][path.name] = at + len(new)
        for line in new.split(b"\n"):
            if b'"usage"' not in line:
                continue
            try:
                row = json.loads(line)
                said = row["message"]
                if row["type"] != "assistant" or said.get("model") == "<synthetic>" or str(row.get("timestamp") or "~") < piece["since"]:
                    continue
                key, cost = str(said.get("id") or row.get("uuid")), dollars(str(said.get("model") or ""), said["usage"], table)
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if mine is chat or key not in chat:  # a helper that began as a copy of this chat holds its answers too
                mine[key] = round(max(cost, mine.get(key, 0)), 6)
    return sum(chat.values()), sum(helpers.values())


# ---------------------------------------------------------------- the note of it, beside the chat's record
def load(record):
    state = json.loads((record.with_suffix("") / "limit.json").read_text(encoding="utf-8"))
    return state if isinstance(state["pieces"], list) else None


def save(record, state):
    file = record.with_suffix("") / "limit.json"
    new = file.with_name(f"limit.{os.getpid()}.new")
    new.write_text(json.dumps(state), encoding="utf-8")
    os.replace(new, file)


@contextlib.contextmanager
def alone(record):
    """Tools run side by side, and so do their hooks: one at a time. After two seconds it goes on without the lock."""
    record.with_suffix("").mkdir(parents=True, exist_ok=True)
    with open(record.with_suffix("") / "limit.lock", "a") as f:
        with contextlib.suppress(ImportError):
            import fcntl
            for _ in range(40):
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError:
                    time.sleep(0.05)
        yield


def running(state):
    """The piece of work whose money is being counted, or None."""
    return state["pieces"][-1] if state and state["pieces"] and state["pieces"][-1]["closed"] is None else None


# ---------------------------------------------------------------- what is said, and when
def step(spent, most):
    """0 below 70%, then 70, 90, 100 and every further 10%."""
    share = int(100 * spent / most + 1e-9)
    return share // 10 * 10 if share >= 100 else 90 if share >= 90 else 70 if share >= 70 else 0


def words_for(piece, at, spent):
    so_far, most = money(spent), money(piece["limit"])
    if at < 90:
        return (f"{so_far} of the {most} for this work are spent. Begin no further view or picture. Finish what is open as finely as everything before, then the "
                "last hour: try it, look at it, repair, bring it out. What no longer fits stays out whole and he hears of it with its price; nothing gets plainer for it.")
    if at < 100:
        return f"{so_far} of the {most} for this work are spent. Now only bring it to its end: repair what does not work, save, bring it out, tell him. No new round of looking, no new helper."
    return (f"His limit of {most} for this work is reached: {so_far} are spent. Stop building. Save everything on GitHub, bring out what works, and end your turn with "
            "the message to him: what he can open, what is not done, and what that would cost. It goes on only with his word: "
            f"`{ME} more <dollars> --quote \"<his words>\"`.")


def new_work(piece, record):
    """He wrote while this was being counted: a remark on it or new work, which only the chat can tell."""
    if any(when > piece["asked"] for when, _ in his_messages(record)):
        return f" He has written since this count began: if that was new work and no remark on this, `{ME} done` ends this count and the new work gets its own."
    return ""


def hear(record, helper="", hooked=True):
    """What the chat, or this helper, has to know now and has not been told yet. `hooked` is when the hook last ran."""
    with alone(record):
        state = load(record)
        piece = running(state)
        if not piece or (not hooked and time.time() - state.get("hooked", 0) < 120):
            return ""
        spent = sum(count(state, record))
        at, told = step(spent, piece["limit"]), piece["told"]
        at = min(at, 100) if helper and at >= 90 else 0 if helper else at
        new = at > told.get(helper, 0)
        if hooked:
            state["hooked"] = time.time()
            told.update({helper: at} if new else {})
        save(record, state)
    if not new:
        return ""
    if helper:
        return ("The money for this work is nearly spent. Finish what you hold in your hands as finely as everything before, save it, hand it back and say what is missing. Begin nothing new."
                if at < 100 else "The money for this work is spent. Save what you have, hand it back now and say what is missing.")
    return words_for(piece, at, spent) + new_work(piece, record)


def pending():
    """For the brain's other commands, where no hook has run for two minutes: a chat without one, or one that lost it when it was started again.
    Not noted as told: a helper may have been the one who read it."""
    record = record_of_this_chat()
    return hear(record, hooked=False) if record and (record.with_suffix("") / "limit.json").is_file() else ""


def before_helper(data):
    """Why this helper does not start, or nothing (called by named_helpers.py)."""
    record = Path(str(data.get("transcript_path") or ""))
    if record.suffix != ".jsonl" or not record.is_file():
        return ""
    draws = str((data.get("tool_input") or {}).get("subagent_type") or "") == "illustrator"
    with alone(record):
        try:
            state = load(record)
        except (OSError, ValueError, KeyError, TypeError):
            state = fresh()
        piece = running(state)
        if not piece:
            if not draws or state.get("held") == len(state["pieces"]):
                return ""
            state["held"] = len(state["pieces"])
            save(record, state)
            return (f"Not started: this work has no price yet. An illustrator costs $3.10 to $7.20. First `{ME} small|photos|part|drawn` ({FOUR}), "
                    "tell him the sum, then send this again. Sent again as it is, it runs; this is said once.")
        left = piece["limit"] - sum(count(state, record))
        save(record, state)
    if left <= 0:
        return "Not started: " + words_for(piece, 100, piece["limit"] - left)
    if draws and left < DRAWER:
        return (f"Not started: {money(left)} of the {money(piece['limit'])} for this work are left and an illustrator costs $3.10 to $7.20. Draw it yourself out of what is there, "
                f"or leave it out whole and name it to him with its price. With his word for more: `{ME} more <dollars> --quote \"<his words>\"`.")
    return ""


# ---------------------------------------------------------------- his words
def machine():
    """What tells a machine's message from his: the pattern stands in the hook that keeps his words (chat.py)."""
    import importlib.util
    file = BRAIN / "contract" / "template" / ".brain" / "hooks" / "chat.py" if BRAIN else HERE.parent / "chat.py"
    spec = importlib.util.spec_from_file_location("limit_chat", file)
    chat = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chat)
    return chat.MACHINE


def typed(row, pattern):
    """(time, text) of a row that he typed, at the prompt or while the chat was working: as engine/said.py, turn_of (a test compares them)."""
    if row.get("isSidechain") or row.get("isMeta") or row.get("isCompactSummary"):
        return None
    a, m = (row.get(k) if isinstance(row.get(k), dict) else {} for k in ("attachment", "message"))
    if row.get("type") == "attachment" and a.get("type") == "queued_command" and not a.get("isMeta") and a.get("commandMode") in (None, "prompt"):
        origin, content, when = a.get("origin"), a.get("prompt"), a.get("timestamp") or row.get("timestamp")
    elif row.get("type") == "user" and m.get("role", "user") == "user":
        origin, content, when = row.get("origin"), m.get("content"), row.get("timestamp")
    else:
        return None
    if isinstance(origin, dict) and origin.get("kind") not in (None, "human"):
        return None
    if isinstance(content, str):
        content = [{"type": "text", "text": content}]
    if not isinstance(content, list) or not all(isinstance(b, dict) and b.get("type") in ("text", "image", "document") for b in content):
        return None
    parts = [b["text"] for b in content if b["type"] == "text" and isinstance(b.get("text"), str)]
    text = "\n".join(p for i, p in enumerate(parts) if not (i and pattern.match(p))).strip() or ("[picture]" if any(b["type"] != "text" for b in content) else "")
    return (str(when or ""), text) if text and not pattern.match("\n".join(parts)) and not pattern.match(text) else None


def his_messages(record):
    pattern, found = machine(), []
    with open(record, "rb") as f:
        for line in f:
            if (b'"user"' in line or b'"queued_command"' in line) and b'"tool_use_id":' not in line:
                with contextlib.suppress(ValueError):
                    row = json.loads(line)
                    found += [t for t in [typed(row, pattern)] if t] if isinstance(row, dict) else []
    return found


def said_by_him(quote, texts):
    """True when these words are a whole message of his, or three and more of them stand in one in this order."""
    plain = lambda s: " ".join(re.sub(r"[^\w$.,]+|[.,](?!\d)", " ", str(s).lower()).split())  # a stop or a comma counts inside a number
    q = plain(quote)
    return bool(q) and any(q == plain(t) or (len(q.split()) > 2 and f" {q} " in f" {plain(t)} ") for t in texts)


# ---------------------------------------------------------------- the command
class No(ValueError):
    """What cannot be done, in one line the chat reads, and the lines of what stands instead."""

    def __init__(self, line, *instead):
        super().__init__(line)
        self.instead = instead


NOT_HIS = "these are not words he typed {}. Take a whole message of his, or at least three words of it in a row; without them the number stays"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def fresh():
    return {"pieces": [], "read": {}, "chat": {}, "helpers": {}}


def note(state, record, kind, sum_, name, quote):
    """Begin a piece of work, or go on with the last one: (he has to be told the sum: it is new, or another one; why it is not the sum that was asked for)."""
    last, messages = state["pieces"][-1] if state["pieces"] else None, his_messages(record)
    newest = max((when for when, _ in messages), default="")
    texts = lambda after: [t for when, t in messages if when > after] if messages else briefs()
    # An open piece goes on until `done`; one that is closed goes on too, unless he has written since or this is the next part of what he asked for.
    if last and (last["closed"] is None or (last["asked"] == newest and not (kind == "part" and name and name not in [p["name"] for p in state["pieces"]]))):
        last["closed"] = None
        kind = last["kind"] if kind == "sum" else kind
        most, usual = about(kind)[0], about(last["kind"])[0]
        want, had = sum_ or (most if kind != last["kind"] else last["limit"]), last["limit"]
        early = kind != last["kind"] and want <= most and had == usual and sum(count(state, record)) < had / 4  # the wrong kind, noticed at the start
        if want > had and not early and not said_by_him(quote, texts(last["noted"])):
            raise No(f"{money(want)} is more than the {money(had)} he was told: " + NOT_HIS.format("since then") + "." + new_work(last, record))
        change(last, want)
        last.update(kind=kind, name=name or last["name"])
        return want != had, ""
    most, since, why = about(kind)[0], last["asked"] if last else "", ""
    since = since if texts(since) else newest[:-1]  # nothing since the last piece: then his newest message (its time, one letter short, is before it)
    if (sum_ or most) > most and not said_by_him(quote, texts(since)):  # then his number stands, never none, and the right words still count
        why = f"{money(sum_)} is more than his {money(most)} for {about(kind)[1]}: " + NOT_HIS.format("for this") + (f". Or name what it is: {FOUR}" if kind == "sum" else "")
    state.update(read={}, chat={}, helpers={})
    state["pieces"].append({"kind": kind, "name": name or "", "limit": most if why else sum_ or most, "asked": newest, "since": max(newest, (last or {}).get("ended") or ""),
                            "noted": since if why else now(), "told": {}, "closed": None})
    return True, why


def briefs():
    """In a chat that another chat opened nobody typed: there his number stands in the brief."""
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or (HERE.parents[2] if not BRAIN else "."))
    return [f.read_text(encoding="utf-8", errors="replace") for f in (root / ".brain" / "chats").glob("*.md") if f.name != "README.md"]


def change(piece, most):
    """Another ceiling: what was said about the old one may be said again about this one. His words raise it once."""
    if most != piece["limit"]:
        piece.update(limit=most, told={}, noted=now() if most > piece["limit"] else piece["noted"])


def record_of_this_chat():
    given, sid = os.environ.get("BRAIN_TRANSCRIPT"), os.environ.get("CLAUDE_CODE_SESSION_ID")
    found = [Path(given)] if given else list((Path.home() / ".claude" / "projects").glob(f"*/{sid}.jsonl")) if sid else []
    return max((f for f in found if f.is_file()), key=lambda f: f.stat().st_mtime, default=None)


def command(what, sum_=None, name="", quote=""):
    """One call of the command: the lines to print."""
    record, begins = record_of_this_chat(), what in KINDS or what == "sum"
    if record is None:
        if begins:
            return [f"At most {money(sum_ or about(what)[0])} for {about(what)[1]}. The record of this chat was not found, so nothing counts it: keep to it yourself.", HELPERS]
        raise No("the record of this chat was not found, so nothing is counted here")
    with alone(record):
        try:
            state = load(record) or fresh()
        except (OSError, ValueError, KeyError, TypeError):
            state = fresh()
        tell, why = note(state, record, what, sum_, name, quote) if begins else (False, "")
        if not state["pieces"]:
            raise No(f"no limit is noted: `{ME} small|photos|part|drawn` ({FOUR})")
        piece = state["pieces"][-1]
        if what == "more":
            messages = his_messages(record)
            if not sum_:
                raise No("say how many dollars more")
            if not said_by_him(quote, [t for when, t in messages if when > piece["noted"]] if messages else briefs()):
                raise No(NOT_HIS.format("since the work began"))
            change(piece, piece["limit"] + sum_)
            piece["closed"] = None
        if piece["closed"] is None:
            chat, helpers = count(state, record)
        else:
            chat, helpers = piece["closed"]
        spent, at = chat + helpers, step(chat + helpers, piece["limit"])
        if what == "done" and piece["closed"] is None:
            piece.update(closed=[chat, helpers], ended=now())
        elif piece["closed"] is None and at > piece["told"].get("", 0):
            piece["told"][""] = at
        save(record, state)
    called = about(piece["kind"])[1] + (f" ({piece['name']})" if piece["name"] else "")
    split = f"{money(chat)} in this chat, {money(helpers)} by helpers"
    if piece["closed"] is not None:
        return [f"This cost {money(spent)} of the {money(piece['limit'])} for {called}: {split}. Say the sum in your last message."]
    lines = [f"At most {money(piece['limit'])} for {called}; {money(spent)} are spent ({split}), {money(max(0, piece['limit'] - spent))} left."]
    if tell:
        lines += ["Tell him in your first two sentences: what he gets for it, what it costs at most, and what stays out. A ceiling, no plan: decide now, in whole views, what fits; nothing gets plainer for it.",
                  f"{about(piece['kind'])[2]} {HELPERS}".strip()]
    lines = [x for x in [*lines, words_for(piece, at, spent) if at else "", new_work(piece, record).strip()] if x]
    if why:
        raise No(why, *lines)
    return lines


def hook():
    data = json.loads(sys.stdin.read() or "{}")
    record = Path(str(data.get("transcript_path") or ""))
    if (record.with_suffix("") / "limit.json").is_file():
        say = hear(record, str(data.get("agent_id") or ""))
        if say:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": data.get("hook_event_name") or "PostToolUse", "additionalContext": say}}))


def arguments(p):
    p.description = "What this work may cost, before it starts, and what it has cost."
    p.add_argument("words", nargs="*", metavar="small|photos|part|drawn|more|done|dollars",
                   help="; ".join(f"{k}: {money(v[0])}, {v[1]}" for k, v in KINDS.items()) + "; another number, or one alone: a lower one is free, a higher one takes his words")
    p.add_argument("--name", default="", help="which part, where a project has several")
    p.add_argument("--quote", default="", help="his words, as he typed them")
    return p


def read(words):
    """(what, dollars) in either order; a sum may stand alone, as he says one: "at most 50 cents"."""
    what = sum_ = None
    for w in words:
        if w in (*KINDS, "more", "done"):
            what = w
            continue
        try:
            sum_ = float(w.strip("$").replace(",", "."))
        except ValueError:
            raise No(f"`{w}` is no number of dollars and none of {', '.join(KINDS)}, more, done") from None
        if not 0 < sum_ < float("inf"):
            raise No("a limit is a number above 0")
    return what or ("sum" if sum_ else None), sum_


def run(a):
    try:
        print("\n".join(command(*read(a.words), a.name, a.quote)))
        return 0
    except No as e:
        print(f"Not changed: {str(e).rstrip('.')}.", *e.instead, sep="\n")
        return 2


def main(argv):
    if argv[:1] == ["hook"]:
        with contextlib.suppress(Exception):  # fail open, always
            hook()
        return 0
    import argparse
    return run(arguments(argparse.ArgumentParser(prog=ME)).parse_args(argv))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
