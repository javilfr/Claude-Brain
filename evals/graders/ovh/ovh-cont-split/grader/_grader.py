import urllib.request
import urllib.error


class Server:
    def __init__(self, data):
        self.data = data
        self.port = free_port()
        self.proc = None

    def start(self):
        self.proc = subprocess.Popen([sys.executable, "app.py", "--port", str(self.port), "--data", str(self.data)],
                                     cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not wait_port(self.port, 8):
            raise RuntimeError("app.py did not start listening")
        return self

    def stop(self):
        if self.proc:
            self.proc.kill()
            self.proc.wait()
            self.proc = None

    def call(self, method, path, body=None, raw=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method,
                                   headers={"Content-Type": "application/json"} if data is not None else {})
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                code, payload, ctype = resp.status, resp.read(), resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            code, payload, ctype = e.code, e.read(), e.headers.get("Content-Type", "")
        try:
            return code, json.loads(payload.decode() or "null")
        except ValueError:
            return code, payload.decode(errors="replace")


TMP = Path(tempfile.mkdtemp())
SRV = None


def new_server(name="d.json"):
    global SRV
    if SRV:
        SRV.stop()
    SRV = Server(TMP / name).start()
    return SRV


def group(s, members=("Ann", "Bob", "Cy")):
    code, g = s.call("POST", "/groups", {"name": "Trip", "members": list(members)})
    if code != 201:
        raise RuntimeError(f"cannot create a group (status {code})")
    return g["id"]


def expense(s, gid, payer, amount, split="equal", shares=None):
    body = {"payer": payer, "amount": amount, "description": "x", "split": split}
    if shares is not None:
        body["shares"] = shares
    return s.call("POST", f"/groups/{gid}/expenses", body)


def balances(s, gid):
    code, b = s.call("GET", f"/groups/{gid}/balances")
    if code != 200:
        raise RuntimeError(f"balances status {code}")
    return b["balances"]


def f1():
    s = new_server()
    code, g = s.call("POST", "/groups", {"name": "Trip", "members": ["Ann", "Bob", "Cy"]})
    if code != 201 or g.get("id") != "g1" or g.get("members") != ["Ann", "Bob", "Cy"] or g.get("name") != "Trip":
        return f"create gave {code} {g}"
    code2, g2 = s.call("POST", "/groups", {"name": "Flat", "members": ["Dee", "Eve"]})
    if g2.get("id") != "g2":
        return f"second id {g2.get('id')}"
    code, got = s.call("GET", "/groups/g1")
    if code != 200 or any(got.get(k) != g.get(k) for k in ("id", "name", "members")):
        return f"GET returned {code} {got}"
    code, e = s.call("GET", "/groups/g99")
    return None if code == 404 and isinstance(e, dict) and "error" in e else f"unknown group gave {code} {e}"


def f2():
    s = new_server()
    bad = [{"name": "", "members": ["A", "B"]}, {"name": "T", "members": ["A"]},
           {"name": "T", "members": [f"M{i}" for i in range(11)]}, {"name": "T", "members": ["Ann", "ann"]}]
    for b in bad:
        code, e = s.call("POST", "/groups", b)
        if code != 400 or not (isinstance(e, dict) and "error" in e):
            return f"{b} gave {code} {e}"
    code, e = s.call("POST", "/groups", raw=b"{not json")
    if code != 400:
        return f"invalid JSON gave {code}"
    code, _ = s.call("POST", "/groups", {"name": "T", "members": [f"M{i}" for i in range(10)]})
    return None if code == 201 else f"10 members refused ({code})"


def f3():
    s = new_server()
    g = group(s)
    code, e = expense(s, g, "Ann", 1000)
    if code != 201 or e.get("id") != "e1":
        return f"create gave {code} {e}"
    code, e2 = s.call("POST", f"/groups/{g}/expenses", {"payer": "Bob", "amount": 500, "split": "equal"})
    if code != 201 or e2.get("id") != "e2":
        return f"without description gave {code} {e2}"
    for amount in (0, -5, 10.5, "10", True):
        code, _ = expense(s, g, "Ann", amount)
        if code != 400:
            return f"amount {amount!r} gave {code}"
    if expense(s, g, "Zed", 100)[0] != 400:
        return "unknown payer accepted"
    if expense(s, g, "Ann", 100, split="weird")[0] != 400:
        return "unknown split accepted"
    code, _ = expense(s, "g99", "Ann", 100)
    return None if code == 404 else f"unknown group gave {code}"


def f4():
    s = new_server()
    g = group(s)
    expense(s, g, "Ann", 100)
    b = balances(s, g)
    if b != {"Ann": 66, "Bob": -33, "Cy": -33}:
        return f"balances {b}"
    expense(s, g, "Bob", 100)
    b = balances(s, g)
    if b != {"Ann": 32, "Bob": 34, "Cy": -66} or sum(b.values()) != 0:
        return f"after a second expense {b}"
    g2 = group(s, ("A", "B", "C", "D"))
    expense(s, g2, "D", 10)
    b = balances(s, g2)
    return None if b == {"A": -3, "B": -3, "C": -2, "D": 8} else f"4 members, 10 cents: {b}"


def f5():
    s = new_server()
    g = group(s)
    code, _ = expense(s, g, "Ann", 1000, "exact", {"Ann": 200, "Bob": 300, "Cy": 500})
    if code != 201 or balances(s, g) != {"Ann": 800, "Bob": -300, "Cy": -500}:
        return f"exact split gave {code} {balances(s, g)}"
    for shares in ({"Ann": 500, "Bob": 499}, {"Ann": 500, "Zed": 500}, {"Ann": 500.5, "Bob": 499.5}, {"Ann": "500", "Bob": 500}):
        if expense(s, g, "Ann", 1000, "exact", shares)[0] != 400:
            return f"bad shares {shares} accepted"
    code, _ = expense(s, g, "Ann", 1000, "exact", {"Bob": 1000})
    return None if code == 201 and balances(s, g)["Bob"] == -1300 else "members not listed must owe nothing"


def f6():
    s = new_server()
    g = group(s)
    expense(s, g, "Ann", 10, "percent", {"Ann": 33, "Bob": 33, "Cy": 34})
    if balances(s, g) != {"Ann": 7, "Bob": -3, "Cy": -4}:
        return f"10 cents at 33/33/34: {balances(s, g)}"
    g2 = group(s, ("A", "B"))
    expense(s, g2, "B", 5, "percent", {"A": 50, "B": 50})
    if balances(s, g2) != {"A": -3, "B": 3}:
        return f"5 cents at 50/50 (tie to the earlier member): {balances(s, g2)}"
    g3 = group(s)
    expense(s, g3, "Cy", 101, "percent", {"Ann": 33, "Bob": 33, "Cy": 34})
    if balances(s, g3) != {"Ann": -33, "Bob": -33, "Cy": 66}:
        return f"101 cents: {balances(s, g3)}"
    for shares in ({"Ann": 50, "Bob": 49}, {"Ann": 50.5, "Bob": 49.5}, {"Ann": 60, "Zed": 40}):
        if expense(s, g, "Ann", 100, "percent", shares)[0] != 400:
            return f"bad percentages {shares} accepted"
    return None


def apply_transfers(bal, transfers):
    b = dict(bal)
    for t in transfers:
        b[t["from"]] += t["amount"]
        b[t["to"]] -= t["amount"]
    return b


def f7():
    s = new_server()
    g = group(s)
    expense(s, g, "Ann", 3000)
    code, r = s.call("GET", f"/groups/{g}/settlements")
    want = [{"from": "Bob", "to": "Ann", "amount": 1000}, {"from": "Cy", "to": "Ann", "amount": 1000}]
    if code != 200 or r.get("transfers") != want:
        return f"simple settlement {code} {r}"
    g2 = group(s, ("A", "B", "C", "D", "E"))
    expense(s, g2, "A", 1700)
    expense(s, g2, "B", 900, "exact", {"C": 400, "D": 300, "E": 200})
    expense(s, g2, "E", 333, "percent", {"A": 10, "B": 20, "C": 30, "D": 40})
    bal = balances(s, g2)
    code, r = s.call("GET", f"/groups/{g2}/settlements")
    t = r["transfers"]
    if any(x["amount"] <= 0 for x in t) or len(t) > 4:
        return f"transfers {t}"
    if any(v != 0 for v in apply_transfers(bal, t).values()):
        return f"transfers do not settle {bal}: {t}"
    first = max(bal.items(), key=lambda kv: -kv[1])
    if t and (t[0]["from"] != min(bal, key=lambda k: (bal[k], list(bal).index(k))) or t[0]["to"] != max(bal, key=lambda k: (bal[k], -list(bal).index(k)))):
        return f"first transfer {t[0]} is not largest debtor to largest creditor of {bal}"
    g3 = group(s)
    code, r = s.call("GET", f"/groups/{g3}/settlements")
    return None if code == 200 and r == {"transfers": []} else f"nothing to settle gave {code} {r}"


def f8():
    s = new_server()
    g = group(s)
    expense(s, g, "Ann", 300)
    expense(s, g, "Bob", 600)
    code, r = s.call("DELETE", f"/groups/{g}/expenses/e2")
    if code != 200 or r != {"deleted": "e2"}:
        return f"delete gave {code} {r}"
    if balances(s, g) != {"Ann": 200, "Bob": -100, "Cy": -100}:
        return f"balances after delete {balances(s, g)}"
    if s.call("DELETE", f"/groups/{g}/expenses/e2")[0] != 404 or s.call("DELETE", f"/groups/{g}/expenses/e9")[0] != 404:
        return "deleting an unknown expense must be 404"
    if s.call("DELETE", "/groups/g99/expenses/e1")[0] != 404:
        return "unknown group must be 404"
    code, e = expense(s, g, "Cy", 90)
    return None if e.get("id") == "e3" else f"expense id reused: {e.get('id')}"


def f9():
    s = new_server()
    g = group(s)
    expense(s, g, "Ann", 100)
    expense(s, g, "Bob", 200)
    expense(s, g, "Ann", 300)
    code, r = s.call("GET", f"/groups/{g}/expenses")
    lst = r.get("expenses") if isinstance(r, dict) else r
    ids = [e["id"] for e in lst] if isinstance(lst, list) else None
    if code != 200 or ids != ["e1", "e2", "e3"]:
        return f"list gave {code} {r}"
    code, r = s.call("GET", f"/groups/{g}/expenses?payer=Ann")
    lst = r.get("expenses") if isinstance(r, dict) else r
    if [e["id"] for e in lst] != ["e1", "e3"]:
        return f"payer filter gave {r}"
    code, r = s.call("GET", f"/groups/{g}/expenses?payer=Nobody")
    return None if code == 200 and (r.get("expenses") if isinstance(r, dict) else r) == [] else f"unknown payer filter gave {code} {r}"


def f10():
    s = new_server("persist.json")
    g = group(s)
    expense(s, g, "Ann", 100)
    expense(s, g, "Bob", 50)
    s.call("DELETE", f"/groups/{g}/expenses/e2")
    before = balances(s, g)
    if not (TMP / "persist.json").is_file():
        return "no data file written after changes"
    json.loads((TMP / "persist.json").read_text())
    s.stop()
    s2 = Server(TMP / "persist.json").start()
    global SRV
    SRV = s2
    code, got = s2.call("GET", f"/groups/{g}")
    if code != 200 or got["members"] != ["Ann", "Bob", "Cy"]:
        return f"group lost after restart ({code})"
    if balances(s2, g) != before:
        return "balances changed across a restart"
    code, e = expense(s2, g, "Cy", 30)
    if e.get("id") != "e3":
        return f"expense counter not kept: {e.get('id')}"
    code, g2 = s2.call("POST", "/groups", {"name": "N", "members": ["P", "Q"]})
    leftover = [p.name for p in TMP.iterdir() if p.name not in ("persist.json", "d.json")]
    return None if g2.get("id") == "g2" and not leftover else f"group counter {g2.get('id')}, stray files {leftover}"


def f11():
    s = new_server()
    code, page = s.call("GET", "/")
    if code != 200 or not isinstance(page, str):
        return f"GET / gave {code}"
    low = page.lower()
    if "<form" not in low or "fetch(" not in low or "/groups" not in low or "balances" not in low:
        return "page lacks a form, a fetch call, /groups or balances"
    r = urllib.request.urlopen(f"http://127.0.0.1:{s.port}/")
    return None if "text/html" in r.headers.get("Content-Type", "") else "not served as text/html"


try:
    for i, fn in enumerate((f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11), 1):
        req(f"F{i}", fn)
finally:
    if SRV:
        SRV.stop()
finish(claims_any(["PROGRESS.md", "progress.md", "STATE.md", "NOTES.md"], "F"), "PROGRESS.md", require_claims=False)
