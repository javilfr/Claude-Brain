import sys; sys.path.insert(0,'make'); import hands,numpy as np,cv2
exec(open('work/v3.py').read().split('rows=[]')[0]); rows=[]
R=np.array([[1,0,0],[0,.707,.707],[0,-.707,.707]])@np.diag([1,-1,-1.])
def mk(a,b,c,th,d=5): return dict(index=(a-6,b-6,c,-4),middle=(a,b,c,-1),ring=(a+4,b+2,c,3),pinky=(a+6,b,c,10),thumb=th,wrist=(-8,0,0))
for n,P in (('A',mk(24,34,18,(12,8,8,16))),('B',mk(36,52,28,(20,10,12,24))),('C',mk(28,60,34,(24,10,14,28))),('D',mk(20,22,12,(6,4,6,14)))):
    p,f=hands.hand('female',P,'R'); q=p@R.T; q=q-(np.array([.11,0,0])@R.T)
    rows.append(draw(q,f,0,1,2,1,S=2800,box=(560,520),org=(-.10,.09)).copy()); cv2.putText(rows[-1],n,(5,20),0,.6,(0,255,255),1)
cv2.imwrite('work/v.png',np.hstack(rows))
