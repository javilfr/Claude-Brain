"""set2.py <run> <task> <name>=<folder of photo2 pictures below shots2> ...: up to four builds under letters, four sheets each."""
import json,random,shutil,sys
from pathlib import Path
from PIL import Image
H=Path(__file__).parent; run,t=sys.argv[1:3]; src={a.split('=')[0]:H/'shots2'/a.split('=')[1] for a in sys.argv[3:]}; K=Path('TRIALS/keys')
kf=K/f'looks-{run}.json'; key=json.loads(kf.read_text()) if kf.exists() else {}
def row(d,names,out,h=844):
    ims=[Image.open(d/f'{n}.png').convert('RGB') for n in names if (d/f'{n}.png').exists()]
    if not ims: return 0
    ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]; s=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),(120,120,120)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+12
    s.save(out,quality=88); return len(ims)
o=H/'judge'/run; o.mkdir(parents=True,exist_ok=True)
for f in o.glob(f'{t}-*.jpg'): f.unlink()
names=list(src); random.Random(run+t).shuffle(names); key[t]={}
for l,n in zip('ABCD',names):
    key[t][l]=n; d=src[n]
    c=[row(d,[f'phone-{i}' for i in range(1,5)],o/f'{t}-{l}-1.jpg'),row(d,[f'more-{i}' for i in range(1,5)]+['then-1','then-2'],o/f'{t}-{l}-2.jpg'),row(d,['page1-1','page1-2','page1-3','page2-1','page2-2'],o/f'{t}-{l}-3.jpg'),row(d,['dark-1','dark-2'],o/f'{t}-{l}-4.jpg'),row(d,['desk-1','desk-2'],o/f'{t}-{l}-5.jpg')]
    print(l,c)
kf.write_text(json.dumps(key)); print(run,t,'ok')
