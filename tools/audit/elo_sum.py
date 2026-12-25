"""elo_sum.py <name> <output file>: Bradley-Terry strength of each opening, for the whole, detail, creativity, execution"""
import json,sys,math,re,collections,statistics as st
name,f=sys.argv[1],sys.argv[2]
K=json.load(open(f'TRIALS/keys/elo-{name}.json'))
t=open(f).read(); j=json.loads(t); R=j if isinstance(j,list) else j.get('result',j)
if isinstance(R,str): R=json.loads(R)
def bt(part):
    W=collections.defaultdict(float); G=collections.defaultdict(lambda: collections.defaultdict(float)); names=set()
    for x in R:
        k=K[x['file']]; a,b=k['A'],k['B']; names|={a,b}; w=x['r'][part]; 
        s=.5 if w['which']=='equal' else (1.0 if w['which']=='A' else 0.0)
        W[a]+=s; W[b]+=1-s; G[a][b]+=1; G[b][a]+=1
    p={n:1.0 for n in names}
    for it in range(800):
        q={}
        for n in names:
            d=sum(g/(p[n]+p[m]) for m,g in G[n].items())+1.0/(p[n]+1.0)   # half a win and a loss against an average one
            q[n]=(W[n]+.5)/d
        g=math.exp(sum(math.log(v) for v in q.values())/len(q)); p={n:v/g for n,v in q.items()}
    return {n:math.log(v) for n,v in p.items()},W,G
P={part:bt(part)[0] for part in ('whole','detail','creativity','execution')}
_,W,G=bt('whole')
json.dump(P,open(f'elo-{name}-scores.json','w'))
print('all openings, strongest first: whole | detail creativity execution | wins of games')
for n in sorted(P['whole'],key=lambda n:-P['whole'][n]): print(f"{P['whole'][n]:+.2f}  {P['detail'][n]:+.2f} {P['creativity'][n]:+.2f} {P['execution'][n]:+.2f}  {W[n]:.1f}/{sum(G[n].values()):.0f}  {n}")
arm=lambda n: 'tuesday' if n.endswith('newest') else 'last week' if n.endswith('today') else 'alone' if n.endswith('without') else 'cheap way'
print('\nby way of working:')
for a in ('tuesday','cheap way','last week','alone'):
    v=[P['whole'][n] for n in P['whole'] if arm(n)==a]; print(f"{a:10s} n={len(v)} mean {st.mean(v):+.2f} sd {st.pstdev(v):.2f} worst {min(v):+.2f} best {max(v):+.2f}")
