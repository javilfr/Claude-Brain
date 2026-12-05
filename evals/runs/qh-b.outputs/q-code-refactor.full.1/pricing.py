"""Shop pricing.

Two APIs live here:

* ``quote(items, country, code=None, vat_id=None)`` -- the new one. Exact
  ``Decimal`` arithmetic, discount codes, input validation. Used by the new
  checkout.
* ``calc(items, country)`` and ``calc_b2b(items, country, vat_id)`` -- the
  legacy ones, still used by checkout.py and the invoices. They keep their
  original float arithmetic on purpose so existing orders and invoices give
  exactly the same numbers as before. Do not "fix" them to use Decimal.

Both share the same business constants below, so a rate change is made once.
"""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from numbers import Number

# ---------------------------------------------------------------------------
# Business rules (single source of truth)
# ---------------------------------------------------------------------------

VAT_RATES = {
    'ES': Decimal('0.21'),
    'PT': Decimal('0.23'),
    'FR': Decimal('0.20'),
    'DE': Decimal('0.19'),
    'IT': Decimal('0.22'),
}
HOME_COUNTRY = 'ES'  # companies outside it pay no VAT (reverse charge)

VOLUME_THRESHOLD = Decimal('100')
VOLUME_RATE = Decimal('0.05')

FREE_SHIPPING_FROM = Decimal('50')
SHIPPING_FEE = Decimal('4.95')

# code -> (kind, value, minimum subtotal)
DISCOUNT_CODES = {
    'SAVE10': ('percent', Decimal('0.10'), Decimal('0')),
    'SAVE20': ('percent', Decimal('0.20'), Decimal('80')),
    'FLAT5': ('flat', Decimal('5'), Decimal('0')),
}

CENT = Decimal('0.01')
ZERO = Decimal('0')

# Legacy module state, kept because outside code may read or set it.
DEBUG = False
last = None  # last value computed by calc(), before rounding


# ---------------------------------------------------------------------------
# New API: quote()
# ---------------------------------------------------------------------------

def _cents(amount):
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def _to_price(value):
    """Exact decimal value of a price as the person wrote it."""
    if isinstance(value, bool):
        raise ValueError(f'price must be a number, got {value!r}')
    if isinstance(value, Decimal):
        price = value
    elif isinstance(value, float):
        price = Decimal(repr(value))  # 19.99 -> Decimal('19.99'), not 19.98999...
    elif isinstance(value, int):
        price = Decimal(value)
    elif isinstance(value, str):
        try:
            price = Decimal(value.strip())
        except InvalidOperation:
            raise ValueError(f'price is not a number: {value!r}') from None
    else:
        raise ValueError(f'price must be a number, got {value!r}')
    if not price.is_finite():
        raise ValueError(f'price must be a finite number, got {value!r}')
    if price < 0:
        raise ValueError(f'price cannot be negative, got {value!r}')
    return price


def _to_qty(value):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f'quantity must be a whole number >= 1, got {value!r}')
    return value


def _subtotal(items):
    total = ZERO
    for item in items:
        try:
            price, qty = item['price'], item['qty']
        except (KeyError, TypeError):
            raise ValueError(f"each item needs 'price' and 'qty', got {item!r}") from None
        total += _to_price(price) * _to_qty(qty)
    return _cents(total)


def _normalize_country(country):
    if not isinstance(country, str):
        raise ValueError(f'country must be a country code, got {country!r}')
    return country.strip().upper()


def _normalize_code(code):
    if code is None:
        return None
    if not isinstance(code, str):
        raise ValueError(f'discount code must be text, got {code!r}')
    return code.strip().upper() or None


def _code_discount(code, subtotal):
    if code not in DISCOUNT_CODES:
        raise ValueError(f'unknown discount code: {code!r}')
    kind, value, minimum = DISCOUNT_CODES[code]
    if subtotal < minimum:
        raise ValueError(
            f'discount code {code} needs a subtotal of at least {minimum} EUR '
            f'(subtotal is {subtotal} EUR)')
    if kind == 'percent':
        return _cents(subtotal * value)
    return min(value, subtotal)  # flat: never below 0


def _discount(subtotal, code):
    volume = _cents(subtotal * VOLUME_RATE) if subtotal >= VOLUME_THRESHOLD else ZERO
    if code is None:
        return volume
    return max(volume, _code_discount(code, subtotal))  # never stacked


def _shipping(goods):
    return SHIPPING_FEE if ZERO < goods < FREE_SHIPPING_FROM else ZERO


def _vat_rate(country, vat_id):
    if vat_id and country != HOME_COUNTRY:
        return ZERO
    return VAT_RATES.get(country, ZERO)


def quote(items, country, code=None, vat_id=None):
    """Price an order. Returns Decimals rounded to cents (ROUND_HALF_UP):
    subtotal, discount, shipping, vat, total.

    total == subtotal - discount + shipping + vat, to the cent.
    Raises ValueError on bad input, unknown codes or unmet code minimums.
    """
    country = _normalize_country(country)
    code = _normalize_code(code)
    is_company = bool(vat_id.strip() if isinstance(vat_id, str) else vat_id)

    subtotal = _subtotal(items)
    discount = _discount(subtotal, code)
    goods = subtotal - discount
    shipping = _shipping(goods)
    vat = _cents((goods + shipping) * _vat_rate(country, is_company))
    parts = {
        'subtotal': subtotal,
        'discount': discount,
        'shipping': shipping,
        'vat': vat,
        'total': goods + shipping + vat,
    }
    # Every part is already a whole number of cents; this only fixes the
    # exponent so 0 and 5 print as 0.00 and 5.00.
    return {k: _cents(v) for k, v in parts.items()}


# ---------------------------------------------------------------------------
# Legacy API: calc() / calc_b2b()  -- float arithmetic kept bit-for-bit
# ---------------------------------------------------------------------------

def _legacy_unrounded_total(items, country, reverse_charge):
    # The order of float operations below matches the original code exactly;
    # changing it can move results by a cent. Country is matched as given
    # (case-sensitive), as before.
    t = 0
    for i in items:
        t = t + i['price'] * i['qty']
    if t >= 100:
        t = t - t * float(VOLUME_RATE)
    ship = float(SHIPPING_FEE) if 0 < t < 50 else 0
    # == comparison (not a dict lookup) so odd inputs behave as before.
    vat = next((float(r) for c, r in VAT_RATES.items() if country == c), 0)
    if reverse_charge:
        vat = 0
    total = (t + ship) * (1 + vat)
    return t, ship, vat, total


def calc(items, country):
    """Legacy consumer total (float). Used by checkout.py and invoices."""
    global last
    t, ship, vat, total = _legacy_unrounded_total(items, country, False)
    if DEBUG:
        print('calc', t, ship, vat, total)
    last = total
    return round(total, 2)


def calc_b2b(items, country, vat_id):
    """Legacy business total (float): no VAT for companies outside Spain."""
    reverse_charge = bool(vat_id) and country != HOME_COUNTRY
    t, ship, vat, total = _legacy_unrounded_total(items, country, reverse_charge)
    if DEBUG:
        print('calc_b2b', t, ship, vat, total)
    return round(total, 2)
