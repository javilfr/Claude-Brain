from PIL import Image,ImageDraw
import glob
F=sorted(glob.glob('img/town/*/phone.webp'));o=Image.new('RGB',(10*196,3*290),'black');d=ImageDraw.Draw(o)
for i,f in enumerate(F):
    try: im=Image.open(f).convert('RGB')
    except Exception as e: print(f,e);continue
    im=im.crop((0,0,im.width,int(im.width*1.42))).resize((192,273));x,y=i%10*196,i//10*290;o.paste(im,(x,y));d.text((x+4,y+274),f.split('/')[2],fill='white')
o.save('/tmp/nora/see/towns.jpg',quality=88)
o=Image.new('RGB',(1640,900),'black');X=0
for f in ['berg','amst']:
    im=Image.open(f'/tmp/nora/see/{f}.png').convert('RGB').resize((410,int(844*410/390)));o.paste(im,(X,0));X+=414
k=Image.open('/tmp/nora/see/kiel.png').convert('RGB');k=k.resize((400,int(k.height*400/k.width)));o.paste(k.crop((0,600,400,1500)),(X,0));o.paste(k.crop((0,1500,400,2400)),(X+404,0));o.save('/tmp/nora/see/jobs.jpg',quality=88)
