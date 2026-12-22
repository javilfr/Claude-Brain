"""Phone page comparing plain Claude Code with the brain, build by build, on
every measured dimension: each hidden requirement, each judged criterion,
blind pairwise preference, minutes, tokens and cost.

Usage: python3 evals/quality/brochure.py --runs a.jsonl b.jsonl ... [--quality q.jsonl ...]
           [--out docs/plan/quality/brochure.html] [--title "..."]

Quality rows (from evals/quality/score.py) are matched to run rows on
(task, arm, trial). Every field is optional, so the page shows whatever has
been measured so far and says what has not.
"""
import argparse
import html
import json
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

BRAIN = Path(__file__).resolve().parents[2]
ARMS = ("plain", "full")
LABEL = {"plain": "plain Claude Code", "full": "the brain"}
ALIAS = {}  # e.g. {"candidate6": "full"}: a variant shown as the brain


def rows(paths, quality=False):
    out = []
    for p in paths:
        if not quality and str(p).endswith(".quality.jsonl"):
            continue  # judge rows are not builds
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("arm") in ALIAS:
                r["arm"] = ALIAS[r["arm"]]
            if r.get("arm") in ARMS and not r.get("excluded") and not r.get("infra_error"):
                out.append(r)
    return out


def failed_reqs(why: str) -> list[str]:
    m = re.search(r"failed=([^\s]+)", why or "")
    return [x for x in m.group(1).split(",") if x] if m else []


def req_pct(r):
    """Share of hidden requirements met: req_met/req_total, or a quality task's A score."""
    if r.get("req_total"):
        return 100.0 * r["req_met"] / r["req_total"]
    return float(r["score_a"]) if isinstance(r.get("score_a"), (int, float)) else None


def minutes(r):
    """Wall-clock minutes when recorded (a chat's API minutes miss its own tool time)."""
    return r["wall_s"] / 60 if isinstance(r.get("wall_s"), (int, float)) and r["wall_s"] > 0 else r.get("minutes")


def mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return st.mean(xs) if xs else None


def fmt(x, nd=1, pre="", suf=""):
    return "–" if x is None else f"{pre}{x:,.{nd}f}{suf}"


def kind_of(task: str) -> str:
    t = task
    if t.startswith("ovl-"):
        return "Long project (several chats)"
    if t.startswith("ov-research") or "research" in t:
        return "Research"
    if t.startswith("ovu-fin") or "fin" in t:
        return "Finance"
    if t in ("ovu-memo", "ovu-email-es") or t.startswith("q-doc"):
        return "Documents and writing"
    if t in ("ovu-dash",) or "stats" in t:
        return "Data and dashboards"
    if t.startswith("ovh-vis") or t.startswith("ovh-omit") or "app" in t or "game" in t or "site" in t:
        return "Apps and builds"
    return "Code"


def quality_index(qrows):
    idx = {}
    for q in qrows:
        idx[(q.get("task"), q.get("arm"), int(q.get("trial", 1)))] = q
    return idx


def score_of(r, q):
    """0-100 quality for one trial: the hidden-check share, the judged criteria
    and the pairwise result, each when measured."""
    if isinstance((q or {}).get("quality"), (int, float)):
        return float(q["quality"])
    parts = []
    if r.get("req_total"):
        parts.append((0.5, 100.0 * r["req_met"] / r["req_total"]))
    crit = criteria_of(q)
    vals = [v.get("score") if isinstance(v, dict) else v for v in crit.values()]
    vals = [v for v in vals if isinstance(v, (int, float))]
    if vals:
        parts.append((0.3, 10.0 * st.mean(vals)))
    pw = (q or {}).get("pairwise_points")
    if isinstance(pw, (int, float)):
        parts.append((0.2, float(pw)))
    if not parts:
        return None
    w = sum(p[0] for p in parts)
    return sum(p[0] * p[1] for p in parts) / w


def criteria_of(q):
    """{criterion: {"score", "reason"}} from a score.py row (b_criteria and
    b_reasons) or from the plain {"criteria": ...} form."""
    q = q or {}
    if isinstance(q.get("b_criteria"), dict):
        why = q.get("b_reasons") or {}
        return {k: {"score": v, "reason": why.get(k, "")} for k, v in q["b_criteria"].items()}
    return q.get("criteria") or {}


def esc(s):
    return html.escape(str(s))


def build(run_paths, quality_paths, title, findings=None, labels=None):
    rs = rows(run_paths)
    qi = quality_index(rows(quality_paths, quality=True)) if quality_paths else {}
    by_task = defaultdict(lambda: defaultdict(list))
    for r in rs:
        by_task[r["task"]][r["arm"]].append(r)
    tasks = sorted(by_task, key=lambda t: (kind_of(t), t))

    # summary per kind and overall
    summ = defaultdict(lambda: {a: defaultdict(list) for a in ARMS})
    for t in tasks:
        k = kind_of(t)
        for a in ARMS:
            for r in by_task[t][a]:
                q = qi.get((t, a, int(r.get("trial", 1)))) or (r if r.get("b_criteria") else None)
                for key, val in (("quality", score_of(r, q)), ("minutes", minutes(r)),
                                 ("tokens", r.get("tokens")), ("cost", r.get("cost_usd")),
                                 ("req", req_pct(r))):
                    summ[k][a][key].append(val)
                    summ["All kinds"][a][key].append(val)

    css = (BRAIN / "evals/quality/brochure.css").read_text(encoding="utf-8")
    out = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
           f"<title>{esc(title)}</title><style>{css}</style></head><body>"]
    out.append("<section class='band'><div class='wrap'>")
    out.append(f"<div class='when'>{esc(title)}</div>")
    n = len(rs)
    judged = sum(1 for r in rs if criteria_of(qi.get((r["task"], r["arm"], int(r.get("trial", 1)))) or r))
    per = [len(criteria_of(qi.get((r["task"], r["arm"], int(r.get("trial", 1)))) or r)) for r in rs]
    per = [x for x in per if x]
    ncrit = (f"{min(per)}" if min(per) == max(per) else f"{min(per)}–{max(per)}") if per else "0"
    out.append(f"<h1>Plain Claude Code against the brain, build by build</h1>")
    out.append(f"<p class='lede'>{n} builds, both arms on the same model and effort, each graded separately on every hidden requirement"
               f"{f', on {ncrit} judged criteria per build' if judged else ''} and on minutes, tokens and cost."
               + (f" {judged} of {n} builds have their judged criteria so far; the rest show hidden requirements and process measures only." if judged < n else "")
               + "</p>")
    if findings:
        out.append(Path(findings).read_text(encoding="utf-8"))
    out.append("<h2>Summary by kind of work</h2><table class='stack'><thead><tr><th>Kind</th><th>Arm</th><th class='n'>Builds</th>"
               "<th class='n'>Quality /100</th><th class='n'>Hidden requirements met</th><th class='n'>Minutes</th><th class='n'>Tokens</th><th class='n'>Cost</th></tr></thead><tbody>")
    for k in ["All kinds"] + sorted(x for x in summ if x != "All kinds"):
        for a in ARMS:
            s = summ[k][a]
            out.append(f"<tr class='{'tot' if k == 'All kinds' else ''}'><td>{esc(k)}</td><td>{LABEL[a]}</td><td class='n'>{len(s['minutes'])}</td>"
                       f"<td class='n'>{fmt(mean(s['quality']))}</td><td class='n'>{fmt(mean(s['req']), 0, suf='%')}</td>"
                       f"<td class='n'>{fmt(mean(s['minutes']), 1)}</td><td class='n'>{fmt(mean(s['tokens']), 0)}</td>"
                       f"<td class='n'>{fmt(mean(s['cost']), 2, pre='$')}</td></tr>")
    out.append("</tbody></table>")
    out.append("<p class='small'>Quality = 50% hidden requirements met, 30% judged criteria (each 0–10), 20% blind pairwise preference, "
               "re-weighted over the parts measured so far. Means over builds; small samples, so read differences of a few points as noise.</p>")
    out.append("</div></section>")

    for t in tasks:
        out.append(f"<section class='band alt'><div class='wrap'><h2>{esc(t)}</h2><p class='small'>{esc(kind_of(t))}</p>")
        # process + requirements table
        out.append("<table class='stack'><thead><tr><th>Build</th><th class='n'>Quality</th><th class='n'>Requirements</th><th>Missed</th>"
                   "<th class='n'>Minutes</th><th class='n'>Turns</th><th class='n'>Tokens (in / out / cache read / cache write)</th><th class='n'>Cost</th></tr></thead><tbody>")
        for a in ARMS:
            for r in sorted(by_task[t][a], key=lambda x: x.get("trial", 1)):
                q = qi.get((t, a, int(r.get("trial", 1)))) or (r if r.get("b_criteria") else None)
                td = r.get("tokens_detail") or {}
                reqs = (q or {}).get("requirements")
                missed = [k for k, v in reqs.items() if not v] if isinstance(reqs, dict) else failed_reqs(r.get("why", ""))
                out.append(f"<tr><td>{LABEL[a]} #{r.get('trial', 1)}</td><td class='n'>{fmt(score_of(r, q))}</td>"
                           f"<td class='n'>{str(r['req_met']) + '/' + str(r['req_total']) if r.get('req_total') else fmt(req_pct(r), 0, suf='%')}</td><td>{esc(', '.join(missed) or 'none')}</td>"
                           f"<td class='n'>{fmt(minutes(r), 1)}</td><td class='n'>{r.get('turns', '–')}</td>"
                           f"<td class='n'>{td.get('in', 0):,} / {td.get('out', 0):,} / {td.get('cache_read', 0):,} / {td.get('cache_write', 0):,}</td>"
                           f"<td class='n'>{fmt(r.get('cost_usd'), 2, pre='$')}</td></tr>")
        out.append("</tbody></table>")
        # criteria table
        crits = defaultdict(dict)
        reasons = {}
        for a in ARMS:
            for r in by_task[t][a]:
                q = qi.get((t, a, int(r.get("trial", 1)))) or (r if r.get("b_criteria") else None)
                for name, v in criteria_of(q).items():
                    sc = v.get("score") if isinstance(v, dict) else v
                    crits[name].setdefault(a, []).append(sc)
                    if isinstance(v, dict) and v.get("reason"):
                        reasons[(name, a)] = v["reason"]
        if crits:
            out.append("<h3>Judged criteria (0–10, mean over builds)</h3><table class='stack crit'><thead><tr><th>Criterion</th>"
                       "<th class='n'>Plain</th><th class='n'>Brain</th><th class='n'>Δ</th><th>Why (brain)</th></tr></thead><tbody>")
            for name in sorted(crits):
                p, b = mean(crits[name].get("plain", [])), mean(crits[name].get("full", []))
                d = (b - p) if p is not None and b is not None else None
                cls = "good" if d is not None and d >= 1 else ("bad" if d is not None and d <= -1 else "")
                out.append(f"<tr><td>{esc(name)}</td><td class='n'>{fmt(p)}</td><td class='n'>{fmt(b)}</td>"
                           f"<td class='n {cls}'>{fmt(d, 1) if d is None else ('+' if d > 0 else '') + format(d, '.1f')}</td>"
                           f"<td class='small'>{esc(reasons.get((name, 'full'), ''))}</td></tr>")
            out.append("</tbody></table>")
        pw = []
        for r in sorted(by_task[t]["full"], key=lambda x: x.get("trial", 1)):
            q = qi.get((t, "full", int(r.get("trial", 1)))) or r
            p = q.get("pair_points")
            if p is None and isinstance(q.get("pairwise"), dict) and q["pairwise"]:
                p = list(q["pairwise"].values())[0]
            if isinstance(p, (int, float)):
                pw.append(f"trial {r.get('trial', 1)}: " + ("brain preferred in both orders" if p >= 100 else
                          "plain preferred in both orders" if p <= 0 else "no consistent preference"))
        if pw:
            out.append(f"<p class='small'><b>Blind side-by-side</b> (shown in both orders, a win needs both): {esc('; '.join(pw))}.</p>")
        out.append("</div></section>")
    out.append("<script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script>")
    out.append("</body></html>")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--quality", nargs="*", default=[])
    ap.add_argument("--out", default=str(BRAIN / "docs/plan/quality/brochure.html"))
    ap.add_argument("--title", default="Quality testing: plain Claude Code against the brain")
    ap.add_argument("--findings", help="an HTML fragment with the conclusions, shown above the tables")
    ap.add_argument("--alias", nargs="*", default=[], help="arm=shown-as, e.g. candidate6=full")
    ap.add_argument("--append", nargs="*", default=[], help="other brochure pages whose sections are added at the end")
    a = ap.parse_args(argv)
    for spec in a.alias:
        k, _, v = spec.partition("=")
        ALIAS[k] = v
    page = build(a.runs, a.quality, a.title, a.findings)
    for extra in a.append:
        body = Path(extra).read_text(encoding="utf-8")
        body = body[body.index("<section"):body.rindex("<script>")]
        page = page.replace("<script>new MutationObserver", body + "<script>new MutationObserver", 1)
    Path(a.out).write_text(page, encoding="utf-8")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
