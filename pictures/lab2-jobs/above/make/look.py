import paint,numpy as np,cv2,sys
P=paint.Picture(sys.argv[1]);L=P.lit.mean(-1);d=P.mask('deck');print(np.percentile(L[d],[1,5,10,20,35,50,70,90,99]).round(3))
g=P.mask('ground');print(np.percentile(L[g],[1,5,10,20,35,50,70,90,99]).round(3))
cv2.imwrite('../tmp/T.png',(P.T[...,::-1]*255).astype('u1')[::2,::2])
