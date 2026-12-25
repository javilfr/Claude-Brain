cd /tmp/nora/views/make; px=${1:-1}
for f in ${2:-phone desk}; do for i in ${3:-marsk blau-gruen-partner stadt-luebeck-gruenflaechen kystnaer fjord-falk bygd}; do echo $i $f $px; done; done | xargs -P 4 -L1 sh -c 'python3 places.py $0 $1 $2 >/tmp/nora/views/job/$0-$1.log 2>&1 || (echo FAIL $0 $1; tail -4 /tmp/nora/views/job/$0-$1.log)'
