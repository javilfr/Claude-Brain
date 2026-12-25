cd /tmp/cards/one/ref/cards
for t in 1 2 3 4 5 6 7 8; do for r in king queen jack; do for s in hearts spades clubs diamonds; do f=${r}_$s.svg
[ $(stat -c %s $f 2>/dev/null || echo 0) -gt 9000 ] && continue
curl -sSL -m 40 -A 'Mozilla/5.0 (compatible; reference sheet)' -o $f "https://commons.wikimedia.org/wiki/Special:FilePath/English_pattern_${r}_of_${s}.svg"; sleep 20; done; done; done
