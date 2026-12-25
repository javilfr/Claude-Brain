"""row.py <out.jpg> <height> <folder below shots2> <name> ...: pictures of one build side by side"""
import sys,os
from PIL import Image
out,h,d=sys.argv[1],int(sys.argv[2]),'WORK/looks/shots2/'+sys.argv[3]+'/'
ims=[Image.open(d+n+'.png').convert('RGB') for n in sys.argv[4:] if os.path.exists(d+n+'.png')]; ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]
s=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),(120,120,120)); x=0
for i in ims: s.paste(i,(x,0)); x+=i.width+12
s.save(out,quality=86); print(out,s.size)
