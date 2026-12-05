import math

ZONES = {"DE": (490, 100), "AT": (490, 100), "FR": (690, 150), "NL": (690, 150), "BE": (690, 150),
         "US": (1490, 400), "CA": (1490, 400)}


def _half_up(num, den):
    return (2 * num + den) // (2 * den)


def quote(weight_kg, country, express=False, code=None):
    zone = ZONES.get(str(country).upper())
    if zone is None:
        raise ValueError(f"unknown country {country!r}")
    if weight_kg <= 0 or weight_kg > 30:
        raise ValueError("weight must be over 0 and at most 30 kg")
    halves = math.ceil(weight_kg * 2 - 1e-9)
    base = zone[0] + zone[1] * halves // 2
    exp = _half_up(base, 2) if express and base < 3000 else 0
    disc = 0
    if code is not None:
        c = str(code).upper()
        if c == "SAVE10":
            disc = _half_up(base + exp, 10)
        elif c == "FREESHIP":
            disc = base + exp if halves <= 4 else 0
        else:
            raise ValueError(f"unknown code {code!r}")
    return {"base": base, "express": exp, "discount": disc, "total": max(0, base + exp - disc)}
