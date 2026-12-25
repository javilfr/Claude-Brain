import sys
from PIL import Image
d,o,w,*n=sys.argv[1:];w=int(w)
ims=[Image.open(f'{d}/{x}.png').convert('RGB') for x in n];ims=[m.resize((w,int(w*m.height/m.width)),Image.LANCZOS) for m in ims]
s=Image.new('RGB',(len(ims)*(w+10),max(m.height for m in ims)))
for i,m in enumerate(ims): s.paste(m,(i*(w+10),0))
s.save(o,quality=88)
