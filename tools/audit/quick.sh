#!/bin/bash
# quick.sh <name> <tests...>: some tests of the working copy, away from the net
cd WORK/wt-studio
export TMPDIR=WORK/tmp-t BRAIN_NO_NETWORK=1; mkdir -p $TMPDIR
n=$1; shift; timeout 900 python3 -m unittest "$@" > WORK/foren/t-$n.txt 2>&1; echo "$n exit $?"; tail -n 12 WORK/foren/t-$n.txt | cut -c1-400
