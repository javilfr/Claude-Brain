#!/usr/bin/env python3
"""Lifecycle audit: drive a whole project life through the brain's commands,
the way a session uses them, on throwaway copies, and inject faults.

Each step records exit code, wall time, output bytes (about bytes/4 tokens
enter the conversation) and whether the expected effect happened. Nothing
touches the real brain or any real project: the brain is copied with
`git archive`, the project is a fresh git repository with a bare remote.

Usage: python3 evals/lifecycle_audit.py [--out results.jsonl]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sh(cmd, cwd, env=None, timeout=300):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout, shell=isinstance(cmd, str))
    return r.returncode, r.stdout + r.stderr, round(time.time() - t0, 2)


class Audit:
    def __init__(self, base: Path):
        self.base = base
        self.brain = base / "Claude-Brain"
        self.proj = base / "proj"
        self.rows = []
        self.env = dict(os.environ, BRAIN_NO_NETWORK="1", BRAIN_SESSION_ID="audit-session", GIT_AUTHOR_NAME="a",
                        GIT_AUTHOR_EMAIL="a@b", GIT_COMMITTER_NAME="a", GIT_COMMITTER_EMAIL="a@b")
        self.env.pop("BRAIN_RADAR", None)

    def setup(self):
        self.brain.mkdir(parents=True)
        subprocess.run(f"git -C {ROOT} archive HEAD | tar -x -C {self.brain}", shell=True, check=True)
        sh("git init -q && git add -A && git commit -qm base", self.brain, self.env)
        remote = self.base / "remote.git"
        sh(f"git init -q --bare {remote}", self.base, self.env)
        self.proj.mkdir()
        sh(f"git init -q -b main && git remote add origin {remote} && echo '# proj' > README.md && git add -A && git commit -qm init && git push -q origin main",
           self.proj, self.env)

    def brain_cmd(self, step, args, expect_code=0, check=None, project=True):
        cmd = [sys.executable, str(self.brain / "bin" / "brain")] + args
        if project and "--project" not in args and args[0] not in ("detect", "doctor", "lint", "items", "budget"):
            pass
        code, out, secs = sh(cmd, self.proj, self.env)
        ok = (code == expect_code) if expect_code is not None else True
        effect = None
        if check is not None:
            try:
                effect = bool(check(out))
            except Exception as e:  # a failing check is a finding, not a crash
                effect = f"check error: {e}"
        row = {"step": step, "cmd": "brain " + " ".join(args), "code": code, "expected": expect_code, "ok": ok,
               "effect": effect, "seconds": secs, "bytes": len(out.encode()), "tail": out.strip().splitlines()[-1][:160] if out.strip() else ""}
        self.rows.append(row)
        return code, out

    def run(self):
        P = ["--project", str(self.proj)]
        b = self.brain_cmd
        b("detect", ["detect"])
        b("init a new project", ["init", str(self.proj), "--family", "software", "--title", "Audit app", "--release", "main-on-green", "--force"],
          check=lambda o: (self.proj / ".brain" / "project.json").is_file())
        b("validate", ["validate"] + P)
        b("boot", ["boot", "Build a small todo web app"] + P)
        # configure a real gate command
        pj = self.proj / ".brain" / "project.json"
        m = json.loads(pj.read_text())
        m["gates"] = [{"id": "unit", "kind": "command", "command": "python3 -c \"import sys; sys.exit(0)\""}]
        m.setdefault("commands", {})["check_fast"] = "python3 -c \"print('ok')\""
        pj.write_text(json.dumps(m, indent=2))
        b("validate after gate set", ["validate"] + P)
        b("req add 1", ["req", "add", "--quote", "Users can add a todo"] + P)
        b("req add 2", ["req", "add", "--quote", "Todos persist after reload", "--check", "python3 -c \"print(1)\""] + P)
        b("req add 3", ["req", "add", "--quote", "It works on a phone"] + P)
        b("req check fails while open", ["req", "check"] + P, expect_code=1)
        b("recall", ["recall", "build a todo web app that works on a phone"] + P)
        b("run noisy command", ["run"] + P + ["--", "python3", "-c", "import sys\nfor i in range(5000): print('log line', i)\nprint('FAILED test_x'); sys.exit(1)"],
          expect_code=1, check=lambda o: len(o) < 4000 and "FAILED" in o)
        b("run passing command", ["run"] + P + ["--", "python3", "-c", "print('all good')"])
        b("gate", ["gate", "--all"] + P, check=lambda o: (self.proj / ".brain" / "log").exists())
        b("req verify", ["req", "verify"] + P, expect_code=None)
        rows = [json.loads(l) for l in (self.proj / ".brain" / "requirements.jsonl").read_text().splitlines() if l.strip()]
        for r in rows:
            b(f"req evidence {r['id']}", ["req", "evidence", r["id"], "gate:unit", "--done"] + P, expect_code=None)
        b("req check passes", ["req", "check"] + P)
        b("checkpoint push", ["checkpoint", "--item", "todo list UI", "--done", "requirements", "--next", "persistence", "--stage", "build", "--tier", "2", "--push"] + P,
          check=lambda o: sh("git log origin/main --oneline | wc -l", self.proj, self.env)[1].strip() != "1")
        b("resume", ["resume"] + P, check=lambda o: len(o.splitlines()) <= 12)
        b("status", ["status"] + P, check=lambda o: (self.proj / "STATUS.md").is_file())
        b("release push", ["release", "--run-gates", "--push"] + P, expect_code=None)
        b("handover", ["handover"] + P, expect_code=None)
        b("close", ["close", "--outcome", "ok", "--class", "software.feature", "--tier", "2"] + P, expect_code=None,
          check=lambda o: any((self.brain / "learning" / "inbox").glob("*audit-session*")))
        b("learn note refused without evidence", ["learn", "note", "--text", "Always run the gate twice", "--class", "testing"] + P, expect_code=1)
        b("doctor", ["doctor"])
        b("brain repo left clean by the session (except inbox)", ["guard", "--help"], expect_code=None,
          check=lambda o: all(l[3:].startswith("learning/inbox/") for l in sh("git status --porcelain", self.brain, self.env)[1].splitlines() if l.strip()))
        # ---- faults
        st = self.proj / ".brain" / "STATE.md"
        saved = st.read_text()
        st.unlink()
        b("fault: STATE.md deleted, boot", ["boot", "Continue"] + P, expect_code=None, check=lambda o: "Traceback" not in o)
        b("fault: STATE.md deleted, resume", ["resume"] + P, expect_code=None, check=lambda o: "Traceback" not in o)
        st.write_text(saved)
        good = pj.read_text()
        pj.write_text("{ not json")
        b("fault: corrupt project.json, boot", ["boot", "Continue"] + P, expect_code=None, check=lambda o: "Traceback" not in o)
        b("fault: corrupt project.json, checkpoint", ["checkpoint", "--item", "x"] + P, expect_code=None, check=lambda o: "Traceback" not in o)
        pj.write_text(good)
        rq = self.proj / ".brain" / "requirements.jsonl"
        rq.write_text(rq.read_text() + "{broken line\n")
        b("fault: broken requirements line, req check", ["req", "check"] + P, expect_code=None, check=lambda o: "Traceback" not in o)
        sh("git remote set-url origin /nonexistent/remote.git", self.proj, self.env)
        b("fault: unreachable remote, checkpoint push", ["checkpoint", "--item", "y", "--push"] + P, expect_code=None, check=lambda o: "Traceback" not in o)
        # concurrent checkpoints
        procs = [subprocess.Popen([sys.executable, str(self.brain / "bin" / "brain"), "checkpoint", "--item", f"parallel {i}"] + P,
                                  cwd=self.proj, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(4)]
        outs = [p.communicate()[0] for p in procs]
        state_ok = (self.proj / ".brain" / "STATE.md").read_text().count("## ") >= 1
        self.rows.append({"step": "fault: four checkpoints at once", "cmd": "4x checkpoint", "code": max(p.returncode for p in procs), "expected": None,
                          "ok": True, "effect": state_ok and not any("Traceback" in o for o in outs), "seconds": None, "bytes": sum(len(o) for o in outs),
                          "tail": " | ".join(o.strip().splitlines()[-1][:60] for o in outs if o.strip())})
        # adopt an existing codebase
        app = self.base / "app"
        shutil.copytree(ROOT / "evals" / "fixtures" / "unmanaged-app", app)
        sh("git init -q && git add -A && git commit -qm app", app, self.env)
        code, out, secs = sh([sys.executable, str(self.brain / "bin" / "brain"), "adopt", str(app), "--title", "Existing app"], app, self.env)
        before = set(p.name for p in app.iterdir())
        self.rows.append({"step": "adopt existing codebase", "cmd": "brain adopt", "code": code, "expected": 0, "ok": code == 0,
                          "effect": (app / ".brain" / "project.json").is_file() and (app / "package.json").is_file(), "seconds": secs,
                          "bytes": len(out), "tail": out.strip().splitlines()[-1][:160] if out.strip() else ""})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    base = Path(tempfile.mkdtemp(prefix="brain-lifecycle-"))
    au = Audit(base)
    try:
        au.setup()
        au.run()
    finally:
        if a.out:
            Path(a.out).write_text("\n".join(json.dumps(r) for r in au.rows) + "\n")
        shutil.rmtree(base, ignore_errors=True)
    bad = [r for r in au.rows if not r["ok"] or r["effect"] not in (None, True)]
    for r in au.rows:
        flag = "FAIL" if r in bad else "ok  "
        print(f"{flag} {r['step'][:48]:48} code={r['code']} {r['seconds']}s {r['bytes']}B  {r['tail'][:90]}")
    print(f"\n{len(au.rows) - len(bad)} of {len(au.rows)} steps as expected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
