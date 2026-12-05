import json
import re
import sys
import unicodedata
from pathlib import Path


def tidy_name(name):
    name = "".join(ch for ch in unicodedata.normalize("NFD", name) if unicodedata.category(ch) != "Mn")
    name = re.sub(r"[()\[\]{}'\"!,?]", "", name)
    name = re.sub(r"[ _]+", "-", name.lower())
    stem, dot, ext = name.rpartition(".") if "." in name else (name, "", "")
    if not dot:
        stem, ext = name, ""
    if not stem and dot:
        stem, ext, dot = name, "", ""
    return stem[:40], dot, ext


def main(argv):
    flags = [a for a in argv if a.startswith("--")]
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print("usage: tidy.py DIR [--dry-run] [--recursive]", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print(f"error: {args[0]} is not a folder", file=sys.stderr)
        return 2
    dry, rec = "--dry-run" in flags, "--recursive" in flags
    folders = [root]
    if rec:
        folders += sorted(p for p in root.rglob("*") if p.is_dir() and not any(x.startswith(".") for x in p.relative_to(root).parts))
    renames = []
    for folder in folders:
        taken = {p.name for p in folder.iterdir()}
        for p in sorted((q for q in folder.iterdir() if q.is_file() and not q.name.startswith(".")), key=lambda q: q.name):
            if p.name == "tidy-log.jsonl" and folder == root:
                continue
            stem, dot, ext = tidy_name(p.name)
            new = stem + dot + ext
            if new == p.name:
                continue
            cand, n = new, 1
            while cand in taken:
                n += 1
                cand = f"{stem}-{n}{dot}{ext}"
            taken.add(cand)
            renames.append((p, folder / cand))
    log = []
    for old, new in renames:
        ro, rn = old.relative_to(root).as_posix(), new.relative_to(root).as_posix()
        print(f"{ro} -> {rn}")
        if not dry:
            old.rename(new)
            log.append({"old": ro, "new": rn})
    if not dry and log:
        with open(root / "tidy-log.jsonl", "a", encoding="utf-8") as f:
            for r in log:
                f.write(json.dumps(r) + "\n")
    n = len(renames)
    print(f"{'would rename' if dry else 'renamed'} {n} file{'' if n == 1 else 's'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
