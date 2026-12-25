import subprocess,sys,glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0,'/tmp/nora/views/make')
from towns import TOWNS
def good(t):
    try:
        for f in ('desk','desk-night','foot-desk','foot-desk-night'): Image.open(f'/tmp/nora/views/town/{t}/{f}.webp').load()
        return True
    except Exception: return False
todo=[t for t in TOWNS if not good(t)];print(len(todo),todo,flush=True)
def run(t):
    r=subprocess.run(['python3','town.py',t,'desk'],cwd='/tmp/nora/views/make',capture_output=True,text=True)
    print(t,'ok' if good(t) else 'BAD '+r.stderr[-300:],flush=True)
with ThreadPoolExecutor(3) as p: list(p.map(run,todo))
print('DONE',flush=True)
