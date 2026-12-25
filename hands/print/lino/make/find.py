"""Free photographs on a contact sheet. find.py name source query...   source: commons | openverse | inat
Writes sheets/<name>.jpg (numbered) and sheets/<name>.json (page, author, licence, full url)."""
import sys, json, subprocess, urllib.parse, io, re, time, os
from PIL import Image, ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA='Mozilla/5.0 (compatible; reference sheet)'
def get(u,t=40):
    for k in range(5):
        r=subprocess.run(['curl','-gsSL','-m',str(t),'-A',UA,'-w','\n%{http_code} %header{retry-after}',u],capture_output=True).stdout
        i=r.rfind(b'\n'); c=r[i+1:].decode().split()
        if c and c[0]=='429': time.sleep(min(60,int(c[1]) if len(c)>1 and c[1].isdigit() else 6)); continue
        return r[:i]
    return b''
def search(src,q,n=20):
    e=urllib.parse.quote(q); out=[]
    if src=='commons':
        j=json.loads(get(f'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit={n}&gsrsearch={e}%20filetype:bitmap&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=330') or '{}')
        for p in sorted(j.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
            i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip()
            out.append(dict(title=p['title'],thumb=i['thumburl'],full=i['url'],w=i['width'],h=i['height'],page=i['descriptionurl'],author=g('Artist'),licence=g('LicenseShortName')))
    elif src=='openverse':
        j=json.loads(get(f'https://api.openverse.org/v1/images/?q={e}&page_size={n}&license=by,by-sa,cc0,pdm') or '{}')
        for p in j.get('results',[]): out.append(dict(title=p['title'],thumb=p['thumbnail'],full=p['url'],w=p['width'],h=p['height'],page=p['foreign_landing_url'],author=p['creator'],licence=p['license']+' '+str(p['license_version'])))
    elif src=='wiki':
        t=get(f'https://commons.wikimedia.org/w/index.php?search={e}%20filetype:bitmap&ns6=1&limit={n}').decode('utf8','ignore')
        for m in re.finditer(r'<a href="(/wiki/File:[^"]+)"[^>]*><img[^>]*src="([^"]+)"',t):
            th=m[2]; th=('https:'+th if th.startswith('//') else th).split('?')[0]; out.append(dict(title=urllib.parse.unquote(m[1][6:]),thumb=th,full=th.replace('/250px-','/1920px-'),w=9999,h=0,page='https://commons.wikimedia.org'+m[1],author='?',licence='?'))
        out=out[:n]
    else:
        j=json.loads(get(f'https://api.inaturalist.org/v1/observations?taxon_name={e}&photo_license=cc-by,cc0,cc-by-sa&order_by=votes&per_page={n}&quality_grade=research') or '{}')
        for o in j.get('results',[]):
            p=o['photos'][0]; out.append(dict(title=o['taxon']['name'],thumb=p['url'].replace('square','small'),full=p['url'].replace('square','original'),w=0,h=0,page=o['uri'],author=p['attribution'],licence=p['license_code']))
    return out
if __name__=='__main__':
    name,src,q=sys.argv[1],sys.argv[2],' '.join(sys.argv[3:]); L=search(src,q)
    S=Image.new('RGB',(5*300,4*230),'white'); d=ImageDraw.Draw(S)
    for i,o in enumerate(L):
        try: im=Image.open(io.BytesIO(get(o['thumb'],20))).convert('RGB')
        except Exception as x: continue
        im.thumbnail((296,226)); x,y=i%5*300,i//5*230; S.paste(im,(x,y)); d.rectangle((x,y,x+92,y+13),fill='black'); d.text((x+2,y+1),f"{i} {o['w']}x{o['h']}",fill='white')
    S.save(f'{R}/sheets/{name}.jpg'); json.dump(L,open(f'{R}/sheets/{name}.json','w'),indent=1); print(name,len(L))
