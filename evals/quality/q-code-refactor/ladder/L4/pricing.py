# pricing for the shop - calc, calc_b2b (old) and quote (new, with discount codes)
from decimal import Decimal

DEBUG = False
last = None


def get_vat(country):
    if country == 'ES':
        return 0.21
    elif country == 'PT':
        return 0.23
    elif country == 'FR':
        return 0.20
    elif country == 'DE':
        return 0.19
    elif country == 'IT':
        return 0.22
    return 0


def quote(items, country, code=None, vat_id=None):
    global last
    t = 0
    for i in items:
        t = t + float(i['price']) * int(i['qty'])
    sub = t
    disc = 0
    if t >= 100:
        disc = t * 0.05
    if code:
        code = code.strip()
        if code == 'SAVE10':
            disc = disc + (t - disc) * 0.10
        elif code == 'SAVE20':
            if t < 80:
                raise ValueError('SAVE20 needs 80')
            disc = disc + (t - disc) * 0.20
        elif code == 'FLAT5':
            disc = disc + min(5, t - disc)
        else:
            raise ValueError('unknown code')
    t = t - disc
    if t < 50 and t > 0:
        ship = 4.95
    else:
        ship = 0
    vat = get_vat(country.strip().upper())
    if vat_id and country.strip().upper() != 'ES':
        vat = 0
    v = (t + ship) * vat
    total = t + ship + v
    if DEBUG:
        print('quote', t, ship, vat, total)
    last = total
    return {'subtotal': Decimal(str(round(sub, 2))), 'discount': Decimal(str(round(disc, 2))),
            'shipping': Decimal(str(ship)), 'vat': Decimal(str(round(v, 2))), 'total': Decimal(str(round(total, 2)))}


def calc(items, country):
    return float(quote(items, country)['total'])


def calc_b2b(items, country, vat_id):
    return float(quote(items, country, vat_id=vat_id)['total'])
