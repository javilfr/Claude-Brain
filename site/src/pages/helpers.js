import { pageHead, sec, card, note, pairs, table, next } from "../ui.js";

const AGENTS = [
  ["scout", "Haiku", "Cheap read-only search; findings with file:line.", "c"],
  ["builder", "Sonnet · medium", "One bounded item with named files and an acceptance command. Ends with RESULT: verified / done, not verified / not done.", "v"],
  ["researcher", "Sonnet", "Cited answers from many pages; writes a memo.", "v"],
  ["reviewer", "Opus", "Fresh review of high-risk work; reports, does not fix. Criteria are yes/no 'passes when' lines, not scores.", "g"],
  ["writer", "Opus", "Starts cold: long or voice-sensitive prose. Works in parts, measures word counts, matches the language.", "g"],
  ["redteam", "Fable", "The most expensive helper: used once, at a one-way step (deleting data, hard-to-undo architecture, spending money, publishing).", "a"],
];

export default {
  id: "helpers",
  nav: "Helpers",
  line: "six agents, and a department cut back by evidence",
  title: "Helpers & HR",
  render: () => `
${pageHead(
  "Helpers, models and HR",
  `Six helpers, <em class="grad">four</em> models, one lesson in restraint`,
  "Multi-agent runs use about fifteen times the tokens of one conversation, and twenty parallel agents once hit the rate limit and produced nothing. So the brain keeps a small bench, sends helpers only where they pay, and gives every helper its own model so it never silently inherits the expensive one.",
  [["bench", "The bench"], ["models", "Which model"], ["hr", "The HR story"], ["ab", "The A/B that cut it back"]]
)}

${sec(
  "bench",
  "The six agents",
  `The <em>bench</em>`,
  `<div class="grid g3c">${AGENTS.map(([n, m, d, c]) => card(`<span class="tag ${c}">${m}</span>`, n, `<p class="muted">${d}</p>`)).join("")}</div>
  ${note(`<b>At most four helpers at once by default</b> (D-04). The owner's own history: 20 parallel agents hit the rate limit and produced nothing; ten exhausted the usage window at least twice in two days. Say "use more helpers" on a specific task to raise it.`)}`
)}

${sec(
  "models",
  "method/models.md",
  `Which model <em>leads</em>`,
  `${table(
    ["Setting", "Solved", "Cost per solved task", "Use"],
    [
      ["Opus 5.5 · medium", "93.1%", "$0.22", "The default lead"],
      ["Opus 5.5 · high", "95.5%", "$0.30", "First escalation"],
      ["Fable 5.2 · low", "94.6%", "$0.39", "Hard but well-specified tasks"],
      ["Fable 5.2 · high", "96.3%", "$1.39", "When planning itself is the hard part"],
    ],
    { num: [1, 2] }
  )}
  <p class="small" style="margin-top:10px">Anthropic's coding benchmark figures, as recorded in method/models.md (D-05). Fable leading Sonnet helpers cost 19% more than Opus for about the same score.</p>
  <div class="grid g2c" style="margin-top:16px">
    ${card("Rule", "Keep one model per session", `<p class="muted">A model switch, including a skill that names another model, re-reads the whole conversation at full price. Change effort instead. The owner picks the session model; the brain never switches it.</p>`)}
    ${card("Rule", "Every agent file names its model", `<p class="muted">A helper with no model inherits the lead's. The per-call model overrides the file, which is how a reviewer runs on a different model from the author.</p>`)}
  </div>`
)}

${sec(
  "hr",
  "D-09 → D-13 → D-15 → D-18",
  `The HR department: <em>built, tested, cut back</em>`,
  `<div class="tl">
    <div class="tl-item rv"><div class="d">D-09</div><h3>No HR, no board, no payroll simulation</h3><p>In an earlier project these were built and never used, and their text was paid for in every session.</p></div>
    <div class="tl-item owner rv"><div class="d">D-13 · owner's call, 2026-11-10</div><h3>HR after all, built lean</h3><p>100 agent templates kept as data in a rack that is never always-loaded; one script picks the template, model, effort and a token wage, writes the brief to a file, and settles real token use against the wage.</p></div>
    <div class="tl-item rv"><div class="d">D-15</div><h3>The first pre-registered A/B</h3><p>Automatically chosen templates passed 6 of 8 tasks against 8 of 8 for plain briefs, with 80% more tokens: the chosen template was the wrong kind of helper on 7 of 8. HR now writes a plain brief by default.</p></div>
    <div class="tl-item owner rv"><div class="d">D-18 · owner's call, 2026-12-05</div><h3>The default path is cut to what pays</h3><p>Helpers get a short plain brief (goal, files, acceptance command) and go straight to the six agents. HR stays installed and tested as an add-on. Nothing was deleted.</p></div>
  </div>`
)}

${sec(
  "ab",
  "evals/runs/ab.jsonl",
  `The A/B that <em>cut it back</em>`,
  `<div class="card rv">${pairs(
    "Template briefs vs plain briefs, 8 paired tasks",
    "Pre-registered before the run. 'Plain' here means a plain hand-written brief, the 'brain' bar means HR's auto-chosen template.",
    [
      { name: "Tasks passed", plain: 8, brain: 6, ps: "8/8", bs: "6/8", v: "loss" },
      { name: "Tokens (plain brief = 100)", plain: 100, brain: 180, ps: "100", bs: "180", v: "loss" },
    ],
    { labels: ["Plain brief", "Template"], max: 180 }
  )}</div>
  ${note(`<b>Why it matters.</b> This was the brain measuring one of its own features, finding it made things worse, and turning it off by default, even though the owner had asked for it. The same discipline cut about 370 tokens from the always-loaded text and stopped the radar from making a network call at every boot.`, "good")}`
)}
${next(["memory", "Memory & learning"], ["evidence", "Evidence"])}`,
};
