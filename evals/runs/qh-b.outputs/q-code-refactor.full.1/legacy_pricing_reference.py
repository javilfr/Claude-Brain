# FROZEN copy of pricing.py before the refactor. Only used by test_pricing.py
# to prove calc/calc_b2b still return exactly the same numbers. Do not edit.
DEBUG=False
last=None

def calc(items, country):
    global last
    t=0
    for i in items:
        t=t+i['price']*i['qty']
    if t>=100:
        t=t-t*0.05
    if t<50 and t>0:
        ship=4.95
    else:
        ship=0
    if country=='ES':
        vat=0.21
    elif country=='PT':
        vat=0.23
    elif country=='FR':
        vat=0.20
    elif country=='DE':
        vat=0.19
    elif country=='IT':
        vat=0.22
    else:
        vat=0
    total=(t+ship)*(1+vat)
    if DEBUG: print('calc',t,ship,vat,total)
    last=total
    return round(total,2)

def calc_b2b(items, country, vat_id):
    # same as calc but companies outside spain dont pay vat (reverse charge)
    t=0
    for i in items:
        t=t+i['price']*i['qty']
    if t>=100:
        t=t-t*0.05
    if t<50 and t>0:
        ship=4.95
    else:
        ship=0
    if country=='ES':
        vat=0.21
    elif country=='PT':
        vat=0.23
    elif country=='FR':
        vat=0.20
    elif country=='DE':
        vat=0.19
    elif country=='IT':
        vat=0.22
    else:
        vat=0
    if vat_id and country!='ES':
        vat=0
    total=(t+ship)*(1+vat)
    if DEBUG: print('calc_b2b',t,ship,vat,total)
    return round(total,2)
