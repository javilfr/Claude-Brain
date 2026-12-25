# Colour print cut after photographs

**Picture.** Lej da Segl (Silsersee, Engadin), October: Piz da la Margna with its flat summit and the wooded Chastè peninsula, both from one real photograph of the lake. The boathouse, stones, person, bird and single trees come from photographs taken elsewhere, so the place is real and the arrangement is not. Seven inks on cream paper: pale blue, larch gold, stone violet, spruce green, rust, lake blue, night. I chose them by eye from the photographs; they are not measured by a program.

**Good at.** Anything with a clear outline and one light: bird, person, stones, mountain, tree. One hand over everything, letters included, because all things share seven plates and one gouge. The gouge marks come from one trick: brush noise along the form (structure tensor), add it to the tone, cut at a threshold. That alone gives tapered marks, dense near the dark. What stands above the water is given back by printing the same plates upside down.

**Failed or weak.**
- Dark photographs turn into a black mass (the wood at the left, its reflection). Contrast per kind helps, not fully. In the slope behind it the marks curl like worms.
- Thin things (jetty, piles) are fussy at double size.
- One tree of the far shore, the stone pine, is small and partly hidden behind the boathouse on the phone.
- A cut-out ends where its photograph ends. Straight edges have to be hidden behind something. The big larch on the desk picture has a hard lower crown edge and a patch of meadow at its root.
- Small eyes and mouths get lost: the bird's eye is put in by hand (`DOTS`).
- A mirrored texture shows at once; stones have to be quilted.
- Close up, some edges still look like a good posterisation, not like a knife.

**Time.** Phone at full size: 46 s on the clock, 17 s of processor time, with the machine shared. Desk: 90 s on the clock. Cutting out is once per photograph, 5 to 40 s each with the model.

**Keep** (all in `make/`): `engine.py` block_cut, gouges, direction, knife, Press; `scene.py` tone_cut, letters, ground; `cut_hand.py` quilt, drawn; `cuts.py` by_points, by_colour; `find.py` search.

**To know.**
- Order: `find.py`, `take.py`, `cut_all.py`, `cut_hand.py`, then `scene.py phone 3 out.png`. `things.py` holds one recipe per thing: reference colours, then inks with the tone below which each is printed. A new subject means new recipes and a new layout, about five looks each.
- Look for photographs against a plain sky or water. 1000 pixels are enough.
- Give neighbours different inks: gold before gold is lost.
- Openverse was closed for the day and Commons' API answered 429; the Commons search page worked. Photographs marked flickr.com in `credits.json` were found by a program's search of Flickr, which its robots.txt forbids: not to be repeated; `find.py` no longer can.
- Three photographs used are CC BY-SA (`margna2`, `larchD`, `larchE`): the picture must carry that licence, or they are replaced. Sources in `credits.json`.
- The person is a stranger from a CC BY photograph, reduced to a few shapes but perhaps known to friends: replace before publishing.
