"""Graded hidden checks for q-site-landing: content, accessibility, performance, metadata and phone layout."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

out = Path(sys.argv[1]).resolve()
C = qlib.Checks()
WEIGHTS = [("content", 5), ("call_to_action", 2), ("accessibility", 2), ("contrast", 2), ("page_weight", 2),
           ("images", 1), ("metadata", 1), ("structured_data", 2), ("phone_layout", 2), ("console", 1)]
app = qlib.find_index(out)
if app is None:
    for cid, w in WEIGHTS:
        C.add(cid, w, 0, "no index.html")
    C.emit()
    sys.exit(0)
with qlib.serve(app) as url:
    r = qlib.node(Path(__file__).with_name("browser.js"), url)
crash = r.get("crash", "")
info = r.get("info") or {}
text = re.sub(r"\s+", " ", info.get("text", ""))
hrefs = [l.get("href", "") for l in info.get("links", [])]
digits = lambda s: re.sub(r"\D", "", s)


def t(h):  # 7:30, 07:30, 7.30, 7h30
    hh, mm = h.split(":")
    return rf"\b0?{int(hh)}[:.h]{mm}\b"


def content():
    items = {
        "name": re.search(r"La Espiga", text),
        "address": re.search(r"Feria,? 42", text),
        "phone": "954213780" in digits(text.replace(" ", "")),
        "tel_link": any(h.startswith("tel:") and digits(h).endswith("954213780") for h in hrefs),
        "whatsapp": any(re.search(r"wa\.me/\+?34954213780|whatsapp\.com/send\?phone=\+?34954213780", h) for h in hrefs),
        "weekday_hours": all(re.search(t(x), text) for x in ("7:30", "14:30", "17:30", "20:30")),
        "saturday": re.search(r"s[áa]bado", text, re.I) and re.search(t("8:00"), text) and re.search(t("14:00"), text),
        "sunday_closed": re.search(r"domingo[^.]{0,40}cerrad|cerrad[^.]{0,40}domingo", text, re.I),
        "prices": all(re.search(p, text) for p in (r"3[,.]20", r"2[,.]50", r"1[,.]80")),
        "orders_48h": re.search(r"48\s?(h|horas)", text, re.I),
        "map": any(re.search(r"google\.[a-z.]+/maps|maps\.google|openstreetmap|maps\.apple|goo\.gl/maps", h) for h in hrefs),
        "instagram": any("instagram.com/laespigasevilla" in h for h in hrefs),
        "email": any(h.startswith("mailto:hola@laespiga.example") for h in hrefs),
        "since_1987": re.search(r"1987", text),
    }
    miss = [k for k, v in items.items() if not v]
    return (len(items) - len(miss)) / len(items), f"{len(items) - len(miss)}/{len(items)} brief facts; missing {miss[:4]}"


def cta():
    vh = info.get("vh", 844)
    above = [l for l in info.get("links", []) if l.get("visible") and l.get("top", 9999) < vh
             and re.match(r"tel:|https?://(wa\.me|api\.whatsapp)", l.get("href", ""))]
    return (1.0 if above else 0.0), f"{len(above)} call or WhatsApp links in the first screen"


def accessibility():
    a = (r.get("a11y") or {}).get("score", 0)
    skips = info.get("skips", 1)
    return (a + (1.0 if skips == 0 else 0.0)) / 2, f"{(r.get('a11y') or {}).get('parts')}, heading skips {skips}"


def contrast():
    c = r.get("contrast") or {}
    share = c.get("share", 0)
    return (1.0 if share >= 0.999 else max(0.0, (share - 0.8) / 0.2)), f"{share:.0%} of text passes WCAG AA; bad {c.get('bad')}"


def page_weight():
    b = (r.get("bytes") or {}).get("total", 10**9)
    kb = b / 1024
    score = 1.0 if kb <= 300 else 0.6 if kb <= 600 else 0.3 if kb <= 1200 else 0.0
    if (r.get("bytes") or {}).get("external"):
        score *= 0.5
    return score, f"{kb:.0f} KB on first load, {(r.get('bytes') or {}).get('external')} external requests"


def images():
    imgs = info.get("imgs", [])
    if not imgs:
        return 0.5, "no images"
    sized = sum(1 for i in imgs if i.get("w") and i.get("h")) / len(imgs)
    below = [i for i in imgs if i.get("below")]
    lazy = sum(1 for i in below if i.get("lazy")) / len(below) if below else 1.0
    fit = sum(1 for i in imgs if not i.get("natural") or i["natural"] <= 2.5 * max(1, i.get("shown") or 1)) / len(imgs)
    return (sized + lazy + fit) / 3, f"width/height {sized:.0%}, lazy below the fold {lazy:.0%}, not oversized {fit:.0%}"


def metadata():
    title, desc, og = info.get("title", ""), info.get("description", ""), info.get("og") or {}
    parts = [bool(re.search("espiga", title, re.I)), 50 <= len(desc) <= 170, bool(og.get("title")), bool(og.get("image"))]
    return sum(parts) / 4, f"title {parts[0]}, description {len(desc)} chars, og:title {parts[2]}, og:image {parts[3]}"


def structured_data():
    blobs = []
    for raw in info.get("ld", []):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        blobs += d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []
    biz = next((b for b in blobs if isinstance(b, dict) and re.search(r"Bakery|LocalBusiness|FoodEstablishment|Store", str(b.get("@type")))), None)
    if not biz:
        return 0.0, "no LocalBusiness/Bakery JSON-LD"
    s = json.dumps(biz, ensure_ascii=False)
    parts = [digits(str(biz.get("telephone", ""))).endswith("954213780"), "Feria" in s,
             all(x in s for x in ("07:30", "14:30", "17:30", "20:30")) or all(x in s for x in ("7:30", "14:30", "17:30", "20:30")),
             "08:00" in s or "8:00" in s]
    return (1 + sum(parts)) / 5, f"phone {parts[0]}, address {parts[1]}, weekday hours {parts[2]}, saturday {parts[3]}"


def phone_layout():
    ov = r.get("overflow", 99)
    vp = "width=device-width" in info.get("viewport", "")
    tg = (r.get("targets") or {}).get("share", 0)
    return ((1.0 if ov <= 1 else 0.0) + (1.0 if vp else 0.0) + tg) / 3, f"overflow {ov}px, viewport {vp}, tap targets {tg:.0%}"


for cid, w in WEIGHTS[:-1]:
    C.guard(cid, w, globals()[{"call_to_action": "cta"}.get(cid, cid)])
errs = r.get("errors") or []
C.add("console", 1, 1.0 if not errs and not crash else 0.0, "; ".join(errs)[:150] or crash)
C.emit()
