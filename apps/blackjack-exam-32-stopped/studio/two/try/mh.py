import json,numpy as np
D='/tmp/cards/two/ref/mh/mpfb2/src/mpfb/data/'
V=[];F=[];FT=[];VT=[];g=None;G={}
for l in open(D+'3dobjs/base.obj'):
    s=l.split()
    if not s: continue
    if s[0]=='v': V.append([float(q) for q in s[1:4]])
    elif s[0]=='vt': VT.append([float(q) for q in s[1:3]])
    elif s[0]=='g': g=s[1]
    elif s[0]=='f': G.setdefault(g,[]).append(len(F)); F.append([q.split('/')for q in s[1:]])
print(len(V),len(VT),len(F),list(G)[:6]); V=np.array(V); print(V.min(0),V.max(0))
w=json.load(open(D+'rigs/standard/weights.default.json')); print(w.keys()); W=w['weights']; print([ (k,len(v)) for k,v in W.items() if '.R' in k and any(q in k for q in('finger','wrist','metac','lowerarm'))])
r=json.load(open(D+'rigs/standard/rig.default.json')); r=r.get('bones',r); print(json.dumps({k:r[k] for k in ('wrist.R','finger2-1.R')},indent=0)[:1500])
