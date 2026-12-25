#!/usr/bin/env python3
# find.py key "query" ... : contact sheet of Commons results with thumbs, one request after another
import sys,subprocess,json,urllib.parse,os,time,io
import numpy as np
from PIL import Image,ImageDraw
UA='Mozilla/5.0 (compatible; reference sheet)'
def get(u):
    for k in range(12):
        r=subprocess.run(['curl','-gsSL','-m','40','-A',UA,'-w','\n%{http_code} %header{retry-after}',u],capture_output=True).stdout
        i=r.rfind(b'\n');c=(r[i+1:].decode()+' ').split(' ')
        if c[0]=='200':return r[:i]
        time.sleep(min(90,float(c[1] or 6)+1))
    return None
key=sys.argv[1];os.makedirs('work/ref/'+key,exist_ok=True)
rows=[]
allm={}
for qi,q in enumerate(sys.argv[2:]):
    u='https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=10&gsrsearch='+urllib.parse.quote('filetype:bitmap '+q)+'&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=500'
    r=get(u)
    if not r:print('refused',q);continue
    ps=json.loads(r).get('query',{}).get('pages',{}).values()
    ps=sorted(ps,key=lambda p:p['index'])[:8]
    cells=[]
    for k,p in enumerate(ps):
        ii=p['imageinfo'][0];b=get(ii['thumburl'])
        if not b:continue
        try:im=Image.open(io.BytesIO(b)).convert('RGB')
        except Exception:continue
        n=f'{qi}{k}';im.save(f'work/ref/{key}/{n}.jpg',quality=92)
        m=ii['extmetadata']
        import re
        allm[n]=dict(title=p['title'],by=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')).strip(),licence=m.get('LicenseShortName',{}).get('value',''),page=ii['descriptionurl'],picture=ii['url'],w=ii['width'],h=ii['height'])
        im.thumbnail((300,240));cells.append((n,im));time.sleep(.3)
    rows.append((q,cells))
json.dump(allm,open(f'work/ref/{key}/credits.json','w'),indent=1,ensure_ascii=False)
W=1240;H=0;pl=[]
for q,c in rows:
    for a in range(0,len(c),4):
        pl.append((q,c[a:a+4]))
sh=Image.new('RGB',(W,len(pl)*256+4),'white');d=ImageDraw.Draw(sh)
for r,(q,c) in enumerate(pl):
    for x,(n,im) in enumerate(c):
        sh.paste(im,(x*310,r*256+14));d.text((x*310+2,r*256+1),n+' '+q[:40],fill='black')
sh.save(f'work/ref/{key}.jpg',quality=85);print(key,[(q,len(c)) for q,c in rows])
