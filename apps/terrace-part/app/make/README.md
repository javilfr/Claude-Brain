# The pictures

- `plants.py`: each plant as one function in centimetres, `phone.py`: the terrace, `all.py`: every file. Hand: gouache, `.brain/look/hands/paint.py`.
- Sign for thirst, the same for all: a blue bottle beside the pot. The can stands at the one that has waited longest.

**He watered one:** set its `watered` in `data/plants.json`. Nothing else; the pictures of both states exist.

**He has a new one:** add its record to `data/plants.json`. It stands on the terrace at once as a freshly planted pot and has a page. Then draw it: a function in `plants.py`, its place in `AT`, `ORDER` and `CAN`, its camera in `CAMERA`, its line in `DRAWN` and `TAG` (`app.js`) and in `HOW` (`words.js`).

    python3 apps/plants/make/all.py /tmp/plants home && python3 apps/plants/make/all.py /tmp/plants pages && python3 apps/plants/make/all.py /tmp/plants bits
    sh apps/plants/make/into-app.sh /tmp/plants
