import sys,cv2,numpy as np; sys.path.insert(0,'.')
import letters as Lt, picture as P
for nm,v,S in (('phone',P.PHONE,3),('desk',P.DESK,2)):
    im=cv2.imread(f'../{nm}.png'); print(nm,im.shape[1],im.shape[0]); H,W=im.shape[:2]
    a=np.zeros((H,W),np.float32)
    for t in v['words']: a=np.maximum(a,Lt.write(H,W,t['text'],t['x']*S,t['y']*S,t['xh']*S,w=t['w'],flat=t.get('flat',.5),angle=t.get('angle',28),seed=t.get('seed',3),track=t.get('track',.1),wob=t.get('wob',.018))[0])
    m=a>.3; y,x=np.nonzero(m); print(' edges pt: left',x.min()/S,'right',(W-1-x.max())/S,'bottom',(H-1-y.max())/S)
    # anything drawn: strong departure from the plain wall colour, outside the letters
    lab=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),.7*S),cv2.COLOR_BGR2LAB).astype(int); box=lab[y.min():y.max(),x.min():x.max()]; wall=np.median(box[~cv2.dilate(m.astype(np.uint8),np.ones((9*S//2,)*2))[y.min():y.max(),x.min():x.max()].astype(bool)],0)
    d=np.abs(lab-wall); near=cv2.dilate(m.astype(np.uint8),np.ones((3*S+1,)*2))>0; o=((d[...,0]>38)|(d[...,1:].max(-1)>16))&~near
    dist=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)/S; q=np.where(o,dist,1e9); k=np.unravel_index(q.argmin(),q.shape); print(' nearest drawn thing pt',round(q.min(),1),'at',k[1]/S,k[0]/S)
