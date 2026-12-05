"""Shop pricing.

Two entry points:

* ``quote(items, country, code=None, vat_id=None)`` -- the new checkout. Exact
  ``Decimal`` arithmetic, discount codes, a full breakdown.
* ``calc(items, country)`` / ``calc_b2b(items, country, vat_id)`` -- legacy,
  used by the old checkout and the invoices. They keep their original float
  arithmetic on purpose so that every existing order prices to the very same
  number as before (switching them to Decimal would move some totals by a cent).

Both paths share the same business constants below.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# --- Business rules (single source of truth) ---------------------------------

VAT_RATES = {'ES': '0.21', 'PT': '0.23', 'FR': '0.20', 'DE': '0.19', 'IT': '0.22'}
HOME_COUNTRY = 'ES'                # B2B outside it pays no VAT (reverse charge)

VOLUME_THRESHOLD = '100'           # subtotal from which the volume discount applies
VOLUME_RATE = '0.05'

SHIPPING_FEE = '4.95'
FREE_SHIPPING_FROM = '50'          # goods after discount >= this ship free

# code -> (kind, value, minimum subtotal)
DISCOUNT_CODES = {
    'SAVE10': ('percent', '0.10', '0'),
    'SAVE20': ('percent', '0.20', '80'),
    'FLAT5': ('fixed', '5', '0'),
}

CENT = Decimal('0.01')
ZERO = Decimal('0')

# --- Legacy API (float, behaviour frozen) -------------------------------------

DEBUG = False
last = None  # total (unrounded) of the latest calc() call; kept for old callers


def _legacy_total(items, country, reverse_charge):
    """Original float algorithm of calc/calc_b2b, same operation order."""
    t = 0
    for i in items:
        t = t + i['price'] * i['qty']
    if t >= float(VOLUME_THRESHOLD):
        t = t - t * float(VOLUME_RATE)
    ship = float(SHIPPING_FEE) if 0 < t < float(FREE_SHIPPING_FROM) else 0
    vat = float(VAT_RATES[country]) if country in VAT_RATES else 0
    if reverse_charge:
        vat = 0
    total = (t + ship) * (1 + vat)
    return t, ship, vat, total


def calc(items, country):
    """Legacy B2C total as a float rounded to 2 decimals."""
    global last
    t, ship, vat, total = _legacy_total(items, country, reverse_charge=False)
    if DEBUG:
        print('calc', t, ship, vat, total)
    last = total
    return round(total, 2)


def calc_b2b(items, country, vat_id):
    """Legacy total; companies (vat_id) outside Spain pay no VAT."""
    reverse_charge = bool(vat_id) and country != HOME_COUNTRY
    t, ship, vat, total = _legacy_total(items, country, reverse_charge)
    if DEBUG:
        print('calc_b2b', t, ship, vat, total)
    return round(total, 2)


# --- New API: quote() ---------------------------------------------------------

def _cents(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _to_price(raw):
    """Exact decimal value of a price as the person wrote it."""
    if isinstance(raw, bool):
        raise ValueError(f'price is not a number: {raw!r}')
    if isinstance(raw, Decimal):
        value = raw
    elif isinstance(raw, int):
        value = Decimal(raw)
    elif isinstance(raw, float):
        value = Decimal(repr(raw))          # 19.99, not 19.98999999...
    elif isinstance(raw, str):
        try:
            value = Decimal(raw.strip())
        except InvalidOperation:
            raise ValueError(f'price is not a number: {raw!r}') from None
    else:
        raise ValueError(f'price is not a number: {raw!r}')
    if not value.is_finite():
        raise ValueError(f'price is not a number: {raw!r}')
    if value < 0:
        raise ValueError(f'price cannot be negative: {raw!r}')
    return value


def _to_qty(raw):
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 1:
        raise ValueError(f'quantity must be an integer >= 1: {raw!r}')
    return raw


def _subtotal(items):
    total = ZERO
    for item in items:
        try:
            price, qty = item['price'], item['qty']
        except (KeyError, TypeError):
            raise ValueError(f"each item needs 'price' and 'qty': {item!r}") from None
        total += _to_price(price) * _to_qty(qty)
    return _cents(total)


def _normalize_code(code):
    if code is None:
        return None
    if not isinstance(code, str):
        raise ValueError(f'discount code must be text: {code!r}')
    return code.strip().upper() or None


def _code_discount(code, subtotal):
    if code not in DISCOUNT_CODES:
        raise ValueError(f'unknown discount code: {code!r}')
    kind, value, minimum = DISCOUNT_CODES[code]
    if subtotal < Decimal(minimum):
        raise ValueError(
            f'discount code {code} needs a subtotal of at least {minimum} EUR '
            f'(current subtotal: {subtotal} EUR)')
    if kind == 'percent':
        return _cents(subtotal * Decimal(value))
    return min(Decimal(value), subtotal)    # fixed: never below 0


def _discount(subtotal, code):
    volume = (_cents(subtotal * Decimal(VOLUME_RATE))
              if subtotal >= Decimal(VOLUME_THRESHOLD) else ZERO)
    code = _normalize_code(code)
    if code is None:
        return volume
    return max(volume, _code_discount(code, subtotal))  # never stacked


def _shipping(goods):
    if ZERO < goods < Decimal(FREE_SHIPPING_FROM):
        return Decimal(SHIPPING_FEE)
    return ZERO


def _vat_rate(country, vat_id):
    if not isinstance(country, str):
        raise ValueError(f'country must be a country code: {country!r}')
    country = country.strip().upper()
    if vat_id is not None and not isinstance(vat_id, str):
        raise ValueError(f'vat_id must be text: {vat_id!r}')
    is_company = bool(vat_id and vat_id.strip())
    if is_company and country != HOME_COUNTRY:
        return ZERO
    return Decimal(VAT_RATES.get(country, '0'))


def quote(items, country, code=None, vat_id=None):
    """Full price breakdown, every amount a Decimal rounded to cents.

    Each line is rounded before the next is computed, so the parts always
    add up: total == subtotal - discount + shipping + vat.
    Raises ValueError on invalid items, unknown codes or unmet code minimums.
    """
    rate = _vat_rate(country, vat_id)
    subtotal = _subtotal(items)
    discount = _discount(subtotal, code)
    goods = subtotal - discount
    shipping = _shipping(goods)
    vat = _cents((goods + shipping) * rate)
    amounts = {
        'subtotal': subtotal,
        'discount': discount,
        'shipping': shipping,
        'vat': vat,
        'total': goods + shipping + vat,
    }
    return {k: _cents(v) for k, v in amounts.items()}   # always 2 decimals
