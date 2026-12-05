"""Graded hidden checks for q-app-habit: a phone habit tracker with streaks and offline use."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

out = Path(sys.argv[1]).resolve()
C = qlib.Checks()
app = qlib.find_index(out)
if app is None:
    for cid, w in [("add", 4), ("streak", 5), ("streak_pending", 3), ("unmark", 2), ("best", 3), ("persist", 4),
                   ("offline", 4), ("layout", 2), ("targets", 2), ("a11y", 2), ("install", 1), ("validation", 1), ("console", 2)]:
        C.add(cid, w, 0, "no index.html")
    C.emit()
    sys.exit(0)

with qlib.serve(app) as url:
    r = qlib.node(Path(__file__).with_name("browser.js"), url)
crash = r.get("crash", "")
C.add("add", 4, 1 if r.get("add") else 0, "habit added from the form" if r.get("add") else "could not add a habit " + crash)
C.add("streak", 5, (0.6 if r.get("streak3") else 0) + (0.4 if r.get("streak_seq") else 0), "streak counts 1, 2, 3 over three days")
C.add("streak_pending", 3, 1 if r.get("pending") else 0, "streak still 3 on a new day before marking")
C.add("unmark", 2, 1 if r.get("unmark") else 0, "marking today can be undone")
C.add("best", 3, (0.5 if r.get("reset") else 0) + (0.5 if r.get("best") else 0), "after a missed day: current 0, best 3")
C.add("persist", 4, 1 if r.get("persist") else 0, "habit and marks survive a reload")
C.add("offline", 4, 1 if r.get("offline") else (0.25 if r.get("sw") else 0), "reload works offline")
ov = r.get("overflow", 999)
C.add("layout", 2, 1 if ov <= 1 and r.get("viewport") else (0.5 if ov <= 1 else 0), f"overflow {ov}px at 390px")
C.add("targets", 2, (r.get("targets") or {}).get("share", 0), "tap targets >= 40px")
C.add("a11y", 2, (r.get("a11y") or {}).get("score", 0), str((r.get("a11y") or {}).get("parts")))
C.add("install", 1, 1 if r.get("manifest") else 0, "web app manifest linked")
C.add("validation", 1, 1 if r.get("empty_rejected") else 0, "a blank name is not added")
errs = r.get("errors") or []
C.add("console", 2, 1 if not errs and not crash else 0, "; ".join(errs)[:150] or crash)
C.emit()
