"""Regrade kept trial folders with the current graders, reading REPORT.md/ANSWER.md where they were
written (project, or the brain folder before the 5 Dec fix). Usage: python3 evals/regrade_kept.py <work-dir> <run> [all]"""
import json,sys,shutil,tempfile
from pathlib import Path
sys.path.insert(0,'/home/user/Claude-Brain')
from engine import evals as E
work=Path(sys.argv[1]); run=sys.argv[2]; ALL=len(sys.argv)>3
tasks=E.load_tasks(Path('/home/user/Claude-Brain/evals/tasks'))
for d in sorted(work.iterdir()):
    proj=d/'project'; brain=d/'Claude-Brain'
    if not brain.is_dir(): brain=proj
    tid=max((t for t in tasks if d.name.startswith('bw-'+t+'-')),key=len,default=None)
    if tid is None: continue
    arm=d.name[len('bw-'+tid+'-'):].rsplit('-',1)[0]
    misplaced=[f for f in ('REPORT.md','ANSWER.md') if (brain/f).exists() and not (proj/f).exists()]
    if not misplaced and not ALL: continue
    tmp=Path(tempfile.mkdtemp())/'p'; shutil.copytree(proj,tmp)
    for f in misplaced: shutil.copy(brain/f,tmp/f)
    ok,why,last=E.grade_detail(tasks[tid],tmp)
    print(tid,arm,'content',('PASS' if ok else 'FAIL'),(why or last)[:120])
