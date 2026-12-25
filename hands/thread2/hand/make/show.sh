cd WORK/spike/thread2/hand/make
for i in 1 2 3; do PYTHONDONTWRITEBYTECODE=1 /usr/bin/env time -f "p$i %es %Us cpu %MKB" python3 p$i.py 2; done
python3 -c "
from PIL import Image
for i in (1,2,3): Image.open(f'WORK/spike/thread2/hand/p{i}.png').convert('RGB').resize((585,1266),Image.LANCZOS).save(f'WORK/wt-studio/kits/look/hands/show/thread-{i}.jpg',quality=88)"
cd /; PYTHONDONTWRITEBYTECODE=1 python3 - <<'P'
import resource,subprocess,time
t=time.time(); r=subprocess.run(['python3','WORK/wt-studio/kits/look/hands/thread.py','WORK/spike/thread2/hand/out']); u=resource.getrusage(resource.RUSAGE_CHILDREN); print('test exit',r.returncode,round(time.time()-t,1),'s wall',round(u.ru_utime,1),'s cpu',u.ru_maxrss//1024,'MB')
P
wc -l WORK/spike/thread2/hand/make/p?.py; ls -la WORK/wt-studio/kits/look/hands/show/thread-* WORK/wt-studio/kits/look/hands/thread.py; cmp WORK/spike/thread2/hand/make/thread.py WORK/wt-studio/kits/look/hands/thread.py && echo same; echo ALLDONE
