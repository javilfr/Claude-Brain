# exam only: everybody draws at medium effort, and a second stranger looks at the whole
from pathlib import Path
W = Path('WORK/wt-studio')
def put(f, a, b):
    p = W / f; t = p.read_text(); assert t.count(a) == 1, (f, t.count(a), a[:70]); p.write_text(t.replace(a, b)); print(f, len(t), '->', len(t) - len(a) + len(b))
put('.claude/agents/illustrator.md', 'effort: high', 'effort: medium')
put('.claude/skills/brain-create/SKILL.md', "Its ten points go back whole, within five minutes, to the illustrator, who is woken, not started anew, in one message with all the rest: the points,",
    "Its ten points go back whole, within five minutes, to the illustrator, who is woken, not started anew, turns the whole round after them and ends its turn a third time with `whole.png`. A second fresh `eye` looks at it the same way, and what it says goes back in one message with all the rest: the points,")
put('.claude/agents/illustrator.md', "Your turn ends early twice, with the three small ones and with the first whole picture, and each time you are woken within minutes with what a stranger said; after that with the finished picture and all that belongs to it.",
    "Your turn ends early three times, with the three small ones, with the first whole picture and with the whole picture after a stranger's ten points, and each time you are woken within minutes with what a stranger said; after that with the finished picture and all that belongs to it.")
