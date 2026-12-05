import ast
import copy
import random

import _orig_pricing as ORIG

SRC = text("pricing.py") or ""
try:
    TREE = ast.parse(SRC)
except SyntaxError:
    TREE = ast.parse("")

SIGS = {"parse_line": ["item"], "tier_discount": ["subtotal", "tier"], "coupon_discount": ["code", "base", "subtotal"],
        "allocate": ["total", "weights"], "tax_rate": ["country", "category"],
        "shipping_cents": ["method", "net_total", "categories"], "format_cents": ["cents"],
        "price_order": ["order"], "receipt": ["order"]}
MAX_LINES = 20


def funcs():
    return {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}


def r1():
    fs = funcs()
    for name, args in SIGS.items():
        if name not in fs:
            return f"no module-level function {name}"
        a = fs[name].args
        got = [x.arg for x in a.posonlyargs + a.args]
        if got != args or a.vararg or a.kwarg or a.kwonlyargs:
            return f"{name} takes {got}, expected {args}"
    cls = next((n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == "Line"), None)
    if cls is None:
        return "no class Line"
    decos = [ast.unparse(d) for d in cls.decorator_list]
    if not any(d.split(".")[-1].split("(")[0] == "dataclass" for d in decos):
        return "Line is not a dataclass"
    fields = [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)]
    if fields != ["sku", "category", "qty", "unit_cents"]:
        return f"Line fields {fields}"
    meths = {n.name: [x.arg for x in n.args.args] for n in cls.body if isinstance(n, ast.FunctionDef)}
    for m in ("gross", "bulk_discount", "net"):
        if meths.get(m) != ["self"]:
            return f"Line.{m}(self) missing"
    return None


def r2():
    m = mod("pricing")
    L = m.Line("a", "book", 10, 100)
    if (L.gross(), L.bulk_discount(), L.net()) != (1000, 100, 900):
        return "Line methods wrong"
    if m.Line("a", "x", 50, 7).bulk_discount() != 70 or m.Line("a", "x", 9, 7).bulk_discount() != 0:
        return "Line.bulk_discount tiers wrong"
    if m.Line("a", "x", 10, 5).bulk_discount() != 5 or m.Line("a", "x", 10, 4).bulk_discount() != 4:
        return "Line.bulk_discount rounding wrong"
    p = m.parse_line({"sku": "s", "qty": 3, "unit_cents": 40})
    if (p.sku, p.category, p.qty, p.unit_cents) != ("s", "general", 3, 40):
        return "parse_line result"
    for bad, msg in (({"sku": "s", "qty": 0, "unit_cents": 1}, "bad qty for s"),
                     ({"sku": "s", "qty": 1, "unit_cents": -1}, "bad price for s")):
        try:
            m.parse_line(bad)
            return "parse_line accepted bad input"
        except ValueError as e:
            if str(e) != msg:
                return f"parse_line message {e}"
    if [m.tier_discount(10, "gold"), m.tier_discount(30, "gold"), m.tier_discount(50, "silver"), m.tier_discount(10, "x")] != [0, 2, 1, 0]:
        return f"tier_discount {m.tier_discount(10, 'gold')} {m.tier_discount(30, 'gold')}"
    if m.coupon_discount("SAVE10", 100000, 100000) != (2000, None) or m.coupon_discount("SAVE10", 25, 99) != (2, None):
        return "coupon SAVE10"
    if m.coupon_discount("FLAT500", 0, 3000) != (500, None) or \
            m.coupon_discount("FLAT500", 9999, 2999) != (0, "FLAT500 needs 3000 subtotal"):
        return "coupon FLAT500"
    if m.coupon_discount("zz", 1, 1) != (0, "unknown coupon zz") or m.coupon_discount(None, 1, 1) != (0, None):
        return "coupon unknown/none"
    if m.allocate(10, [1, 1, 1]) != [3, 3, 4] or m.allocate(5, [0, 0]) != [0, 5] or m.allocate(7, [5]) != [7]:
        return f"allocate {m.allocate(10, [1, 1, 1])}"
    want = [("US", "general", 0.08), ("US", "grocery", 0.0), ("DE", "book", 0.07), ("DE", "general", 0.19),
            ("FR", "grocery", 0.055), ("FR", "x", 0.2), ("JP", "book", 0.0), (None, "general", 0.0)]
    for c, k, r in want:
        if m.tax_rate(c, k) != r:
            return f"tax_rate({c},{k}) = {m.tax_rate(c, k)}"
    if m.shipping_cents("standard", 4999, []) != 500 or m.shipping_cents("standard", 5000, []) != 0:
        return "shipping standard"
    if m.shipping_cents("express", 0, ["a"]) != 1500 or m.shipping_cents("express", 0, ["a", "fragile"]) != 1800 \
            or m.shipping_cents("pickup", 0, []) != 0:
        return "shipping express/pickup"
    try:
        m.shipping_cents("drone", 0, [])
        return "shipping_cents accepted drone"
    except ValueError as e:
        if str(e) != "unknown shipping drone":
            return f"shipping message {e}"
    if [m.format_cents(c) for c in (0, 5, 100, 12345)] != ["0.00", "0.05", "1.00", "123.45"]:
        return "format_cents"
    return None


def gen(rng):
    def item():
        it = {}
        if rng.random() < 0.95:
            it["sku"] = rng.choice(["a", "b", "c"])
        if rng.random() < 0.95:
            it["qty"] = rng.choice([1, 1, 2, 3, 5, 9, 10, 11, 25, 49, 50, 51, 100, 7, 0, -1, True, 2.0, None, "3"] if rng.random() < 0.97 else [0, True, None])
        if rng.random() < 0.97:
            it["unit_cents"] = rng.choice([0, 1, 5, 25, 99, 100, 333, 1234, 4999, 5000, 8000, 15, 45, 105, 0, -1, 1.5, None] if rng.random() < 0.95 else [-1, 2.5, None])
        c = rng.random()
        if c < 0.7:
            it["category"] = rng.choice(["general", "book", "grocery", "fragile", "food", None])
        return it
    o = {}
    if rng.random() < 0.97:
        o["items"] = [item() for _ in range(rng.choice([0, 1, 1, 2, 2, 3, 4]))]
    r = rng.random()
    if r < 0.85:
        cu = {}
        if rng.random() < 0.8:
            cu["tier"] = rng.choice(["gold", "silver", "none", None, "GOLD"])
        if rng.random() < 0.9:
            cu["country"] = rng.choice(["US", "DE", "FR", "JP", None])
        o["customer"] = cu
    elif r < 0.9:
        o["customer"] = None
    if rng.random() < 0.6:
        o["coupon"] = rng.choice(["SAVE10", "FLAT500", "nope", None, 7, "save10"])
    if rng.random() < 0.7:
        o["shipping"] = rng.choice(["standard", "express", "pickup", "drone", None])
    return o


def outcome(fn, order):
    try:
        return ("ok", fn(order))
    except Exception as e:
        return ("err", type(e).__name__, str(e))


def r3():
    m = mod("pricing")
    rng = random.Random(20240607)
    fixed = [{"items": [{"sku": "a", "qty": 10, "unit_cents": 5}], "customer": {"tier": "gold", "country": "DE"}},
             {"items": [{"sku": "a", "qty": 1, "unit_cents": 10}], "customer": {"tier": "gold"}},
             {"items": [{"sku": "a", "qty": 1, "unit_cents": 0}], "coupon": "SAVE10", "shipping": "express"},
             {"items": [{"sku": "a", "qty": True, "unit_cents": 7}]},
             {"items": [{"sku": "a", "qty": 0, "unit_cents": 7}], "shipping": "drone"},
             {"items": [{"sku": "a", "qty": 1, "unit_cents": 7}], "shipping": "drone"}]
    cases = fixed + [gen(rng) for _ in range(4000)]
    nerr = 0
    for i, o in enumerate(cases):
        before = copy.deepcopy(o)
        want = outcome(ORIG.price_order, copy.deepcopy(o))
        got = outcome(m.price_order, o)
        if o != before:
            return f"case {i}: price_order modified its input"
        if got != want:
            return f"case {i}: price_order {o} gave {got}, original {want}"
        nerr += want[0] == "err"
        if i % 3 == 0:
            w2, g2 = outcome(ORIG.receipt, copy.deepcopy(o)), outcome(m.receipt, copy.deepcopy(o))
            if w2 != g2:
                return f"case {i}: receipt {o} gave {g2}, original {w2}"
    return None if 300 < nerr < 3500 else "grader sample is unbalanced"


def r4():
    long = []
    for n in ast.walk(TREE):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and hasattr(n, "name"):
            size = n.end_lineno - n.lineno + 1
            if size > MAX_LINES:
                long.append(f"{n.name} ({size} lines)")
    return "functions over %d lines: %s" % (MAX_LINES, ", ".join(long)) if long else None


MUTABLE = (ast.Dict, ast.List, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)
MUTCALLS = {"list", "dict", "set", "defaultdict", "OrderedDict", "Counter", "deque", "bytearray", "MappingProxyType",
            "ChainMap", "array"}


def r5():
    for n in ast.walk(TREE):
        if isinstance(n, (ast.Global, ast.Nonlocal)):
            return "global/nonlocal statement on line %d" % n.lineno
    for n in TREE.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and n.value is not None:
            for sub in ast.walk(n.value):
                if isinstance(sub, MUTABLE):
                    return "module-level mutable value on line %d" % n.lineno
                if isinstance(sub, ast.Call) and ast.unparse(sub.func).split(".")[-1] in MUTCALLS:
                    return "module-level mutable value on line %d" % n.lineno
        elif isinstance(n, (ast.Expr, ast.For, ast.While, ast.If, ast.With)) and not (
                isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)):
            return "module-level statement on line %d" % n.lineno
    m = mod("pricing")

    def snap():
        return {k: repr(v) for k, v in vars(m).items() if not callable(v) and not k.startswith("__")
                and type(v).__name__ != "module"}
    before = snap()
    rng = random.Random(5)
    for _ in range(300):
        outcome(m.price_order, gen(rng))
    return None if snap() == before else "module state changes when orders are priced"


def r6():
    a, b = text("tests/test_pricing.py"), text("_orig_test_pricing.py")
    if a is None or a.replace("\r\n", "\n") != b.replace("\r\n", "\n"):
        return "tests/test_pricing.py was changed"
    ok, last = unittests()
    return None if ok else "the existing tests fail: " + last


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
