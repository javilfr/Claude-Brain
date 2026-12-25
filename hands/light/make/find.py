"""find.py: free photographs from Flickr's public search page.  search(words, tag) -> fl/<tag>.json (list of url, title, owner, licence, page) and a numbered sheet fl/<tag>.jpg"""
import sys,re,json,subprocess,urllib.parse,concurrent.futures as cf,io
from PIL import Image,ImageDraw
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
def curl(u):return subprocess.run(['curl','-gsSL','-m','30','-A',UA,u],capture_output=True).stdout
LIC={4:'CC BY 2.0',5:'CC BY-SA 2.0',7:'no known restrictions',9:'CC0',10:'PDM',11:'CC BY 4.0',12:'CC BY-SA 4.0'}
def search(words,tag,n=24):
    h=curl('https://www.flickr.com/search/?'+urllib.parse.urlencode({'text':words,'license':'4,5,9,10,11,12','sort':'relevance'})).decode('utf8','ignore')
    out=[];seen=set()
    for seg in re.split(r'(?="username":")',h)[1:]:
        l=re.search(r'"license":"?(\d+)',seg);us=re.findall(r'"(\w{1,2})":\{"data":\{"displayUrl":"([^"]+)"',seg)
        if not us or not l:continue
        i=re.search(r'/(\d+)_',us[0][1].replace('\\','')).group(1)
        if i in seen:continue
        seen.add(i);g=lambda k:(re.search('"%s":"([^"]*)"'%k,seg) or [0,''])[1]
        U={k:'https:'+u.replace('\\','') for k,u in us}
        out.append(dict(id=i,u=U,lic=LIC.get(int(l[1]),l[1]),author=g('username'),title=g('title'),page='https://www.flickr.com/photos/%s/%s'%(g('ownerNsid'),i)))
    out=out[:n]
    json.dump(out,open(f'fl/{tag}.json','w'),indent=1)
    def th(o):
        u=o['u'].get('n') or o['u'].get('m')
        try:return Image.open(io.BytesIO(curl(u))).convert('RGB')
        except Exception:return Image.new('RGB',(50,50))
    with cf.ThreadPoolExecutor(6) as e:T=list(e.map(th,out))
    S=Image.new('RGB',(8*200,-(-len(out)//8)*200 or 10),'white');d=ImageDraw.Draw(S)
    for k,im in enumerate(T):
        im.thumbnail((196,196));S.paste(im,(k%8*200,k//8*200));d.text((k%8*200+4,k//8*200+4),str(k),fill='red')
    S.save(f'fl/{tag}.jpg');print(tag,len(out),{o['lic'] for o in out})
if __name__=='__main__':
    a=sys.argv[1:]
    for w,t in zip(a[::2],a[1::2]):search(w,t)
