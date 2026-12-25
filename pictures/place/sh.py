import sys
from PIL import Image
*fs,out=sys.argv[1:]; H=1690; I=[Image.open(f).convert('RGB') for f in fs]; I=[i.resize((round(i.width*H/i.height),H),1) for i in I]
s=Image.new('RGB',(sum(i.width+12 for i in I),H)); x=0
for i in I: s.paste(i,(x,0)); x+=i.width+12
s.save(out,quality=88)
