# Skipping Stones

A small game for the minutes one waits: pick up a stone, flick it over the lake with the thumb. Open `index.html` from any web server; there is no build step.

- `src/physics.js` how a stone skips, and how the thumb becomes a throw. No dice: the same throw always ends the same way.
- `src/lake.js` the stones of the beach, the places along the shore, the hours of the day.
- `src/game.js`, `src/water.js`, `src/map.js` the lake, its surface, and the map with the ten best throws; `src/figure.js` the stone from the side, in flight and in the figure beside a best throw.
- The shore follows the date: a winter printing from December to February (in the south from June to August), summer for the rest. `?season=winter`, `?hour=evening` show another one.
- `draw/` the plates are drawn by this code and printed into `art/`: `node draw/print.mjs [bank,back,beach,lilies,lilies2,front,map,mapwide,stones,icon] [morning,day,evening,night] [scale] [folder] [summer,winter]`.
- `node --test tests/unit.test.mjs` checks the physics, `node tests/play.mjs` plays the game in a browser.

A new stone: one line in `STONES` (`src/lake.js`), its outline and marks in `pebble` (`draw/scenery.js`) and in `MARK` (`src/figure.js`), its name in `sw.js`, then print `stones`.

Typeface: Old Standard TT by Alexey Kryukov, SIL Open Font License (`fonts/OFL.txt`).
