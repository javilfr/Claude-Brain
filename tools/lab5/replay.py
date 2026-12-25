"""replay.py: puts the program of the beach's first whole picture (22:28) together again, call by call, without its many renders"""
import re, subprocess, glob, os
S = 'WORK'; A = S + '/lab5/a/first'
for f in ('05', '06', '07', '08', '10', '11'):
    t = open(glob.glob(f'{S}/lab5/replay/{f}-*.sh')[0]).read()
    t = t.replace('/tmp/nora/first', A).replace('TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/Claude-Brain', S + '/wt-lean3')
    t = re.sub(r'timeout 118 python3 first\.py', 'true', t)
    t = re.sub(r'(?m)^python3 -c "\n(?:.*\n)*?.*"\s*$', 'true', t) if f == '07' else t
    t = t.replace('python3 two.py', 'true').replace('python3 make/two.py', 'true')
    if f == '11': t = t.split('rm -f *1.py;')[0]
    if f == '07': t = t.replace(f'cp {A}/try.png {A}/state1.png && ', '')
    r = subprocess.run(['bash', '-c', t], capture_output=True, text=True); print(f, r.returncode, (r.stdout + r.stderr)[-300:].strip())
