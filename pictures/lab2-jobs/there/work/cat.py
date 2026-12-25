import sys,subprocess,re,io,os,time,json,html,urllib.parse
from PIL import Image,ImageDraw
UA='Mozilla/5.0 (compatible; reference sheet)'
def get(u,n=8):
    for k in range(n):
        r=subprocess.run(['curl','-gsSL','-m','40','-A',UA,'-w','\n%{http_code} %header{retry-after}',u],capture_output=True).stdout
        i=r.rfind(b'\n');c=(r[i+1:].decode()+' ').split(' ')
        if c[0]=='200':return r[:i]
        if c[0]=='404':return None
        time.sleep(min(70,float(c[1] or 6)+1))
key,cat=sys.argv[1:3];lim=int(sys.argv[3]) if len(sys.argv)>3 else 16
os.makedirs('work/ref/'+key,exist_ok=True)
p=get('https://commons.wikimedia.org/wiki/Category:'+cat)
if not p:print(key,'none');sys.exit()
p=p.decode();th=[]
for m in re.finditer(r'(?:https:)?//(?:upload|thumb)\.wikimedia\.org/wikipedia/commons/thumb/([^"/]+/[^"/]+/([^"/]+))/\d+px-[^" ?]+',p):
    if m[1] not in [t[0] for t in th] and re.search(r'\.(jpe?g|png)$',m[2],re.I):th.append((m[1],m[2]))
step=max(1,len(th)//lim);th=th[::step][:lim]
cells=[];cr={}
for i,(a,b) in enumerate(th):
    im=get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/500px-{b}',4)
    if not im:continue
    try:im=Image.open(io.BytesIO(im)).convert('RGB')
    except Exception:continue
    n=f'{i:02d}';im.save(f'work/ref/{key}/{n}.jpg',quality=93);cr[n]=dict(file=urllib.parse.unquote(b),picture='https://upload.wikimedia.org/wikipedia/commons/'+a,page='https://commons.wikimedia.org/wiki/File:'+b)
    im.thumbnail((300,240));cells.append((n,im));time.sleep(.2)
json.dump(cr,open(f'work/ref/{key}/credits.json','w'),indent=1,ensure_ascii=False)
H=max(1,(len(cells)+3)//4);sh=Image.new('RGB',(1240,H*256),'white');d=ImageDraw.Draw(sh)
for i,(n,im) in enumerate(cells):
    sh.paste(im,(i%4*310,i//4*256+14));d.text((i%4*310,i//4*256+1),n+' '+cr[n]['file'][:44],fill='black')
sh.save(f'work/ref/{key}.jpg',quality=85);print(key,len(cells),'of',len(th))
