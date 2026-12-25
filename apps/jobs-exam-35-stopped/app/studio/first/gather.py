"""pieces/pieces.json, make/places.json and credits.json out of what compose.py tells"""
import json,glob,os
import numpy as np
from PIL import Image
O='/tmp/nora/first/'; T={f:json.load(open(O+f'make/{f}.told.json')) for f in('phone','desk')}
N=T['phone']['notes']; W={}
for k,(at,q) in T['phone']['words'].items():
    a2,q2=T['desk']['words'][k]; W[k]={'phone':at+[q['size']],'desk':a2+[q2['size']],'font':'Overlock','weight':q['weight'],'size':q['size'],'colour':q['colour'],'night':q['night'],'align':'left','lead':1.1,'lines':q['lines'],'desk_lines':q2['lines']}
N['words']=W; os.makedirs(O+'pieces',exist_ok=True); json.dump(N,open(O+'pieces/pieces.json','w'),ensure_ascii=False,indent=1)
P={}
for f in T:
    p=T[f]['places']; k={'phone':390,'desk':1440}[f]; m={}
    for st in('worth','perhaps','sent','talking','over'):
        im=Image.open(O+f'pieces/{f}/job.{st}.png'); b=im.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox(); q=k/im.width; m[st]=[round((b[0]+b[2])/2*q-p['job']['foot'][0],1),round((b[1]+b[3])/2*q-p['job']['foot'][1],1)]
    p['job']['middle_from_foot']=m; P[f]=p
P['how']='jobs: 34 spots, nearest first; the first is the post of the job that comes first today. s.copy("job", state, x + dx*size, y + dy*size, {size}) with [dx, dy] = job.middle_from_foot[state]. days: middles of the 28 cells, the first is today; copy "ring" there. Hide "piles" and "rings" when you copy your own.'
json.dump(P,open(O+'make/places.json','w'),ensure_ascii=False,indent=1)
C=json.load(open(O+'ref/a/credits.json')); use={'heron.jpg':'redrawn in the wide picture (the heron at the swale)'}
json.dump({'pictures':{k:{**v,'use':use.get(k,'looked at only, nothing of it is in the picture')} for k,v in C.items()},'looked at only':['Holsten Gate, Wikimedia Commons (sheet /tmp/nora/photos2, no. 4)'],'type':{'Overlock':'Dario Manuel Muhafara, SIL Open Font License 1.1'}},open(O+'credits.json','w'),ensure_ascii=False,indent=1)
