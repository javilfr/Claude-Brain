import sys
from PIL import Image
out,w,*fs=sys.argv[1:]; w=int(w); a=[Image.open('/tmp/nora/see3/'+f+'.png').convert('RGB') for f in fs]; a=[x.resize((w,round(x.height*w/x.width)),Image.LANCZOS) for x in a]
if a[0].width>a[0].height: W=Image.new('RGB',(w,sum(x.height+6 for x in a))); y=0
else: W=Image.new('RGB',(len(a)*(w+8),max(x.height for x in a))); y=None
for i,x in enumerate(a):
    if y is None: W.paste(x,(i*(w+8),0))
    else: W.paste(x,(0,y)); y+=x.height+6
W.save(out,quality=88)
