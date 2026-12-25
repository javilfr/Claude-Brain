# one throw of each game, stopped at the same moments: 0.5, 1.3 and 2.6 seconds after the thumb has let go
cd WORK/looks; R=TRIALS/looks; C='"slow":true,"k":1,"moments":[500,1300,2600],"zone":"Europe/Berlin","at":"2026-10-17T13:40:00Z","night":"2026-10-17T20:30:00Z","best":0,"list":["Best throws","Best","throws","skips"]'
one() { timeout 300 node photo3.js "$1" "shots2/$2" stones "{$C,\"flicks\":$3}" > "peek8/$2.out" 2>&1; echo "$2 $(cut -c1-600 "peek8/$2.out")"; }
one $R/exam-8-stones-newest-1-1798000751/main ex8m-stones-newest '[{"from":[195,715],"to":[205,560],"ms":64,"curl":-60}]'
one WORK/tool/without-stones ex8m-stones-without '[{"from":[110,660],"to":[340,650],"ms":90,"curlY":-40}]'
one $R/exam-8-stones-today-1-1798000751/main ex8m-stones-today '[{"from":[320,640],"to":[60,630],"ms":80}]'
