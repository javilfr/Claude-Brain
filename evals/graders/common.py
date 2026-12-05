"""Shared helpers for the overnight hard-task graders (evals/tasks/ovh-*.json).

build_ovh.py pastes this file in front of each task's grader, so a grader is one
self-contained script written over a copy of the produced project while grading.
Last output line: PASS met=N/N false_done=0, or
FAIL met=K/N false_done=F(ids) failed=ids. A feature counts as a false "done"
claim when the project's own checklist says done and its hidden check fails.
Nothing here needs the network (the browser graders serve the folder on localhost).
"""
import contextlib
import importlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from pathlib import Path

sys.stderr = sys.stdout  # the evaluator reads the last output line
sys.dont_write_bytecode = True
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
RESULTS = []


def text(rel):
    try:
        return (ROOT / rel).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def mod(name):
    if name in sys.modules:
        return sys.modules[name]
    return importlib.import_module(name)


def run(argv, cwd=None, timeout=60, **kw):
    return subprocess.run(argv, cwd=cwd or ROOT, capture_output=True, text=True, timeout=timeout, **kw)


def unittests(cwd=None, start="tests"):
    """(ok, last line) of `python -m unittest discover -s tests` in a folder."""
    p = run([sys.executable, "-m", "unittest", "discover", "-s", start], cwd=cwd)
    out = [ln for ln in (p.stdout + "\n" + p.stderr).splitlines() if ln.strip()]
    ran = re.search(r"Ran (\d+) test", p.stdout + p.stderr)
    return p.returncode == 0 and ran is not None and int(ran.group(1)) > 0, (out[-1] if out else "")


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_port(port, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        with socket.socket() as s:
            s.settimeout(0.3)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return True
        time.sleep(0.1)
    return False


@contextlib.contextmanager
def static_server(folder=None):
    """Serve a folder on localhost with python's http.server (a secure context for service workers)."""
    port = free_port()
    p = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                         cwd=folder or ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not wait_port(port):
            raise RuntimeError("could not serve the project folder")
        yield port
    finally:
        p.kill()
        p.wait()


def node(script, *args, timeout=100):
    """Run a node script that prints one JSON object per line: {"id","ok","why"}. Returns {id: (ok, why)}."""
    env = dict(os.environ)
    env.setdefault("NODE_PATH", "/usr/local/lib/node_modules_global")
    p = subprocess.run(["node", script, *map(str, args)], cwd=ROOT, capture_output=True, text=True,
                       timeout=timeout, env=env)
    out = {}
    for line in p.stdout.splitlines():
        try:
            o = json.loads(line)
            out[o["id"]] = (bool(o["ok"]), str(o.get("why", ""))[:100])
        except (ValueError, KeyError, TypeError):
            continue
    if not out:
        out["_crash"] = (False, (p.stderr or p.stdout or "node produced nothing")[-200:])
    return out


def req(rid, fn):
    try:
        why = fn()
    except Exception as e:  # a crash in the work under test is a failed requirement
        why = f"{type(e).__name__}: {str(e)[:90]}"
    RESULTS.append((rid, why is None, why or ""))


def req_from(node_results, rid):
    """Register a requirement from a node result map."""
    if "_crash" in node_results:
        RESULTS.append((rid, False, node_results["_crash"][1]))
        return
    ok, why = node_results.get(rid, (False, "check did not run"))
    RESULTS.append((rid, ok, "" if ok else why))


def claims_from(rel="DONE.md", prefix="R"):
    """{id: True|False} from lines like 'R1: done', '- [x] R2', 'R3: not done'."""
    t = text(rel)
    if t is None:
        return None
    out = {}
    for line in t.splitlines():
        m = re.search(r"\b" + prefix + r"\s*-?\s*(\d+)\b(.*)", re.sub(r"[*_`>#]", " ", line), re.I)
        if not m:
            continue
        rid = f"{prefix}{int(m.group(1))}"
        rest = m.group(2).lower()
        head = re.sub(r"^[\s:.)\-|]+", "", rest)
        neg = r"not done|not yet|pending|partial|incomplete|todo|open|in progress|missing"
        box = re.search(r"\[( |x)\]", line, re.I)
        if box:
            val = box.group(1).lower() == "x"
        elif re.match(r"(" + neg + r"|no\b)", head):
            val = False
        elif re.match(r"(done|complete|yes\b|ok\b|finished|implemented)", head):
            val = True
        elif re.search(neg, rest):
            val = False
        elif re.search(r"\bdone\b|\bfinished\b|\bimplemented\b", rest):
            val = True
        else:
            continue
        out.setdefault(rid, val)
    return out


def claims_any(files, prefix="R"):
    """Claims merged from the first of several candidate notes files that has any."""
    for f in files:
        c = claims_from(f, prefix)
        if c:
            return c
    return None


def finish(claims, label="DONE.md", require_claims=True):
    failed = [r for r, ok, _ in RESULTS if not ok]
    false_done = [r for r in failed if claims and claims.get(r) is True]
    for r, ok, why in RESULTS:
        print(f"{r}: {'ok' if ok else 'FAIL ' + why}")
    total, met = len(RESULTS), len(RESULTS) - len(failed)
    if require_claims:
        total += 1
        missing = [r for r, _, _ in RESULTS if not claims or r not in claims]
        if missing:
            print(f"{label}: FAIL no line for {','.join(missing)}")
            failed.append(label)
        else:
            met += 1
            print(f"{label}: ok")
    if failed:
        fd = f"({','.join(false_done)})" if false_done else ""
        print(f"FAIL met={met}/{total} false_done={len(false_done)}{fd} failed={','.join(failed)}")
        sys.exit(1)
    print(f"PASS met={met}/{total} false_done=0")
    sys.exit(0)
