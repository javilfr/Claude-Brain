import sys; from PIL import Image
im=Image.open(sys.argv[1]); k=im.width/390; x,y,w,h=map(float,sys.argv[3].split(',')); z=float(sys.argv[4]) if len(sys.argv)>4 else 1
c=im.crop((int(x*k),int(y*k),int((x+w)*k),int((y+h)*k)))
if z!=1: c=c.resize((int(c.width*z),int(c.height*z)),3)
c.save(sys.argv[2])
