# Cut paper in layers (card)

Pragser Wildsee under the Seekofel, early on a June morning. One height map and one colour map, 5,363 sheets in the phone picture, 7,809 in the wide one, lit once.

**Does well.** One hand from edge to edge, letters included, because everything passes through the same lamp: contact-sharp, distance-soft shadows, cut edges, fibre. The place is right without drawing skill, because outlines come from photographs (mountain, slope, eight photographs of trees, clouds, 200 pebbles) or are traced from them (boathouse, duck, thrower, larch twig). At phone size it reads at a glance; close up each thing is visibly made of parts.

**Water.** Turn the unlit colour map over, pull it apart with noise that is much wider than high, let lying slits open on the water's own paper (5 % far off, about half near), quantise into 11 papers, cut again. Tint light parts towards aqua. Untinted apricot rock looked like mud banks, and mixing it evenly with teal gave khaki.

**Failed.** Splitting the rock wall finely by light looked like peeling paint, and adding rock banks made it worse. What helped: morning shade put in by hand as six polygons (`SHADE`), then a coarse knife (blur 5, no piece under 1,500 square pixels). It is now calm, but the wall still knows less about rock than a hand would. Colour inlay by nearest colour was useless for the duck and is gone. Turning a photograph over to widen the desk picture showed at once as a face. SlimSAM on a point grid had no result after eight minutes on the busy machine; watershed on the dark gaps took seconds. The thrower has no face and stays a little doll-like. Trees keep some blobs. Close up, the mist sheet shows a blurred copy of what is behind it.

**Time.** Phone 54 to 72 s, desk 55 to 76 s, one core of a machine that was overloaded. Phone at 2 work pixels per picture pixel, desk at 1.5; at 1 it looks jagged but is enough for judging. Run: `python3 shed.py ../src/pebbles.jpg ../work/pebbles.pkl` once, then `python3 phone.py out.png 2`, `python3 desk.py out.png 1.5`.

**Keep.** `paper.py`: `Table`, `light`, `knife`, `tones`. `things.py`: `by_light`. `shed.py`: `stones`. `scene.py`: `reflect`, `pebbles`+`Ground`, `vellum`, `haze`, `skipstone`, `larch`, `streak`, `letters`. `find.py`: Flickr search by licence, numbered sheets, credits.

**Somebody else must know.** (1) Heights are a stage: a thing laid later replaces what is under it, so lay from far to near and give water and shore nearly the same height, or the shore throws a black band. (2) Low steps need weaker shadows, else every sheet has an ink outline. (3) Knife radius and smallest crumb decide between craft and filter: for this size 1.2 to 3 picture pixels and 50 to 1,500 square pixels. (4) People, animals and buildings: trace 10 to 25 polygons over a photograph, do not segment. (5) Coordinates are placed by hand in `phone.py` and `desk.py`; no code composes a picture.

Photographs and licences: `credits.json` (some CC BY-SA: derived pictures carry that duty). Font: Piazzolla, OFL.

The search program (make/find.py) asked Flickr, whose robots.txt forbids that; it is deleted and must not be rebuilt.
