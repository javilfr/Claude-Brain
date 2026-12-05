# Decisions

- 2026-12-05: Plain HTML/CSS/JS, no build step, so it can be hosted as static files (GitHub Pages) and installed as a PWA.
- Data lives in localStorage (key `habits-v1`) on the phone; `navigator.storage.persist()` asked so the browser does not evict it. Export/import JSON backup added because phone storage can be wiped.
- Offline via service worker, network-first with cache fallback (updates arrive when online).
- Current streak counts consecutive days ending today; if today is not marked yet, a streak ending yesterday still counts (you have until midnight).
- Marking: tap any of the last 7 days (to fix a forgotten day). Dates are local calendar days, DST-safe.
- Interface in Spanish.
