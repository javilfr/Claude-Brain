# Gouache after photographs: Buttermere, an October afternoon

**Run:** `OMP_NUM_THREADS=1 python3 make/lake.py phone phone.png` (or `desk desk.png`). A third argument `ck.npz` keeps the upper half, so that shore, figure and stones can be tried again in about 25 s of computing.
**Time:** a full phone picture takes about 60 s of computing on one core (3 to 4 minutes on the clock while seven shared the machine), the desk picture about 100 s.

**What the method does well**
- One brush mark (`lay`) makes everything: sky, stones, letters, reeds, face. That gives one hand from edge to edge, words included; the letters are skeletons written with the same flat brush.
- Photographs give what one cannot invent (the skyline, where light falls, the edge of a cloud, a real throwing pose), but not the colours: light and dark are cut into five or six flat tones (`planes`), each with a colour chosen by hand. This is the step that separates it from an oil filter. The first trial, strokes straight over the photograph, looked exactly like one.
- Water: strokes that each look up the painted scene above, a ripple's distance off. The reflection breaks by itself and never disagrees with what stands above it.
- Pebbles: every one has its own outline, shadow, body, shaded and lit plane; about 900 on the phone beach.

**Where it failed**
- Figures: the photograph is far too small to paint from. The woman is traced by hand as about 15 polygons and 45 strokes (`woman`), the face and the hand are still the weakest places. This does not come out of a program for any subject; the pose has to be drawn once each time.
- Trees keep the outline of their photograph but the leaves are one kind of dab for each species; pines needed their stems by hand, and ground in the photograph must be cut away (it became a brown fence at first).
- Small far things (skipping stone, rings) are thin at phone size.
- The house is drawn from knowledge, not from a photograph of a house at Buttermere; it is a type, not a portrait. The foot of the fell and the wood are composed, not surveyed.
- The same photographs serve both pictures, so clouds and trees are recognisably related in the two.

**Keep:** `brush.py` whole (`lay`, `region`, `field`, `mix`, `finish`), `letters.write`, `scene.planes`, `scene.ripples` with `water`, `scene.pebbles`, `scene.stone`, `scene.tree`, `life.reeds`.

**To know**
- Choose the ramp of tones for each thing by hand; never use the photograph's own colours for more than a tenth.
- Hard frisket (`clip`) where the eye goes: skyline, figure, stones. Leave it off for clouds and leaves.
- Streaks and relief must stay low (streak .02 to .05, relief .03): more looks like a plug-in.
- Sources: the photographs were found by a program on Flickr's search page, which its robots.txt forbids. Do not repeat it; that script is removed. `credits.json` lists the photographs; several are CC BY-SA, so check share-alike before publishing.
