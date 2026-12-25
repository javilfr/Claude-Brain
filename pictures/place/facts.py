"""towns.json: what the app has to know of each town's picture; credits.json"""
import json,os
from towns import TOWNS
V='/tmp/nora/views'; R={}
for n,T in TOWNS.items():
    f=f'{V}/town/{n}/facts.json'
    if not os.path.exists(f): print('missing',n); continue
    q=json.load(open(f)); R[n]=dict(title=T['title'],ground=T['foot'],foot=q['phone']['foot'],foot_night=q['phone-night']['foot'],contrast_ink=min(q['phone']['contrast'],q['desk']['contrast']),contrast_cream=min(q['phone-night']['contrast'],q['desk-night']['contrast']),kb={k:v['kb'] for k,v in q.items()},credit='© OpenStreetMap contributors')
    b=[k for k in ('contrast_ink','contrast_cream') if R[n][k]<(7 if 'ink' in k else 5)]; b and print('too weak',n,b)
json.dump(R,open(V+'/town/towns.json','w'),indent=1,ensure_ascii=False); print(len(R),'towns')
json.dump([dict(what='Ground plans of all towns, coasts, rivers',source='OpenStreetMap by OpenFreeMap vector tiles (OpenMapTiles schema), https://openfreemap.org',author='OpenStreetMap contributors',licence='ODbL 1.0',show='© OpenStreetMap contributors, OpenMapTiles, OpenFreeMap'),
 dict(what='Heights: the mountains in "all", the slopes in Bergen, Edinburgh, Vejle, Trondheim, Oslo, Gothenburg',source='Terrain Tiles on AWS, https://registry.opendata.aws/terrain-tiles/',author='Mapzen and others (SRTM, GMTED2010, ETOPO1, Kartverket, EU-DEM among them)',licence='open, attribution',show='Terrain Tiles (Mapzen/AWS)'),
 dict(what='Places of the landmarks (landmarks.json)',source='Nominatim, https://nominatim.openstreetmap.org',author='OpenStreetMap contributors',licence='ODbL 1.0'),
 dict(what='Lettering of A',source='Josefin Sans, Google Fonts',author='Santiago Orozco',licence='SIL OFL 1.1'),dict(what='Photographs',source='none used or redrawn in these views')],open(V+'/credits.json','w'),indent=1,ensure_ascii=False)
