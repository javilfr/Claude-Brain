import json,sys
f='CLAUDE_FILES'
res=[]
for l in open(f):
    try: r=json.loads(l)
    except: continue
    if r.get('result') is not None: res.append(r['result'])
json.dump(res, open('WORK/foren/all-results.json','w'))
pk=[r for r in res if isinstance(r,dict) and 'why_tuesday_richer' in r]
want=sys.argv[1:]
for p in pk:
    if not any(p['app'].startswith(w) for w in want): continue
    print('\n=====', p['app'][:60])
    for c in p['why_tuesday_richer']:
        print(f"- [{c['strength']}] {c['cause']}\n    evidence: {c['evidence'][:700]}\n    against: {c['against_it'][:400]}\n    sentence: {c['sentence_of_the_way'][:300]}")
    print('  BETTER NOW:', str(p['what_the_cheaper_way_does_better'])[:2500]); print('  SURPRISES:', str(p['surprises'])[:2500])
