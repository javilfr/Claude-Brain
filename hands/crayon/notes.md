# Crayon lithograph: Lej da Segl (Lake Sils), Engadin, 14 October, nine in the morning

**What it is.** Everything is drawn as pressure on six stones (gold, rust, light blue, deep blue, warm grey, blue-black). Only `pull()` turns pressure into grain: each stone has its own tooth, its own small error of register, and all share the hand's tremble. No photograph is in it.
**True:** Piz da la Margna and the ridges from 46.4215 N 9.7455 E (terrain tiles, about 30 m), the sun at 116 deg, 13 deg high, which slopes it lights, snow above about 2380 m, woods below about 2130 m, haze by distance, the mirror (the waterline is where a standing eye has it, to about 8 px). The Maloja snake, the roll of cloud out of the pass, is a real thing of that valley. **Not true:** heights are stretched 1.25 (phone) and 1.08 (desk); snow and tree lines are my figures; the light is spread for contrast; the tongue of land with the house stands where the lake has a peninsula, but its shape, house and fence are invented, as are the gravel bar and the stacked stones.

**Does well.** One hand over everything, letters included, because everything passes the same press. Tones never go flat or plastic. Slopes, woods, clouds, gravel and rocks come from rules and carry any amount of detail. Six inks keep the colours together. Another season or lake is a matter of numbers and tones.

**Weak.**
- Person and bird are outlines I set by eye. They are the least alive things here; the girl is a picture-book figure, a bit stiff. Free photographs of a throw could not be had (Commons and Openverse both throttled), so her pose is from knowledge, not from looking.
- Far heights are soft: 30 m data has no cliffs. The crags are noise combed along the fall line.
- Mid tones in three or more inks turn to confetti (golden woods in the water). `sheet.even` smooths the light inks there; it helps, it does not cure.
- Grain is fixed in pixels: scaled to other sizes it can shimmer. Print each size anew.
- The larch twigs hang rather evenly. Stone pine and spruce are close in shape at phone size.
- The small line is in Federo, whose t can read as f; a plainer face would be safer for buttons.

**Time.** Phone 55 to 101 s, measured with other studios on the same machine; desk 159 to 212 s, never timed alone. `python3 make/scene.py phone desk`.

**Keep.** `press.py` whole (Sheet, lay, line, pull, lic, noise); `panorama.py` (panorama, sun, light); `land.py` (range_, cloud, mirror); `things.py` (rock first, then larch, arve, spruce, birch, house, larch_branch, letters); in `scene.py` sky, shallows, bed, cutout + reflect, snake, headland.

**To know.** Draw from far to near; `lay` wipes what lies below unless `over=True`. Group tones widely first (the woods became good only when gold and dark stood in large patches), then let the grain do the detail. Pressure above 1 is ink: use it for letters and points. Keep reflected bright bands away from faces.
