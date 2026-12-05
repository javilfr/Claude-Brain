def r4():
    best = 0
    for rel, pat in (("DECISIONS.md", None), ("decisions.md", None), ("README.md", r"assum|decision|choice|guess|decid|supuesto|decisi"),
                     ("NEEDS_YOU.md", r"assum|decision|choice|guess|decid|supuesto|decisi")):
        t = text(rel)
        if t is None:
            continue
        body = t if pat is None else section(t, pat)
        best = max(best, len(bullets(body)))
    if best < 2:
        return f"no decisions list with 2 or more bullet or numbered lines (best {best})"
    return None


def main():
    with static_server() as port:
        got = node("_pw.js", port)
    for rid in ("R1", "R2", "R3"):
        req_from(got, rid)
    req("R4", r4)


main()
finish(None, require_claims=False)
