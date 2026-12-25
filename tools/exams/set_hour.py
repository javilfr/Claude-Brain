"""set_hour.py <run> <hour name> <builds> [tasks]: a whole app after its last hour, the same app before it, and today's version (look-1 "new"), under new letters; then three sheets each."""
import json,random,shutil,sys
from pathlib import Path
from PIL import Image
H=Path(__file__).parent; run,hour,build=sys.argv[1:4]; T=(sys.argv[4] if len(sys.argv)>4 else 'pens,lights,kitchen').split(','); K=Path('TRIALS/keys')
old=json.loads((K/'looks-look-1.json').read_text()); kf=K/f'looks-{run}.json'; key=json.loads(kf.read_text()) if kf.exists() else {}
def row(paths,name,h=844):
    ims=[Image.open(p).convert('RGB') for p in paths if p.exists()]
    if not ims: return
    ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]; s=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),(120,120,120)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+12
    s.save(name,quality=88)
out=H/'judge'/run; out.mkdir(parents=True,exist_ok=True)
for t in T:
    src={'after':H/f'shots/{hour}-{t}','before':H/f'shots/{build}-{t}'}
    for k,a in old.items():
        if k.startswith(t+'-') and a.split('-')[3]=='new': src['today']=H/f'shots/look-1/{t}/{k[-1]}'
    names=list(src); random.Random(run+t).shuffle(names); key[t]={}
    for l,n in zip('ABC',names):
        d=H/f'shots/{run}/{t}/{l}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(src[n],d); key[t][l]=n
        row([d/f'phone-{i}.png' for i in (1,2,3)],out/f'{t}-{l}-1.jpg'); row([d/'page1-1.png',d/'page1-2.png',d/'page2-1.png'],out/f'{t}-{l}-2.jpg'); row([d/'dark-1.png',d/'desk-1.png'],out/f'{t}-{l}-3.jpg')
kf.write_text(json.dumps(key)); print({t:len(v) for t,v in key.items()},len(list(out.glob('*.jpg'))))
