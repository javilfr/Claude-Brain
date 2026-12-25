"""set_exam.py <run> <exam run> <task,...>: photographs of every build of a run with all arms in it, under letters; then the three sheets."""
import json, random, re, shutil, subprocess, sys
from pathlib import Path
H=Path(__file__).parent; run,exam,T=sys.argv[1],sys.argv[2],sys.argv[3].split(','); B=Path('TRIALS/looks'); K=Path(f'TRIALS/keys/looks-{run}.json')
OPEN={'birds':'Kingfisher,Hoopoe','shop':'','pens':'Pelikan,Parker','lights':'Hercules,Hatteras'}
key=json.loads(K.read_text()) if K.exists() else {}
for t in T:
    arms={}
    for d in sorted(B.glob(f'{exam}-{t}-*/main')):
        m=re.match(rf'{exam}-{t}-(.+)-(\d+)-\d+$',d.parent.name); arms[f'{m[1]}#{m[2]}']=d
    names=list(arms); random.Random(run+t).shuffle(names); key[t]={}
    for l,n in zip('ABCDEFG',names):
        o=H/f'shots/{run}/{t}/{l}'; shutil.rmtree(o,ignore_errors=True)
        p=subprocess.run(['node',str(H/('photo_kitchen.js' if t=='kitchen' else 'photo.js')),str(arms[n]),str(o),OPEN.get(t,'')],capture_output=True,text=True,timeout=300); key[t][l]=n; print(t,l,p.stdout[-300:].strip())
K.write_text(json.dumps(key))
from PIL import Image
out=H/'judge'/run; out.mkdir(parents=True,exist_ok=True)
def row(paths,name,h=844):
    ims=[Image.open(p).convert('RGB') for p in paths if p.exists()]
    if not ims: return
    ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]; s=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),(120,120,120)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+12
    s.save(out/name,quality=88)
for t in T:
    for x in key[t]:
        d=H/'shots'/run/t/x
        row([d/f'phone-{n}.png' for n in (1,2,3)],f'{t}-{x}-1.jpg')
        row([d/'phone-4.png'] if t=='shop' else [d/'page1-1.png',d/'page1-2.png',d/'page2-1.png'],f'{t}-{x}-2.jpg')
        row([d/'dark-1.png',d/'desk-1.png'],f'{t}-{x}-3.jpg')
print(sorted(p.name for p in out.glob('*')))
