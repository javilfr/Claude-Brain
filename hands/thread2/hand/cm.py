"""cm.py key "words": sheet from Commons, one request at a time"""
import sys,json,subprocess,io,urllib.parse,time,re
from PIL import Image,ImageDraw
def get(u):
    for k in range(4):
        r=subprocess.run(['curl','-gsSL','-m','25','-A','Mozilla/5.0 (compatible; reference sheet)','-w','\n%{http_code}',u],capture_output=True).stdout; b,c=r.rsplit(b'\n',1)
        if c==b'200': return b
        time.sleep(6)
    return b''
key,q=sys.argv[1:3]; d=json.loads(get('https://commons.wikimedia.org/w/api.php?action=query&format=json&formatversion=2&generator=search&gsrnamespace=6&gsrlimit=15&gsrsearch='+urllib.parse.quote(q+' filetype:bitmap')+'&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=500')); o=[]
for p in sorted(d.get('query',{}).get('pages',[]),key=lambda p:p['index']):
    i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value',''))[:80]
    o.append(dict(title=p['title'],page=i['descriptionurl'],author=g('Artist'),licence=g('LicenseShortName'),url=re.sub(r'/500px','/1920px',i['thumburl']),mid=i['thumburl']))
S=Image.new('RGB',(5*404,3*304),'white');dr=ImageDraw.Draw(S)
for k,x in enumerate(o):
    try: a=Image.open(io.BytesIO(get(x['mid']))).convert('RGB');a.thumbnail((400,300))
    except Exception: continue
    X,Y=k%5*404,k//5*304;S.paste(a,(X,Y));dr.text((X+4,Y+2),str(k),fill='red');time.sleep(.3)
S.save(f'sheets/{key}.jpg');json.dump(o,open(f'sheets/{key}.json','w'),indent=0);print(key,len(o))
