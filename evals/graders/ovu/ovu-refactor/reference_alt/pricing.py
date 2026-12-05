"""Order pricing (alternative layout). Money is integer cents."""
from dataclasses import dataclass

_COUNTRIES = frozenset(("US", "DE", "FR"))


@dataclass
class Line:
    sku: str
    category: str
    qty: int
    unit_cents: int

    def gross(self):
        return self.unit_cents * self.qty

    def bulk_discount(self):
        pct = 20 if self.qty >= 50 else 10 if self.qty >= 10 else 0
        return (self.gross() * pct + 50) // 100

    def net(self):
        return self.gross() - self.bulk_discount()


def parse_line(item):
    sku = item.get("sku")
    qty, unit = item.get("qty"), item.get("unit_cents")
    if not isinstance(qty, int) or qty <= 0:
        raise ValueError(f"bad qty for {sku}")
    if not isinstance(unit, int) or unit < 0:
        raise ValueError(f"bad price for {sku}")
    return Line(sku, item.get("category", "general"), qty, unit)


def tier_discount(subtotal, tier):
    rate = {"gold": 0.05, "silver": 0.02}.get(tier, 0)
    return round(subtotal * rate) if rate else 0


def coupon_discount(code, base, subtotal):
    if code is None:
        return (0, None)
    if code == "SAVE10":
        return (min(round(base * 0.10), 2000), None)
    if code == "FLAT500" and subtotal >= 3000:
        return (500, None)
    if code == "FLAT500":
        return (0, "FLAT500 needs 3000 subtotal")
    return (0, f"unknown coupon {code}")


def allocate(total, weights):
    n, denom, parts = len(weights), sum(weights), []
    for w in weights[:-1]:
        parts.append(total * w // denom if denom else 0)
    parts.append(total - sum(parts))
    return parts if n else []


def tax_rate(country, category):
    if category == "grocery" and country == "US":
        return 0.0
    base = {"US": 0.08, "DE": 0.19, "FR": 0.2}.get(country, 0.0)
    if category in ("book", "grocery") and country in ("DE", "FR"):
        return 0.07 if country == "DE" else 0.055
    return base if country in _COUNTRIES else 0.0


def shipping_cents(method, net_total, categories):
    if method == "standard":
        return 0 if net_total >= 5000 else 500
    if method == "express":
        extra = 300 if any(c == "fragile" for c in categories) else 0
        return 1500 + extra
    if method != "pickup":
        raise ValueError(f"unknown shipping {method}")
    return 0


def format_cents(cents):
    whole, part = divmod(cents, 100)
    return f"{whole}.{part:02d}"


def _discounts(lines, order, subtotal):
    tier = tier_discount(subtotal, (order.get("customer") or {}).get("tier"))
    cents, note = coupon_discount(order.get("coupon"), subtotal - tier, subtotal)
    return tier, min(cents, subtotal - tier), note


def price_order(order):
    if not order.get("items"):
        raise ValueError("empty order")
    lines = [parse_line(i) for i in order["items"]]
    nets = [ln.net() for ln in lines]
    subtotal = sum(nets)
    tier, coupon, note = _discounts(lines, order, subtotal)
    shares = allocate(tier + coupon, nets)
    country = (order.get("customer") or {}).get("country")
    tax = 0
    for ln, net, share in zip(lines, nets, shares):
        tax += round((net - share) * tax_rate(country, ln.category))
    ship = shipping_cents(order.get("shipping", "standard"), subtotal - tier - coupon,
                          [ln.category for ln in lines])
    return {"subtotal": subtotal, "bulk_discount": sum(ln.bulk_discount() for ln in lines),
            "tier_discount": tier, "coupon_discount": coupon, "tax": tax, "shipping": ship,
            "total": subtotal - tier - coupon + tax + ship, "notes": [note] if note else []}


def receipt(order):
    r = price_order(order)
    rows = [("Subtotal", r["subtotal"], "")]
    rows += [(lbl, r[k], "-") for lbl, k in (("Bulk discount", "bulk_discount"),
                                              ("Member discount", "tier_discount"),
                                              ("Coupon", "coupon_discount")) if r[k]]
    rows.append(("Tax", r["tax"], ""))
    text = [f"{lbl}: {sign}{format_cents(v)}" for lbl, v, sign in rows]
    text.append("Shipping: " + (format_cents(r["shipping"]) if r["shipping"] else "free"))
    text += [f"Note: {n}" for n in r["notes"]]
    text.append(f"Total: {format_cents(r['total'])}")
    return "\n".join(text)
