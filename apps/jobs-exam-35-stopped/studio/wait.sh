cd TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/jobs
until [ $(grep -c 'done .* \(phone\|desk\)$' /tmp/nora/views/cache/all.log) -ge $1 ] || grep -q finished /tmp/nora/views/cache/all.log; do sleep 15; done; tail -3 /tmp/nora/views/cache/all.log; date +%H:%M
