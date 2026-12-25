import sys; sys.path.insert(0,'make'); import hands,numpy as np,cv2
exec(open('work/v3.py').read().split('rows=[]')[0]); rows=[]
V=np.array([[1,0,0],[0,.707,.707],[0,-.707,.707]])
T=dict(index=(70,92,50,-3),middle=(76,96,50,-1),ring=(80,98,50,0),pinky=(84,96,50,2),thumb=(46,34,26,44),wrist=(-8,0,0))
L=dict(index=(40,60,34,-3),middle=(48,66,36,-1),ring=(54,70,36,0),pinky=(58,70,36,2),thumb=(30,24,14,26),wrist=(-8,0,0))
for side in 'RL':
  for n,P in (('tight',T),('loose',L)):
    for roll in (0,-45,45) if side=='R' else (0,):
        sg=1
        p,f=hands.hand('female',P,side); R=hands.rot((1,0,0),roll)@np.diag([1,-1,-1.]); q=p@(V@R).T; q=q-(np.array([.11,0,0])@(V@R).T)
        rows.append(draw(q,f,0,1,2,1,S=2600,box=(500,460),org=(-.10,.09)).copy()); cv2.putText(rows[-1],f'{side} {n} {roll}',(5,20),0,.6,(0,255,255),1)
cv2.imwrite('work/v.png',np.vstack([np.hstack(rows[:4]),np.hstack(rows[4:])]))
