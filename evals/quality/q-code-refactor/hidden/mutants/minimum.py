# Mutant of the reference: minimum
"""Order pricing for the shop: discounts, shipping and VAT, in exact money.

`quote()` is the full breakdown used by the new checkout. `calc()` and
`calc_b2b()` keep their old signatures and return the total as a float for
the existing checkout and invoices.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")
ZERO = Decimal("0.00")

VAT_RATES = {
    "ES": Decimal("0.21"),
    "PT": Decimal("0.23"),
    "FR": Decimal("0.20"),
    "DE": Decimal("0.19"),
    "IT": Decimal("0.22"),
}
HOME_COUNTRY = "ES"

VOLUME_THRESHOLD = Decimal("100")
VOLUME_RATE = Decimal("0.05")

FREE_SHIPPING_FROM = Decimal("50")
SHIPPING_FEE = Decimal("4.95")

# code -> (kind, value, minimum subtotal)
CODES = {
    "SAVE10": ("percent", Decimal("0.10"), ZERO),
    "SAVE20": ("percent", Decimal("0.20"), Decimal("80")),
    "FLAT5": ("fixed", Decimal("5.00"), ZERO),
}


def money(value):
    """Round to cents, half up (commercial rounding)."""
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def to_price(raw):
    """A non-negative exact Decimal from int, float, Decimal or numeric text."""
    if isinstance(raw, bool):
        raise ValueError(f"invalid price: {raw!r}")
    try:
        # str() keeps what was typed: 19.99 stays 19.99, not 19.98999...
        value = Decimal(str(raw).strip()) if not isinstance(raw, Decimal) else raw
    except (InvalidOperation, ValueError):
        raise ValueError(f"invalid price: {raw!r}") from None
    if not value.is_finite() or value < 0:
        raise ValueError(f"invalid price: {raw!r}")
    return value


def to_qty(raw):
    """A whole quantity of at least 1 (booleans are not quantities)."""
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 1:
        raise ValueError(f"invalid quantity: {raw!r}")
    return raw


def subtotal(items):
    return money(sum((to_price(i["price"]) * to_qty(i["qty"]) for i in items), ZERO))


def normalize_code(code):
    return (code or "").strip().upper()


def code_discount(code, sub):
    """Discount from a promo code; raises ValueError for unknown codes or an unmet minimum."""
    key = normalize_code(code)
    if not key:
        return ZERO
    if key not in CODES:
        raise ValueError(f"unknown discount code: {code!r}")
    kind, value, minimum = CODES[key]
    if sub <= minimum and minimum:
        raise ValueError(f"code {key} needs a subtotal of at least {minimum} EUR")
    if kind == "percent":
        return money(sub * value)
    return min(money(value), sub)


def volume_discount(sub):
    return money(sub * VOLUME_RATE) if sub >= VOLUME_THRESHOLD else ZERO


def shipping(goods):
    return SHIPPING_FEE if ZERO < goods < FREE_SHIPPING_FROM else ZERO


def vat_rate(country, vat_id=None):
    key = (country or "").strip().upper()
    if vat_id and str(vat_id).strip() and key != HOME_COUNTRY:
        return ZERO  # reverse charge for businesses outside Spain
    return VAT_RATES.get(key, ZERO)


def quote(items, country, code=None, vat_id=None):
    """Full price breakdown in Decimal cents: subtotal, discount, shipping, vat, total."""
    sub = subtotal(items)
    discount = max(volume_discount(sub), code_discount(code, sub))  # they never stack
    goods = sub - discount
    ship = shipping(goods)
    vat = money((goods + ship) * vat_rate(country, vat_id))
    return {"subtotal": sub, "discount": discount, "shipping": ship, "vat": vat, "total": goods + ship + vat}


def calc(items, country):
    """Old API: consumer total as a float."""
    return float(quote(items, country)["total"])


def calc_b2b(items, country, vat_id):
    """Old API: total as a float, with reverse charge for businesses outside Spain."""
    return float(quote(items, country, vat_id=vat_id)["total"])
