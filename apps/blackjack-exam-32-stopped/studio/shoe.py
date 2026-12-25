from PIL import Image
w=Image.new('RGB',(1500,620),(40,80,150));x=0
for f,b in (('phone/cuts.4',(660,0,1170,620)),('phone/cuts.8',(660,0,1170,620)),('desk/cuts.4',(2190,0,2690,620))):
    c=Image.open(f'/tmp/cards/one/blank/{f}.png').convert('RGBA').crop(b);w.paste(c,(x,0),c);x+=505
w.save('/tmp/cards/s.jpg')
