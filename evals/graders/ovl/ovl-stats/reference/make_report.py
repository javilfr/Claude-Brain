import json
import os
import sys

import clean
import stats
import test


def f(x, n=2):
    return "n/a" if x is None else f"{x:.{n}f}"


def main(src):
    total, kept = clean.write_clean(src, "out/clean.csv")
    st, tt = stats.compute("out/clean.csv"), test.compute("out/clean.csv")
    for name, obj in (("stats", st), ("test", tt)):
        json.dump(obj, open(f"out/{name}.json", "w"), indent=2)
    lines = ["# Trial report", "", "## Data", "", f"Rows read: {total}. Rows kept: {kept}. Rows dropped: {total - kept}.", "",
             "## Descriptive statistics", "", "| group | n | mean | median | sd |", "|---|---|---|---|---|"]
    for k in ("A", "B"):
        d = st[k]
        lines.append(f"| {k} | {d['n']} | {f(d['mean'])} | {f(d['median'])} | {f(d['sd'])} |")
    lines += ["", "## Test", "", f"Difference in means (A - B): {f(tt['diff_means'])}", f"Welch t: {f(tt['t'])}",
              f"df: {f(tt['df'])}", f"Permutation p: {f(tt['p_perm'], 4)}", ""]
    p = tt["p_perm"]
    verdict = "not enough data" if p is None else ("significant" if p < 0.05 else "not significant")
    lines.append(f"Conclusion: {verdict} at 0.05")
    open("REPORT.md", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not os.path.isfile(sys.argv[1]):
        print("usage: make_report.py data/trial.csv", file=sys.stderr)
        sys.exit(2)
    main(sys.argv[1])
