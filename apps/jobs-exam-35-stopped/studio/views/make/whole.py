"""python3 whole.py <form>... : what is missing or cut off, as lines for all.sh; a picture that does not open to its last row counts as missing"""
import sys,os,json,glob
from PIL import Image
from places2 import ORDER
D='/tmp/nora/views/'; S=os.path.getmtime(D+'cache/stamp')
def fine(p):
    try: im=Image.open(p); im.load(); return os.path.getmtime(p)>=S
    except Exception: return False
def bad(d,f,last):
    L=[last,D+d+f'/ground/{f}.png']; P=glob.glob(D+d+f'/pieces/{f}/*.png')
    return not P or not all(fine(p) for p in L+P) or os.path.getmtime(last)<max(os.path.getmtime(p) for p in P)-2
if __name__=='__main__':
    P=os.environ.get('PX','2')
    for f in sys.argv[1:]:
        for k in('worth','weeks','where'):
            if bad(k,f,D+f'{k}/filled-{f}.png'): print('views.py',k,f,P)
        for i in ORDER+['new']:
            if bad('job/'+i,f,D+f'job/{i}/{f}.png'): print('one.py',i,f,P)
