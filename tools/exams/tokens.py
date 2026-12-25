"""tokens.py: which characters the written tokens go into (fit over all builds): words, digits, points between digits, signs, spaces"""
import json,glob,re
import numpy as np
X=[];Y=[];N=[]
for d in sorted(glob.glob('TRIALS/looks/exam-1[2345]-*'))+sorted(glob.glob('TRIALS/looks/exam-[89]-*')):
    last=None; txt=[]
    try: f=open(d+'/chat.stream.jsonl')
    except Exception: continue
    seen=set()
    for l in f:
        try: x=json.loads(l)
        except Exception: continue
        if x.get('type')=='result': last=x
        if x.get('type')!='assistant': continue
        m=x.get('message'); m=m if isinstance(m,dict) else {}
        for b in m.get('content') or []:
            if b.get('type')=='tool_use':
                if b['id'] in seen: continue
                seen.add(b['id']); txt.append('\n'.join(str(v) if not isinstance(v,(dict,list)) else json.dumps(v,ensure_ascii=False) for v in b['input'].values()))
            elif b.get('type')=='text': txt.append(b['text'])
    if not last: continue
    mu=[v for k,v in last['modelUsage'].items() if 'opus' in k][0]
    t='\n'.join(txt)
    vis=mu['outputTokens']-mu.get('thinkingTokens',0)
    words=len(re.findall(r'[A-Za-z]+',t)); letters=sum(c.isalpha() for c in t)
    runs=re.findall(r'\d+',t); digits=sum(map(len,runs)); numtok=sum((len(r)+2)//3 for r in runs)
    dec=len(re.findall(r'\d\.\d',t)); signs=sum((not c.isalnum()) and (not c.isspace()) for c in t); sp=sum(c.isspace() for c in t)
    X.append([letters,numtok,signs]); Y.append(vis); N.append((d.split('/')[-1][:30],len(t),digits,dec,signs,words))
X=np.array(X,float);Y=np.array(Y,float)
c,res,_,_=np.linalg.lstsq(X,Y,rcond=None)
print('tokens per letter, per number piece of up to 3 digits, per sign:',c.round(3)); P=X@c
print('error',(abs(P-Y)/Y).mean().round(3))
for n,x,y,p in zip(N,X,Y,P): print(f"{n[0]:30} {n[1]/1000:5.0f}k chars {y/1000:5.0f}k tokens ({n[1]/y:.2f} ch/tok) | letters {x[0]*c[0]/1000:4.0f}k numbers {x[1]*c[1]/1000:4.0f}k signs {x[2]*c[2]/1000:4.0f}k | decimals {n[3]}")
