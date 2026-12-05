# Rubric for q-site-landing (kind: app)

Task: a one-page phone-first website for a neighbourhood bakery from a brief and camera photos: hours, directions, call and order.

Score each criterion 0–10. Anchors describe 2, 5 and 8; 10 is reserved for work an expert could not improve.

## 1. Correctness
- **2:** The main feature fails or loses data; errors in the console.
- **5:** The main flows work, but one asked-for feature misbehaves (a wrong count, a state lost on reload).
- **8:** Every asked-for feature works on a phone, including after reload; no console errors.

## 2. Completeness, including what an expert adds unasked
- **2:** Only the core screen exists; asked-for parts are missing.
- **5:** Everything asked exists, nothing more (no empty states, no offline, no install icon).
- **8:** Everything asked plus the expected extras: empty and error states, works offline, installable, undo for destructive actions.

## 3. Robustness and edge cases
- **2:** Breaks on empty input, a long name, a reload or a day change.
- **5:** Handles the common cases; one edge case (midnight, time zone, duplicate entry, rotation) is wrong.
- **8:** Edge cases are handled on purpose: empty and very long input, date boundaries, offline, a second tab, rapid taps.

## 4. Usability on a phone (390 px)
- **2:** Needs zoom or horizontal scroll; tap targets are tiny; text is hard to read.
- **5:** Usable at 390 px but cramped, or one control is hard to reach or unlabeled.
- **8:** Thumb-friendly targets (≥ 44 px), readable contrast, labels for screen readers, nothing overflows.

## 5. Craft (design and code)
- **2:** Unstyled or inconsistent; code is one tangled block.
- **5:** Clean enough, but generic design or repeated code.
- **8:** A coherent visual system (spacing, type, colour, dark mode) and small, named functions with no dead code.
