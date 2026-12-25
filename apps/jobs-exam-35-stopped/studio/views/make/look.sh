cd /tmp/nora/views/make; f=$1; shift; echo $@ | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'python3 one.py {} '$f' 1 look >../cache/l-{}.log 2>&1 || (echo FAIL {}; tail -3 ../cache/l-{}.log)'
