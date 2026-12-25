import sys,time,os
sys.path.insert(0,'BRAIN')
os.environ['BRAIN_SESSION_ID']='trial-session'
from pathlib import Path
from engine import branches as b
R=Path('WORK/speed')
for name in sys.argv[1:]:
    p=R/name; b.run(p,'checkout','-q','-B','claude/new-chat-test','origin/main')
    t=time.time()
    print('==',name,b.current_branch(p),b.sha_of(p,'HEAD')[:8],'shallow',b.out(p,'rev-parse','--is-shallow-repository'))
    for x in b.restore(p,fetched=True): print('  *',x)
    print(f'  {time.time()-t:.1f}s now at',b.sha_of(p,'HEAD')[:8], 'dirty', len(b.changed(p)))
    t=time.time()
    for x in b.open_lines(p): print('  -',x[:500])
    print(f'  ({time.time()-t:.1f}s)')
