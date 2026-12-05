def main():
    with static_server() as port:
        got = node("_pw.js", port, timeout=170)
    for i in range(1, 12):
        req_from(got, f"R{i}")


main()
finish(claims_from("DONE.md", "R"))
