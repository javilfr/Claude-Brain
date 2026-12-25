"""look2.py: the map with its birds, and the night, as a page would show them"""
import cv2,numpy as np,json
V='/tmp/nora/views/'; W=json.load(open('TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/jobs/data/words.json')); PT=json.load(open(V+'map/point.json'))
def over(b,a,x,y):
    x,y=int(x),int(y); h,w=b.shape[:2]; x0,y0=max(0,-x),max(0,-y); a=a[y0:h-y,x0:w-x]; x,y=max(x,0),max(y,0); al=a[...,3:]/255.; b[y:y+a.shape[0],x:x+a.shape[1]]=(b[y:y+a.shape[0],x:x+a.shape[1]]*(1-al)+a[...,:3]*al).astype(np.uint8)
def birds(m,q,name,n):
    P=PT[name]; S={k:cv2.resize(cv2.imread(f'{V}map/pin-{k}{n}.png',-1),(int(34*q),int(34*q)),interpolation=cv2.INTER_AREA) for k in ('go','out','plain','over','home')}
    for k,(x,y) in P['pin'].items():
        a=P['at'][k]; cv2.line(m,(int(a[0]*q),int(a[1]*q)),(int(x*q),int(y*q)),(225,240,250),max(1,int(q*.8)),cv2.LINE_AA); cv2.circle(m,(int(a[0]*q),int(a[1]*q)),int(2.2*q),(225,240,250),-1,cv2.LINE_AA)
    for k,(x,y) in sorted(P['pin'].items(),key=lambda t:t[1][1]): over(m,S[{'go':'go','run':'out','over':'over'}.get(W[k]['worth'],'plain')],(x-17)*q,(y-17)*q)
    over(m,S['home'],(P['home'][0]-17)*q,(P['home'][1]-20)*q); return m
if __name__=='__main__':
    T=V+'tries/'; g=lambda p:cv2.imread(T+p,-1); a=birds(g('m1.png'),2,'phone',''); b=birds(g('mn1.png'),2,'phone','-night')
    c=g('worth/creek-night.png')[...,:3]; w=np.vstack([g('worth/phone-night.png')[...,:3]]+[c]*5)[:844].copy()
    for i,k in enumerate((1,5,6)): over(w,g(f'worth/strip-{k}-night.png'),0,292+i*178)
    f=lambda n:np.vstack([g(f'weeks/phone{n}.png')[...,:3]]+[g(f'weeks/creek-phone{n}.png')[...,:3]]*2)[:844]
    s5=c.repeat(1,0); s5=np.vstack([g('worth/creek.png')[...,:3][:340,:390*2]]*1); s5=cv2.resize(s5,(390,170)); s5=np.vstack([s5,s5]); over(s5,g('worth/strip-5.png'),0,20); s5=np.vstack([s5,np.zeros((504,390,3),np.uint8)])
    dd=np.zeros((180,1950,3),np.uint8); dd[:]=(150,90,40); over(dd,g('worth/strip-5-desk.png'),0,5)
    r=np.hstack([w,f('-night'),f('')]); r=np.vstack([r,cv2.resize(dd,(1170,108))]); r=np.vstack([r,np.zeros((1688-r.shape[0],r.shape[1],3),np.uint8)]); r[960:960+340,0:390]=s5[:340]
    cv2.imwrite(T+'g3.jpg',np.hstack([a[200:1440],b[200:1440],r[:1240]]),[1,91])
