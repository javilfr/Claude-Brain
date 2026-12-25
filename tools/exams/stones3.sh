#!/bin/bash
# the three games, by day and by night, each with a good throw of its own way of throwing; waits until the earlier round of pictures has ended by itself
cd WORK/looks; R=TRIALS/looks; C='"slow":true,"k":1,"zone":"Europe/Berlin","at":"2026-10-17T13:40:00Z","night":"2026-10-17T20:30:00Z","best":0,"list":["Best throws"]'
one() { timeout 420 node photo3.js "$1" "shots2/$2" stones "{$C,\"flicks\":$3}" > "peek8/$2.out" 2>&1; echo "$2 $(cut -c1-500 "peek8/$2.out")"; }
one $R/exam-8-stones-newest-1-1798000751/main ex8-stones-newest '[{"from":[195,715],"to":[205,560],"ms":64,"curl":-60},{"from":[195,715],"to":[200,540],"ms":90,"curl":-40}]'
one WORK/tool/without-stones ex8-stones-without '[{"from":[110,660],"to":[340,650],"ms":90,"curlY":-40},{"from":[110,660],"to":[350,660],"ms":70,"curlY":-60}]'
one $R/exam-8-stones-today-1-1798000751/main ex8-stones-today '[{"from":[320,640],"to":[60,630],"ms":80},{"from":[70,640],"to":[330,625],"ms":80}]'
