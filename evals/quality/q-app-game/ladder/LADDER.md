# Ladder for q-app-game

The browser checks fake the clock and seed `Math.random`, so two runs of the same output are identical; touch is sent as real touch events.

| Level | A | Defects added |
|---|---|---|
| L0 | 100.0 | Reference: full-screen canvas at device pixel ratio, hold-left/right touch and arrow keys, rising difficulty, DOM score and record, record in localStorage, restart by tap, pause button and auto-pause in the background, clamped frame time, no scroll or zoom. |
| L1 | 91.7 | Canvas at 1× (blurry on phones); no keyboard controls. |
| L2 | 83.3 | No pause when the app goes to the background; frame time not clamped (rocks jump after a stall). |
| L3 | 70.8 | Record not saved (session only); no difficulty curve. |
| L4 | 43.8 | Score drawn only on the canvas (not visible to the DOM or screen readers); no pause button; page can scroll and zoom during play (no `touch-action`, no `preventDefault`). |
