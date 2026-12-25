"""take.py sheet:number=name ...   brings the photograph (at most 2560 wide on Commons) to ph/<name>.jpg and notes it in credits.json"""
import sys,json,io,os
from find import get,R
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
C=f'{R}/credits.json'; cr=json.load(open(C)) if os.path.exists(C) else {}
for a in sys.argv[1:]:
    s,n=a.split('='); s,i=s.split(':'); o=json.load(open(f'{R}/sheets/{s}.json'))[int(i)]
    u=o['full']
    if 'upload.wikimedia' in u and o['w']>1920: u=o['thumb'].replace('/330px-','/1920px-')
    b=get(u,90)
    try: im=Image.open(io.BytesIO(b)).convert('RGB')
    except Exception: print('failed',u,b[:200]); continue
    if max(im.size)>3000: im.thumbnail((3000,3000))
    im.save(f'{R}/ph/{n}.jpg',quality=94); cr[n]={k:o[k] for k in('title','page','author','licence')}; print(n,im.size,o['licence'])
json.dump(cr,open(C,'w'),indent=1)
