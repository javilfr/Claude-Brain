"""take.py name=sheet:number ... : fetch the chosen photographs into ph/ and write credits.json"""
import sys,json,subprocess,os
C=json.load(open('credits.json')) if os.path.exists('credits.json') else {}
for a in sys.argv[1:]:
    k,v=a.split('=');s,n=v.split(':');x=json.load(open(f'sheets/{s}.json'))[int(n)]
    r=subprocess.run(['curl','-gsSLf','-m','40','-A','Mozilla/5.0 (compatible; reference sheet)','-o',f'ph/{k}.jpg',x['url']])
    from PIL import Image
    try: im=Image.open(f'ph/{k}.jpg'); print(k,r.returncode,im.size); 
    except Exception as e: print(k,e); continue
    if max(im.size)>2000: im.convert('RGB').resize((int(im.width*2000/max(im.size)),int(im.height*2000/max(im.size)))).save(f'ph/{k}.jpg',quality=93)
    C[k]={q:x[q] for q in('title','page','author','licence')}
json.dump(C,open('credits.json','w'),indent=1,ensure_ascii=False)
