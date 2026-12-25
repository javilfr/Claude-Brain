"""cmsheet.py cat: numbered sheet of the thumbnails of a Commons listing cm/<cat>.json"""
import json,sys,subprocess,io,time
from PIL import Image,ImageDraw
P=sorted(json.load(open(f'cm/{sys.argv[1]}.json'))['query']['pages'].values(),key=lambda p:p['title'])[:48]
S=Image.new('RGB',(1600,-(-len(P)//8)*200),'white');d=ImageDraw.Draw(S)
for k,p in enumerate(P):
    i=p['imageinfo'][0];b=subprocess.run(['curl','-sSL','-m','20','-A','Mozilla/5.0 (compatible; reference sheet)',i['thumburl']],capture_output=True).stdout
    try:im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((196,196));S.paste(im,(k%8*200,k//8*200))
    except Exception:print('miss',k,len(b));time.sleep(2)
    d.text((k%8*200+4,k//8*200+4),str(k),fill='red');print(k,p['title'][:60],i['width'],i['height'],i['extmetadata'].get('LicenseShortName',{}).get('value'))
S.save(f'cm/{sys.argv[1]}.jpg')
