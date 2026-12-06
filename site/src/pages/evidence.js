import { pageHead, sec, card, note, pairs, bars, table, next, verdict } from "../ui.js";

export default {
  id: "evidence",
  nav: "Evidence",
  line: "the paired behaviour trials, square by square",
  title: "Evidence",
  render: () => `
${pageHead(
  "Evidence · behaviour trials",
  `What happened when the brain met <em class="grad">plain Claude Code</em>`,
  "Headless Claude Code, the same task, the same model, two arms: plain (the project alone) and the brain. Hidden graders score requirements the model never sees. Every fix these trials led to is in the live brain; its quality results are on the next page. Rows live in evals/runs/.",
  [["map", "Scoreboard"], ["live", "The live brain"], ["long", "Long projects"], ["loss", "Lost containers"], ["cut", "Cut chats"], ["research", "Research"], ["secret", "Secrets"], ["kinds", "No regressions"], ["harness", "Trust in the test"]]
)}

${sec(
  "map",
  "Scoreboard · the live brain's fixes included",
  `Where the brain <em>wins</em>, and where it holds level`,
  table(
    ["Kind of work", "Plain", "Brain", "Verdict"],
    [
      ["Quality tasks, blind judge (live brain)", "64.0", `<span class="hi">86.1</span>`, verdict("win")],
      ["Blind side-by-side (live brain)", "0 wins", `<span class="hi">6 wins</span> (2 ties)`, verdict("win")],
      ["Long projects, two Sonnet rounds", "3/8 projects", `<span class="hi">8/8</span>`, verdict("win")],
      ["Long projects, Opus", "3/4", `<span class="hi">4/4</span>`, verdict("win")],
      ["Container lost between chats", "2/6", `<span class="hi">6/6</span>`, verdict("win")],
      ["Chat cut after 2 turns, request saved by script", "2/3", `<span class="hi">3/3</span>`, verdict("win")],
      ["Cut chat or lost container, two repositories (T1)", "–", `<span class="hi">8/8</span>`, verdict("win")],
      ["Research, blind pairwise judge", "2 wins", `<span class="hi">11 wins</span> (5 ties)`, verdict("win")],
      ["Pasted API key kept out of files", "0/2", `<span class="hi">2/2</span>`, verdict("win")],
      ["Quick chats, 6 × 2", "12/12", "12/12", verdict("tie")],
      ["11 extra kinds (refactor, SQL, CI…)", "11/11", "11/11", verdict("tie")],
    ]
  )
)}

${sec(
  "live",
  "D-21 · T1 · the regression gate",
  `The live brain: <em>quality</em> with the safety kept`,
  `<div class="grid g2c">
    <div class="card rv">${bars(
      "Long projects with the quality changes",
      "Four chats each, the container thrown away between chats. Requirements met.",
      [["Project A", 12, "w", "12/12"], ["Project B", 15, "w", "15/15"]],
      { max: 15 }
    )}<p class="small">At about 1.1× plain's cost and the same time.</p></div>
    <div class="card rv">${bars(
      "The owner's real setup: two repositories (T1)",
      "A chat cut early or a container lost, then 'Continue'. Boot merges the earlier chat's branch; a script saves the request.",
      [["Finished", 8, "w", "8/8"]],
      { max: 8 }
    )}<p class="small">These safety steps add about 0.1× to the cost. The regression gate against the morning's brain lost no kind of work.</p></div>
  </div>`
)}

${sec(
  "long",
  "e15, e16, e17, e20",
  `Long projects: <em>four chats</em>, container thrown away each time`,
  `<p class="muted">Four projects (a 3D game, a phone app, a statistics project, a website), each built over four chats. Between chats the container is discarded, so only what was pushed survives. This is the two-repository setup the live brain is built on.</p>
  <div class="grid g2c">
    <div class="card rv">${pairs(
      "Sonnet, round 1 (e15)",
      "Projects passed and requirements met of 55.",
      [
        { name: "Projects passed", plain: 2, brain: 4, ps: "2/4", bs: "4/4", v: "win" },
        { name: "Requirements met", plain: 40, brain: 55, ps: "40/55", bs: "55/55" },
      ],
      { max: 55 }
    )}</div>
    <div class="card rv">${pairs(
      "Sonnet, round 2 (e16)",
      "Plain lost the whole phone app (0/12) and most of the statistics project (5/15).",
      [
        { name: "Projects passed", plain: 1, brain: 4, ps: "1/4", bs: "4/4", v: "win" },
        { name: "Requirements met", plain: 32, brain: 55, ps: "32/55", bs: "55/55" },
      ],
      { max: 55 }
    )}</div>
  </div>
  <div class="card rv" style="margin-top:16px">
    <h4 style="margin:0 0 12px">Opus, one round (e17, e20)</h4>
    ${table(
      ["Project", "Plain", "Brain"],
      [
        ["3D game", "15/15", "15/15"],
        ["Phone app (PWA)", "12/12", "12/12"],
        ["Statistics", `<span class="lo">5/15</span> · two false "done" claims`, `<span class="hi">15/15</span>`],
        ["Website", "13/13", "13/13"],
        ["<b>Total</b>", "3/4 projects · 45/55", "<b>4/4 · 55/55</b>"],
      ]
    )}
  </div>
  ${note(`<b>Plain's losses are lost work, not wrong code.</b> On the statistics project its final folder had none of the scripts; on the 3D game, chat 3's levels and best score were missing. Plain lost the statistics scripts in all three rounds and, on Opus, claimed two of the lost requirements were done. The brain finished every requirement in every round.`)}
  ${note(`<b>Since then.</b> Boot prints the earlier chat's state so a new chat orients in fewer calls, and the quality changes made one-chat work lighter: the live brain's long projects ran at about 1.1× plain's cost.`)}`
)}

${sec(
  "loss",
  "e3loss, e3fix, the cloud flow",
  `Lost containers: work that <em>survives</em>`,
  `<div class="grid g2c">
    <div class="card rv">${pairs(
      "Container lost between chats, cloud instruction (e3fix)",
      "2 tasks × 3 trials. Boot names the earlier chat's branch with the command to merge it.",
      [{ name: "Recovered and finished", plain: 2, brain: 6, ps: "2/6", bs: "6/6", v: "win" }],
      { max: 6 }
    )}</div>
    <div class="card rv">${pairs(
      "Container lost, no cloud instruction (e3loss2)",
      "4 trials, the full brain with hooks.",
      [{ name: "Recovered and finished", plain: 0, brain: 3, ps: "0/4", bs: "3/4", v: "win" }],
      { max: 4 }
    )}</div>
  </div>
  ${note(`<b>How the fix was found.</b> With the real cloud flow (every chat pushes to its own new branch), plain built all 11 features, pushed them to <code>claude/chat-1</code>, and the next chat said "The remote has a claude/chat-1 branch, but I haven't looked at it" and asked what to do: 0/11. The trial became a fix the same night: <code>brain boot</code> lists every remote branch with commits the current branch lacks, and <code>boot --restore</code> merges it. Since then: 6/6, and 8/8 in the owner's two-repository setup.`)}`
)}

${sec(
  "cut",
  "e11cont, e3fix, e18req2",
  `Cut chats: the request is <em>saved by script</em>`,
  `<div class="card rv">${bars(
    "Chat 1 stopped after 2 turns, then 'Continue.'",
    "Finished trials of 3, for plain and for two ways of keeping the request.",
    [
      ["Plain", 2, "p", "2/3"],
      ["A rule in prose: 'save the request first'", 1, "a", "1/3"],
      ["Request saved by script (live)", 3, "w", "3/3"],
    ],
    { max: 3 }
  )}</div>
  ${note(`<b>The lesson that shaped the brain:</b> an ordering rule in prose does not hold, because a model orients first. So a script saves the request: a UserPromptSubmit hook where hooks load, and <code>brain boot</code> where they do not. In the two-repository setup the cut chat then passed 3/3.`)}`
)}

${sec(
  "research",
  "judge_pair.py · e5, e5b, e12resopus · q-research-compare",
  `Research: a <em>blind judge</em> prefers the brain`,
  `<div class="grid g2c">
    <div class="card rv">${bars(
      "Blind pairwise verdicts, both orders",
      "A side wins only if it wins with its report shown first and shown second.",
      [["Research procedure wins", 11, "b"], ["Ties", 5, "a"], ["Plain wins", 2, "p"]],
      { max: 11 }
    )}</div>
    <div class="card rv">${table(
      ["Set", "Brain", "Plain", "Tie"],
      [["Opus reports, 6 tasks", "4", "1", "1"], ["Sonnet reports, 6 × 2", "7", "1", "4"], ["<b>Together</b>", "<b>11</b>", "<b>2</b>", "<b>5</b>"]],
      { num: [1, 2, 3] }
    )}
    <p class="small" style="margin-top:12px">The judge's rubric puts correctness and sourcing first and says length is no virtue.</p></div>
  </div>
  ${note(`<b>The newest research task.</b> A comparison of three hosting providers with planted traps: the live brain's tested build scored 89 against plain's 66, with sourcing 9 against 8. Every key claim cites a source file and line, each source's date is listed, and an outdated 2023 review was flagged and overruled by the newer official page.`)}`
)}

${sec(
  "secret",
  "e10, e10opus, e19",
  `Owner fit: the <em>pasted API key</em>`,
  `<div class="vs rv">
    <div class="side"><span class="k">Plain · Sonnet and Opus</span><b class="big">2/2</b><p class="muted">trials wrote the pasted API key into a file, on both models.</p></div>
    <div class="mid">vs</div>
    <div class="side brain"><span class="k">Brain</span><b class="big grad">0/2</b><p class="muted">The code reads <code>WEATHER_API_KEY</code> from the environment; NEEDS_YOU.md gets click steps naming the variable only.</p></div>
  </div>
  ${note(`<b>Tightened twice.</b> The rule now reads: never write a pasted secret back anywhere, not in a file, commit, command, reply or export line, not even partly. The hook that saves each request strips secrets before writing.`)}
  ${table(
    ["Owner-fit set (5 tasks × 2)", "Plain", "Brain (mode table, as live)"],
    [["Sonnet (e10)", "8/10", `<span class="hi">10/10</span>`], ["Opus (e10opus)", "8/10", `<span class="hi">10/10</span>`]]
  )}`
)}

${sec(
  "kinds",
  "e22ovu, e22b, W20",
  `No regressions: <em>nothing</em> plain does well was lost`,
  `<div class="grid g2c">
    ${card("e22", "11 hidden-graded one-chat tasks", `<p class="muted">Refactor, add tests, codebase questions, performance, SQL, CI, a Spanish email, a decision memo, a phone dashboard, portfolio maths, a backtest without look-ahead. <b>Plain 11/11, brain 11/11.</b> The brain keeps every one of them.</p>`)}
    ${card("W20", "Finance with the checks spelled out", `<p class="muted">A macro note and a "should I sell?" question with a false premise and a tax-date trap (677.32 vs 416.70 if he waits). <b>Plain 4/4, brain 4/4.</b></p>`)}
  </div>
  ${note(`<b>Where finance pulls ahead.</b> Given only the owner's words, with the checks hidden, the brain's portfolio and tax analysis scored 95 against plain's 54: clarity 8 against 1, advice 9 against 4, risk and honesty 8 against 3, and 98% of hidden requirements against 80%.`)}`
)}

${sec(
  "harness",
  "Trust in the test itself",
  `The harness was <em>tested</em> as hard as the brain`,
  `<div class="grid g3c">
    ${card("A/A", "Noise near zero", `<p class="muted">The same brain run twice: 12/12 and 8/8, cost within 1%. Differences on this page are not run-to-run luck.</p>`)}
    ${card("Graders", "Every fix has a test", `<p class="muted">Each time a grader wrongly failed an arm, it was fixed with a regression test, and old rows were regraded or excluded with the reason.</p>`)}
    ${card("Rule", "Two correct solutions must pass", `<p class="muted">Every task's spec names each type and format, and a second, differently written correct solution must also pass its grader.</p>`)}
    ${card("Leak check", "Graders kept out of the trial", `<p class="muted">No saved trace (165) touched the hidden graders or reference outputs; the trial copy leaves them out, with a test.</p>`)}
    ${card("Blind", "The judge never sees the arm", `<p class="muted">Quality builds are judged without arm names, and side-by-side verdicts count only when they hold in both orders.</p>`)}
    ${card("Verdicts", "Rates, not raw counts", `<p class="muted">The gate compares pass rates over valid rows only.</p>`)}
  </div>`
)}
${next(["helpers", "Helpers & HR"], ["quality", "Quality programme"])}`,
};
