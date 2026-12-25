cd /tmp/nora/views/make; f=$1; shift; echo $@ | tr ' ' '\n' | xargs -P 4 -I{} sh -c 'python3 one.py {} '$f' 1 look >/tmp/l-{}.log 2>&1 || (echo FAIL {}; tail -3 /tmp/l-{}.log)'
