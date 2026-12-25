cd WORK/spike/thread2/hand
python3 -c "
import cv2,numpy as np,sys
a=[cv2.imread(f) for f in sys.argv[1:]]; h=min(i.shape[0] for i in a); cv2.imwrite('ab.png',np.hstack([cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA) for i in a]))" "$@"
