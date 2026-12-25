import json,sys
d=json.load(open('WORK/foren/apply/method.json'))
o=[]
for k,v in d.items():
    o.append(f'##### {k} ({len(v)})')
    for e in v:
        if isinstance(e,dict): o.append('\n'.join(f'{a}: {b}' for a,b in e.items())+'\n--')
        else: o.append(str(e)+'\n--')
s='\n'.join(o)
a,b=map(int,sys.argv[1:]);print(len(s));print(s[a:b])
