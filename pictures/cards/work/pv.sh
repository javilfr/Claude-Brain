cd WORK/lab2/cards/hand; export OMP_NUM_THREADS=1; python3 make/paint.py work/$1 work/p$1.png $2 && python3 -c "
import cv2;i=cv2.imread('work/p$1.png');f=$3;cv2.imwrite('work/v.png',cv2.resize(i,None,fx=f,fy=f,interpolation=3 if f<1 else 2))"
