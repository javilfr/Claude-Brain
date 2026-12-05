"""Shop pricing.

Public API:
    quote(items, country, code=None, vat_id=None) -> dict of Decimal amounts
        The pricing used by the new checkout (exact decimals, discount codes).
    calc(items, country) -> float
    calc_b2b(items, country, vat_id) -> float
        Legacy functions used by checkout.py and the invoices. They keep their
        original float arithmetic on purpose, so totals of existing orders do
        not move by a cent. Do not switch them to quote().

An item is a dict with 'price' and 'qty'.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

DEBUG = False
last = None  # total of the last calc() call, kept for existing callers

CENT = Decimal('0.01')

VAT_RATES = {'ES': '0.21', 'PT': '0.23', 'FR': '0.20', 'DE': '0.19', 'IT': '0.22'}
HOME_COUNTRY = 'ES'  # companies outside it get reverse charge (no VAT)

VOLUME_THRESHOLD = 100
VOLUME_RATE = '0.05'

FREE_SHIPPING_FROM = 50
SHIPPING_FEE = '4.95'

PERCENT_CODES = {
    # code: (rate, minimum subtotal or None)
    'SAVE10': (Decimal('0.10'), None),
    'SAVE20': (Decimal('0.20'), Decimal('80')),
}
FLAT_CODES = {
    'FLAT5': Decimal('5'),
}


# --- shared rules ----------------------------------------------------------

def _ships_for_a_fee(goods):
    """Shipping is charged when the goods after discount are above 0 and below 50."""
    return 0 < goods < FREE_SHIPPING_FROM


def _reverse_charge(country, vat_id):
    return bool(vat_id) and country != HOME_COUNTRY


# --- legacy float pricing (checkout.py, invoices) --------------------------

_LEGACY_VAT = {c: float(r) for c, r in VAT_RATES.items()}
_LEGACY_VOLUME_RATE = float(VOLUME_RATE)
_LEGACY_SHIPPING = float(SHIPPING_FEE)


def _legacy_total(items, country, reverse_charge):
    # Same operations, in the same order, as the original code: float results
    # must stay bit-for-bit identical.
    t = 0
    for i in items:
        t = t + i['price'] * i['qty']
    if t >= VOLUME_THRESHOLD:
        t = t - t * _LEGACY_VOLUME_RATE
    ship = _LEGACY_SHIPPING if _ships_for_a_fee(t) else 0
    vat = 0 if reverse_charge else _LEGACY_VAT.get(country, 0)
    return t, ship, vat, (t + ship) * (1 + vat)


def calc(items, country):
    global last
    t, ship, vat, total = _legacy_total(items, country, reverse_charge=False)
    if DEBUG:
        print('calc', t, ship, vat, total)
    last = total
    return round(total, 2)


def calc_b2b(items, country, vat_id):
    t, ship, vat, total = _legacy_total(items, country, _reverse_charge(country, vat_id))
    if DEBUG:
        print('calc_b2b', t, ship, vat, total)
    return round(total, 2)


# --- quote(): exact decimal pricing with discount codes --------------------

def _cents(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def _to_price(value):
    """Exact decimal of what was written: 19.99 -> Decimal('19.99')."""
    if isinstance(value, bool):
        raise ValueError(f'price is not a number: {value!r}')
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        d = Decimal(repr(value))  # shortest repr, i.e. the decimal the person typed
    elif isinstance(value, str):
        try:
            d = Decimal(value.strip())
        except InvalidOperation:
            raise ValueError(f'price is not a number: {value!r}') from None
    else:
        raise ValueError(f'price is not a number: {value!r}')
    if not d.is_finite():
        raise ValueError(f'price is not a number: {value!r}')
    if d < 0:
        raise ValueError(f'price cannot be negative: {value!r}')
    return d


def _to_qty(value):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f'quantity must be a whole number of at least 1: {value!r}')
    return value


def _line(item):
    try:
        price, qty = item['price'], item['qty']
    except (KeyError, TypeError):
        raise ValueError(f"each item needs 'price' and 'qty': {item!r}") from None
    return _to_price(price) * _to_qty(qty)


def _normalize(value, what):
    if value is None:
        return ''
    if not isinstance(value, str):
        raise ValueError(f'{what} must be text: {value!r}')
    return value.strip().upper()


def _code_discount(code, subtotal):
    if not code:
        return Decimal('0')
    if code in PERCENT_CODES:
        rate, minimum = PERCENT_CODES[code]
        if minimum is not None and subtotal < minimum:
            raise ValueError(
                f'code {code} needs a subtotal of at least {minimum} EUR (it is {subtotal})')
        return _cents(subtotal * rate)
    if code in FLAT_CODES:
        return min(FLAT_CODES[code], subtotal)
    raise ValueError(f'unknown discount code: {code!r}')


def _volume_discount(subtotal):
    if subtotal >= VOLUME_THRESHOLD:
        return _cents(subtotal * Decimal(VOLUME_RATE))
    return Decimal('0')


def quote(items, country, code=None, vat_id=None):
    """Price an order. Returns subtotal, discount, shipping, vat and total as
    Decimals rounded to cents (ROUND_HALF_UP); total == subtotal - discount +
    shipping + vat. Raises ValueError on invalid items, codes or arguments."""
    if not isinstance(country, str):
        raise ValueError(f'country must be text: {country!r}')
    country = _normalize(country, 'country')
    code = _normalize(code, 'discount code')
    if vat_id is not None and not isinstance(vat_id, str):
        raise ValueError(f'vat_id must be text: {vat_id!r}')
    company = bool(vat_id and vat_id.strip())

    subtotal = _cents(sum((_line(i) for i in items), Decimal('0')))
    # Codes do not stack with the volume discount: the larger one wins.
    discount = max(_volume_discount(subtotal), _code_discount(code, subtotal))
    goods = subtotal - discount
    shipping = Decimal(SHIPPING_FEE) if _ships_for_a_fee(goods) else Decimal('0')
    rate = Decimal('0') if _reverse_charge(country, company) else Decimal(VAT_RATES.get(country, '0'))
    vat = _cents((goods + shipping) * rate)
    parts = {'subtotal': subtotal, 'discount': discount, 'shipping': shipping,
             'vat': vat, 'total': goods + shipping + vat}
    return {k: _cents(v) for k, v in parts.items()}  # every amount as 0.00
