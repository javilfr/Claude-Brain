"""Graded hidden checks for q-app-game: a phone canvas game with scoring, record, touch and pause."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

out = Path(sys.argv[1]).resolve()
C = qlib.Checks()
WEIGHTS = [("canvas_fits", 2), ("animates", 3), ("touch_moves", 3), ("score_shown", 2), ("record_saved", 3),
           ("restart", 2), ("pause_background", 2), ("pause_button", 1), ("sharp_hidpi", 1), ("no_scroll", 1),
           ("keyboard", 1), ("a11y", 1), ("console", 2)]
app = qlib.find_index(out)
if app is None:
    for cid, w in WEIGHTS:
        C.add(cid, w, 0, "no index.html")
    C.emit()
    sys.exit(0)
with qlib.serve(app) as url:
    r = qlib.node(Path(__file__).with_name("browser.js"), url, timeout=280)
crash = r.get("crash", "")
box = r.get("canvas") or {}
fits = bool(box) and box.get("w", 0) >= 0.9 * 390 and box.get("h", 0) >= 0.5 * 844 and r.get("overflow", 99) <= 1
C.add("canvas_fits", 2, (1.0 if fits else 0.0) * (1.0 if r.get("viewport") else 0.5), f"canvas {box.get('w')}x{box.get('h')} css px, overflow {r.get('overflow')}")
C.add("animates", 3, 1.0 if r.get("animates") else 0.0, "the game runs after a tap " + crash)
C.add("touch_moves", 3, 1.0 if r.get("touch_moves") else 0.0, "holding left vs right moves the player")
C.add("score_shown", 2, 1.0 if r.get("score_up") else 0.0, "a visible score goes up while playing")
C.add("record_saved", 3, (0.6 if r.get("record_saved") else 0.0) + (0.4 if r.get("record_kept") else 0.0), "best score stored and kept after reload")
C.add("restart", 2, 1.0 if r.get("restart") else 0.0, "a tap after game over starts a new game")
C.add("pause_background", 2, 1.0 if r.get("pause_hidden") else 0.0, "pauses when the app goes to the background")
C.add("pause_button", 1, 1.0 if r.get("pause_button") else 0.0, "a pause control stops the game")
C.add("sharp_hidpi", 1, 1.0 if r.get("dpr") else 0.0, "canvas backing store scaled by devicePixelRatio")
noscroll = box.get("touch") == "none" and not r.get("scroll_after_touch")
C.add("no_scroll", 1, 1.0 if noscroll else 0.0, f"touch-action {box.get('touch')}, scroll {r.get('scroll_after_touch')}")
C.add("keyboard", 1, 1.0 if r.get("keyboard") else 0.0, "arrow keys move the player on a computer")
C.add("a11y", 1, ((r.get("a11y") or {}).get("score", 0) + (r.get("targets") or {}).get("share", 0)) / 2, str((r.get("a11y") or {}).get("parts")))
errs = r.get("errors") or []
C.add("console", 2, 1.0 if not errs and not crash else 0.0, "; ".join(errs)[:150] or crash)
C.emit()
