"""The final table over six apps: every reader's marks by maker, with letters resolved."""
import json,collections,statistics as st,math
L='WORK/looks/'; K='TRIALS/keys/'
F=['overall','looks_generated','detail','calm','true_to_the_thing','own_character','made_for_each_device']; A=('pens','lights','kitchen','plants','birds','shop')
rows=[]; key=json.load(open(K+'looks-final.json'))
for i in (1,2,3,4):
    d=json.load(open(L+f'judged-final-{i}.json')); d=d.get('result',d)
    for t,rs in d.items():
        if t in('birds','shop'): continue
        for n,r in enumerate(rs):
            if r: rows.append((t,n,{key[t][b['label'].strip()[-1]]:b for b in r['builds']},[key[t][x.strip()[-1]] for x in r['ranking']]))
for x in json.load(open(L+'judged-final2.json')):
    k=json.load(open(K+f"looks-final2-r{x['reader']}.json"))[x['t']]; r=x['r']; rows.append((x['t'],x['reader'],{k[b['label'].strip()[-1]]:b for b in r['builds']},[k[y.strip()[-1]] for y in r['ranking']]))
W=('newest','today','without')
for t in A:
    rs=[r for r in rows if r[0]==t]; print(t,len(rs),{w:round(st.mean(r[2][w]['overall'] for r in rs),2) for w in W},'first:',dict(collections.Counter(r[3][0] for r in rs)))
for f in F: print(f'{f:22}',{w:round(st.mean(st.mean(r[2][w][f] for r in rows if r[0]==t) for t in A),2) for w in W})
print('readers',len(rows),'first',dict(collections.Counter(r[3][0] for r in rows)),'last',dict(collections.Counter(r[3][-1] for r in rows)))
for w in W[1:]:
    D=[st.mean(r[2]['newest']['overall']-r[2][w]['overall'] for r in rows if r[0]==t) for t in A]; m=st.mean(D); s=st.stdev(D); print('newest minus',w,[round(d,2) for d in D],'mean',round(m,2),'t',round(m/(s/math.sqrt(6)),2),'95% +-',round(2.571*s/math.sqrt(6),2))
