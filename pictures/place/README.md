# The other views: how they are made
all.sh writes everything (N=3 at a time), check joins A and looks at every town. Log: /tmp/nora-views.log.
- beach.py the first picture's hand (a copy) · ground.py the same hand for real ground: covers, houses, trees, water, foot, night
- all.py A, with layout.py (true coast, grown where towns crowd; spots) · town.py B · towns.py the 30 towns · things.py the things and the paper · facts.py towns.json, credits.json

## A new town in ten lines
1. Its middle: `lat, lon` of what one should see, not of the station. Precise coordinates of landmarks: Nominatim.
2. `mpp`, metres for one point on the phone: 3 an old small town, 5 a town centre, 8 a lake or harbour, 12 to 15 lakes. The frame is 390 x 345 points.
3. A line in TOWNS (towns.py): `name=dict(title='Name',lat=..,lon=..,mpp=..,foot='sand|marsh|meadow|quay|snow',film=FILM['river'],roofs=('roofa','roofb'),big='roofe')`
4. `roofs`, `big` (large halls), `land=dict(base=..,grass=..,wood=..)`: names of RAMP in ground.py. `woods`, `parks`: kinds of trees.
5. `hill=1` where slopes matter, `ditch=2` to make small streams visible, `far` how wide the shallow water is, `ships`, `clear` (no houses round a spot).
6. What only it has: a function `name(b,P)` with `tower(b,P,lat,lon,radius m,height m,'copp')`, `b.block(outline,height,'sail')`, `b.geese_at`; put it in as `marks=name`.
7. Look: `python3 town.py name phone 1 day /tmp/try/` (half a minute), then with `night`, then `desk`.
8. In full: `python3 town.py name`, then `python3 facts.py` and `./check`.
9. The job itself needs its spot in A: `rm ~/.cache/nora-grow-*`, then `python3 all.py` (words.json and places.json name the town).
10. Pictures are webp, 1170 wide and 2880 wide; the foot is cut from the same print, so it joins and repeats.
