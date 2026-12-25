"""set_any.py <run> <task> <name>=<folder of photographs> ...: two to four builds of one task under letters, three sheets each."""
import json,random,shutil,sys
from pathlib import Path
from PIL import Image
H=Path(__file__).parent; run,t=sys.argv[1:3]; src={a.split('=')[0]:H/'shots'/a.split('=')[1] for a in sys.argv[3:]}; K=Path('TRIALS/keys')
kf=K/f'looks-{run}.json'; key=json.loads(kf.read_text()) if kf.exists() else {}
def row(paths,name,h=844):
    ims=[Image.open(p).convert('RGB') for p in paths if p.exists()]
    if not ims: return
    ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]; s=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),(120,120,120)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+12
    s.save(name,quality=88)
out=H/'judge'/run; out.mkdir(parents=True,exist_ok=True)
names=list(src); random.Random(run+t).shuffle(names); key[t]={}
for l,n in zip('ABCD',names):
    d=H/f'shots/{run}/{t}/{l}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(src[n],d); key[t][l]=n
    row([d/f'phone-{i}.png' for i in (1,2,3)],out/f'{t}-{l}-1.jpg'); row([d/'page1-1.png',d/'page1-2.png',d/'page2-1.png'],out/f'{t}-{l}-2.jpg'); row([d/'dark-1.png',d/'desk-1.png'],out/f'{t}-{l}-3.jpg')
kf.write_text(json.dumps(key)); print(run,t,{l:len(list((H/f'shots/{run}/{t}/{l}').glob('*.png'))) for l in key[t]},len(list(out.glob(f'{t}-*.jpg'))))
