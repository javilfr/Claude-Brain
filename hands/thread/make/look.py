import sys;from PIL import Image
a=Image.open(sys.argv[1]);b=[list(map(int,q.split(','))) for q in sys.argv[3:]];o=[a.crop((x,y,x+w,y+h)).resize((int(w*1.35),int(h*1.35)),1) for x,y,w,h in b]
S=Image.new('RGB',(sum(i.width for i in o)+8*len(o),max(i.height for i in o)));x=0
for i in o: S.paste(i,(x,0));x+=i.width+8
S.save(sys.argv[2])
