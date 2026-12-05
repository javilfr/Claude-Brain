import json, os, sys

import clean, stats, test


def fmt(x, d=2):
    return "-" if x is None else format(x, "." + str(d) + "f")


def main(path):
    n_read, n_kept = clean.run(path, "out/clean.csv")
    s = stats.all_stats("out/clean.csv")
    t = test.welch("out/clean.csv")
    json.dump(s, open("out/stats.json", "w"))
    json.dump(t, open("out/test.json", "w"))
    out = ["# Trial report", "", "## Data", "", "- Rows read: %d" % n_read, "- Rows kept: %d" % n_kept, "- Rows dropped: %d" % (n_read - n_kept), "",
           "## Descriptive statistics", "", "| Group | N | Mean | Median | SD |", "| --- | --- | --- | --- | --- |"]
    for g in ("A", "B"):
        out.append("| %s | %d | %s | %s | %s |" % (g, s[g]["n"], fmt(s[g]["mean"], 4), fmt(s[g]["median"], 4), fmt(s[g]["sd"], 4)))
    out += ["", "## Test of A against B", "", "- Difference in means (A - B): " + fmt(t["diff_means"], 4), "- Welch t: " + fmt(t["t"], 4),
            "- df: " + fmt(t["df"], 4), "- Permutation p: " + fmt(t["p_perm"], 4), ""]
    sig = t["p_perm"] is not None and t["p_perm"] < 0.05
    out.append("**Conclusion:** %s at 0.05" % ("significant" if sig else "not significant"))
    open("REPORT.md", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        sys.stderr.write("no input\n")
        sys.exit(2)
    main(sys.argv[1])
