import subprocess,shutil,json,os
from pathlib import Path
H=Path('WORK/looks'); R=Path('TRIALS/looks')
# the small kitchen tool, the same four moments the older two were taken in
v={"phone-1":{},"more-1":{"do":[{"click":"#people button >> nth=0"},{"wait":500}]},"more-2":{"do":[{"click":"[data-food=\"more\"]"},{"wait":700}]},
   "more-3":{"do":[{"click":"[data-unit=\"tbsp\"]"},{"wait":600}]},"more-4":{"do":[{"click":"[data-food=\"butter\"]"},{"wait":300},{"click":"[data-key=\"C\"]"},{"click":"[data-key=\"¾\"]"},{"wait":700}]},
   "dark-1":{"dark":True},"desk-1":{"wide":True}}
(H/'shots3/kitchen.json').write_text(json.dumps(v))
r=subprocess.run(['node',str(H.parent/'wt-studio/kits/look/see.js'),str(R/'small-1-kitchen-small-1-1798081565/main'),str(H/'shots3/kitchen.json'),'--out',str(H/'shots3/kitchen-small')],capture_output=True,text=True)
print(r.stdout[-900:],r.stderr[-600:])
d=H/'shots2/s1-kitchen-small'; d.mkdir(exist_ok=True)
for f in (H/'shots3/kitchen-small').glob('*-[0-9].png'): shutil.copyfile(f,d/f.name)
for w in ('small','without','maker','plain'):
    d=H/f'shots2/s1-words-{w}'; d.mkdir(exist_ok=True)
    for a,b in (('open','phone-1'),('mid','more-1'),('lost','more-2'),('dark','dark-1'),('desk','desk-1')): shutil.copyfile(H/f'shots3/words-{w}/{a}.png',d/f'{b}.png')
for w,t in (('small','t-320'),('without','t-335')):
    s=H/f'shots2/small-1-steak-{w}'; d=H/f'shots2/s1-steak-{w}'; d.mkdir(exist_ok=True)
    for a in ('phone-1','more-1','dark-1','desk-1','desk-2'): shutil.copyfile(s/f'{a}.png',d/f'{a}.png')
    shutil.copyfile(s/'more-2.png',d/'more-2.png'); shutil.copyfile(s/f'{t}.png',d/'more-3.png'); shutil.copyfile(s/'later.png',d/'more-4.png')
print({p.name:sorted(x.name for x in p.iterdir()) for p in sorted((H/'shots2').glob('s1-*'))})
