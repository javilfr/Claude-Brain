# How the site is made

`site/` is published as it is. `python3 tools/build.py` makes it out of `data/photos.json` (Ilse's words and facts), `data/wall.json` (how each picture hangs) and `photos/`.

## A new photograph, told in the chat
1. Put the file in `photos/`, full size.
2. Add its record to `data/photos.json`, in Ilse's words, with every fact given. A fact that was not given is asked for in the answer, never invented.
3. Look at the picture and add its entry to `data/wall.json`: `horizon` (0 top edge, 1 bottom, `null` none), `size`, `gap`, `short`, `alt`. Without an entry it hangs with careful defaults.
4. `python3 tools/build.py && python3 tests/test_site.py`, look at its place on the wall and at its page on phone and computer, release.

A new series needs a record under `series`, its three colours in `tools/style.css` (taken out of its photographs), and its maps.
A place beyond the edge of a map: draw `tools/maps/<series>-phone` and `-desk` again with the brain's `kits/look/map.py`, hand `print`; the region, inks and size are in their json, colours as in `style.css`.

The idea: one wall, and the horizon of every picture hangs on the same line. Pictures of sky hang high, pictures of rock hang low, and her words stand in the space this leaves. Photographs are never cropped, except the opening on the phone.
