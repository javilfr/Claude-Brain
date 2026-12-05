"""Order pricing. All money is integer cents."""
from dataclasses import dataclass

TAX_RATES = (("US", 0.08), ("DE", 0.19), ("FR", 0.2))
REDUCED_RATES = (("DE", 0.07), ("FR", 0.055))
REDUCED_CATEGORIES = ("book", "grocery")


@dataclass
class Line:
    sku: str
    category: str
    qty: int
    unit_cents: int

    def gross(self):
        return self.qty * self.unit_cents

    def bulk_discount(self):
        if self.qty >= 50:
            pct = 20
        elif self.qty >= 10:
            pct = 10
        else:
            pct = 0
        return (self.gross() * pct + 50) // 100

    def net(self):
        return self.gross() - self.bulk_discount()


def _lookup(table, key, default):
    for k, v in table:
        if k == key:
            return v
    return default


def parse_line(item):
    qty = item.get("qty")
    if not isinstance(qty, int) or qty <= 0:
        raise ValueError("bad qty for " + str(item.get("sku")))
    unit = item.get("unit_cents")
    if not isinstance(unit, int) or unit < 0:
        raise ValueError("bad price for " + str(item.get("sku")))
    return Line(item.get("sku"), item.get("category", "general"), qty, unit)


def tier_discount(subtotal, tier):
    if tier == "gold":
        return round(subtotal * 0.05)
    if tier == "silver":
        return round(subtotal * 0.02)
    return 0


def coupon_discount(code, base, subtotal):
    if code is None:
        return 0, None
    if code == "SAVE10":
        return min(round(base * 0.10), 2000), None
    if code == "FLAT500":
        if subtotal >= 3000:
            return 500, None
        return 0, "FLAT500 needs 3000 subtotal"
    return 0, "unknown coupon " + str(code)


def allocate(total, weights):
    whole = sum(weights)
    parts = []
    left = total
    for i, w in enumerate(weights):
        if i == len(weights) - 1:
            share = left
        else:
            share = total * w // whole if whole else 0
        left -= share
        parts.append(share)
    return parts


def tax_rate(country, category):
    if category == "grocery" and country == "US":
        return 0.0
    if category in REDUCED_CATEGORIES and _lookup(REDUCED_RATES, country, None) is not None:
        return _lookup(REDUCED_RATES, country, 0.0)
    return _lookup(TAX_RATES, country, 0.0)


def shipping_cents(method, net_total, categories):
    if method == "standard":
        return 0 if net_total >= 5000 else 500
    if method == "express":
        return 1500 + (300 if "fragile" in categories else 0)
    if method == "pickup":
        return 0
    raise ValueError("unknown shipping " + str(method))


def format_cents(cents):
    return "%d.%02d" % (cents // 100, cents % 100)


def price_order(order):
    items = order.get("items")
    shipping_cents(order.get("shipping", "standard"), 0, [])
    if not items:
        raise ValueError("empty order")
    lines = [parse_line(it) for it in items]
    subtotal = sum(l.net() for l in lines)
    customer = order.get("customer") or {}
    tier = tier_discount(subtotal, customer.get("tier"))
    coupon, note = coupon_discount(order.get("coupon"), subtotal - tier, subtotal)
    coupon = min(coupon, subtotal - tier)
    discount = tier + coupon
    shares = allocate(discount, [l.net() for l in lines])
    country = customer.get("country")
    tax = sum(round((l.net() - s) * tax_rate(country, l.category)) for l, s in zip(lines, shares))
    shipping = shipping_cents(order.get("shipping", "standard"), subtotal - discount,
                              [l.category for l in lines])
    return {"subtotal": subtotal, "bulk_discount": sum(l.bulk_discount() for l in lines),
            "tier_discount": tier, "coupon_discount": coupon, "tax": tax, "shipping": shipping,
            "total": subtotal - discount + tax + shipping, "notes": [note] if note else []}


def receipt(order):
    r = price_order(order)
    out = ["Subtotal: " + format_cents(r["subtotal"])]
    for label, key in (("Bulk discount", "bulk_discount"), ("Member discount", "tier_discount"),
                       ("Coupon", "coupon_discount")):
        if r[key]:
            out.append("%s: -%s" % (label, format_cents(r[key])))
    out.append("Tax: " + format_cents(r["tax"]))
    out.append("Shipping: " + (format_cents(r["shipping"]) if r["shipping"] else "free"))
    out.extend("Note: " + n for n in r["notes"])
    out.append("Total: " + format_cents(r["total"]))
    return "\n".join(out)
