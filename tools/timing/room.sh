#!/bin/bash
# room.sh <free MB needed> <command…>: starts the command once that much memory has been free for a minute; stops asking after 100 minutes
need=$1; shift; good=0
for i in $(seq 1 600); do
  a=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo); [ "$a" -gt "$need" ] && good=$((good+1)) || good=0
  [ $good -ge 6 ] && { echo "$(date -u +%H:%M:%S) starts with $a MB free"; exec "$@"; }
  sleep 10
done
echo "never $need MB free"
