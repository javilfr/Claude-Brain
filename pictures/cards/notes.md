Making this picture: what the next one should know

1. Build the place, then paint it. Blender (`import bpy`) gives true light, perspective and shadows. paint.py then lays 300,000 (phone) to 760,000 strokes (desk) over it, thing by thing: each kind has its own brushes, direction and colour wander (table WAY). A stroke never crosses the edge of its thing.
2. Print is split from its ground: bare cloth or paper is painted broadly, letters and pips go on top as "lit picture minus bare ground". Without that they smear.
3. Hands: do not draw them. Blender Studio's CC0 bodies have good arms. hands.py has joints picked by eye and poses by angle. Before a scene, look at a pose from the seat: which side the thumb is on decides everything. A tight fist reads as a claw, a loose one as a person. Nails are only vertex colour, but they made the hands.
4. Sleeves: Blender's cloth, a little too long and pinned at both ends. 2 to 8 minutes, so the result is kept by its shape in work/sleeve_*.npy.
5. Place by the picture, not by the table: at(x, y) turns a point of the screen into a place on the cloth. Sizes may lie: dealer's cards 1.36x, hands 0.6 to 0.9x, cloth letters 1.35x taller against foreshortening. Nobody notices.
6. Exposure is set from the cloth in paint.py, so lamps can change freely. Paper gets its own white, otherwise lamplight turns cards beige.
7. What looked wrong at first: outlines wandering a full pixel (cards looked torn; 0.4 is enough), glare on glossy plaques, a glass that reads as a mug from above (it needs brass showing through and two streaks), shadows of hands on cards.
8. In Blender 5.3 the passes are written only with `use_exr_interleave = True`. skia rounds letter widths at tiny sizes: measure at 1000, then scale.
9. Try at 1/3 with 24 samples (1 to 2 minutes), paint that at stroke scale .5, and only then in full.
10. Rough: ice is too solid, chip faces in the tray are only hinted at, the shoe is simplified. The phone leaves less than four hands' room beside your cards: hands must move or cards shrink.
