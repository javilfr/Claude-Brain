"""Three sheets per build for the judges: sheets.py <run> -> judge/<run>/<task>-<letter>-{1,2,3}.jpg"""
import sys
from pathlib import Path
from PIL import Image
H=Path(__file__).parent; run=sys.argv[1]; T=(sys.argv[2] if len(sys.argv)>2 else 'pens,lights,kitchen').split(','); out=H/'judge'/run; out.mkdir(parents=True,exist_ok=True)
def row(paths,name,h=844):
    ims=[Image.open(p).convert('RGB') for p in paths if p.exists()]
    if not ims: return
    ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]
    s=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),(120,120,120)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+12
    s.save(out/name,quality=88)
for t in T:
    for x in 'ABC':
        d=H/'shots'/run/t/x
        row([d/f'phone-{n}.png' for n in (1,2,3)],f'{t}-{x}-1.jpg')
        row([d/'page1-1.png',d/'page1-2.png',d/'page2-1.png'],f'{t}-{x}-2.jpg')
        row([d/'dark-1.png',d/'desk-1.png'],f'{t}-{x}-3.jpg')
row([H/'start-pens'/f for f in ('phone-1.png','page1-1.png','page1-2.png')],'pens-before.jpg')
print(sorted(p.name for p in out.glob('*')))
