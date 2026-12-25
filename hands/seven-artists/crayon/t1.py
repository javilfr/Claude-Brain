import sys,time; sys.path.insert(0,'WORK/wt-studio/kits/look/hands')
from crayon import *
px=float(sys.argv[1]);s=Sheet(390,300,px,inks=sys.argv[2],night=len(sys.argv)>3)
s.area(box(0,0,390,300),'#a9d3e0',along=-25)
for i,c in enumerate(['#f0d0b0','#e8b030','#d04030','#7a3a2a','#508040','#204830','#30609a','#b0b0b8','#707480','#202028','#f0e8d8','#d8a0b0','#806090','#40a0a0','#ffffff']):
    s.area(oval(28+i%8*48,40+i//8*50,21),c,round=14*(i%2),along=lambda x,y:x*2,edge=.8)
s.area(box(10,120,370,50),lambda x,y:mix('#f5b030','#28508a',np.clip((x-10)/370,0,1)),along=0)
s.words('Stones 1948','Federo',44,12,222,'#1b1f33');s.words('Flick low and flat, and let it spin. 0123456789',('Josefin Sans',500),14,14,242,'#1b1f33')
s.after('BRAIN/kits/look/none.png' if 0 else np.dstack([cv2.imread('WORK/spike/crayon/ref/larch_3.jpg')[...,::-1]/255.,cv2.GaussianBlur(np.pad(np.ones((375,500),np.float32)[5:-5,5:-5],5),(0,0),2)*0+np.pad(np.ones((365,490)),5)]),270,180,115,tones=9)
s.line([[10,260],[100,280],[200,255],[260,280]],3,'#c0392b',.5,6)
s.save(f'/tmp/cr_{sys.argv[2]}_{sys.argv[1]}.png');print(np.abs(s.seen(s.ink(rgb('#e8b030')))-rgb('#e8b030')))
