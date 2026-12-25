cd "$(dirname "$0")"; W=../work      # the wide picture out of its parts
python3 inset.py $W/E.hdr $W/Dpt.hdr .41 .57 .28 .52 1728 1080 $W/E1.hdr
python3 inset.py $W/E1.hdr $W/Dslab.hdr .11 .52 .66 1 2880 1800 $W/Dfull.hdr
python3 finish.py $W/Dfull.hdr ../desk.png .008; python3 finish.py $W/Q.hdr ../phone.png .008
