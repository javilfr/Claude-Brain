"""lists.py <prefix>...: every list a stranger gave in a build, with the minute, and what the maker said right after it."""
import json,sys,glob,re,datetime as dt
for pre in sys.argv[1:]:
    for f in sorted(glob.glob(f'TRIALS/looks/{pre}-*/chat.stream.jsonl'))[-1:]:
        print('=====',f.split('/')[-2]); t0=None; after=0
        for l in open(f):
            try: d=json.loads(l)
            except: continue
            ts=d.get('timestamp'); 
            if ts:
                t=dt.datetime.fromisoformat(ts.replace('Z','+00:00')); t0=t0 or t
            mi=(t-t0).total_seconds()/60 if ts and t0 else 0
            if d.get('type')=='user':
                cs=d['message'].get('content',[]); x=''
                if isinstance(cs,str): x=cs
                else:
                    for c in cs:
                        if isinstance(c,dict):
                            y=c.get('content') or c.get('text') or ''
                            x+=y if isinstance(y,str) else ' '.join(z.get('text','') for z in y if isinstance(z,dict))
                if 'overall' in x and 'worst first' in x and 'Base directory' not in x[:200]:
                    x=x[x.find('Marks'):]; print(f'--- list at minute {mi:.1f}'); print(re.sub(r'\n\s*\n','\n',x)[:5000]); after=6
            if d.get('type')=='assistant' and after:
                for c in d['message'].get('content',[]):
                    if c.get('type')=='text' and c['text'].strip(): print(f'   [{mi:.1f}] SAYS',c['text'][:900].replace('\n',' ')); after-=1
                    if c.get('type')=='tool_use' and after: print(f'   [{mi:.1f}]',c['name'],json.dumps(c['input'].get('description') or c['input'])[:200]); after-=1
