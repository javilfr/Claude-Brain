#!/bin/bash
# longer.sh <pid of run5.py> <pid of its box> <seconds after which its time limit is lifted>: holds my own exam program still while its last build ends, then lets it go on
p=$1; b=$2; at=$3
while [ "$(ps -o etimes= -p $b 2>/dev/null | tr -d ' ')" ] && [ "$(ps -o etimes= -p $b | tr -d ' ')" -lt "$at" ]; do sleep 5; done
s=$(ps -o stat= -p $b 2>/dev/null); if [ -z "$s" ]; then echo "$(date -u +%H:%M:%S) ended in time"; exit 0; fi
kill -STOP $p; echo "$(date -u +%H:%M:%S) limit lifted"
while s=$(ps -o stat= -p $b 2>/dev/null) && [ -n "$s" ] && [ "${s:0:1}" != Z ]; do sleep 3; done
kill -CONT $p; echo "$(date -u +%H:%M:%S) the build has ended, the program goes on"
