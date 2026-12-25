"""savewf.py <task output file> <judged-….json>: keeps a workflow's result as the file tally4.py reads."""
import json,sys
t=open(sys.argv[1]).read()
try: d=json.loads(t)
except Exception: d=json.loads(t[t.find('{"'):])
d=d.get('result',d) if isinstance(d,dict) else d
if isinstance(d,str): d=json.loads(d)
json.dump(d,open(sys.argv[2],'w')); print({k:len(v) for k,v in d.items()})
