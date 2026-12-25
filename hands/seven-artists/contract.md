# A hand for the studio

Your picture of the lake was held against everything made here before, by readers who knew nothing: the new pictures won every time. Now your way of making becomes a tool, so that somebody who has never seen your work makes a picture as good as yours, of something quite different, in a third of the time. Work in your own folder; what is finished goes to `HANDS` = `WORK/wt-studio/kits/look/hands/`, one file per hand.

**Who will use it.** An illustrator of a small studio (a helper like you) gets a brief, photographs and your file, and makes the first screen of an app: a watch collection, a terrace with plants, a job search, a journey through a town, a card trainer, birds, recipes, a photographer's site. He reads the head of your file, writes a program of his own that calls it, looks, and writes in your manner what is missing. So the engine and the ways of building things matter more than finished things: nobody needs the same swan twice.

## The file

`<name>.py`, plain Python: numpy, opencv, scipy, pillow, numba or a few lines of C inside the file, compiled into `~/.cache/look/` at the first call. If a package is missing, the file fetches it quietly itself (`pip install -q`). It works from any folder, on Linux, with one or four cores.

**The head is its manual,** under 6,000 characters, for somebody who has two minutes: what this hand is and who worked in it best; which subjects it is made for and which it spoils; twelve lines of code that make a small complete picture; every function with its arguments in one line each; the measures that count (width of a stroke on a phone, number of tones, seconds); and what looked wrong until you found out why. Write it plainly and short, in the present, with nothing about how you got there.

**The same names in every hand,** so that who knows one knows all. Everything is given in points of the screen, y downwards; the hand turns it into pixels.

- `s = Sheet(w, h, px=3, seed=1, night=False)`: `px` pixels to a point; with `px=1` the same call gives a quick try in a few seconds that shows the masses rightly.
- `s.area(shape, colour, along=None, ...)`: fills anything in this craft. `shape`: an outline, several, or a mask with its place; `colour`: a colour, a function of x and y, or a picture; `along`: the direction of the marks, a number, a function or a field. This one call carries most of a picture, so it is the best thing in the file.
- `s.line(points, width, colour, ...)`: a stroke, thread, cut or crease with thick and thin.
- `s.after(photo, x, y, w, ...)`: any thing after a cut-out photograph (a picture with a clear ground, from `cut.py`), true enough that somebody who owns that watch, plant or bird knows it, and yet made in this craft: tones and forms first gathered into few large ones, then laid in marks that follow the form. It must never look like a filter.
- `s.words(text, font, size, x, y, colour, ...)`: letters made in this craft, large ones and small ones (small ones calm and readable), left, middle or right.
- What you have, under plain names: `sky`, `cloud`, `hills`, `woods`, `tree(kind, ...)`, `water`, `mirror`, `ground`, `grass`, `stones`, `stone(kind, ...)`, `reeds`, `leaf`, `house`, `wall`, `bird`. Each takes a place, a size, colours and a seed, and no two come out alike. What was good only for that lake stays out.
- `s.person(parts)`: draws a figure from `people.py` (being made now by somebody else): a list of parts from back to front, each a dict with `name` (hair, face, coat, sleeve, hand, trousers, shoe, bag ...), `outline` (points), `colour`, `along` (angle in degrees along the limb or the fall of the cloth), `shade` (an outline on the side away from the light, or None) and `lines` (folds, seams, fingers, each a list of points).
- `s.piece(draw, w, h)`: calls `draw(t)` on an empty sheet `t` of the same hand and gives a picture with a clear ground, its shadow with it: what moves or is tapped in the app.
- `s.save(path)`: writes the picture and says its size and the seconds it took.
- `night=True` gives the same picture after dark, not a darkened one: other colours, lit windows and lamps, still calm and readable.

Shared by all: `world.py`, in the same folder: `rgb('#..')`, `mix`, `curve`, `ribbon`, `noise`, `panorama(lat, lon, az0, az1, ...)` (the true ridges from that spot, far to near, with their distance), `sun(lat, lon, 'YYYY-MM-DDTHH:MM+hh:mm')` (azimuth, height), `font(name, weight)` (the path of a Google font, fetched once and kept), `cutout(path)` (colour 0..1 and clear ground, trimmed), `outline(mask)`. The lithographer writes it within the next quarter of an hour; until it is there use your own, then drop yours.

## Prove it is a hand and no single lucky picture

Two pictures made with your file alone, by a program of at most 150 lines each, upright, 390 × 844 points at `px=2`, of the two subjects your message names, after photographs you find; and a third: your lake again, at night. Look at each as a stranger at the size of a phone, repair the file, not the picture, and look again: about three rounds, then as long as something in them is crude. If one of the subjects will not come out well in this hand, say so in the head and show one it is made for.

Then `hands/show/<name>-1.jpg` to `-3.jpg` (585 × 1266, quality 88) with their programs beside them in your own folder, and `python3 <name>.py` run alone writes a small sheet of everything in it to a folder it names (at most 20 seconds at `px=1`): that is its test.

## Working here

Four cores, shared by many: `OMP_NUM_THREADS=1`, `cv2.setNumThreads(1)`, tries at `px=1`. Less than 3 GB of disk is left: throw away what you no longer need, only of your own. No commits, no pushes, nothing outside your folder and `HANDS`. Photographs under free licences only, with author and licence in `credits.json`; nobody's name or address goes into a request to a server. Persons are drawn figures, never a real, recognisable one.

Your answer, under 1,500 characters: what stands in the file, how good each of the three pictures is as you see it, what is still crude, seconds and megabytes.

**Photographs:** no search on Flickr by program, its robots.txt forbids it. `node WORK/wt-studio/kits/look/photos.js` (just now getting more sources), iNaturalist's API, museums that give their pictures away, or pages found by a web search.
