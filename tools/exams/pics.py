"""pics.py <pattern>: how many tokens of the maker's context are pictures (28-px squares), and how many of its rounds only look"""
import json,glob,sys,base64,struct,io
from PIL import Image
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    tot={}; n={}; big=[]
    for l in open(d+'/chat.stream.jsonl'):
        try: x=json.loads(l)
        except Exception: continue
        if x.get('type')!='user': continue
        s='maker' if x.get('parent_tool_use_id') else 'main'
        m=x.get('message'); m=m if isinstance(m,dict) else {}
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')!='tool_result' or not isinstance(b.get('content'),list): continue
            for q in b['content']:
                if q.get('type')=='image':
                    try: im=Image.open(io.BytesIO(base64.b64decode(q['source']['data']))); w,h=im.size
                    except Exception: continue
                    t=-(-w//28)*-(-h//28); tot[s]=tot.get(s,0)+t; n[s]=n.get(s,0)+1; big.append((t,w,h))
    big.sort(reverse=True)
    print(d.split('/')[-1][5:32],{k:(n[k],f'{tot[k]/1000:.0f}k tokens') for k in tot},'largest',big[:3],'median',big[len(big)//2] if big else '')
