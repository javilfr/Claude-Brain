import json
S='WORK'
R='TRIALS/looks/exam-34-jobs-studio-1-1798149787/chat.stream.jsonl'
for l in open(R, errors='replace'):
    try: j=json.loads(l)
    except Exception: continue
    if (j.get('timestamp') or '')[11:19]!='22:29:11' or j.get('type')!='assistant': continue
    for x in j['message']['content']:
        if x.get('type')=='tool_use' and x['name']=='SendMessage': m=x['input']['message']
m=m.replace('/tmp/nora/first',S+'/lab5/a/first')
m=m.replace('It is chosen and stands above two of the six already. These are the stranger\'s ten points, whole; then finish it.','It is chosen and stands above two of the six already. These are a stranger\'s ten points, whole; then finish it.')
m=m.replace('Hand back make/all.sh for the full sizes. The disk has only 3 GB left: keep no more than the last good state of large files.\nA colleague draws the other views from your make/ since a few minutes; keep the names of your functions.','Hand back make/all.sh for the full sizes, you do not run it. The disk has only 1.4 GB left: keep no more than the last good state of large files.\nWhoever called you draws the other views from the same make/ since a few minutes; keep the names of the functions.')
assert 'one tongue of foam' in m and 'do not run it' in m
head=f'''Read {S}/wt-lean3/.claude/agents/illustrator.md first: you are that illustrator, and you finish a first picture.

A colleague has brought it to `whole.png`, everything at its place and the fine work still to come, and has gone. You see it for the first time, and that is why it is yours now: whoever has made a picture no longer sees what is crude in it. The idea, the place, the hand and the light stay; every single thing in it you may draw anew, after its photograph. Open `whole.png` (its early-morning version: `whole-night.png`), its program in `make/`, the photographs, `level.jpg` and the brief at once; `hands.jpg` and three small ones are not asked for. Then what the end of `picture.md` says from the ten points on.

LOOK: {S}/wt-lean3/kits/look
The brief: {S}/lab5/a/brief.md
The colleague's folder, yours from now on: {S}/lab5/a/first (whole.png, whole-night.png, make/beach.py, make/first.py: `python3 first.py 2 <out.png> [night]`)
Photographs so far: {S}/lab5/a/photos; put new ones beside them. For anything temporary use {S}/lab5/a/tmp, not /tmp.

'''
open(S+'/lab5/a/order.md','w').write(head+m); print(len(head),len(m)); print((head+m)[-900:])
