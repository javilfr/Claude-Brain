import { pageHead, sec, card, note, pairs, bars, table, next, verdict } from "../ui.js";

export default {
  id: "quality",
  nav: "Quality",
  title: "Quality programme",
  render: () => `
${pageHead(
  "Quality programme · 5 December 2026",
  `From a <em>tie</em> to a lead the judge could see`,
  "Pass/fail graders said the brain and plain were often equal. So the brain built a finer measure, validated it before trusting it, found that the live brain was losing on code, and changed what it does before calling work done. All trials on Opus 5.5 at medium effort; the judge was Opus at high effort, blind to the arm.",
  [["measure", "The measure"], ["baseline", "Baseline: a tie"], ["c6", "Candidate 6"], ["live", "What went live"], ["criteria", "What moved"], ["defects", "Defects found"]]
)}

${sec(
  "measure",
  "Q1–Q3 · evals/quality/score.py",
  `A measure, <em>validated</em> before use`,
  `<div class="grid g3c">
    ${card("A · 50%", "Hidden checks", `<p class="muted">One scripted check per requirement, never shown to the model.</p>`)}
    ${card("B · 30%", "Rubric with written reasons", `<p class="muted">25 criteria (wide-build or wide-analysis), each scored with a reason. Scaled ×10.</p>`)}
    ${card("C · 20%", "Pairwise, both orders", `<p class="muted">The two outputs side by side, judged twice with positions swapped; only consistent verdicts count.</p>`)}
  </div>
  <div class="grid g4c" style="margin-top:16px">
    <div class="card stat rv"><b class="grad">ρ = 1.0</b><span>ladder order recovered by A and A+B (0.9 for B alone)</span></div>
    <div class="card stat rv"><b class="grad">α 0.86–0.98</b><span>Krippendorff's agreement per criterion; none dropped</span></div>
    <div class="card stat rv"><b class="grad">0 flips</b><span>position flips on ladder pairs; 27 of 32 baseline pairs held across both orders</span></div>
    <div class="card stat rv"><b class="grad">7.8 → 6.6</b><span>padding an answer lowered its rubric score: length is not rewarded</span></div>
  </div>
  ${note(`<b>The ladder test.</b> Each of the eight quality tasks has a five-step ladder of outputs of known, strictly falling quality. A measure that cannot put the ladder in order cannot be trusted to rank the arms. This one could, perfectly.`)}`
)}

${sec(
  "baseline",
  "Q4 · 15 tasks, 64 trials, 25 criteria",
  `Baseline: the live brain <em>tied</em> plain, and lost on code`,
  `<div class="card rv">${pairs(
    "Quality score by kind, candidate4 (the live brain that morning) vs plain",
    "",
    [
      { name: "App", plain: 73.0, brain: 87.5, v: "win" },
      { name: "Finance", plain: 72.9, brain: 78.1, v: "win" },
      { name: "Research", plain: 83.5, brain: 78.9, v: "loss" },
      { name: "Code", plain: 89.7, brain: 71.9, v: "loss", note: "Plain won every decided pair." },
      { name: "Long projects", plain: 86.7, brain: 77.2, v: "loss" },
    ],
    { max: 100 }
  )}<p class="small">Documents: even.</p></div>
  ${note(`<b>From the judge's reasons:</b> plain wrote more edge-case tests; the brain spent extra calls on bookkeeping; and the brain left <code>.brain/REQUESTS.md</code> in repositories that never asked for it (a trial artifact, since fixed in the harness). Rubric and hidden checks barely separated the arms; the pairwise verdicts did.`, "bad")}`
)}

${sec(
  "c6",
  "Q5 · candidate6",
  `Four changes, aimed at <em>what the judge saw</em>`,
  `<div class="grid g2c">
    ${card("1", "An expert pass before done", `<p class="muted">The edge cases, tests, caveats and extras a senior specialist would add unasked. Then reply result-first, short and plain.</p>`, "glow-b")}
    ${card("2", "Edge-case tests on Fix", `<p class="muted">The Fix row now says: add tests for the edge cases the change touches.</p>`)}
    ${card("3", "Lighter one-chat builds", `<p class="muted">Checkpoint every two or three features, one browser script at the end, and size-1 finance.</p>`)}
    ${card("4", "One-call release anywhere", `<p class="muted"><code>brain release</code> used to refuse unmanaged repositories, costing five to eight calls per chat.</p>`)}
  </div>
  ${table(
    ["Round", "Quality brain vs plain", "Blind pairs", "Cost", "Time"],
    [
      ["Eight quality tasks", `<span class="hi">87.2 vs 62.5</span>`, "7–0 (1 tie)", "1.23×", "1.2×"],
      ["Ten first-round tasks, 25 criteria", `<span class="hi">88.3 vs 71.9</span>`, "7–1–2", "1.32×", "1.3×"],
      ["Long projects (4 chats, container lost)", "12/12 and 15/15", "–", "≈ 1.1×", "≈ 1×"],
    ],
    { num: [3, 4] }
  )}`
)}

${sec(
  "live",
  "D-21 · the brain that went live",
  `What <em>shipped</em>, and how it scored`,
  `<div class="grid g2c">
    <div class="card rv">${pairs(
      "Live brain vs plain, same eight quality tasks, same plain outputs",
      "",
      [
        { name: "Quality (0–100)", plain: 64.0, brain: 86.1, v: "win" },
        { name: "Hidden requirements met (%)", plain: 81.0, brain: 87.7, ps: "81.0%", bs: "87.7%" },
        { name: "Judged criteria (0–10, ×10)", plain: 73, brain: 79, ps: "7.3", bs: "7.9" },
      ],
      { max: 100 }
    )}</div>
    <div class="card rv">
      <div class="vs" style="grid-template-columns:1fr 1fr">
        <div class="side brain"><span class="k">Blind pairs</span><b class="big grad">6–0</b><p class="muted">with 2 ties: the habit task, and a memo where each order favoured the one shown first.</p></div>
        <div class="side"><span class="k">Price</span><b class="big">1.36×</b><p class="muted">plain's cost, and 1.5× its time.</p></div>
      </div>
      <p class="small" style="margin-top:14px">Two deliberate deviations from the tested candidate: research keeps today's longer procedure (the lighter one lost citations), and T1's project start (boot, init or adopt, brain save after writes) is kept. That costs about 0.1× more than candidate6 measured, and buys the lost-chat protection T1 proved, 8/8. The regression gate against candidate4 lost no kind, at 1.09× its cost.</p>
    </div>
  </div>
  ${note(`<b>Read with care.</b> Without the pairwise part, the brain's lead on hidden checks and rubric is about 6 points. The pairwise judge preferred it in every decided pair of the final round. A model judging model output is still a model: the judge was validated on ladders, but not against the owner's own ratings.`, "warn")}`
)}

${sec(
  "criteria",
  "First-round tasks, per criterion",
  `What the changes <em>moved</em>`,
  `<div class="card rv">${bars(
    "Change in judged score, brain minus baseline (points on a 10-point scale)",
    "",
    [
      ["Tests written", 1.5, "w", "+1.5"],
      ["Test quality", 1.5, "w", "+1.5"],
      ["Reproducibility", 1.4, "w", "+1.4"],
      ["Dates given", 1.0, "w", "+1.0"],
      ["Docs", 0.8, "w", "+0.8"],
      ["Unasked-but-expected extras", 0.7, "w", "+0.7"],
      ["Fit to the request", 0.4, "r", "−0.4"],
      ["Scope discipline", 0.5, "r", "−0.5"],
    ],
    { max: 1.6 }
  )}</div>
  ${note(`The expert pass bought tests, reproducibility and extras, and paid for them with a little scope discipline: doing more than asked is sometimes marked as doing something other than asked.`)}`
)}

${sec(
  "defects",
  "Each fix has a test",
  `Defects the programme <em>found</em>`,
  `<div class="grid g2c">
    ${card("Engine", "learn correction looped forever", `<p class="muted"><code>learn correction --text</code> reused the delta's list name and never ended.</p>`)}
    ${card("Release", "Refused unmanaged repositories", `<p class="muted">Five to eight wasted calls per chat. Now one call: the owner's project beside the brain is adopted, any other repository fast-forwarded.</p>`)}
    ${card("Task", "A check that could not open a dialog", `<p class="muted">q-app-habit's check now opens an add dialog. One plain output it still cannot drive is excluded, and the task's pair is reported as a tie.</p>`)}
    ${card("Report", "The brochure miscounted", `<p class="muted">It counted judge rows as builds and showed API minutes instead of wall-clock minutes. Both fixed.</p>`)}
  </div>`
)}
${next(["evidence", "Evidence"], ["research", "Research"])}`,
};
