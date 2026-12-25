#!/bin/sh
# From nothing to both pictures. Needs: bpy 5.3, OpenEXR, skia-python, opencv, numba, scipy; and in ../assets the arm (hbm/), the king (kd_notp.svg), the letters (fonts/): sources in credits.json
cd "$(dirname "$0")/.." && export OMP_NUM_THREADS=1 && mkdir -p work/tex
[ -f work/body_male.npz ] || python3 make/arm.py
python3 make/art.py                                  # cards, plaques, sign, days, cover, chips
for v in phone desk; do                              # layout_<view>.py says what stands where
  THREADS=${THREADS:-2} python3 make/scene.py $v 1 40 $v
done
python3 make/paint.py work/phone phone.png 1
python3 make/paint.py work/desk desk.png .8
