import subprocess,time,re,json,urllib.parse
UA='Mozilla/5.0 (compatible; reference sheet)'
def get(u,o=None,n=40):
    for i in range(n):
        r=subprocess.run(['curl','-gsSL','-m','40','-A',UA,'-w','\n%{http_code}',u],capture_output=True).stdout;i=r.rfind(b'\n')
        if r[i+1:]==b'200':return r[:i]
        if r[i+1:]==b'404':return None
        time.sleep(7)
res={}
for key,q in (('tram','BSAG GT8N-1'),('bryg','Bryggen Bergen'),('rain','Regengarten Straße'),('lint','Ribe Station tog'),('peg','Absteckpflock')):
    r=get('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=6&gsrsearch='+urllib.parse.quote(q)+'&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=960')
    if not r: print(key,'none',flush=True);continue
    k=0
    for p in sorted(json.loads(r).get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
        ii=p['imageinfo'][0]
        if not re.search(r'\.jpe?g$',ii['url'].split('?')[0],re.I) or k>=(3 if key!='peg' else 2):continue
        b=get(ii['thumburl'],n=12)
        if b:
            open(f'work/full/{key}{k}.jpg','wb').write(b);m=ii['extmetadata'];res[f'{key}{k}']=dict(title=p['title'],by=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')),licence=m.get('LicenseShortName',{}).get('value',''),page=ii['descriptionurl']);k+=1
        print(key,k,flush=True);json.dump(res,open('work/full/res.json','w'),indent=1,ensure_ascii=False)
