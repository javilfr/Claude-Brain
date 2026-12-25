"""tally3.py <run> <output>: marks of the whole apps by maker"""
import json,statistics as st,sys
run,f=sys.argv[1:3]; raw=open(f).read()
try: d=json.loads(raw)
except Exception: d=None
if isinstance(d,dict) and 'result' in d: d=d['result']
if d is None or isinstance(d,str):
    i=min(x for x in (raw.find('{"pens"'),raw.find('{"lights"'),raw.find('{"kitchen"')) if x>=0); d,_=json.JSONDecoder().raw_decode(raw[i:])
key=json.load(open(f'TRIALS/keys/looks-{run}.json')); K=['looks_generated','detail','calm','true_to_the_thing','own_character','made_for_each_device','overall']; T={}
for t,rs in d.items():
    for r in rs:
        if not r: continue
        print(t,'RANK',[key[t][x.strip()[-1]] for x in r['ranking']],'|',r['why'][:420])
        for b in r['builds']:
            a=key[t][b['label'].strip()[-1]]
            for k in K: T.setdefault((t,a),{}).setdefault(k,[]).append(b[k]); 
            T[(t,a)].setdefault('faults',[]).extend(b['faults'])
print(f"\n{'':20}"+' '.join(f'{k[:10]:>10}' for k in K))
for (t,a),m in sorted(T.items()): print(f'{t+" "+a:20}'+' '.join(f'{st.mean(m[k]):10.2f}' for k in K))
print()
for a in dict.fromkeys(k[1] for k in T): print(f'{"all "+a:20}'+' '.join(f'{st.mean(v for (t,x),m in T.items() if x==a for v in m[k]):10.2f}' for k in K))
if '--faults' in sys.argv:
    for (t,a),m in T.items():
        if a=='newest': print('\n==',t,a); [print(' -',x) for x in m['faults']]
