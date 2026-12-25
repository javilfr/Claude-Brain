from PIL import Image
T='WORK/lab2/cards/hand/work/tex/'
c=Image.new('RGB',(1500,1330),(12,91,76)); x=0
def put(n,x,y,h): 
    i=Image.open(T+n+'.png').convert('RGBA'); i=i.resize((int(i.width*h/i.height),h),Image.LANCZOS); c.paste(i,(x,y),i); return x+i.width+8
for n in ('10s','6h','Kd','back'): x=put(n,x,0,520)
x=0
for n in ('HIT','STAND','DOUBLE','SPLIT','SURRENDER'): x=put('move_'+n,x,530,380)
x=0
for n in ('sign','days','cover'): x=put(n,x,920,400)
for n in ('chip_red','chip_blue'): x=put(n,x,920,190)
c.save(T+'../c.png')
