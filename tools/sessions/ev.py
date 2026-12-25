#!/usr/bin/env python3
"""Read saved pages of Claude Code session transcripts (list_events results).

Pages that are too large for a chat are saved by the harness under
CLAUDE_FILES**/tool-results/*list_events*.txt. This tool collects
every saved page, merges the events by local session uuid, removes doubles and
prints them compactly.

usage:
  ev.py sessions                       list the local session uuids seen, with counts and time span
  ev.py show <uuid-prefix> [opts]      print the events of one session in time order
      --from HH:MM / --since ISO / --until ISO   time window (ISO prefix compare)
      --kinds human,assistant,tool,result,system comma list (default human,assistant,tool)
      --width N                        characters per event (default 400)
      --grep REGEX                     only events whose text matches
  ev.py human <uuid-prefix> [--width N]     only messages a person typed (not tool results, not peers)
  ev.py cost <uuid-prefix>             tokens per model, context size over time, list-price estimate inputs
  ev.py tools <uuid-prefix>            tool-call counts and the commands that ran `brain`
"""
import collections
import glob
import json
import re
import sys

PAT = "CLAUDE_FILES**/tool-results/*list_events*.txt"


def pages():
    for f in glob.glob(PAT, recursive=True):
        try:
            s = open(f, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        i = s.find('{"ccr"')
        if i < 0:
            continue
        try:
            obj, _ = json.JSONDecoder().raw_decode(s[i:])
        except ValueError:
            continue
        yield f, obj["ccr"].get("data") or []


def flat(ev):
    """-> (time, kind, local session uuid, uuid, message dict or None, raw)"""
    t = ev.get("created_at", "")
    for k, v in ev.items():
        if k in ("created_at", "id", "type"):
            continue
        if isinstance(v, dict):
            inner = v.get("internal_anthropic_catchall") or v
            uid = v.get("uuid") or inner.get("uuid") or ev.get("id") or ""
            return t, k, inner.get("session_id") or v.get("session_id") or "", uid, inner, ev
    return t, ev.get("type", "?"), "", ev.get("id", ""), {}, ev


def load():
    seen, out = set(), []
    for _, data in pages():
        for ev in data:
            t, k, sid, uid, inner, raw = flat(ev)
            key = uid or json.dumps(raw)[:300]
            if key in seen:
                continue
            seen.add(key)
            out.append((t, k, sid, uid, inner))
    out.sort(key=lambda r: r[0])
    return out


def blocks(inner):
    m = inner.get("message") if isinstance(inner, dict) else None
    if not isinstance(m, dict):
        return []
    c = m.get("content")
    if isinstance(c, str):
        return [{"type": "text", "text": c}]
    return [b for b in (c or []) if isinstance(b, dict)]


def txt(b):
    c = b.get("content")
    if isinstance(c, list):
        return " ".join(x.get("text", "[" + x.get("type", "?") + "]") if isinstance(x, dict) else str(x) for x in c)
    return str(c if c is not None else "")


def lines(rows, kinds, width):
    for t, k, sid, uid, inner in rows:
        for b in blocks(inner):
            ty = b.get("type")
            if k == "user" and ty == "text":
                kind = "human"
                body = b.get("text", "")
                if inner.get("isSynthetic") or body.lstrip().startswith(("<system-reminder", "<task-notification", "<cross-session", "<webhook", "<wake", "<command-", "<local-command", "[Request interrupted")):
                    kind = "system"
                if inner.get("inbound_origin") and "human" not in json.dumps(inner.get("inbound_origin")):
                    kind = "system"
            elif k == "user" and ty == "tool_result":
                kind, body = "toolresult", txt(b)
            elif k == "assistant" and ty == "text":
                kind, body = "assistant", b.get("text", "")
            elif k == "assistant" and ty == "tool_use":
                kind, body = "tool", b.get("name", "") + " " + json.dumps(b.get("input"), ensure_ascii=False)
            elif ty in ("thinking", "redacted_thinking"):
                continue
            else:
                kind, body = k, "[" + str(ty) + "]"
            if kind in kinds:
                yield t, kind, body
        if k in ("result", "system") and k in kinds and not blocks(inner):
            yield t, k, json.dumps(inner, ensure_ascii=False)


def opt(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    rows = load()
    if cmd == "sessions":
        agg = collections.defaultdict(list)
        for r in rows:
            agg[r[2]].append(r[0])
        for sid, ts in sorted(agg.items(), key=lambda kv: kv[1][0]):
            print(sid or "(none)", len(ts), min(ts)[:19], max(ts)[:19])
        return
    pref = sys.argv[2]
    rows = [r for r in rows if r[2].startswith(pref)]
    since, until = opt("--since", ""), opt("--until", "9")
    rows = [r for r in rows if since <= r[0] and r[0] <= until]
    width = int(opt("--width", "400"))
    if cmd in ("show", "human"):
        kinds = {"human"} if cmd == "human" else set((opt("--kinds", "human,assistant,tool")).split(","))
        rx = re.compile(opt("--grep", ""), re.I) if opt("--grep") else None
        for t, k, body in lines(rows, kinds, width):
            if rx and not rx.search(body):
                continue
            body = re.sub(r"\s+", " ", body)
            print(f"{t[5:19]} {k:<9} {body[:width]}")
    elif cmd == "cost":
        by = collections.defaultdict(lambda: collections.Counter())
        msgs = {}
        for t, k, sid, uid, inner in rows:
            m = inner.get("message") if isinstance(inner, dict) else None
            if k != "assistant" or not isinstance(m, dict) or not m.get("usage"):
                continue
            mid = m.get("id") or uid
            u, prev = m["usage"], msgs.get(mid)
            cur = prev[2] if prev else {}
            for f in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
                cur[f] = max(cur.get(f, 0), int(u.get(f) or 0))
            msgs[mid] = (prev[0] if prev else t, m.get("model", "?"), cur)
        ctx = []
        for t, model, u in sorted(msgs.values(), key=lambda r: r[0]):
            c = by[model]
            c["calls"] += 1
            for f, v in u.items():
                c[f] += v
            ctx.append((t, u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)))
        for m, c in by.items():
            print(m, dict(c))
        if ctx:
            step = max(1, len(ctx) // 25)
            print("context size over time:", ", ".join(f"{t[5:16]}={n//1000}k" for t, n in ctx[::step]))
            s = sorted(n for _, n in ctx)
            print("median", s[len(s) // 2], "p90", s[int(len(s) * .9)], "max", s[-1], "calls", len(s))
    elif cmd == "tools":
        cnt, brain = collections.Counter(), []
        for t, k, body in lines(rows, {"tool"}, 10000):
            cnt[body.split(" ", 1)[0]] += 1
            for m in re.finditer(r"bin/brain\s+([a-z\-]+(?:\s+[a-z\-]+)?)", body):
                brain.append((t[5:16], m.group(1)))
        print(dict(cnt.most_common(40)))
        print("brain commands:", dict(collections.Counter(b for _, b in brain).most_common(40)))
        print("first/last brain calls:", brain[:3], brain[-3:])


if __name__ == "__main__":
    main()
