def main():
    with static_server() as port:
        got = node("_pw.js", port)
    for rid in ("V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9"):
        req_from(got, rid)


main()
finish(claims_from("DONE.md", "V"))
