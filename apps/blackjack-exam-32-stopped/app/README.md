# Third Base

A trainer for blackjack basic strategy, made for the tables in `data/rules.json`: six decks, dealer stands on 17, double after a split, late surrender. It needs no server and no build; the folder is the site.

- `js/strategy.js` the chart, `js/words.js` the reasons, `js/game.js` the deal, the rules and what comes back when.
- `tools/odds.mjs` works the odds out from the shoe into `data/odds.json`; `npm test` holds the chart against them.
- `tools/play.mjs` plays the app in a browser and compares it with a second reckoning.
- `studio/` holds the programs that drew the pictures; `tools/join.mjs` brings their pictures in. Changed rules mean new odds, a new chart, new sentences and a new print on the cloth.
- Sources: `credits.html`.
