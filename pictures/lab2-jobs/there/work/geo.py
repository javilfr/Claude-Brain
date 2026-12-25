import sys,json,subprocess,io,urllib.parse,time,os
from PIL import Image,ImageDraw
UA='Mozilla/5.0 (compatible; reference sheet)'
g=lambda u:subprocess.run(['curl','-gsSL','-m','30','-A',UA,u],capture_output=True).stdout
key=sys.argv[1];cells=[];cr={};os.makedirs('work/ref/'+key,exist_ok=True)
import re
for qi,q in enumerate(sys.argv[2:]):
    j=json.loads(g('https://www.geograph.org.uk/syndicator.php?q='+urllib.parse.quote_plus(q)+'&format=JSON&perpage=8'))
    for k,it in enumerate(j.get('items',[])[:8]):
        p=g(it['link']).decode('utf8','ignore')
        m=re.search(r'https://s\d\.geograph\.org\.uk/(?:geophotos|photos)/[^"\']+?_[0-9a-f]{8}\.jpg',p)
        if not m:continue
        try:im=Image.open(io.BytesIO(g(m[0]))).convert('RGB')
        except Exception:continue
        n=f'{qi}{k}';im.save(f'work/ref/{key}/{n}.jpg',quality=92)
        cr[n]=dict(title=it['title'],by=it.get('author'),licence='CC BY-SA 2.0',page=it['link'],picture=m[0])
        im.thumbnail((300,240));cells.append((n,im));time.sleep(.3)
json.dump(cr,open(f'work/ref/{key}/credits.json','w'),indent=1)
H=(len(cells)+3)//4;sh=Image.new('RGB',(1240,H*256),'white');d=ImageDraw.Draw(sh)
for i,(n,im) in enumerate(cells):
    sh.paste(im,(i%4*310,i//4*256+14));d.text((i%4*310,i//4*256+1),n+' '+cr[n]['title'][:44],fill='black')
sh.save(f'work/ref/{key}.jpg',quality=85);print(len(cells))
