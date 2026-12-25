cd WORK/lab2/cards/hand; export OMP_NUM_THREADS=1
THREADS=${T:-3} python3 make/scene.py $1 $2 $3 $4 2>&1 | grep -v -i "warn\|fontc\|Deprec\|w=bpy" | tail -8; python3 make/exr.py work/$4 && python3 -c "
import cv2;p='work/$4.png';i=cv2.imread(p);f=${5:-1};cv2.imwrite(p,cv2.resize(i,None,fx=f,fy=f,interpolation=3))"
