"""sheet.py <app> <out.png>: every found thing of one program drawn once, small, with its name"""
import importlib.util, json, os, sys, traceback, inspect
S='WORK/'; app,out=sys.argv[1:3]
F=[o for o in json.load(open(S+'harvest/stock/found.json')) if o['app']==app]; mods={}
def mod(f):
    if f not in mods:
        d=os.path.dirname(f); sys.path.insert(0,d); os.chdir(d)
        sp=importlib.util.spec_from_file_location('m%d'%len(mods),f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); mods[f]=m
    return mods[f]
sys.path[:0]=[S+'wt-studio/kits/look/hands',S+'wt-studio/kits/look']
import numpy as np
from PIL import Image, ImageDraw
cells=[]; 
for o in F:
    try:
        m=mod(o['file']); fn=getattr(m,o['name']); Sh=m.Sheet; s=Sh(150,150,px=1,seed=3)
        k={}; a=list(inspect.signature(fn).parameters.items())[3:]; pos=[]
        for n,p in a:
            if p.default is not inspect._empty: break
            pos.append({'w':84,'h':96,'r':30,'k':1.0,'seed':1,'colour':'#d8492f','c':'#d8492f','col':'#8aa24a','n':5,'words':('Bar',),'kind':'stand','lit':True,'turn':0,'state':'rest'}.get(n,60))
        fn(s,75,118 if any(n=='h' for n,_ in a) else 92,*pos)
        p='WORK/harvest/stock/_t.png'; s.save(p); im=Image.open(p).convert('RGB')
    except Exception as e:
        im=Image.new('RGB',(150,150),'#eeeeee'); ImageDraw.Draw(im).text((4,60),f'{type(e).__name__}: {str(e)[:60]}'[:44],fill='#aa0000')
    c=Image.new('RGB',(154,170),'white'); c.paste(im.resize((150,150)),(2,2)); ImageDraw.Draw(c).text((6,154),o['name'],fill='black'); cells.append(c)
W=12; sh=Image.new('RGB',(W*154,((len(cells)-1)//W+1)*170),'white')
for i,c in enumerate(cells): sh.paste(c,((i%W)*154,(i//W)*170))
sh.save(out); print(len(cells),sh.size)
