import cv2,numpy as np
H='/tmp/cards/one/'; g=cv2.imread(H+'ground/desk.png').astype(np.float32); o=[cv2.imread(H+'desk.png').astype(np.float32)]
for l in ('hit.ready,stand.right,double.asleep,split.ready,surrender.right,bet.3,stack.6,rack.4,cuts.8,chart.rest','hit.right,stand.pressed,double.right,split.right,surrender.asleep,bet.4,stack.2,rack.1,cuts.5,chart.rest'):
    a=g.copy()
    for n in l.split(','): p=cv2.imread(H+f'pieces/desk/{n}.png',-1).astype(np.float32); al=p[...,3:]/255; a=a*(1-al)+p[...,:3]*al
    o.append(a)
f=lambda a,k:cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
top=f(o[0],.5); low=np.concatenate([f(o[1],.25),f(o[2],.25)],1); cv2.imwrite(H+'try/desk_sheet.jpg',np.concatenate([top,low],0).astype(np.uint8),[1,90])
