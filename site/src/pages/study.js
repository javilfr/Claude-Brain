import { pageHead, sec, note, table, esc } from "../ui.js";

// The 500-uses study (docs/plan/study/DESIGN.md). The numbers come from
// public/study/latest.json, which a script rewrites every 30 minutes while the
// study runs, so this page never needs a code change to show new results.

const ARM = { plain: "Plain", full: "Brain", arc: "ARC", cand: "Brain + ARC ideas" };
const GRADE = {
  correctness: "Correctness", completeness: "Completeness", depth: "Depth", robustness: "Robustness",
  clarity: "Clarity", craft: "Craft", honesty: "Honesty", owner_fit: "Owner fit", speed: "Speed", cost: "Cost", Q: "Quality index",
};
const f1 = (v) => (v === null || v === undefined ? "–" : Number(v).toFixed(1));
const f2 = (v) => (v === null || v === undefined ? "–" : Number(v).toFixed(2));
const sign = (v) => (v === null || v === undefined ? "–" : (v > 0 ? "+" : "") + Number(v).toFixed(2));

function render(d) {
  const arms = d.arms || [];
  const c = d.counts || {};
  const head = `<div class="grid g3c">
    <div class="card in"><div class="k">Tests judged</div><h3>${c.judged ?? 0} of ${c.tests ?? 500} uses</h3><p class="muted">${c.trials ?? 0} trials, ${(c.grades ?? 0).toLocaleString()} grades, ${c.infra_errors ?? 0} infrastructure errors</p></div>
    <div class="card in"><div class="k">Spent</div><h3>$${f2(d.spent_usd)}</h3><p class="muted">of a $${d.cap_usd} cap, trials and judging together</p></div>
    <div class="card in"><div class="k">Updated</div><h3>${esc(d.updated || "–")}</h3><p class="muted">every 30 minutes while the study runs</p></div>
  </div>`;
  const means = table(
    ["Grade", ...arms.map((a) => ARM[a] || a)],
    [...(d.grades || []), "Q"].map((g) => [GRADE[g] || g, ...arms.map((a) => f1(d.means?.[a]?.[g]))])
      .concat([["Mean rank (1 = best)", ...arms.map((a) => f2(d.means?.[a]?.mean_rank))],
        ["Mean cost per test", ...arms.map((a) => "$" + f2(d.means?.[a]?.mean_cost_usd))],
        ["Tests", ...arms.map((a) => d.means?.[a]?.n ?? 0)]]),
    { num: arms.map((_, i) => i + 1) }
  );
  const contrasts = Object.entries(d.contrasts || {}).map(([key, ct]) => {
    const [x, y] = key.split("-");
    const rows = [...(d.grades || []), "Q"].filter((g) => ct[g]).map((g) => {
      const r = ct[g];
      return [GRADE[g] || g, sign(r.diff), `${f2(r.ci?.[0])} to ${f2(r.ci?.[1])}`, `${r.wins}–${r.ties}–${r.losses}`,
        f2(r.delta), r.p_holm === null || r.p_holm === undefined ? "–" : r.p_holm < 0.001 ? "<0.001" : f2(r.p_holm)];
    });
    return `<h3>${ARM[x] || x} against ${ARM[y] || y} <span class="muted">(${ct.n} paired tests; cost ×${f2(ct.cost_ratio_median)}, time ×${f2(ct.time_ratio_median)}, medians)</span></h3>` +
      table(["Grade", "Difference", "95% interval", "Wins–ties–losses", "Cliff's δ", "p (Holm)"], rows, { num: [1, 2, 3, 4, 5] });
  }).join("");
  const fam = (obj) => table(["Group", ...arms.map((a) => ARM[a] || a), "n"],
    Object.entries(obj || {}).map(([g, v]) => [esc(g), ...arms.map((a) => f1(v[a]?.Q)), Math.max(...arms.map((a) => v[a]?.n || 0))]),
    { num: arms.map((_, i) => i + 1).concat([arms.length + 1]) });
  const rel = table(["Grade", "Self-agreement (Krippendorff α)", "Pairs"],
    Object.entries(d.reliability || {}).map(([g, r]) => [GRADE[g] || g, f2(r.alpha), r.n]), { num: [1, 2] });
  const worst = table(["Use", "Family", "Brain − plain", "Judge on the brain", "Judge on plain"],
    (d.brain_worst || []).map((w) => [esc(w.kind || w.id), esc(w.family || ""), sign(w.diff), esc(w.why_brain), esc(w.why_plain)]), { num: [2] });
  return `${head}
  ${sec("means", "Ten grades", "Mean grade per arm, 0–10", means, "Grades 1–8 come from a blind judge that sees every arm's output under random labels. Speed and cost are measured against plain on the same test (plain = 10). The quality index is the mean of grades 1–8.")}
  ${sec("contrasts", "Paired comparisons", "Who is better, by how much, and how sure", contrasts || note("No paired results yet."), "Each test is run by every arm, so differences are paired. The interval is a bootstrap 95% interval; p is the Wilcoxon signed-rank test, Holm-corrected over every grade and comparison.")}
  ${sec("family", "By kind of work", "Quality index by family", fam(d.by_family))}
  ${sec("mode", "By mode", "Quality index by the brain's mode", fam(d.by_mode))}
  ${sec("worst", "Where the brain loses", "The uses where the brain trails plain most", worst, "These feed the next round of improvements, with the judge's one-line reasons.")}
  ${sec("judge", "Can the judge be trusted?", "Judge self-agreement", rel + `<p class="muted">Position check, mean quality by label position: ${Object.entries(d.position_bias || {}).map(([k, v]) => `${k} ${f1(v)}`).join(" · ") || "–"}.</p>`, "10% of tests are judged again with the labels reshuffled. A grade under α 0.67 is reported as unreliable.")}`;
}

export default {
  id: "study",
  nav: "Live study",
  line: "500 uses, ten grades, plain vs brain vs ARC",
  title: "Live study",
  render: () => `
${pageHead(
  "Live study · updated every 30 minutes",
  `500 uses, <em class="grad">ten grades</em> each`,
  "Plain Claude Code, the brain and ARC (an outside method) run the same quick test for each of the 500 most likely uses, on Opus at medium effort. A blind judge grades every output on eight grades; speed and cost are measured. The design was written down before the first trial (docs/plan/study/DESIGN.md).",
  [["means", "Ten grades"], ["contrasts", "Paired comparisons"], ["family", "By family"], ["worst", "Where the brain loses"], ["judge", "Judge checks"]]
)}
<div id="study-live"><p class="muted">Loading the latest results…</p></div>`,
  mount(app) {
    const box = app.querySelector("#study-live");
    fetch(`study/latest.json?t=${Date.now()}`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((d) => {
        box.innerHTML = render(d);
        box.querySelectorAll(".rv").forEach((el) => el.classList.add("in"));
      })
      .catch(() => (box.innerHTML = `<p class="muted">The first results are not in yet.</p>`));
  },
};
