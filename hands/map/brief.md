# `map.py`: any region of the earth as something made by hand

`loved-phone.png` and `loved-desk.png` in this folder show a page whose map was judged the best drawing of its trial: a wall map cut out of layered card, land in white sheets along true heights, sea in blue ones along true depths, real pins with real shadows, threads. The code that made it stands in `TRIALS/looks/exam-8-jobs-newest-1-1798002558/main/tools/` (card.py, coast.py, land.py, places.py). Every chat that needs a map writes such code anew, for hours, or takes a flat one. Make one tool of it that anybody can call for any region, and make the result better than that picture.

## The tool

One file, `map.py` in this folder (Python 3 with numpy, scipy, Pillow; cv2 and shapely may be there: do without them or fetch them quietly with pip), later `kits/look/map.py`. Its head comment is its whole manual, in the manner of `BRAIN/kits/look/town.js` (read lines 1 to 60 of it): what one calls, what one gets, every option in one line, what it cannot do. Called like this:

    python3 map.py "49.5,-3 to 63,22" out '{"size":[1170,1500],"hand":"card"}'      a region by two corners
    python3 map.py "Bremen 53.08,8.80; Bergen 60.39,5.32; Aarhus 56.16,10.20" out …   the region that holds these places, with a margin
    … '{"try":[{"hand":"card"},{"hand":"relief"},{"hand":"print"},{"hand":"antique"}, …]}'   up to eight variants, small, numbered on one sheet try.png
    … '{"views":{"opening":{},"desk":{"size":[2880,1800]},"south":{"region":"…"}}}'            each in full, in a folder of its own

It writes `map.png` and `map.json`. In `map.json`: everything a page needs to put any latitude and longitude on the picture (and a tiny function for it, usable in Python and in a browser), the places given with their pixel, their height and whether they lie on land, the depth of each sheet, the light's direction as an angle and the shadow's offset for each pixel of height, so that a pin set by the page throws its shadow like the rest; free areas (large calm parts of sea or plain, as boxes) where words can stand.

Data: heights and sea depths from `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png` (metres = R·256 + G + B/256 − 32768; negative is sea); coasts, lakes, rivers, borders, main roads, railways, woods, ice and built-up land from the vector tiles that `BRAIN/kits/look/town-tiles.js` already reads (see there which server and how it decodes; port what you need), or from Natural Earth. What was fetched once is kept in `~/.cache/map`. It must work from a county (30 km across) to a continent (4,000 km), over the sea, islands and both hemispheres, with a projection that does not distort a northern country (say which).

## The hands

Each has to look as if a very good craftsman had made exactly this region.

- **card** first: stacked sheets with a knife's calm outlines (islands and pinholes below a size dropped, edges antialiased, never a staircase), the thickness of each sheet visible, a lit white cut edge towards the lamp, soft and sharp shadows together that grow with the height, a hint of paper fibre and tiny differences of tone from sheet to sheet, sea in four to six stacked blues along true depths, rivers and lakes let into the card, borders as scored lines. Colours can be chosen (land, sea, water, wood). Hills must not look like crumbs: choose thresholds and smoothing by the scale of the map.
- **relief**: the Swiss manner (Imhof, swisstopo): warm light from the north-west, cool shade, tones by height, rock drawn as rock, ice, woods, lakes and rivers fine and clear, haze in the valleys. For walks and mountains.
- **print**: a poster in four to six inks: flat land, relief only by carved strokes along the fall lines, water lines along the coast, woods as marks.
- **antique**: a copperplate map: hachures along the slope (Lehmann), coast with water lining, paper, one ink, thin colour along the borders.

## How to work

Start with what is there, make `card` equal to the loved picture for its region, then better, then other regions: the North Sea of the picture, Costa Rica, the Bernese Alps at 80 km across, the Aegean, Lofoten, Patagonia, one flat country. Look at each result as a whole and at double size, beside the loved picture, and change what is worst. Then the other hands, one after the other; a hand that does not reach the level of a printed map one would hang on a wall is left out, and you say so. Try at a third of the size; set `OMP_NUM_THREADS=1`, others share the four cores. A full phone picture should take well under a minute of computing, the sheet of tries too.

Hand back: `map.py`; `show/` with one full picture for each hand and region that is good (name: region-hand.png); `notes.md`, half a page: what is good, what is not, seconds, what somebody has to know. You have about an hour and a half; save each good state before you go on.
