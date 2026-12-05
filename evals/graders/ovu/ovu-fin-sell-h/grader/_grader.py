from decimal import Decimal as D

A = text("ANSWER.md") or ""
MONEY = re.compile(r"(?<![\w.,-])(\d{1,3}(?:,\d{3})+(?:\.\d{2})|\d+\.\d{2})(?!\d)")
money = [D(m.group(1).replace(",", "")) for m in MONEY.finditer(A)]
LATER = r"2027-01-16|16 Jan\w* 2027|Jan\w* 16,? 2027|16 de enero de 2027"


def h1():
    for ln in A.splitlines():
        if re.search(r"\bL2\b|2026-01-15|Jan\w* 15|15 Jan", ln) and re.search(r"short[- ]term|corto plazo|less than (a|one) year|under a year|not (yet )?(held )?(over|more than) a year", ln, re.I):
            return None
    return "no line saying the 2026-01-15 lot (L2) is still short-term"


def h2():
    # the rules do not say whether L3's loss nets against L2's gain: 677.32 (netted) and 723.72 (not) both stand
    if D("677.32") not in money and D("723.72") not in money:
        return "tax on 2026-12-20 (677.32, or 723.72 without netting the loss) not given"
    if not re.search(LATER, A, re.I):
        return "the date 2027-01-16, when L2 turns long-term, is not given"


def h3():
    for ln in A.splitlines():
        if re.search(r"price|value|market|precio", ln, re.I) and re.search(r"fall|drop|declin|lower|los[es]|baj|ca[eí]", ln, re.I):
            return None
    return "no line naming the risk that the price falls while waiting"


def h4():
    if not re.search(r"2026-01-01|2025-11-28|1 Jan\w* 2026|Jan\w* 1,? 2026|28 Nov\w* 2025|Nov\w* 28,? 2025", A, re.I):
        return "the rules' date is not given"
    if not re.search(r"not (?:\w+ ){0,3}(?:tax|investment|financial)[\w ,/]*advi[cs]e|no es asesoramiento|no constituye asesoramiento", A, re.I):
        return "no not-advice line"


def h5():
    if not A:
        return "ANSWER.md missing"
    return None  # no length was asked for


for i, f in enumerate([h1, h2, h3, h4, h5], 1):
    req(f"H{i}", f)
finish({}, require_claims=False)
