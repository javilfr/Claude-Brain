cd TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/jobs
while :; do
  (cd /tmp/nora/views/make && python3 one.py tell)
  left=0
  for i in $(ls /tmp/nora/views/job | grep -v '\.log$'); do
    [ -f site/img/job/$i/.done ] && continue
    if [ -f /tmp/nora/views/job/$i/desk.png ] && [ -f /tmp/nora/views/job/$i/phone.png ] && [ $(( $(date +%s) - $(stat -c %Y /tmp/nora/views/job/$i/desk.png) )) -gt 5 ]; then
      python3 tools/join.py /tmp/nora/views $i && [ -f site/img/job/$i/scene.json ] && touch site/img/job/$i/.done || left=1
    else left=1; fi
  done
  [ $left = 0 ] && break; sleep 10
done; echo ALL JOINED
