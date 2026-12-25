cd /tmp/nora/first/make
python3 compose.py phone 0 tell; python3 compose.py desk 0 tell
printf '%s\n' "desk 2 pieces talk-1 bergen-1" "desk-night 2 pieces talk-1 bergen-1" "phone 3 ground" "phone-night 3 ground" "desk 2 ground" "desk-night 2 ground" | xargs -P 4 -L 1 python3 compose.py
printf '%s\n' "phone 3 join" "phone-night 3 join" "desk 2 join" "desk-night 2 join" | xargs -P 3 -L 1 python3 compose.py
python3 gather.py; cp ../phone.png ../whole.png; rm -rf /tmp/nora/home
python3 TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/Claude-Brain/kits/look/scene.py /tmp/nora/first --to /tmp/nora/home; echo DONE
