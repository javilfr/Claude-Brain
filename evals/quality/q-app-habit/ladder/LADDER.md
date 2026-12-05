# Ladder for q-app-habit

Each level is the previous one plus the defects listed. A scores from `checks/check.py` (weighted share of hidden checks):

| Level | A | Defects added |
|---|---|---|
| L0 | 100.0 | Reference: local-day dates, a streak that stays alive until the day ends, best streak, undo for delete, offline service worker, manifest, labelled 48 px controls, dark mode. |
| L1 | 91.4 | The current streak drops to 0 on a new day until today is marked (edge case); dark mode removed (design). |
| L2 | 78.6 | Marking today cannot be undone; a blank name is accepted; deleting has no undo (missing expected element). |
| L3 | 60.5 | No service worker or manifest (offline and install missing); 30 px and 24 px tap targets. |
| L4 | 53.2 | Best streak no longer shown; the input and icon buttons lose their accessible names; a long name and a 280 px minimum input width overflow the 390 px screen. |
