# Embroidery by code: Ullswater, an October afternoon

**How it works.** `needle.c` lays 250 000 stitches one over the other. Each is lit as a small raised cylinder of silk: gleam by the direction of the thread, a shadow on the thread beneath, fibres, twist. `sew.py` holds the stitches, `things.py` one function for each kind of thing, `heights.py` the real hills seen from Pooley Bridge (up is exaggerated about twice), `scene.py` two layouts, phone and desk, of the same functions. No photograph is in the picture.

**Does well.** Anything with a direction: feathers, hair, cloth, leaves, water, hills, letters. The material holds everything together, words included. Letters turn with their stroke, from any font. Water asks the finished picture above it. The same things go into another format in minutes.

**Failed or weak.**
- Drawing is still drawing: person, dog and swan stand on points set by hand (the swan after a photograph). The girl's hands and boots are simple. A new figure needs new points and two or three looks.
- Clouds: billows out of noise, only fair. White on a pale sky has little contrast; seeds have to be tried.
- Where strokes of a letter meet (t, n, e) the stitches collide; a sewer would end one stroke and start the next.
- The far wood and the steamer are small, near noise at phone size. The beach is lively; it is not a place for words.
- The boathouse is after the Duke of Portland's from memory: I found no free photograph of it in the time.
- Reflections of swan and shore are true in place, but the reeds have none.

**Computing.** Phone: 24 s of processor time, 66 to 101 s by the clock, because seven makers shared four cores; desk 170 s by the clock. Two runs give the same file to the byte. The hills' heights are cached in `ref/view_*.npz`; the first time adds half a minute or more.

**Keep.** `Cloth.fur` (long and short), `rows` (laid work), `satin`, `stem`, `split`, `couch`, `knots`, `leaf`, `word`, `ground`, `shade`; `fells`, `water`, `cloud`, `oak`, `birch`, `conifer`, `pine`, `farwood`, `reeds`, `pebble`, `throwing_stone`, `boathouse`, `swan`, `person`, `dog`.

**To know.** Threads are 2 to 4.6 px at 1170 wide; thinner turns to fog, thicker to wool. Always paint the ground under a filling, or cloth shows as dark specks. Sky and water want `twist` below 0 (flat floss, no tapered ends); without it, specks appear where stitches meet and the sky turns into lines. Lay far things first. A rim that follows the outline makes a stone look like a ball of yarn: give it planes instead. Run: `python3 make/scene.py phone` (needs gcc once, numpy, cv2, PIL).
