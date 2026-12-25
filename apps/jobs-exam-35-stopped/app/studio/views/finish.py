import json,os,glob; from PIL import Image
D='/tmp/nora/views/'; F=json.load(open(D+'make/facts.json')); F=F if isinstance(F,dict) else {j['id']:j for j in F}
from places2 import ORDER
ph=[]
for a in ('ph','ph2','ph3','ph4','../photos','../photos2'):
    for p in glob.glob(D+a+'/photos.json'): ph.append(json.load(open(p)))
C=dict(looked_at=ph,note='photographs were looked at only, nothing of them is in a picture; places without a photograph here are drawn from knowledge')
for i in ORDER:
    w=F[i]['where']; json.dump(dict(place=w.get('place'),fact=w.get('place_line'),source=w.get('place_source')),open(D+f'job/{i}/credits.json','w'),ensure_ascii=False,indent=1)
C['places']={i:F[i]['where'].get('place_source') for i in ORDER}; C['coast']='(c) OpenStreetMap contributors, OpenMapTiles, OpenFreeMap; heights: Terrain Tiles (Mapzen/AWS: SRTM, GMTED2010, ETOPO1 and others)'
json.dump(C,open(D+'credits.json','w'),ensure_ascii=False,indent=1); json.dump(dict(coast=C['coast']),open(D+'where/credits.json','w'),ensure_ascii=False)
for f,w,n in(('phone',240,9),('desk',480,5),('phone-night',240,9)):
    L=[Image.open(D+f'job/{i}/{f}.png').convert('RGB') for i in ORDER if os.path.exists(D+f'job/{i}/{f}.png')]; L=[a.resize((w,round(a.height*w/a.width)),3) for a in L]; h=max(a.height for a in L); S=Image.new('RGB',(n*(w+8)-8,-(-len(L)//n)*(h+8)-8),'#8a8a8a'); [S.paste(a,(i%n*(w+8),i//n*(h+8))) for i,a in enumerate(L)]; S.save(D+('sheet.jpg' if f=='phone' else f'sheet-{f}.jpg'),quality=86)
[os.remove(p) for p in glob.glob(D+'*/*-look.png')+glob.glob(D+'job/*/*-look.png')]
