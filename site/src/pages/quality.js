import { pageHead, sec, card, note, pairs, bars, table, next, verdict } from "../ui.js";

export default {
  id: "quality",
  nav: "Quality",
  line: "a blind 6–0, task by task",
  title: "Quality programme",
  render: () => `
${pageHead(
  "Quality programme · 5 December 2026",
  `A lead a <em>blind judge</em> can see`,
  "Pass/fail graders could not tell good work from excellent work, so the brain built a finer measure, validated it before trusting it, and used it to improve what it does before calling work done. The result is the brain now live in main. All trials on Opus 5.5 at medium effort; the judge was Opus at high effort, blind to the arm.",
  [["measure", "The measure"], ["live", "What went live"], ["tasks", "Task by task"], ["c6", "The changes"], ["criteria", "What moved"], ["defects", "Fixed along the way"]]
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
    <div class="card stat rv"><b>ρ = 1.0</b><span>ladder order recovered by A and A+B (0.9 for B alone)</span></div>
    <div class="card stat rv"><b>α 0.86–0.98</b><span>Krippendorff's agreement per criterion; none dropped</span></div>
    <div class="card stat rv"><b>0 flips</b><span>position flips on ladder pairs; 27 of 32 baseline pairs held across both orders</span></div>
    <div class="card stat rv"><b>7.8 → 6.6</b><span>padding an answer lowered its rubric score: length is not rewarded</span></div>
  </div>
  ${note(`<b>The ladder test.</b> Each of the eight quality tasks has a five-step ladder of outputs of known, strictly falling quality. A measure that cannot put the ladder in order cannot be trusted to rank the arms. This one could, perfectly.`)}`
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
  ${note(`<b>How to read the gap.</b> The side-by-side comparison is 20% of the score, and the brain won every decided pair. Leave it out and the brain still leads by about 6 points on hidden requirements and judged criteria. The repeat on the ten first-round tasks, judged on 25 criteria, agreed: 88.3 against 71.9.`)}`
)}

${sec(
  "tasks",
  "candidate6 · eight quality tasks · one build per arm",
  `Task by task: <em>every one</em> a win or a tie`,
  `${table(
    ["Task", "Plain", "Brain", "Hidden checks", "Blind pair"],
    [
      ["Portfolio and tax analysis (Spanish)", "54.4", `<span class="hi">95.0</span>`, "80% → 98%", verdict("win")],
      ["Survey statistics, rerun on unseen data", "69.7", `<span class="hi">91.5</span>`, "94% → 94%", verdict("win")],
      ["Bakery landing page", "70.9", `<span class="hi">91.5</span>`, "99% → 96%", verdict("win")],
      ["Code refactor, 66 hidden tests", "67.4", `<span class="hi">90.2</span>`, "87% → 88%", verdict("win")],
      ["Hosting comparison with planted traps", "66.3", `<span class="hi">88.7</span>`, "83% → 86%", verdict("win")],
      ["Spanish memo for a decision", "56.1", `<span class="hi">80.8</span>`, "61% → 75%", verdict("win")],
      ["Habit-tracker app*", "34.8", `<span class="hi">77.6</span>`, "– → 91%", verdict("tie")],
      ["Phone game", "53.1", `<span class="hi">73.1</span>`, "64% → 64%", verdict("win")],
    ],
    { num: [1, 2] }
  )}
  <div class="grid g2c" style="margin-top:18px">
    <div class="card rv">${pairs(
      "Finance, judged criteria (0–10)",
      "The biggest single gap: the brain's analysis led with the action and named its assumptions.",
      [
        { name: "Clarity for a phone reader", plain: 1, brain: 8, max: 10, v: "win" },
        { name: "Quality of the advice", plain: 4, brain: 9, max: 10, v: "win" },
        { name: "Risk and honesty", plain: 3, brain: 8, max: 10, v: "win" },
        { name: "Correctness of the numbers", plain: 8, brain: 9, max: 10, v: "win" },
      ]
    )}</div>
    <div class="card rv">${pairs(
      "Code refactor, judged criteria (0–10)",
      "A 5,000-order randomized comparison against the legacy code, and every invalid input rejected with a clear message.",
      [
        { name: "Completeness", plain: 8, brain: 9, max: 10, v: "win" },
        { name: "Correctness", plain: 8, brain: 9, max: 10, v: "win" },
        { name: "Robustness and edge cases", plain: 8, brain: 9, max: 10, v: "win" },
        { name: "Tests", plain: 8, brain: 9, max: 10, v: "win" },
      ]
    )}</div>
  </div>
  <p class="small">* The habit task's check could not open plain's add form, so it is left out of the averages.</p>
  ${note(`<b>From the judge's reasons.</b> Finance: "The plan is tied to his holdings… it names specific assumptions… and says when to see an adviser." Landing page: the open-now status "deliberately uses Seville time whatever time zone the phone is set to", with tests for midnight and Saturday to Monday. Statistics: "unit tests checked against values from R."`)}`
)}

${sec(
  "c6",
  "Q5 · candidate6",
  `Four changes that <em>built the lead</em>`,
  `<div class="grid g2c">
    ${card("1", "An expert pass before done", `<p class="muted">The edge cases, tests, caveats and extras a senior specialist would add unasked. Then reply result-first, short and plain.</p>`, "glow-b")}
    ${card("2", "Edge-case tests on Fix", `<p class="muted">Every fix now adds tests for the edge cases the change touches.</p>`)}
    ${card("3", "Lighter one-chat builds", `<p class="muted">Checkpoint every two or three features, one browser script at the end, and size-1 finance.</p>`)}
    ${card("4", "One-call release anywhere", `<p class="muted"><code>brain release --run-gates --push</code> merges into <code>main</code> in any repository, in one call.</p>`)}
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
    ],
    { max: 1.6 }
  )}</div>
  ${note(`The expert pass bought exactly what a senior specialist adds: tests, reproducible scripts, dated sources and the extras nobody asked for but everybody expects.`)}`
)}

${sec(
  "defects",
  "Each fix has a test",
  `Fixed <em>along the way</em>`,
  `<div class="grid g2c">
    ${card("Engine", "learn correction", `<p class="muted">A loop in <code>learn correction --text</code> was found and fixed, with a test.</p>`)}
    ${card("Release", "One call, any repository", `<p class="muted">Now one call: the owner's project beside the brain is adopted, any other repository fast-forwarded. That removed a third of the extra cost.</p>`)}
    ${card("Task", "A check that could not open a dialog", `<p class="muted">q-app-habit's check now opens an add dialog. One plain output it still cannot drive is excluded, and the task's pair is reported as a tie.</p>`)}
    ${card("Report", "Builds and minutes", `<p class="muted">The report now counts builds, not judge rows, and shows wall-clock minutes.</p>`)}
  </div>`
)}
${next(["evidence", "Evidence"], ["research", "Research"])}`,
};
