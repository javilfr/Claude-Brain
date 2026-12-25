# map.py

All four hands stand: card, relief, print, antique. `show/` has them, name: region-hand.png; `try-sheet.png` is what "try" gives.

**Good.** Card is calmer and cleaner than the loved picture: true steps down to the sea floor, no staircases, each sheet with a lit edge and a shadow that softens with height. It holds
from 25 km (Lerici) to a continent, inland too. Relief is at its best in high mountains (Bern: drawn rock, ice, woods). Print lives from its coast. Antique has real Lehmann hachures.

**Not good yet.**
- Print is weakest far from the sea; hills in a mild country look sparse. Antique in the Alps is very dark and dense: take a wider region.
- Rivers: chosen by length in the picture, so a known short one may be missing and a few begin or end abruptly. Between about 200 and 1,000 km the tiles
  know few rivers; then finer ones are fetched (Costa Rica), and some odd pieces remain.
- Sea depth is known to one or two kilometres: in small bays the sheets are broad guesses (the dark hollow in Morecambe Bay on lakedistrict-card).
- Heights beside the coast are coarse; "metres" of a harbour town can be some metres off.
- Railways and ice are not drawn in card; railways in no hand. Roads only in relief, on request.

**Seconds** (1170 x 1500, one core, busy machine): card 7 to 12, relief 6 to 8, print 6 to 7, antique 8 to 10 of computing. Desk 2880 x 1800 card 35. Sheet of eight tries about 20 on the clock.
Waiting was two to four times longer while others used the cores. First call for a region: some seconds more for fetching.

**To know.** The region is always whole in the picture, so a wide region in an upright picture shows much more above and below; `room` keeps a side free for words. Names, pins and threads are
the page's: `point`/`js`, `light` and `free` in map.json are made for that (checked in Python and node). The credit has to stand in the app. Needs numpy, scipy, Pillow, nothing else.
