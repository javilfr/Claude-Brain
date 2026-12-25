import sys; from PIL import Image
o,w,n,*f=sys.argv[1:]; w=int(w); n=int(n); I=[Image.open(x).convert('RGB') for x in f]; I=[i.resize((w,i.height*w//i.width)) for i in I]; h=max(i.height for i in I); r=-(-len(I)//n)
S=Image.new('RGB',(w*n,h*r)); [S.paste(i,(w*(k%n),h*(k//n))) for k,i in enumerate(I)]; S.save(o,quality=85)
