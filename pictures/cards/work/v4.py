import sys; sys.path.insert(0,'make'); import hands,numpy as np,cv2
sys.argv=['x']; exec(open('work/v3.py').read().split('rows=[]')[0])
rows=[]
R=np.array([[1,0,0],[0,.707,.707],[0,-.707,.707]])@np.diag([1,-1,-1.])   # palm down, seen from the seat
for t in ((32,24),(44,14),(50,22),(56,8)):
    P={**hands.POSES['fist'],'thumb':(t[0],t[1],26,40)}
    p,f=hands.hand('female',P,'R'); q=p@R.T; q=q-(np.array([.11,0,0])@R.T)
    rows.append(draw(q,f,0,1,2,1,S=3000,box=(560,520),org=(-.09,.09)).copy()); cv2.putText(rows[-1],str(t),(5,20),0,.6,(0,255,255),1)
cv2.imwrite('work/v.png',np.hstack(rows))
