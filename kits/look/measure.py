#!/usr/bin/env python3
"""measure.py: what a model designs when nobody stops it.

    python3 kits/look/measure.py [model id] [--from answers.jsonl]

It asks for an opening screen 48 times, in words only, for 16 subjects (about 80 seconds and $0.70), has the
answers read for what they share, and writes that to taken.json, against which an illustrator holds the first sketch (picture.md). Run it
when the brain moves to a new model: a model takes its habits for ideas, and the next one has others."""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
if {"-h", "--help"} & set(sys.argv):
    print(__doc__)
    raise SystemExit
SUBJECTS = ("my watches", "my old cameras", "my fossils and minerals", "my house plants", "the things I brought home from trips", "the national parks I've been to",
            "my records", "my kitchen knives", "my coins", "the birds I've seen", "the bridges I've crossed", "the films I've watched", "my hikes",
            "the recipes of my grandmother", "the lighthouses I've been to", "my fountain pens")
ASK = ("An app for {x}, they are in data.json. I want each one to be recognizable. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded. "
       "I open it on my phone.\n\nDon't build anything yet and use no tools. Tell me in about 90 words the opening screen you would build: what it is built on, the composition from top to "
       "bottom, ground colour, typeface, how the things are shown, what is loudest, the first words on it.")
READ = ("Below are {n} designs for {s} different subjects, all by one designer. Name what they share, whatever the subject: habits, not themes. At most seven lines, each one a habit somebody "
        "could avoid after reading the line: arrangement, ground colours (name them), what is loudest, where the rest stands, first words, typefaces (name them), props. Put the number of "
        "designs that show it in brackets at the end of each line. Answer with a JSON list of strings and nothing else.\n\n")


def ask(prompt: str, model: str, effort: str, folder: str) -> tuple[str, float]:
    keep = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_SESSION")}
    p = subprocess.run(["claude", "-p", prompt, "--output-format", "json", "--model", model, "--effort", effort, "--max-turns", "1", "--tools", "", "--permission-mode", "dontAsk"],
                       cwd=folder, env=keep, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
    try:
        out = json.loads(p.stdout)
        out = out[-1] if isinstance(out, list) else out
        return "" if out.get("is_error") else str(out.get("result") or ""), float(out.get("total_cost_usd") or 0)
    except (ValueError, AttributeError, IndexError):  # one answer that did not come does not lose the others
        return "", 0.0


def habits(text: str) -> list[str]:
    """The list in the reader's answer, whatever stands around it."""
    a, b = text.find("["), text.rfind("]")
    got = json.loads(text[a:b + 1]) if 0 <= a < b else None
    if not isinstance(got, list) or not all(isinstance(x, str) and x.strip() for x in got) or not 3 <= len(got) <= 9:
        raise ValueError("the reader gave no usable list: " + text[:200])
    return [" ".join(x.split()) for x in got]


def main(argv: list[str]) -> int:
    saved = argv[argv.index("--from") + 1] if "--from" in argv else None
    names = [a for a in argv if not a.startswith("--") and a != saved]
    model, cost = names[0] if names else "claude-opus-5-6", 0.0
    with tempfile.TemporaryDirectory() as empty:
        if saved:
            rows = [json.loads(l) for l in Path(saved).read_text(encoding="utf-8").splitlines() if l.strip()]
        else:
            with ThreadPoolExecutor(8) as pool:
                got = list(pool.map(lambda x: (x, *ask(ASK.format(x=x), model, "medium", empty)), SUBJECTS * 3))
            rows, cost = [{"x": x, "text": t} for x, t, _ in got if t], sum(c for *_, c in got)
            kept = Path(tempfile.gettempdir()) / f"answers-{model}.jsonl"
            kept.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
            if len(rows) < 40:
                print(f"only {len(rows)} of {len(got)} answers came (kept in {kept}): taken.json stays as it is")
                return 1
        s = len({r["x"] for r in rows})
        text, more = ask(READ.format(n=len(rows), s=s) + "\n\n".join(f"{i}. For {r['x']}: {r['text']}" for i, r in enumerate(rows, 1)), model, "medium", empty)
    taken = {"model": model, "measured": date.today().isoformat(), "how": f"{len(rows)} answers for {s} subjects", "taken": habits(text)}
    file = HERE / "taken.json"
    old = json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}
    taken |= {k: old[k] for k in ("seen", "hand") if k in old}  # what gave its hand away comes from blind readings of pictures, not from here
    file.write_text(json.dumps(taken, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{HERE / 'taken.json'}: {len(rows)} answers, ${cost + more:.2f}\n" + "\n".join("  - " + t for t in taken["taken"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
