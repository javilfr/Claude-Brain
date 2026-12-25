The picture, in this order (one core each, OMP_NUM_THREADS=1):
1. `python3 emblem.py; python3 faces.py`: everything printed (cards, back, cloth, chips, sign, book, days) into `tex/`
2. `./run.sh <name> 3 30`: `scene.py` puts `things.py` and `hand3.py` where they stand and writes light, depth and names of things into `../ref/<name>` (10 min; `run.sh x 1 16`: 40 s)
3. `python3 picture.py ../passes ../phone.png`: `brush.py` paints them, 30 s
A thing in another state is one line of `build()` in `scene.py`: cards, `shoe(left=)`, `tumbler(full=)`, `stack`, `arm(pose)`. `patch.py` lays one place rendered again into the whole.
`studies.py` draws the three small ones. `data/`: the king (Dmitry Fomin, CC0) and the MakeHuman mesh (CC0).
