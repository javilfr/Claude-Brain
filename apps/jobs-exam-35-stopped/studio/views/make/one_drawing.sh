# one drawing, if there is room for it on the disk
if [ "$(df -m /tmp | tail -1 | awk '{print $4}')" -lt 200 ]; then echo "NO ROOM LEFT, not drawn: $*"; else python3 "$@"; fi
