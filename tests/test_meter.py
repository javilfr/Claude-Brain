"""The meter of the agent `maker` (.claude/hooks/meter.py): what it has written, told to it at every 20,000 characters and every ten minutes."""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METER = ROOT / ".claude/hooks/meter.py"


class Meter(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)
        self.env = {**os.environ, "TMPDIR": t.name}

    def call(self, n=0, who="a-1", text=None):
        text = text if text is not None else json.dumps({"agent_id": who, "tool_name": "Bash", "tool_input": {"command": "x" * n}})
        r = subprocess.run([sys.executable, METER], input=text, capture_output=True, text=True, env=self.env)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"] if r.stdout else ""

    def test_it_speaks_when_another_twenty_thousand_are_full_and_not_between(self):
        said = [self.call(n) for n in (9000, 9000, 9000, 9000, 9000, 60000)]
        self.assertEqual([bool(s) for s in said], [False, False, True, False, True, True])
        self.assertIn("Meter: 27,000 characters written, 0 minutes gone.", said[2])
        self.assertIn("Meter: 105,000 characters written", said[5])
        self.assertEqual(self.call(9000, who="b"), "", "every maker has a meter of its own")

    def test_it_speaks_after_ten_minutes(self):
        self.call(10)
        f = self.dir / "claude-brain-meter" / "a1"
        began, written, said = json.loads(f.read_text())
        f.write_text(json.dumps([began - 11 * 60, written, said]))
        self.assertIn("11 minutes gone", self.call(10))
        self.assertEqual(self.call(10), "")

    def test_calls_that_end_at_the_same_moment_are_all_counted(self):
        text = json.dumps({"agent_id": "c", "tool_input": {"command": "x" * 1000}})
        runs = [subprocess.Popen([sys.executable, METER], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, env=self.env) for _ in range(8)]
        for r in runs:
            r.stdin.write(text)
            r.stdin.close()
        self.assertEqual({r.wait() for r in runs}, {0})
        self.assertGreaterEqual(json.loads((self.dir / "claude-brain-meter/c").read_text())[1], 8000)

    def test_a_chat_itself_and_broken_input_are_left_alone(self):
        for text in ("", "{", "[]", json.dumps({"tool_input": {"command": "x" * 90000}}), json.dumps({"agent_id": "../../x", "tool_input": None})):
            self.assertEqual(self.call(text=text), "")
        self.assertEqual({p.name for p in (self.dir / "claude-brain-meter").iterdir()}, {"x"})

    def test_the_maker_wears_it_and_both_say_the_same_limits(self):
        agent, skill = (ROOT / ".claude/agents/maker.md").read_text(), (ROOT / ".claude/skills/brain-create/SKILL.md").read_text()
        command = re.search(r"command: '(.+)'$", agent, re.M).group(1)
        brain = self.dir / "work" / "Claude-Brain"
        (brain / "bin").mkdir(parents=True)
        (brain / "bin/brain").write_text("")
        (brain / ".claude/hooks").mkdir(parents=True)
        (brain / ".claude/hooks/meter.py").write_text(METER.read_text())
        for at in (brain, brain.parent):  # the brain alone, and beside a project
            r = subprocess.run(["bash", "-c", command], input=json.dumps({"agent_id": at.name, "tool_input": {"c": "x" * 21000}}), capture_output=True, text=True, env={**self.env, "CLAUDE_PROJECT_DIR": str(at)})
            self.assertIn("Meter: 21,000", r.stdout, r.stderr)
        for limit in ("80,000", "half an hour"):
            self.assertIn(limit, skill)
        said = METER.read_text()
        self.assertIn("80,000 for the first version", said)
        self.assertIn("50,000 for all repairs", skill)
        self.assertIn("130,000 and 30 minutes", said)


if __name__ == "__main__":
    unittest.main()
