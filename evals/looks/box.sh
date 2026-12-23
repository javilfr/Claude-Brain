#!/bin/bash
# box.sh <box> <folder to start in> <folders to hide, a : between them> <program> …
# Runs a build with a view of the disk of its own: of the hidden folders it sees nothing but its box, /tmp is empty, /mnt too,
# and it sees no other programs. What it leaves running ends with it. The hiding itself changes nothing on the real disk. But every
# folder not named can be read, and what a build writes there (/var/tmp, /usr) stays and is seen by the next one. Linux, as root.
export BOX=$1 BOX_START=$2 BOX_HIDE=$3; shift 3
exec unshare -m -p -f --kill-child --mount-proc bash -c '
set -e
mount --make-rprivate /
mkdir -p "$BOX/tmproot"
mount -t tmpfs -o size=1m tmpfs /mnt; mkdir /mnt/box
mount --bind "$BOX" /mnt/box
mount --bind /mnt/box/tmproot /tmp; chmod 1777 /tmp
IFS=:; for d in $BOX_HIDE; do if [ -d "$d" ]; then mount -t tmpfs -o size=1m tmpfs "$d"; fi; done; unset IFS d
mkdir -p "$BOX"; mount --bind /mnt/box "$BOX"
umount /mnt/box; rmdir /mnt/box
start=$BOX_START; unset BOX BOX_START BOX_HIDE; cd "$start"; unset start
exec "$@"' _ "$@"
