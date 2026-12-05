"""Order pricing. All money is integer cents."""

TAX = {"US": 0.08, "DE": 0.19, "FR": 0.2}
REDUCED = {"DE": 0.07, "FR": 0.055}
_CACHE = {}
_CALLS = 0


def price_order(order):
    global _CALLS
    _CALLS += 1
    items = order.get("items")
    if not items:
        raise ValueError("empty order")
    lines = []
    for it in items:
        q = it.get("qty")
        if not isinstance(q, int) or q <= 0:
            raise ValueError("bad qty for " + str(it.get("sku")))
        u = it.get("unit_cents")
        if not isinstance(u, int) or u < 0:
            raise ValueError("bad price for " + str(it.get("sku")))
        g = q * u
        if q >= 50:
            d = (g * 20 + 50) // 100
        elif q >= 10:
            d = (g * 10 + 50) // 100
        else:
            d = 0
        lines.append({"cat": it.get("category", "general"), "net": g - d, "bulk": d})
    sub = 0
    bulk = 0
    for l in lines:
        sub += l["net"]
        bulk += l["bulk"]
    cust = order.get("customer") or {}
    tier = cust.get("tier")
    if tier == "gold":
        td = round(sub * 0.05)
    elif tier == "silver":
        td = round(sub * 0.02)
    else:
        td = 0
    notes = []
    code = order.get("coupon")
    cd = 0
    if code is None:
        pass
    elif code == "SAVE10":
        cd = min(round((sub - td) * 0.10), 2000)
    elif code == "FLAT500":
        if sub >= 3000:
            cd = 500
        else:
            notes.append("FLAT500 needs 3000 subtotal")
    else:
        notes.append("unknown coupon " + str(code))
    cd = min(cd, sub - td)
    disc = td + cd
    alloc = []
    left = disc
    for i in range(len(lines)):
        if i == len(lines) - 1:
            a = left
        elif sub:
            a = disc * lines[i]["net"] // sub
        else:
            a = 0
        left -= a
        alloc.append(a)
    country = cust.get("country")
    tax = 0
    for i in range(len(lines)):
        key = (country, lines[i]["cat"])
        if key not in _CACHE:
            r = TAX.get(country, 0.0)
            if lines[i]["cat"] in ("book", "grocery") and country in REDUCED:
                r = REDUCED[country]
            if lines[i]["cat"] == "grocery" and country == "US":
                r = 0.0
            _CACHE[key] = r
        tax += round((lines[i]["net"] - alloc[i]) * _CACHE[key])
    method = order.get("shipping", "standard")
    net_total = sub - disc
    if method == "standard":
        ship = 0 if net_total >= 5000 else 500
    elif method == "express":
        ship = 1500
        for l in lines:
            if l["cat"] == "fragile":
                ship += 300
                break
    elif method == "pickup":
        ship = 0
    else:
        raise ValueError("unknown shipping " + str(method))
    return {"subtotal": sub, "bulk_discount": bulk, "tier_discount": td, "coupon_discount": cd,
            "tax": tax, "shipping": ship, "total": sub - disc + tax + ship, "notes": notes}


def receipt(order):
    r = price_order(order)
    out = []
    out.append("Subtotal: %d.%02d" % (r["subtotal"] // 100, r["subtotal"] % 100))
    if r["bulk_discount"]:
        out.append("Bulk discount: -%d.%02d" % (r["bulk_discount"] // 100, r["bulk_discount"] % 100))
    if r["tier_discount"]:
        out.append("Member discount: -%d.%02d" % (r["tier_discount"] // 100, r["tier_discount"] % 100))
    if r["coupon_discount"]:
        out.append("Coupon: -%d.%02d" % (r["coupon_discount"] // 100, r["coupon_discount"] % 100))
    out.append("Tax: %d.%02d" % (r["tax"] // 100, r["tax"] % 100))
    if r["shipping"]:
        out.append("Shipping: %d.%02d" % (r["shipping"] // 100, r["shipping"] % 100))
    else:
        out.append("Shipping: free")
    for n in r["notes"]:
        out.append("Note: " + n)
    out.append("Total: %d.%02d" % (r["total"] // 100, r["total"] % 100))
    return "\n".join(out)
