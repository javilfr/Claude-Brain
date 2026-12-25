export OMP_NUM_THREADS=1
python3 make/scene.py phone 3 work/s3.exr 14 > work/f1.log 2>&1; python3 make/paint.py phone 3 work/s3.exr work/p3.png >> work/f1.log 2>&1; echo phone done >> work/final.log
python3 make/scene.py desk 2 work/d2.exr 12 > work/f2.log 2>&1; python3 make/paint.py desk 2 work/d2.exr work/d2.png >> work/f2.log 2>&1; echo desk done >> work/final.log
