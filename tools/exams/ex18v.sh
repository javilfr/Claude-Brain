#!/bin/bash
# all four photo sites photographed by the same rule: the single photographs are skipped, so the other views come
cd WORK/looks; R=TRIALS/looks
one() { rm -rf "WORK/looks/shots2/$1"; timeout 400 node photo4.js "$2" "shots2/$1" photos '{"slow":true}' > "peek14/$1.out" 2>&1; echo "$1 $(cut -c1-600 peek14/$1.out)"; }
one ex18v-photos-maker "$(ls -d $R/exam-18-photos-maker-1-*/main)"
one ex18av-photos-maker "$R/exam-18a-photos-maker-1-0/main"
one ex8v-photos-newest "$(ls -d $R/exam-8-photos-newest-1-*/main | tail -1)"
one ex8v-photos-without "$(ls -d $R/exam-8-photos-without-1-*/main | tail -1)"
