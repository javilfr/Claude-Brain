"""scale.py make <name> <comparisons per picture> <app>:<label>=<picture> ...    all pictures two by two, also of different apps; then Workflow({scriptPath: foren/scale-<name>.js})
scale.py sum <name> <task output>    strength of each (Bradley and Terry on 'whole' and on all four), wins, reasons -> foren/scale-<name>.json"""
import json, os, random, sys, math, collections
from PIL import Image
S='WORK/'; mode,name=sys.argv[1:3]
if mode=='make':
    k=int(sys.argv[3]); rnd=random.Random(name); REQ=json.load(open('BRAIN/evals/looks/requests.json'))['tasks']
    extra=S+'foren/more_requests.json'
    if os.path.exists(extra): REQ.update(json.load(open(extra)))
    I={}
    for a in sys.argv[4:]:
        l,p=a.split('=',1); app,lab=l.split(':',1); assert os.path.exists(p),p; assert app in REQ,app; I[lab]=(app,p)
    F=list(I); best=None
    for t in range(400):
        c={f:0 for f in F}; P=[]; seen=set()
        while min(c.values())<k:
            a=min(F,key=lambda f:(c[f],rnd.random())); cand=[f for f in F if f!=a and frozenset((a,f)) not in seen]
            if not cand: seen=set(); continue
            b=min(cand,key=lambda f:(c[f],rnd.random())); seen.add(frozenset((a,b))); P.append((a,b)); c[a]+=1; c[b]+=1
        if best is None or len(P)<len(best): best=P
    D=S+f'foren/pairs/{name}'; os.makedirs(D,exist_ok=True); jobs=[]; key={}; cache={}
    def pic(f):
        if f not in cache:
            i=Image.open(I[f][1]).convert('RGB'); cache[f]=i.resize((round(i.width*1500/i.height),1500),Image.LANCZOS)
        return cache[f]
    for n,(a,b) in enumerate(best):
        if rnd.random()<.5: a,b=b,a
        x,y=pic(a),pic(b); s=Image.new('RGB',(x.width+y.width+60,1540),(22,24,28)); s.paste(x,(20,20)); s.paste(y,(x.width+40,20)); f=f'{D}/{n:03d}.jpg'; s.save(f,quality=92)
        key[f'{n:03d}.jpg']=dict(A=a,B=b); jobs.append(dict(file=f,a=REQ[I[a][0]]['request'],b=REQ[I[b][0]]['request'],same=I[a][0]==I[b][0]))
    json.dump(key,open(f'TRIALS/keys/scale-{name}.json','w'))
    js=open(S+'foren/elo-one.js').read(); i=js.index('const JOBS = '); j=js.index('const side = ')
    js=js[:i]+'const JOBS = '+json.dumps(jobs,ensure_ascii=False)+';\n'+js[j:]
    open(S+f'foren/scale-{name}.js','w').write(js); print(len(F),'pictures',len(best),'pairs',S+f'foren/scale-{name}.js')
else:
    key=json.load(open(f'TRIALS/keys/scale-{name}.json')); o=json.load(open(sys.argv[3])); R=o if isinstance(o,list) else o['result']
    W=collections.defaultdict(float); G=[]; why=collections.defaultdict(list)
    for r in R:
        k=key[r['file']]; v=r['r']
        for part,wt in (('whole',1.),):
            x=v[part]; w={'A':1.,'B':0.,'equal':.5}[x['which']]; G.append((k['A'],k['B'],w,x['by']))
        why[k['A']].append(('+' if v['whole']['which']=='A' else '-')+f" {v['whole']['by']} vs {k['B']}: "+v['why']); why[k['B']].append(('+' if v['whole']['which']=='B' else '-')+f" {v['whole']['by']} vs {k['A']}: "+v['why'])
    N=sorted({x for g in G for x in g[:2]}); s={n:0. for n in N}
    for it in range(4000):
        d={n:-.12*s[n] for n in N}
        for a,b,w,by in G:
            p=1/(1+math.exp(s[b]-s[a])); d[a]+=w-p; d[b]-=w-p
        for n in N: s[n]+=.08*d[n]
    m=sum(s.values())/len(s); s={n:round(v-m,2) for n,v in s.items()}
    for n in sorted(N,key=lambda n:-s[n]):
        g=[(w if a==n else 1-w) for a,b,w,by in G if n in(a,b)]; print(f'{s[n]:+.2f}  {n:28s} {sum(g):.1f} of {len(g)}')
    json.dump(dict(strength=s,why=why),open(S+f'foren/scale-{name}.json','w'),ensure_ascii=False,indent=1)
