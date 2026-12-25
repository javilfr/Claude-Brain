# Plants: a terrace, and which plant is thirsty today

**The request, written for this trial:** "New part for the archive: the plants on my terrace, my list is in data/plants.json. I want to see at a glance which one needs water today, and each gets its own page. When I water one or get a new one I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded."
("Tell you here" is a chat: the app has no button for watering, no form, nothing to add.)

**Hand:** gouache, `LOOK/hands/paint.py`. Decided.
**Place:** decided: the terrace itself, seen as he sees it with the can in his hand, with the south corner and the west wall. The three studies are three views of THIS place, not other places.

## Who looks
- He, on the terrace in the morning, phone upright in one hand, the can in the other, low sun, two seconds: which one first? Then a tap on that plant.
- He, in the evening on the sofa with the phone, dark: tomorrow's, and the page of the aloe because somebody asked how old it is.
- He at the computer, wide, with minutes: looks for each of his nine and finds the one lemon.
- A friend he hands the phone to: "that one has nine children in other people's kitchens".

## The nine, each itself, at true height against each other (cm)
1. Aloe (Aloe vera), 55, on the step, half shade. The oldest, since 2012. Offsets at its foot.
2. Swiss cheese plant (Monstera deliciosa), 210, INSIDE, beside the terrace door: seen through the open door, its newest leaf turned away from the window.
3. Bougainvillea (B. glabra), 320, the whole west wall. The large loud thing of the picture, magenta bracts on white wall.
4. Lemon tree (Citrus limon), 165, south, in the big clay pot. EXACTLY ONE lemon hangs on it, never two.
5. Bird of paradise (Strelitzia reginae), 140, in the south corner, full sun. No flower open now (its three came in a February): at most a bud.
6. Lavender (L. angustifolia), 45, pot on the railing, cut back hard: a tight grey-green cushion, no bloom.
7. Geranium (Pelargonium zonale), 38, pot on the railing. RED flowers.
8. Passion flower (Passiflora caerulea), 280, climbs the drainpipe with tendrils. One blue-white flower at most.
9. Caper bush (Capparis spinosa), 60, grows out of a crack in the wall below the railing, by itself, no pot. Never watered.

Also there: the watering can (his; it is what the app is about), a tap or a full bucket, terracotta floor tiles with wet dark patches where somebody has just watered, the step, the open door, the drainpipe, the railing and the view of sky over it, saucers, a pair of secateurs, perhaps a sparrow. Nobody knows which town: no landmark, no sea, no name of a place. No person's face; his own hand with the can at the lower edge is allowed.

**Hour and month:** late December, about nine in the morning, low clear sun from the south-east, long shadows across tiles and wall. Mild, southern, white walls.

## How it shows what is thirsty (the heart of it)
Which are thirsty changes every day; any of the eight can be. It must be seen in two seconds without reading, on the plant itself, and be calm when none is. So every one of the eight has two states: **fine** (upright, earth dark and damp, a wet ring under the pot) and **thirsty** (leaves hang, earth pale and cracked, and something one spots from arm's length: your idea, a true thing of this terrace, the same for all eight, e.g. what the can has to do with it). The caper has one state. The **watering can** is a piece of its own that the app stands beside the plant that has waited longest.
On 24 December: thirsty are aloe (since two days), bougainvillea and lemon tree (since yesterday), Swiss cheese plant (today). Fine: geranium and passion flower (tomorrow), bird of paradise (27th), lavender (29th), caper (never). **Draw this day as the whole picture.**
Beside each plant its name must be readable or quickly found: real text the app sets, so leave a quiet spot at each, best on a thing there (a plant label of wood or slate stuck in the earth, chalk on the pot, on the wall).

## Words in the picture
The name: **Plants**, once. The line for today, two short lines of real text the app changes every day; longest: "Four want water. The aloe first, it has waited two days." When none: "Nobody is thirsty. The geranium tomorrow." Choose a typeface from Google Fonts with an open licence and put its woff2 file in your folder (the app loads nothing from another server).

## What lives, as pieces, for phone, desk and the night of both
`aloe monstera bougainvillea lemon strelitzia lavender passion geranium` with `.fine` and `.thirsty`; `caper.fine`; `can.stands`; `name`. Everything else is ground. Each plant is tapped to open its page: at least 44 points of it free. He gets new plants: one free spot on the terrace where a pot could stand (`new.fine`, `new.thirsty`: a plain clay pot with fresh green shoots, not in the whole picture).

## Program
Each plant is ONE function (state, height, night) that can be called again large, alone, for its own page. Draw each after photographs: the sheets are in `/tmp/plants/photos` (made by `photos.js`, numbered; look at them first).

## The other views (a colleague draws them later out of your program)
One page for each plant, upright and wide: that plant large, at its own spot of the terrace, with what only it has: the strelitzia with the three flowers of that February; the monstera whose new leaf turns from the window; the bougainvillea and the forgotten can; the lemon tree with the one lemon; the lavender when the bees have finished; the passion flower on its one day; the aloe with nine small pots; the geranium, red; the caper in its crack, with nobody touching it. His note stands on it as the large words.

## Money
This whole app has a small fixed budget. Work in few calls, view few sheets, small ones (`world.py look`), and no picture opened at full size.
