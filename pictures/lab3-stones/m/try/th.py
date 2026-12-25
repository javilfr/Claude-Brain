import json,glob,re,subprocess,sys,os,time
from PIL import Image,ImageDraw
d=json.load(open('q_Apgar+Lake+McDonald.json'))['query']['pages'].values()
o=Image.new('RGB',(1500,900));g=ImageDraw.Draw(o)
for i,p in enumerate(d):
    v=p['imageinfo'][0]; m=v['extmetadata']; f=f'ap{i}.jpg'
    print(i,p['title'],re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')).strip(),m.get('LicenseShortName',{}).get('value'))
    if not os.path.exists(f): subprocess.run(['curl','-s','-m','30','-A','reference-sheet/1.0','-o',f,v['thumburl']]); time.sleep(1.5)
    try: im=Image.open(f).convert('RGB'); im.thumbnail((298,298)); o.paste(im,(i%5*300,i//5*300)); g.text((i%5*300+4,i//5*300+4),str(i),fill='red')
    except Exception as e: print(e)
o.save('ap.jpg')
