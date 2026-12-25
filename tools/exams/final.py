"""Pictures of whole apps with photo2.js for a run: final.py <build prefix>=<task>=<name> ... (at most three at once)"""
import glob, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
H='WORK/looks'
def one(a):
    pre,task,name=a.split('='); src=pre if pre.startswith('/') else sorted(glob.glob(f'TRIALS/looks/{pre}*/main'))[-1]
    r=subprocess.run(['node','photo2.js',src,f'shots2/{name}',task],cwd=H,capture_output=True,text=True,timeout=170,env={**os.environ,'NODE_PATH':subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()})
    return f'{name}: {(r.stdout or r.stderr)[-420:]}'
with ThreadPoolExecutor(2) as ex:
    for x in ex.map(one,sys.argv[1:]): print(x,flush=True)
