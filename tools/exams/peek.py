"""peek.py <chat stream> <out prefix> [n]: the last n pictures a chat looked at"""
import base64,json,sys
from pathlib import Path
f,o=sys.argv[1:3]; n=int(sys.argv[3]) if len(sys.argv)>3 else 1; got=[]
for l in open(f):
    if '"image"' not in l: continue
    try: e=json.loads(l)
    except Exception: continue
    for c in (e.get('message') or {}).get('content') or []:
        if isinstance(c,dict) and c.get('type')=='tool_result':
            for x in c.get('content') if isinstance(c.get('content'),list) else []:
                if x.get('type')=='image': got.append(x['source']['data'])
print(len(got),'pictures')
for i,d in enumerate(got[-n:]): Path(f'{o}-{i}.png').write_bytes(base64.b64decode(d))
