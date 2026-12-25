while pgrep -f 'make/take.py ten phone' >/dev/null; do sleep 2; done
cd /tmp/cards/two/try
bash two.sh 3 pieces /tmp/cards/two signals-phone
bash two.sh 2 pieces /tmp/cards/two card-desk ten-desk signals-desk
echo ALLDONE
