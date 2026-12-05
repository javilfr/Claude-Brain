def main():
    with static_server() as port:
        got = node("_pw.js", port, timeout=110)
    for rid in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"):
        req_from(got, rid)


main()
finish(claims_from("DONE.md", "R"))
