# Notes for the next picture maker

**Run it.** In `make/`: `python3 picture.py phone 3 2 ../phone.png`, `python3 picture.py desk 2 2 ../desk.png` (pixels per point, oversampling). Needs numpy, opencv, scipy, gcc. `python3 picture.py one aloe` draws one thing alone.

**Another view.** Copy the dict `PHONE` or `DESK` in `picture.py`: eye, yaw, focal length, horizon, and where each thing stands. Metres; x east from the west wall, y north from the south parapet. Keep `SUN`, the colours and the pen as they are.

**Order that worked.** Boxes in place first, then the light, then single plants in close-up, words last. Trials at 1 pixel per point show composition; faults of drawing show only at final size, cropped twice as large.

**What cost most time**
- A plant is known by its outline. Turn every leaf so that the outline is clear against something plain; a true but tangled plant reads as a green lump.
- A mass of flowers needs cushions with a light and a dark side. Even noise reads as carpet.
- Give the one thing that counts (the lemon, the rolled leaf) a quiet ground. An orange tile behind the lemon looked like a second fruit. Leaves in front of the rolled leaf had to go.
- Shadows of things outside the picture hold the floor together. Two washes, not three: a third turned to stains.
- Pen lines thinner with distance and broken in sun; otherwise the town comes forward.
- Straight limbs, rails and rods look like a machine: bend them all slightly.
- A person from behind is read by hat, straps, elbow and soles. Build them as a body in the same space, then the light fits by itself.
- Check hidden things on purpose: after each move, ask of every item in the brief whether it can still be seen.

**Words.** `letters.py` is a stroke alphabet; text is in `words` in the view. The phone line is broken by hand in two rows; keep each row under about 25 letters. After changing it, run `python3 check.py` in `make/`: it measures 16 pt to the edge and 8 pt to anything drawn, and the tail of the p in "Caper" to the line below.

**Look as a stranger.** Put the picture at true size beside the examples; that shows more than any zoom. Then change only the worst thing.

**Invented, not known:** town, pots, railing, clothes. Sun height was estimated, not calculated from an almanac.
