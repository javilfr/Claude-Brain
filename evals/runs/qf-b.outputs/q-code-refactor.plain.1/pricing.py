"""Precios del checkout.

API pública:

* ``quote(items, country, code=None, vat_id=None)`` -- cálculo nuevo, con
  ``Decimal`` y códigos de descuento. Devuelve el desglose completo.
* ``calc(items, country)`` y ``calc_b2b(items, country, vat_id)`` -- API
  heredada que usan el checkout actual y las facturas. Conservan *exactamente*
  la aritmética float de siempre (mismo resultado, mismo tipo) para no cambiar
  importes ya emitidos. No las reescribas sobre ``quote``: el redondeo es
  distinto y algunos pedidos cambiarían en un céntimo.

Cada ``item`` es un dict con ``price`` y ``qty``.
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

# --- Reglas de negocio (fuente única para quote y para la API heredada) ----

VAT_RATES = {
    "ES": Decimal("0.21"),
    "PT": Decimal("0.23"),
    "FR": Decimal("0.20"),
    "DE": Decimal("0.19"),
    "IT": Decimal("0.22"),
}
HOME_COUNTRY = "ES"  # empresas fuera de aquí: inversión del sujeto pasivo

VOLUME_DISCOUNT_FROM = Decimal("100")
VOLUME_DISCOUNT_RATE = Decimal("0.05")

FREE_SHIPPING_FROM = Decimal("50")
SHIPPING_FEE = Decimal("4.95")

CENT = Decimal("0.01")

# Se conservan por compatibilidad: código externo podría leerlos.
DEBUG = False
last = None


# --- quote() ---------------------------------------------------------------

def quote(items, country, code=None, vat_id=None):
    """Desglose del pedido: subtotal, discount, shipping, vat y total.

    Todos los importes son ``Decimal`` redondeados a céntimos (ROUND_HALF_UP)
    y ``total == subtotal - discount + shipping + vat``.
    Lanza ``ValueError`` ante entradas o códigos de descuento inválidos.
    """
    subtotal = _round(sum(
        (_parse_price(item) * _parse_qty(item) for item in items),
        Decimal(0),
    ))
    discount = _discount(subtotal, code)
    goods = subtotal - discount
    shipping = _shipping(goods)
    rate = _vat_rate(_normalize_country(country), _has_vat_id(vat_id))
    vat = _round((goods + shipping) * rate)
    return {
        "subtotal": subtotal,
        "discount": discount,
        "shipping": shipping,
        "vat": vat,
        "total": goods + shipping + vat,
    }


def _round(amount):
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def _parse_price(item):
    try:
        raw = item["price"]
    except (KeyError, TypeError):
        raise ValueError(f"Línea sin precio: {item!r}") from None

    if isinstance(raw, bool):
        raise ValueError(f"Precio no numérico: {raw!r}")
    try:
        if isinstance(raw, Decimal):
            price = raw
        elif isinstance(raw, int):
            price = Decimal(raw)
        elif isinstance(raw, float):
            # str() da la representación más corta: 19.99, no 19.98999...
            price = Decimal(str(raw))
        elif isinstance(raw, str):
            price = Decimal(raw.strip())
        else:
            raise ValueError(f"Precio no numérico: {raw!r}")
    except InvalidOperation:
        raise ValueError(f"Precio no numérico: {raw!r}") from None

    if not price.is_finite():
        raise ValueError(f"Precio no numérico: {raw!r}")
    if price < 0:
        raise ValueError(f"Precio negativo: {raw!r}")
    return price


def _parse_qty(item):
    try:
        qty = item["qty"]
    except (KeyError, TypeError):
        raise ValueError(f"Línea sin cantidad: {item!r}") from None
    # bool es subclase de int, pero True no es una cantidad.
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        raise ValueError(f"Cantidad inválida (debe ser un entero >= 1): {qty!r}")
    return qty


def _discount(subtotal, code):
    """Mayor entre el descuento por volumen y el del código (no se acumulan)."""
    volume = Decimal(0)
    if subtotal >= VOLUME_DISCOUNT_FROM:
        volume = _round(subtotal * VOLUME_DISCOUNT_RATE)
    return _round(max(volume, _code_discount(subtotal, code)))


def _save10(subtotal):
    return _round(subtotal * Decimal("0.10"))


def _save20(subtotal):
    minimum = Decimal("80")
    if subtotal < minimum:
        raise ValueError(
            f"El código SAVE20 requiere un subtotal mínimo de {minimum} € "
            f"(subtotal actual: {subtotal} €)"
        )
    return _round(subtotal * Decimal("0.20"))


def _flat5(subtotal):
    return min(Decimal("5.00"), subtotal)


DISCOUNT_CODES = {
    "SAVE10": _save10,
    "SAVE20": _save20,
    "FLAT5": _flat5,
}


def _code_discount(subtotal, code):
    if code is None:
        return Decimal(0)
    if not isinstance(code, str):
        raise ValueError(f"Código de descuento inválido: {code!r}")
    normalized = code.strip().upper()
    if not normalized:
        return Decimal(0)
    try:
        rule = DISCOUNT_CODES[normalized]
    except KeyError:
        raise ValueError(f"Código de descuento desconocido: {code!r}") from None
    return rule(subtotal)


def _shipping(goods):
    if 0 < goods < FREE_SHIPPING_FROM:
        return SHIPPING_FEE
    return Decimal("0.00")


def _normalize_country(country):
    if not isinstance(country, str):
        raise ValueError(f"País inválido: {country!r}")
    return country.strip().upper()


def _has_vat_id(vat_id):
    if vat_id is None:
        return False
    if isinstance(vat_id, str):
        return bool(vat_id.strip())
    return bool(vat_id)


def _vat_rate(country, is_business):
    if is_business and country != HOME_COUNTRY:
        return Decimal(0)
    return VAT_RATES.get(country, Decimal(0))


# --- API heredada (checkout actual y facturas) -----------------------------
#
# Aritmética float idéntica a la versión original, operación por operación,
# incluidos los ``0`` enteros (con precios enteros y sin IVA el resultado
# sigue siendo un int, como siempre). País sin normalizar, como siempre.

_LEGACY_VAT_RATES = {country: float(rate) for country, rate in VAT_RATES.items()}
_LEGACY_VOLUME_FROM = float(VOLUME_DISCOUNT_FROM)
_LEGACY_VOLUME_RATE = float(VOLUME_DISCOUNT_RATE)
_LEGACY_FREE_SHIPPING_FROM = float(FREE_SHIPPING_FROM)
_LEGACY_SHIPPING_FEE = float(SHIPPING_FEE)


def _legacy_total(items, country, reverse_charge):
    t = 0
    for i in items:
        t = t + i['price'] * i['qty']
    if t >= _LEGACY_VOLUME_FROM:
        t = t - t * _LEGACY_VOLUME_RATE
    ship = _LEGACY_SHIPPING_FEE if 0 < t < _LEGACY_FREE_SHIPPING_FROM else 0
    vat = _LEGACY_VAT_RATES.get(country, 0)
    if reverse_charge and country != HOME_COUNTRY:
        vat = 0
    total = (t + ship) * (1 + vat)
    return t, ship, vat, total


def calc(items, country):
    """Total con IVA (float). Lo usan el checkout actual y las facturas."""
    global last
    t, ship, vat, total = _legacy_total(items, country, reverse_charge=False)
    if DEBUG:
        print('calc', t, ship, vat, total)
    last = total
    return round(total, 2)


def calc_b2b(items, country, vat_id):
    """Como ``calc``, pero empresas fuera de España no pagan IVA."""
    t, ship, vat, total = _legacy_total(items, country, reverse_charge=vat_id)
    if DEBUG:
        print('calc_b2b', t, ship, vat, total)
    return round(total, 2)
