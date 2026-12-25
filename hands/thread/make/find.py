"""find.py: sheets of free photographs from Wikimedia Commons. python3 find.py key "search words" [key words ...]
Gives sheets/<key>.jpg (numbered) and sheets/<key>.json (title, url, author, licence)."""
import sys,json,time,subprocess,urllib.parse,io,re,os
from PIL import Image,ImageDraw
UA='Mozilla/5.0 (compatible; reference sheet)'
def get(url,t=25,tries=5):
    for k in range(tries):
        r=subprocess.run(['curl','-gsSL','-m',str(t),'-A',UA,'-w','\n%{http_code} %header{retry-after}',url],capture_output=True)
        b,_,tail=r.stdout.rpartition(b'\n'); p=tail.decode().split()
        if p and p[0]=='200': return b
        time.sleep(min(float(p[1]) if len(p)>1 and p[1].isdigit() else 4,60)+.5)
    return None
def search(key,q,n=12):
    u='https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=%d&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=500&gsrsearch=%s'%(n,urllib.parse.quote(q+' filetype:bitmap'))
    b=get(u)
    if not b: print(key,'no answer');return
    pg=sorted(json.loads(b).get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',0))
    out=[];ims=[]
    for p in pg:
        i=p['imageinfo'][0];m=i.get('extmetadata',{});t=get(i['thumburl'])
        if not t: continue
        try: im=Image.open(io.BytesIO(t)).convert('RGB')
        except Exception: continue
        im.thumbnail((400,300)); ims.append(im)
        out.append(dict(n=len(out),title=p['title'],w=i['width'],h=i['height'],url=i['url'],thumb=i['thumburl'],page=i['descriptionurl'],author=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','?')).strip()[:80],licence=m.get('LicenseShortName',{}).get('value','?')))
        time.sleep(.3)
    W=4;S=Image.new('RGB',(W*404,((len(ims)+W-1)//W)*304+1),'white');d=ImageDraw.Draw(S)
    for k,im in enumerate(ims):
        x,y=k%W*404,k//W*304;S.paste(im,(x,y));d.rectangle((x,y,x+30,y+16),fill='black');d.text((x+4,y+2),str(k),fill='white')
    S.save(f'sheets/{key}.jpg');json.dump(out,open(f'sheets/{key}.json','w'),indent=0);print(key,len(out),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    for k in range(0,len(a),2): search(a[k],a[k+1])
