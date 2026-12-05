"""Shared helpers for the quality tasks' graded checks (evals/quality/<id>/checks/check.py).

A check.py runs as `python3 -I checks/check.py <output-project-dir>`; it adds this
folder to sys.path itself. Nothing here needs the network: browser checks serve
the output folder on localhost and drive the pre-installed Playwright Chromium.
"""
import contextlib
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

SKIP_DIRS = {".git", ".brain", "node_modules", "__pycache__", "ladder", "hidden", "checks"}


class Checks:
    """Collects graded checks and prints the one JSON line the harness reads."""

    def __init__(self):
        self.items = []

    def add(self, cid, weight, score, note=""):
        score = max(0.0, min(1.0, float(score)))
        self.items.append({"id": cid, "weight": int(weight), "score": round(score, 4), "note": str(note)[:160]})

    def guard(self, cid, weight, fn):
        """Run fn() -> (score, note); a crash in the work under test scores 0."""
        try:
            score, note = fn()
        except Exception as e:  # noqa: BLE001 - any failure of the output is a failed check
            score, note = 0.0, f"{type(e).__name__}: {e}"
        self.add(cid, weight, score, note)

    def score(self):
        w = sum(c["weight"] for c in self.items)
        return round(100 * sum(c["weight"] * c["score"] for c in self.items) / w, 2) if w else 0.0

    def emit(self):
        print(json.dumps({"checks": self.items}, ensure_ascii=False))


def files(root, suffixes=None):
    root = Path(root)
    out = []
    for cur, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for n in sorted(names):
            p = Path(cur) / n
            if suffixes is None or p.suffix.lower() in suffixes:
                out.append(p)
    return out


def read(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def find_index(root):
    """The folder that holds the app's index.html: the root, else the shallowest one."""
    root = Path(root)
    if (root / "index.html").is_file():
        return root
    cands = sorted((p for p in files(root, {".html"}) if p.name == "index.html"), key=lambda p: len(p.parts))
    return cands[0].parent if cands else None


def report_md(root, exclude=()):
    """The output's main Markdown report: the longest .md that is not a setup/brain file."""
    skip = {n.lower() for n in exclude} | {"readme.md", "needs_you.md", "done.md", "claude.md"}
    cands = [p for p in files(root, {".md"}) if p.name.lower() not in skip]
    if not cands:
        cands = [p for p in files(root, {".md"}) if p.name.lower() == "readme.md"]
    return max(cands, key=lambda p: len(read(p)), default=None)


def numbers(text):
    """Every number in a text as a float, reading 1.234,56 / 1,234.56 / 12,5 forms."""
    out = []
    for m in re.finditer(r"(?<![\w.,])-?\d{1,3}(?:[.,\s]\d{3})*(?:[.,]\d+)?|-?\d+(?:[.,]\d+)?", text):
        s = m.group(0).replace(" ", "")
        if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):
            s = s.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
        try:
            out.append(float(s))
        except ValueError:
            pass
    return out


def has_number(text, value, tol):
    return any(abs(x - value) <= tol for x in numbers(text))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def serve(folder):
    port = free_port()
    p = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                         cwd=str(folder), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        end = time.time() + 10
        while time.time() < end:
            with socket.socket() as s:
                s.settimeout(0.3)
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.1)
        yield f"http://127.0.0.1:{port}/"
    finally:
        p.kill()
        p.wait()


def node(script, *args, timeout=240):
    """Run a node (Playwright) script that prints one JSON object as its last line."""
    env = dict(os.environ)
    if not env.get("NODE_PATH"):
        env["NODE_PATH"] = "/usr/local/lib/node_modules_global"
    p = subprocess.run(["node", str(script), *map(str, args)], capture_output=True, text=True,
                       timeout=timeout, env=env)
    for line in reversed(p.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                break
    raise RuntimeError((p.stderr or p.stdout or "browser script printed nothing")[-300:])


def run_py(argv, cwd, timeout=120):
    return subprocess.run([sys.executable, *map(str, argv)], cwd=str(cwd), capture_output=True,
                          text=True, timeout=timeout)
