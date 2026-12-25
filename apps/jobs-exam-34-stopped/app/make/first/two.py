import sys
from PIL import Image
f=sys.argv[1]; n=sys.argv[2]; a,b=(Image.open(f'{f}/{n}{e}.png').convert('RGB') for e in ('','-night')); v=n=='desk'
if v: a,b=(q.resize((1440,900),1) for q in (a,b)); S=Image.new('RGB',(1440,1820),'white'); S.paste(a,(0,0)); S.paste(b,(0,920))
else: a,b=(q.resize((780,1688),1) for q in (a,b)); S=Image.new('RGB',(1580,1688),'white'); S.paste(a,(0,0)); S.paste(b,(800,0))
S.save(f'{f}/two.jpg',quality=92)
