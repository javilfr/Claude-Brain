# the eight geese of one photograph and one standing, each cut out by points; boxes are parts of the picture
cd "$(dirname "$0")/.."; C="python3 ${LOOK:-WORK/wt-studio/kits/look}/cut.py"; F=ref/take/flight.jpg
export OMP_NUM_THREADS=1
$C $F ref/cut/g1.png --box .195,.18,.40,.42 --at .295,.365 .28,.29 .223,.316
$C $F ref/cut/g2.png --box .315,.42,.495,.74 --at .43,.52 .39,.50 .335,.48 .42,.63
$C $F ref/cut/g3.png --box .595,.50,.775,.81 --at .67,.60 .695,.58 .615,.59 .695,.70
$C $F ref/cut/g4.png --box .74,.63,.93,.85 --at .85,.78 .855,.71 .77,.763
$C $F ref/cut/g5.png --box .135,.65,.33,.90 --at .24,.845 .215,.77 .158,.80
$C $F ref/cut/g6.png --box .32,.17,.51,.46 --at .43,.30 .43,.24 .345,.278 --not .55,.36
$C ref/take/goose3.jpg ref/cut/s1.png --box .1,.3,.72,.95 --at .4,.65 .57,.6 .62,.4 .25,.6 .42,.8
