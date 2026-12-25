"""savej.py <task output file> <name>: keeps a reading as judged-<name>.json (the list only)"""
import json,sys
x=json.load(open(sys.argv[1])); r=x['result'] if isinstance(x,dict) and 'result' in x else x
if isinstance(r,str): r=json.loads(r)
json.dump(r,open(f'judged-{sys.argv[2]}.json','w')); print(len(r),'readings kept')
