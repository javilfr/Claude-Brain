from pathlib import Path
R = Path('WORK/wt-studio')
f = R / 'CLAUDE.md'
t = f.read_text(encoding='utf-8')
def e(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)
# ---- what goes in
e('| advise | 0 (1 sources) | A decision with risks or money at stake | Key point first, risks. |',
  '| advise | 0 (1 sources) | A decision with risks or money at stake | Key point first, risks, what would change the advice; facts with source and date, or said to be unchecked; the professional when one is due. Danger: first line 112 (Spain, EU) or 911 (US); crisis line 024 or 988. |')
e('His language and voice; nothing that sounds written by AI. |', 'His language and voice; nothing that sounds written by AI. Before sending: `method/dod/writing-or-translation.md`. |')
e('| Done means observed running. |', '| Done means observed running; a new scheduled job: `method/dod/automation.md`. |')
e('With the brain attached you are the project\'s main chat: you plan, decide, judge the look, merge and release. A part one hand makes in an hour, or a finished one that should look better, goes to one of the brain\'s agents; a longer one to an auxiliary chat (`brain-chats`), each with its own folders and branch; the rest you do. Auxiliary chats never merge or push to `main`.',
  'With the brain attached you are the project\'s main chat: you plan, decide, merge and release. A part worth an hour or more goes to an auxiliary chat (`brain-chats`) with its own folders and branch; they never merge or push to `main`. A smaller one he will look at you lead here, its pictures made by the brain\'s illustrators; the rest you do.')
# ---- what paid for it: things said twice
e(' Create and edit the request\'s files in the project (the other repository), never here, unless it is about the brain.', ' The request\'s files go into the project (the other repository), never here, unless it is about the brain.')
e('Take mode and size from the request (size 0 answer, 1 task, 2 one-chat deliverable, 3 many chats). A first word can force one ("Quick:").', 'Mode and size come from the request (0 answer, 1 task, 2 one chat, 3 many chats). A first word can force one ("Quick:").')
f.write_text(t, encoding='utf-8')
print(len(t.encode()))
