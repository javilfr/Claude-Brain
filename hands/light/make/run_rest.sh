cd "$(dirname "$0")"; export OMP_NUM_THREADS=1      # everything at full size, taken up again after a stop
for i in 1 2 3 4 5; do [ -f ../work/Q.hdr ] && break; python3 bands.py phone 1 18 Q 8 > ../work/Q.log 2>&1; done
for i in 1 2 3 4 5 6 7 8; do [ -f ../work/E.hdr ] && break; LITE=1 python3 bands.py desk .6 13 E 8 > ../work/E.log 2>&1; done     # bands 0 to 3 were rendered without LITE
for i in 1 2 3 4 5; do [ -f ../work/Dslab.hdr ] && break; LITE=1 python3 scene.py desk 1 16 ../work/Dslab.hdr .11 .52 .66 1 > ../work/Ds.log 2>&1; done
for i in 1 2 3 4 5; do [ -f ../work/Dpt.hdr ] && break; python3 scene.py desk .6 13 ../work/Dpt.hdr .41 .57 .28 .52 > ../work/Dpt.log 2>&1; done   # the point of land, repaired
