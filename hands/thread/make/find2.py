"""find2.py geo|inat key "words" [n] [page]: numbered sheet of free photographs from Geograph (CC BY-SA) or iNaturalist (CC0, CC BY)."""
import sys,json,subprocess,io,urllib.parse,re,time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
UA='Mozilla/5.0 (compatible; reference sheet)'
def get(u):
    for k in range(3):
        r=subprocess.run(['curl','-gsSLf','-m','25','-A',UA,u],capture_output=True)
        if r.returncode==0: return r.stdout
        time.sleep(2)
src,key,q=sys.argv[1:4];n=int(sys.argv[4]) if len(sys.argv)>4 else 15;pg=sys.argv[5] if len(sys.argv)>5 else '1'
o=[]
if src=='geo':
    d=json.loads(get('https://www.geograph.org.uk/syndicator.php?format=JSON&perpage=%d&page=%s&q=%s'%(n,pg,urllib.parse.quote_plus(q))))
    for i in d['items']: o.append(dict(title=i['title'],page=i['link'],author=i['author'],licence='CC BY-SA 2.0',url=re.sub(r'_\d+x\d+(\.jpg)',r'\1',i['thumb'])))
    big=lambda x:x['url']
else:
    d=json.loads(get('https://api.inaturalist.org/v1/observations?per_page=%d&page=%s&photo_license=cc0,cc-by&order_by=votes&%s'%(n,pg,q)))
    for i in d['results']:
        p=i['photos'][0];o.append(dict(title=i['taxon']['name'],page='https://www.inaturalist.org/observations/%d'%i['id'],author=p['attribution'],licence=p['license_code'],url=p['url'].replace('square','original'),mid=p['url'].replace('square','medium')))
def im(x):
    try:
        a=Image.open(io.BytesIO(get(x.get('mid',x['url'])))).convert('RGB');x['size']=a.size;a.thumbnail((400,300));return a
    except Exception as e: return Image.new('RGB',(40,40))
with ThreadPoolExecutor(3) as ex: ims=list(ex.map(im,o[:n]))
W=5;S=Image.new('RGB',(W*404,max(1,(len(ims)+W-1)//W)*304),'white');d=ImageDraw.Draw(S)
for k,a in enumerate(ims):
    x,y=k%W*404,k//W*304;S.paste(a,(x,y));d.rectangle((x,y,x+30,y+16),fill='black');d.text((x+4,y+2),str(k),fill='white')
S.save(f'sheets/{key}.jpg');json.dump(o,open(f'sheets/{key}.json','w'),indent=0);print(key,len(o))
