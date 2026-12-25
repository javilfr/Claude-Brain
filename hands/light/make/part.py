"""part.py name bands k0 k1 out.png: looks at finished bands before the picture is whole"""
import sys,cv2,numpy as np,finish,setting
n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);X=[]
for k in range(a,b+1):
    x=cv2.imread(f'../work/{n}_{k}.hdr',-1);X.append(x[(0 if k==a and a==0 else 20):-20])
x=np.vstack(X)[...,::-1];cv2.imwrite(sys.argv[4],finish.develop(x,setting.DEVELOP,.008)[...,::-1]);print(x.shape)
