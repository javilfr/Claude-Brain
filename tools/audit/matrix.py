"""matrix.py: practices x builds out of the workflow's journal -> matrix.json; then for each practice how often done by which kind of build, and how it goes with the marks inside one app"""
import json, sys, collections, re, statistics as st
S='WORK/foren/'; W='CLAUDE_FILES'
T={l.split(' ',1)[0]:l.split(' ',1)[1].strip() for l in open(S+'practices.txt') if l.strip()}
lab={}; X={}
for l in open(W):
    r=json.loads(l)
    if r['type']=='started': lab[r['agentId']]=r['label']
    if r['type']=='result' and isinstance(r.get('result'),dict): X[lab[r['agentId']]]=r['result']
M=collections.defaultdict(dict); E=collections.defaultdict(dict)
for b,r in X.items():
    for row in r['rows']:
        p=[q.strip() for q in row.split('|',3)]
        if len(p)<3: continue
        M[p[0]][b]=p[1][:1].upper(); E[p[0]][b]=(p[2][:1].upper(), p[3] if len(p)>3 else '')
json.dump(dict(M=M,E=E,X=X,T=T),open(S+'matrix.json','w'))
miss={b:len(T)-sum(b in M[k] for k in T) for b in X}; print(len(M),'practices',len(X),'builds; rows missing:',{b:n for b,n in miss.items() if n})
# marks: whole-app overall from the blind readings of the first workflow (three readers each), centred inside the app
K=json.load(open('TRIALS/keys/blindall.json')); P=json.load(open(S+'pictures.json'))
arm={'tue':'exam-8-{}-newest','lean13':'exam-13-{}-lean','mk14':'exam-14-{}-maker','mk15':'exam-15-{}-maker','mk16':'exam-16-{}-maker','mk17':'exam-17-{}-maker','mk18':'exam-18-{}-maker','mk19':'exam-19-{}-maker','mk21':'exam-21-{}-maker','mk22':'exam-22-{}-maker'}
mark=collections.defaultdict(list)
for s,x in P.items():
    app=s.split('-')[0]
    for b in x['builds']:
        a=K[s].get(b['label'][:1])
        if a in arm: mark[arm[a].format(app)].append(b['overall'])
mark={k:st.mean(v) for k,v in mark.items()}
# the reading of all four makers in one, which has the builds without a brain and of last week
R=json.load(open('WORK/page8/reading.json')) if len(sys.argv)>1 else None
cen={}
for app in ('cards','jobs','photos','stones','closed'):
    v=[m for k,m in mark.items() if f'-{app}-' in k]
    if v:
        for k,m in mark.items():
            if f'-{app}-' in k: cen[k]=m-st.mean(v)
json.dump(dict(mark=mark,cen=cen),open(S+'marks.json','w'))
kind=lambda b: 'none' if 'without' in b else 'before' if 'today' in b else 'tue' if 'newest' in b else 'cheap'
val={'D':1,'P':.5,'N':0,'X':0}
rows=[]
for k in T:
    m=M[k]; by=collections.defaultdict(list)
    for b,c in m.items():
        if c in val: by[kind(b)].append(val[c])
    done=[b for b,c in m.items() if c=='D' and b in cen]; part=[b for b,c in m.items() if c=='P' and b in cen]; no=[b for b,c in m.items() if c in 'NX' and b in cen]
    good=st.mean(cen[b] for b in done) if done else None; bad=st.mean(cen[b] for b in no+part) if no+part else None
    rows.append((k,{q:(round(st.mean(v),2),len(v)) for q,v in by.items()},len(done),len(part),len(no),good,bad,sum(1 for b in m if E[k][b][0]=='S')))
json.dump(rows,open(S+'rows.json','w'))
if __name__=='__main__':
    print(sorted(((round(v,2),k) for k,v in mark.items())))
