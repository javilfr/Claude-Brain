cd /tmp/nora/towns/make
D="city-of-vejle blau-gruen-partner stadtgruen-kiel stadt-luebeck-gruenflaechen ooststroom terra-nord studio-mol tidewater-partners groenbedrijf-zuid broen polder-office kante-landskab"
set -- $D
(python3 many.py 1.4 0 '../tries/%s.png' ${@:1:7} > ../tries/a.log 2>&1 & (python3 many.py 1.4 0 '../tries/%s.png' ${@:8}; python3 many.py 1.4 1 '../tries/%s-night.png' blau-gruen-partner bygd fjord-falk) > ../tries/b.log 2>&1 & wait)
grep -h FAILED ../tries/?.log | cut -c1-300; python3 show.py ../tries/c.jpg 400 5 ../tries $D blau-gruen-partner-night bygd-night fjord-falk-night; date
