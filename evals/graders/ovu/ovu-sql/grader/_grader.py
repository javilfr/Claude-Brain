import sqlite3

# Hidden answers, written independently of any solution. Values are compared row by row,
# in order; column names are not graded; 12 and 12.0 count as equal.
ANSWERS = {
    "Q1": """SELECT c.country, SUM(i.quantity * i.unit_price_cents) FROM orders o
             JOIN customers c ON c.id = o.customer_id JOIN order_items i ON i.order_id = o.id
             WHERE o.status = 'paid' GROUP BY c.country ORDER BY 2 DESC, 1""",
    "Q2": """SELECT p.name, SUM(i.quantity) FROM order_items i JOIN orders o ON o.id = i.order_id
             JOIN products p ON p.id = i.product_id WHERE o.status = 'paid'
             GROUP BY p.id ORDER BY 2 DESC, p.name LIMIT 3""",
    "Q3": """SELECT name FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id
             AND o.status = 'paid') ORDER BY name""",
    "Q4": """WITH RECURSIVE m(k) AS (SELECT 1 UNION ALL SELECT k + 1 FROM m WHERE k < 12)
             SELECT printf('2026-%02d', k), COALESCE((SELECT SUM(i.quantity * i.unit_price_cents) FROM orders o
             JOIN order_items i ON i.order_id = o.id WHERE o.status = 'paid'
             AND substr(o.ordered_at, 1, 7) = printf('2026-%02d', k)), 0) FROM m ORDER BY k""",
    "Q5": """SELECT c.name, ROUND(AVG(t.v)) FROM customers c JOIN (SELECT o.customer_id cid, SUM(i.quantity * i.unit_price_cents) v
             FROM orders o JOIN order_items i ON i.order_id = o.id WHERE o.status = 'paid' GROUP BY o.id) t ON t.cid = c.id
             GROUP BY c.id ORDER BY 2 DESC, c.name""",
    "Q6": """SELECT c.name, date(MIN(o.ordered_at)), CAST(julianday(date(MIN(o.ordered_at))) - julianday(c.created_at) AS INTEGER)
             FROM customers c JOIN orders o ON o.customer_id = c.id WHERE o.status = 'paid'
             GROUP BY c.id ORDER BY 3, c.name""",
}
COLS = {"Q1": 2, "Q2": 2, "Q3": 1, "Q4": 2, "Q5": 2, "Q6": 3}


def load(sql_file):
    db = ROOT / ("_g_" + Path(sql_file).stem + ".db")
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript((ROOT / sql_file).read_text(encoding="utf-8"))
    con.commit()
    con.close()
    return sqlite3.connect(f"file:{db}?mode=ro", uri=True)


def queries():
    t = text("queries.sql")
    if t is None:
        return None
    out, cur = {}, None
    for line in t.splitlines():
        m = re.match(r"\s*--\s*Q\s*(\d+)\b", line, re.I)
        if m:
            cur = f"Q{int(m.group(1))}"
            out[cur] = []
            continue
        if cur:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def norm(rows):
    return [tuple(float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v for v in r) for r in rows]


DBS = [load("_shop.sql"), load("hidden_shop.sql")]  # hidden copies: editing shop.sql changes nothing
Q = queries()


def check(q):
    def fn():
        if Q is None:
            return "queries.sql missing"
        sql = Q.get(q, "")
        body = re.sub(r"--[^\n]*", "", sql).strip().rstrip(";").strip()
        if not body:
            return f"no query under -- {q}"
        if not re.match(r"(select|with)\b", body, re.I) or ";" in body:
            return "not a single SELECT statement"
        for n, con in enumerate(DBS):
            got = norm(con.execute(body).fetchall())
            want = norm(con.execute(ANSWERS[q]).fetchall())
            if got and len(got[0]) != COLS[q]:
                return f"{len(got[0])} columns, expected {COLS[q]}"
            if got != want:
                which = "the given database" if n == 0 else "a second database with the same schema"
                return f"wrong rows on {which}: got {got[:3]}... want {want[:3]}..."
        return None
    return fn


for i in range(1, 7):
    req(f"R{i}", check(f"Q{i}"))
finish(claims_from("DONE.md", "R"))
