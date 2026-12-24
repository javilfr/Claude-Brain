"""Helpers without a kind of their own (24 Dec 2026): the check that sends them
back once, in a main chat and in the chats that have only the project."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import re

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / ".claude/hooks/named_helpers.py"
_spec = importlib.util.spec_from_file_location("named_helpers", FILE)
named = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(named)

BARE = "export const meta = { name: 'look-up', description: 'x' }\nreturn await agent('read it', { label: 'a' })"
TYPED = BARE.replace("label: 'a'", "label: 'a', agentType: 'reader'")


class Scripts(unittest.TestCase):
    def test_which_calls_name_a_kind(self):
        for js, want in {
            "agent('read it')": (1, 1),
            "await agent(`read ${x.map(y=>`a${y}`)}`, {label:'a', schema:S})": (1, 1),
            "await agent(`read ${x}, please {`, {agentType:'reader', schema:S})": (1, 0),
            "agent('x',{agentType:'general-purpose'})": (1, 1),
            "agent('x',{agentType: kind})": (1, 0),
            "agent('x',{agentType, label})": (1, 0),
            "agent('say agentType', {label:'x'})": (1, 1),
            "const o={agentType:'reader'}; agent('x',o); agent('y',{...o,label:'k'})": (2, 0),
            "const o={label:'reader'}; agent('x',o)": (1, 1),
            "agent('x',{agentType:'builder'}); agent('y',{label:'k'})": (2, 1),
            "// agent('x')\n/* agent('y') */ agent('z',{agentType:'eye'})": (1, 0),
            "const a=s.replace(/[\"'(]/g,''); agent(a,{agentType:'eye'})": (1, 0),
            "const a=b/2; const c='x'; agent(c,{label:`${a/2}`})": (1, 1),
            "x.agent('y'); subagent('z')": (0, 0),
            "const read=(p,o)=>agent(p,{agentType:'reader',...o}); read('a',{label:'b'})": (1, 0),
            "agent('x', {": (0, 0),  # a bracket that never closes: nothing is said about it
            "agent('it\\'s (', {label:'a'})": (1, 1),
        }.items():
            self.assertEqual(named.helpers(js), want, js)


class Hook(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def ask(self, tool, given, file=FILE, **more):
        data = {"session_id": "s1", "transcript_path": str(self.base / "s1.jsonl"), "cwd": str(self.base), "tool_name": tool, "tool_input": given, **more}
        p = subprocess.run([sys.executable, str(file)], input=json.dumps(data), capture_output=True, text=True, timeout=30, env=dict(os.environ, TMPDIR=str(self.base)))
        self.assertEqual(p.stdout, "")
        return p.returncode, p.stderr

    def test_a_workflow_is_sent_back_once_and_its_script_lies_where_the_tool_starts_it_from(self):
        code, said = self.ask("Workflow", {"script": BARE})
        self.assertEqual(code, 2)
        self.assertIn("1 of the 1 agent() calls", said)
        kept = Path(re.search(r"The script lies in (\S+?):", said).group(1))
        # Only a file of the chat's own folder of scripts, or one it can read anyway, is started by its path (live, 24 December).
        self.assertEqual(kept.parent, self.base / "s1" / "workflows" / "scripts")
        self.assertTrue(kept.name.startswith("look-up-"))
        self.assertEqual(kept.read_text(), BARE)
        self.assertEqual(self.ask("Workflow", {"scriptPath": str(kept)}), (0, ""), "the same script again: it is meant")
        self.assertEqual(self.ask("Workflow", {"script": BARE}), (0, ""))
        self.assertEqual(self.ask("Workflow", {"script": BARE}, session_id="s2", transcript_path=str(self.base / "s2.jsonl"))[0], 2, "another chat has not heard it")

    def test_what_goes_through_at_once(self):
        for given in ({"script": TYPED}, {"name": "saved-one"}, {"script": BARE, "resumeFromRunId": "wf_1"}, {}, {"scriptPath": "nowhere.js"}, {"script": 7}):
            self.assertEqual(self.ask("Workflow", given), (0, ""), given)
        for kind in ("reader", "Explore", "a-project-s-own"):
            self.assertEqual(self.ask("Agent", {"subagent_type": kind, "prompt": "x"}), (0, ""), kind)
        self.assertEqual(self.ask("Bash", {"command": "ls"}), (0, ""))
        p = subprocess.run([sys.executable, str(FILE)], input="not json", capture_output=True, text=True, timeout=30)
        self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""))

    def test_a_script_by_its_path_is_read(self):
        (self.base / "w.js").write_text(BARE)
        code, said = self.ask("Workflow", {"scriptPath": "w.js"})
        self.assertEqual(code, 2)
        self.assertNotIn("lies in", said, "he knows where it lies")

    def test_a_single_helper_is_named_once_in_a_chat(self):
        code, said = self.ask("Agent", {"prompt": "look at everything", "subagent_type": "general-purpose"})
        self.assertEqual(code, 2)
        self.assertIn("reader (reads much at once", said)
        self.assertEqual(self.ask("Agent", {"prompt": "something else"}), (0, ""))

    def test_it_offers_only_what_is_there(self):
        # The chats that have only the project find four helpers in it; a folder without any has nothing to offer.
        there = self.base / "project"
        (there / ".brain/hooks").mkdir(parents=True)
        file = Path(shutil.copy(FILE, there / ".brain/hooks/named_helpers.py"))
        self.assertEqual(self.ask("Workflow", {"script": BARE}, file=file), (0, ""))
        (there / ".claude/agents").mkdir(parents=True)
        for a in ("builder", "eye", "guest", "reader", "sentry"):
            (there / f".claude/agents/{a}.md").write_text("x")
        code, said = self.ask("Workflow", {"script": BARE}, file=file)
        self.assertEqual(code, 2)
        for a in ("builder (", "eye (", "guest (", "reader ("):
            self.assertIn(a, said)
        for a in ("reviewer (", "illustrator", "researcher ("):
            self.assertNotIn(a, said)
        self.assertIn("you make it yourself", said)


class Registered(unittest.TestCase):
    def test_every_skill_that_starts_helpers_has_the_check_in_its_header(self):
        for skill in ("brain-project", "brain-create", "brain-chats", "brain-audit", "brain-research"):
            head = (ROOT / f".claude/skills/{skill}/SKILL.md").read_text(encoding="utf-8").split("\n---\n")[0]
            self.assertIn("matcher: Workflow|Agent|Task", head, skill)
            self.assertIn("/.claude/hooks/named_helpers.py", head, skill)

    def test_the_names_it_offers_are_helpers_of_the_brain_with_a_level_of_their_own(self):
        for kind in named.FOR:
            head = (ROOT / f".claude/agents/{kind}.md").read_text(encoding="utf-8").split("\n---\n")[0]
            self.assertRegex(head, r"(?m)^effort: (low|medium|high)$", kind)
            self.assertRegex(head, r"(?m)^tools: ", kind)  # without this line it would carry everything after all


if __name__ == "__main__":
    unittest.main()
