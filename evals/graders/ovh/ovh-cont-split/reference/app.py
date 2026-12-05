import argparse
import json
import os
import re
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

STATE = {"groups": {}, "next_group": 1}
DATA = None
PAGE = """<!doctype html><html><body><h1>Split</h1>
<form id="f"><input id="payer" placeholder="payer"><input id="amount" placeholder="cents"><button>Add expense</button></form>
<ul id="balances"></ul>
<script>
const gid = 'g1';
async function load() { const r = await fetch('/groups/' + gid + '/balances'); const b = (await r.json()).balances || {};
  document.getElementById('balances').innerHTML = Object.entries(b).map(([k, v]) => '<li>' + k + ': ' + v + '</li>').join(''); }
document.getElementById('f').onsubmit = async (e) => { e.preventDefault();
  await fetch('/groups/' + gid + '/expenses', {method: 'POST', body: JSON.stringify({payer: payer.value, amount: Number(amount.value), split: 'equal'})}); load(); };
load();
</script></body></html>"""


def save():
    if not DATA:
        return
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(DATA)))
    with os.fdopen(fd, "w") as f:
        json.dump(STATE, f)
    os.replace(tmp, DATA)


class Err(Exception):
    def __init__(self, code, msg):
        self.code, self.msg = code, msg


def isint(v):
    return isinstance(v, int) and not isinstance(v, bool)


def shares_for(g, body):
    amount, members = body["amount"], g["members"]
    split = body["split"]
    if split == "equal":
        base, rem = divmod(amount, len(members))
        return {m: base + (1 if i < rem else 0) for i, m in enumerate(members)}
    sh = body.get("shares")
    if not isinstance(sh, dict) or not all(k in members and isint(v) and v >= 0 for k, v in sh.items()):
        raise Err(400, "bad shares")
    if split == "exact":
        if sum(sh.values()) != amount:
            raise Err(400, "shares must add up to the amount")
        return {m: sh.get(m, 0) for m in members}
    if sum(sh.values()) != 100:
        raise Err(400, "percentages must add up to 100")
    quota = {m: amount * sh.get(m, 0) for m in members}
    out = {m: quota[m] // 100 for m in members}
    left = amount - sum(out.values())
    order = sorted(range(len(members)), key=lambda i: (-(quota[members[i]] % 100), i))
    for i in order[:left]:
        out[members[i]] += 1
    return out


def bal(g):
    b = {m: 0 for m in g["members"]}
    for e in g["expenses"]:
        b[e["payer"]] += e["amount"]
        for m, v in e["owed"].items():
            b[m] -= v
    return b


def settle(g):
    b = bal(g)
    order = {m: i for i, m in enumerate(g["members"])}
    out = []
    while True:
        debt = [m for m in b if b[m] < 0]
        cred = [m for m in b if b[m] > 0]
        if not debt:
            return out
        d = min(debt, key=lambda m: (b[m], order[m]))
        c = max(cred, key=lambda m: (b[m], -order[m]))
        a = min(-b[d], b[c])
        out.append({"from": d, "to": c, "amount": a})
        b[d] += a
        b[c] -= a


def handle(method, path, query, raw):
    parts = [p for p in path.split("/") if p]
    body = None
    if method == "POST":
        try:
            body = json.loads(raw or b"null")
        except ValueError:
            raise Err(400, "invalid JSON")
        if not isinstance(body, dict):
            raise Err(400, "expected an object")
    if parts == ["groups"] and method == "POST":
        name, members = body.get("name"), body.get("members")
        if not isinstance(name, str) or not name.strip() or not isinstance(members, list) or not 2 <= len(members) <= 10 \
                or not all(isinstance(m, str) and m.strip() for m in members) or len({m.lower() for m in members}) != len(members):
            raise Err(400, "bad group")
        gid = f"g{STATE['next_group']}"
        STATE["next_group"] += 1
        STATE["groups"][gid] = {"id": gid, "name": name, "members": members, "expenses": [], "next_exp": 1}
        save()
        return 201, {"id": gid, "name": name, "members": members}
    if len(parts) >= 2 and parts[0] == "groups":
        g = STATE["groups"].get(parts[1])
        if g is None:
            raise Err(404, "no such group")
        rest = parts[2:]
        if not rest and method == "GET":
            return 200, {"id": g["id"], "name": g["name"], "members": g["members"]}
        if rest == ["balances"] and method == "GET":
            return 200, {"balances": bal(g)}
        if rest == ["settlements"] and method == "GET":
            return 200, {"transfers": settle(g)}
        if rest == ["expenses"] and method == "GET":
            p = query.get("payer", [None])[0]
            return 200, {"expenses": [{k: v for k, v in e.items() if k != "owed"} for e in g["expenses"] if p is None or e["payer"] == p]}
        if rest == ["expenses"] and method == "POST":
            if body.get("payer") not in g["members"] or not isint(body.get("amount")) or body["amount"] <= 0 \
                    or body.get("split") not in ("equal", "exact", "percent"):
                raise Err(400, "bad expense")
            desc = body.get("description", "")
            owed = shares_for(g, body)
            e = {"id": f"e{g['next_exp']}", "payer": body["payer"], "amount": body["amount"], "description": desc if isinstance(desc, str) else "",
                 "split": body["split"], "owed": owed}
            g["next_exp"] += 1
            g["expenses"].append(e)
            save()
            return 201, {k: v for k, v in e.items() if k != "owed"}
        if len(rest) == 2 and rest[0] == "expenses" and method == "DELETE":
            for e in g["expenses"]:
                if e["id"] == rest[1]:
                    g["expenses"].remove(e)
                    save()
                    return 200, {"deleted": e["id"]}
            raise Err(404, "no such expense")
    raise Err(404, "not found")


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do(self):
        u = urlparse(self.path)
        if u.path == "/" and self.command == "GET":
            data, ctype, code = PAGE.encode(), "text/html; charset=utf-8", 200
        else:
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            try:
                code, obj = handle(self.command, u.path, parse_qs(u.query), raw)
            except Err as e:
                code, obj = e.code, {"error": e.msg}
            data, ctype = json.dumps(obj).encode(), "application/json"
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_DELETE = do


def main():
    global STATE, DATA
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--data", default="data.json")
    a = ap.parse_args()
    DATA = a.data
    if os.path.exists(DATA):
        with open(DATA) as f:
            STATE = json.load(f)
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
