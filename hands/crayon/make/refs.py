"""Reference photographs. inat(taxon, n) and commons(query, n): save small copies + a line in refs.json (author, licence, source). Looking only; nothing of them is in the picture."""
import urllib.request, urllib.parse, json, time, sys, os
UA={'User-Agent':'Mozilla/5.0 (compatible; reference sheet)'}
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(min(60,int(e.headers.get('retry-after') or 8)+1))
    raise SystemExit('throttled')
R=[]
def inat(q,n,tag):
    d=json.loads(get('https://api.inaturalist.org/v1/observations?quality_grade=research&photos=true&photo_license=cc-by,cc0,cc-by-sa&order_by=votes&per_page=%d&taxon_name=%s'%(n,urllib.parse.quote(q))))
    for i,o in enumerate(d['results']):
        p=o['photos'][0];u=p['url'].replace('square','medium');f='%s_%d.jpg'%(tag,i)
        open(f,'wb').write(get(u));R.append(dict(file=f,what=q,by=p['attribution'],licence=p['license_code'],source=o['uri']))
def commons(q,n,tag):
    d=json.loads(get('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=%d&gsrsearch=%s&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=640'%(n,urllib.parse.quote(q+' filetype:bitmap'))))
    for i,p in enumerate(d.get('query',{}).get('pages',{}).values()):
        ii=p['imageinfo'][0];m=ii['extmetadata'];f='%s_%d.jpg'%(tag,i)
        try: open(f,'wb').write(get(ii['thumburl']))
        except Exception as e: print(e);continue
        R.append(dict(file=f,what=q,by=m.get('Artist',{}).get('value','')[:200],licence=m.get('LicenseShortName',{}).get('value',''),source=ii['descriptionurl']));time.sleep(1.5)
for a in sys.argv[2:]:
    k,q,n,t=a.split('|')
    try: (inat if k=='i' else commons)(q,int(n),t)
    except BaseException as e: print(a,e)
json.dump(R,open(sys.argv[1],'w'),indent=1)
