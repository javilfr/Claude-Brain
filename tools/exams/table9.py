"""table9.py <run> [-f] [-a]: the same for any run (judged-<run>*.json): marks of all readers per task and maker, faults of the newest with -f. Reads judged-'+RUN+'*.json (results of judge6.js)."""
import json,glob,sys,collections,statistics as st
RUN=sys.argv[1]
L='WORK/looks/'; K='TRIALS/keys/'
M=['overall','looks_generated','detail','calm','true_to_the_thing','own_character','made_for_each_device']
got=collections.defaultdict(lambda: collections.defaultdict(list)); faults=collections.defaultdict(list); order=collections.defaultdict(list); lines=collections.defaultdict(list)
for f in sorted(glob.glob(L+'judged-'+RUN+'*.json')):
    run=json.load(open(f)); d=run.get('result',run) if isinstance(run,dict) else run
    for x in d:
        k=json.load(open(K+f"looks-{RUN}-r{x['reader']}.json"))[x['t']]
        for b in x['r']['builds']:
            who=k[b['label'].strip()[-1]]; got[x['t']][who].append([b[m] for m in M]); faults[x['t'],who]+=b['faults']+['UNFINISHED: '+u for u in b['reads_unfinished']]; lines[x['t'],who].append(b['one_line'])
        order[x['t']].append([k[l.strip()[-1]] for l in x['r']['ranking']])
W=['newest','today','without']; allm={w:[] for w in W}
print('%-8s'%'',*['%-22s'%w for w in W])
for t,g in got.items():
    print('%-8s'%t,*['%-22s'%(('%.2f'%st.mean(r[0] for r in g[w])+'  '+'/'.join('%.1f'%r[0] for r in g[w])) if g[w] else '-') for w in W],' '.join('>'.join(o[0] for o in r) for r in order[t]))
    for w in W:
        if g[w]: allm[w].append([st.mean(r[i] for r in g[w]) for i in range(len(M))])
for i,m in enumerate(M): print('%-22s'%m,*['%-8s'%('%.2f'%st.mean(a[i] for a in allm[w]) if allm[w] else '-') for w in W])
if '-f' in sys.argv:
    for t in got:
        for w in (['newest'] if '-a' not in sys.argv else W):
            print('\n==',t,w); [print('  1:',x) for x in lines[t,w]]; [print('   ',x[:260]) for x in faults[t,w]]
