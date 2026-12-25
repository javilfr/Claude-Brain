"""The tests of the kit and of the page on looks, brought to the studio way. Runs once, in wt-studio."""
import re
import sys
from pathlib import Path

R = Path('WORK/wt-studio')
f = R / 'tests/test_look.py'
t = f.read_text(encoding='utf-8')


def cut(start, end):
    """Everything from the line that begins with start up to the line that begins with end."""
    global t
    a = t.index(start)
    b = t.index(end, a)
    t = t[:a] + t[b:]


def e(old, new, n=1):
    global t
    if t.count(old) != n:
        print(t.count(old), old[:100])
        sys.exit(1)
    t = t.replace(old, new)


# ---- the lots are gone
cut('    def lot(self, *args):\n', '    def test_a_tool_called_without_words_explains_itself(self):')
cut('    def test_a_draw_says_first_what_is_taken_and_then_one_condition_of_each_kind(self):', '    def test_a_thing_without_a_photograph_is_named(self):')
e('        for tool in ("lot.js", "photos.js", "plates.js"):', '        for tool in ("photos.js", "plates.js"):')
e('        self.assertFalse((self.dir / "none").exists())\n\n\n    def test_a_plate', '        self.assertFalse((self.dir / "none").exists())\n\n    def test_a_plate')

# ---- before and after: pictures of any other tool, by their name
e('''        self.assertIn("a folder of its own", node(LOOK / "proof.js", before, "--beside", now, "--out", now).stderr)
''', '''        self.assertIn("a folder of its own", node(LOOK / "proof.js", before, "--beside", now, "--out", now).stderr)

    def test_pictures_of_another_tool_stand_beside_the_one_of_the_same_name(self):
        before, now, out = (self.dir / n for n in ("own-was", "own-is", "own-pairs"))
        for folder, colour, names in ((before, (150, 40, 40), ("harbour", "ford", "gone")), (now, (40, 120, 60), ("harbour", "ford", "new"))):
            folder.mkdir()
            for n in names:
                png(folder / f"{n}.png", *((144, 90) if n == "ford" else (39, 84)), colour)
        r = node(LOOK / "proof.js", before, "--beside", now, "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("the phone, each screen before and now: gone, harbour\\n", r.stdout)  # a name that only one folder has is no pair for another one
        self.assertIn("the computer, each screen before and now: ford\\n", r.stdout)
''')
e('self.assertIn("holds no picture this tool took"', 'self.assertIn("holds no picture that could stand beside another"')

# ---- the page
a = t.index('    def test_nothing_limits_how_much_is_drawn(self):')
b = t.index('\n\nif __name__ == "__main__":', a)
t = t[:a] + '''    def test_nothing_limits_how_much_is_drawn(self):
        # His word of 24 December: a price may fall only where nothing gets worse. From 0.13.8 to 0.13.12 a build had $4, 25 minutes, 16 rounds and so many thousand characters for each view,
        # and what a maker was allowed to write became the size of its drawing: 58 pebbles where there had been 254 (D-100).
        texts = {"brain-create": self.text, "illustrator": self.agent("illustrator"), "builder": self.agent("builder"), **{n: (LOOK / n).read_text(encoding="utf-8") for n in ("hour.md", "picture.md")},
                 "brain-chats": (self.root / ".claude/skills/brain-chats/SKILL.md").read_text(encoding="utf-8"),
                 "the common brief": (self.root / "contract/template/.brain/chats/README.md").read_text(encoding="utf-8")}
        limit = re.compile(r"thousand characters|[\\d,]+ characters (?:for|with|in all)|\\b\\d+ rounds\\b|\\$\\d+(?:\\.\\d+)?, \\d+ minutes|meter\\.js|What does not fit|passes \\$\\d+|repair once, stop", re.I)
        self.assertEqual({n: limit.findall(t) for n, t in texts.items() if limit.search(t)}, {})
        for n in ("brain-create", "the common brief"):
            self.assertRegex(texts[n], r"[Dd]etail, creativity and how well both are carried out (?:come first|decide)", n)
        self.assertIn("There is no allowance of money, minutes or length", texts["picture.md"])
        self.assertFalse((LOOK / "meter.js").exists())
        self.assertFalse((LOOK / "README.md").exists(), "a second page beside the skill: the two would drift apart")

    def test_what_made_the_best_pictures_and_builds_stands_in_the_page(self):
        # Each of these was held against finished screens (docs/DECISIONS.md, D-60 to D-101): the page may say it in other words, never leave it out.
        page, picture = self.text, (LOOK / "picture.md").read_text(encoding="utf-8")
        for what in ("**Three pictures of the first screen, by three people.**", "**The choice is not yours.**", "**The one who was chosen goes on:** wake it", "**You join it.**", "**Out, then the last hour.**",
                     "What the world has measured is fetched", '"two of the same side by side"', '"before and after a repair"'):
            self.assertIn(what, page)
        for what in ("then the largest surface", "Nothing is drawn out of your head", "**One hand makes all of it, letters too.**", "**Look as a stranger", "is composed anew", "between 50 and 690"):
            self.assertIn(what, picture)

    def test_only_the_chat_itself_starts_helpers(self):
        # Every cloud chat of his sets CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1: a helper has no tool to call another one, so none of them may be told to.
        for f in sorted((self.root / ".claude/agents").glob("*.md")):
            self.assertNotRegex(f.read_text(encoding="utf-8").split("\\n---\\n")[0], r"(?m)^tools:.*\\bAgent\\b", f.name)
        for n in ("illustrator", "builder"):
            self.assertNotIn("STRANGER", self.agent(n))
        self.assertRegex(self.agent("eye"), r"(?m)^tools: Read, Write$")  # its answer goes from file to file, not through the main chat

    def test_the_page_points_to_tools_that_exist(self):
        handed = {rel.removeprefix(".brain/look/") for rel in contract.LOOK_TOOLS}  # what a chat without the brain finds in its project
        texts = {"brain-create": self.text, **{n: (LOOK / n).read_text(encoding="utf-8") for n in ("hour.md", "picture.md")}, **{n: self.agent(n) for n in ("illustrator", "guest")}}
        named = {n: set(re.findall(r"\\bLOOK/([\\w./-]*\\w)", s)) for n, s in texts.items()}
        self.assertLessEqual({"proof.js", "see.js", "choose.js", "photos.js", "picture.md", "rivals.js", "scene.py", "scene.js", "use.js", "leaf.js", "hour.md"}, named["brain-create"])
        self.assertLessEqual({"photos.js", "cut.py", "plates.js", "map.py", "town.js", "scene.py"}, named["picture.md"])
        for n, tools in named.items():
            self.assertEqual([x for x in sorted(tools) if not (LOOK / x).exists() and x not in handed and x != "hands/"], [], n)
        self.assertLessEqual({"picture.md", "level.jpg", "hands.jpg", "scene.js", "scene.py", "map.py", *(f"hands/{h}.py" for h in ("world", "people", "thread", "crayon", "paint", "card", "lino"))}, handed)
''' + t[b:]
f.write_text(t, encoding='utf-8')
print('tests/test_look.py', len(t))

# ---- what an auxiliary chat finds in its clone
f = R / 'tests/test_chats.py'
t = f.read_text(encoding='utf-8')
e('".brain/look/lot.js",\n                     ".brain/look/taken.json"', '".brain/look/picture.md", ".brain/look/level.jpg", ".brain/look/hands/world.py",\n                     ".brain/look/taken.json"')
e('".claude/agents/guest.md", ".claude/agents/builder.md"):', '".claude/agents/guest.md", ".claude/agents/builder.md",\n                     ".claude/agents/illustrator.md", ".claude/agents/reviewer.md"):')
a = t.index('    def test_the_conditions_drawn_for_all_parts_travel_with_the_briefs(self):')
b = t.index('    def test_the_kit_keeps_what_the_project_wrote_and_is_added_once(self):')
t = t[:a] + '''    def test_a_picture_of_the_kit_travels_byte_by_byte(self):
        contract.ensure_kit(self.p)
        there = self.p / ".brain/look/level.jpg"
        ours = (contract.LOOK / "level.jpg").read_bytes()
        self.assertEqual(there.read_bytes(), ours)
        there.write_bytes(ours[:-9])
        self.assertEqual(contract.refresh_kit(self.p), [".brain/look/level.jpg"])
        self.assertEqual(there.read_bytes(), ours)
        self.assertEqual(contract.refresh_kit(self.p), [])

''' + t[b:]
f.write_text(t, encoding='utf-8')
print('tests/test_chats.py', len(t))
