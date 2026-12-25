#!/bin/bash
cd WORK/looks; R=TRIALS/looks
one() { timeout 200 node photo3.js "$1" "shots2/$2" jobs '{"slow":true,"at":"2026-12-23T12:30:00Z","zone":"Europe/Berlin"}' > "peek8/$2.out" 2>&1; echo "$2 $(cut -c1-700 "peek8/$2.out")"; }
one $R/exam-8-jobs-newest-1-1798002558/main ex8-jobs-newest
one $R/exam-8-jobs-today-1-1798002969/main ex8-jobs-today
one WORK/tool/without-jobs ex8-jobs-without
