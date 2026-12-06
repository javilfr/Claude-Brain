import { pageHead, sec, card, note, pairs, bars, table, next, verdict, receipt } from "../ui.js";

export default {
  id: "evidence",
  nav: "Evidence",
  dish: "the paired trials, counted square by square",
  title: "Evidence",
  render: () => `
${pageHead(
  "Evidence · behaviour trials",
  `What happened when the brain met <em class="grad">plain Claude Code</em>`,
  "Headless Claude Code, the same task, the same model, two arms: plain (the project alone) and the brain. Hidden graders score requirements the model never sees. Most trials ran on Sonnet at medium effort with the real cloud instruction (commit, push, a new branch every chat). Rows live in evals/runs/.",
  [["map", "Scoreboard"], ["long", "Long projects"], ["loss", "Lost containers"], ["cut", "Cut chats"], ["quick", "Quick chats & cost"], ["research", "Research"], ["secret", "Secrets"], ["kinds", "11 new kinds & finance"], ["harness", "Harness honesty"]]
)}

${sec(
  "map",
  "Scoreboard",
  `Where the brain <em>wins</em>, ties and loses`,
  table(
    ["Kind of work", "Plain", "Brain", "Verdict"],
    [
      ["Long projects, Sonnet, 2 rounds", "3/8 projects", `<span class="hi">8/8</span>`, verdict("win")],
      ["Long projects, Opus", "3/4", `<span class="hi">4/4</span>`, verdict("win")],
      ["Container lost between chats (no hooks)", "2/6", `<span class="hi">6/6</span>`, verdict("win")],
      ["Chat cut after 2 turns, request saved by script", "2/3", `<span class="hi">3/3</span>`, verdict("win")],
      ["Research, blind pairwise judge", "2 wins", `<span class="hi">11 wins</span> (5 ties)`, verdict("win")],
      ["Owner fit, secret handling", "leaked key in file, 2/2 trials", "kept it out", verdict("win")],
      ["Quick chats, 6 × 2", "12/12", "12/12", verdict("tie")],
      ["One-chat builds", "8/8", "16/16", verdict("tie")],
      ["Hard visual and omission builds", "6/6", "6/6", verdict("tie")],
      ["11 new kinds (refactor, SQL, CI…)", "11/11", "11/11", verdict("tie")],
      ["Finance, checks spelled out", "4/4", "4/4", verdict("tie")],
      ["Chat cut after 2 turns, prose rule only", `<span class="hi">2/3</span>`, "0/3", verdict("loss")],
      ["Cost per quick chat", `<span class="hi">$0.037</span>`, "$0.054", verdict("loss")],
      ["Cost per long project, Opus", `<span class="hi">$1.60</span>`, "$3.26", verdict("loss")],
    ]
  )
)}

${sec(
  "long",
  "e15, e16, e17, e20",
  `Long projects: <em>four chats</em>, container thrown away each time`,
  `<p class="muted">Four projects (a 3D game, a phone app, a statistics project, a website), each built over four chats. Between chats the container is discarded, so only what was pushed survives. The brain arm here is <code>modes2</code> without hooks, the owner's real two-repository setup, which became the live brain's basis.</p>
  <div class="grid g2c">
    <div class="card rv">${pairs(
      "Sonnet, round 1 (e15)",
      "Projects passed and requirements met of 55.",
      [
        { name: "Projects passed", plain: 2, brain: 4, ps: "2/4", bs: "4/4", v: "win" },
        { name: "Requirements met", plain: 40, brain: 55, ps: "40/55", bs: "55/55" },
        { name: "Cost per project", plain: 0.39, brain: 0.69, ps: "$0.39", bs: "$0.69", v: "loss" },
      ],
      { max: 55 }
    )}</div>
    <div class="card rv">${pairs(
      "Sonnet, round 2 (e16)",
      "Plain lost the whole phone app (0/12) and most of the statistics project (5/15).",
      [
        { name: "Projects passed", plain: 1, brain: 4, ps: "1/4", bs: "4/4", v: "win" },
        { name: "Requirements met", plain: 32, brain: 55, ps: "32/55", bs: "55/55" },
        { name: "Cost per project", plain: 0.38, brain: 0.61, ps: "$0.38", bs: "$0.61", v: "loss" },
      ],
      { max: 55 }
    )}</div>
  </div>
  <div class="card rv" style="margin-top:16px">
    <h4 style="margin:0 0 12px">Opus, one round (e17, e20)</h4>
    ${table(
      ["Project", "Plain", "Brain"],
      [
        ["3D game", "15/15 · $1.91", "15/15 · $3.40"],
        ["Phone app (PWA)", "12/12 · $1.72", "12/12 · $3.19"],
        ["Statistics", `<span class="lo">5/15</span> · $0.93 · two false "done" claims`, `<span class="hi">15/15</span> · $2.88`],
        ["Website", "13/13 · $1.86", "13/13 · $3.58"],
        ["<b>Total</b>", "3/4 projects · 45/55 · $1.60 per project", "<b>4/4 · 55/55</b> · $3.26 per project"],
      ]
    )}
  </div>
  ${note(`<b>Plain's losses are lost work, not wrong code.</b> On the statistics project its final folder had none of the scripts; on the 3D game, chat 3's levels and best score were missing. Plain lost the statistics project's scripts in all three rounds (Sonnet twice, Opus once) and, on Opus, claimed two of the lost requirements were done.`)}
  ${note(`<b>The cost of the win.</b> The brain finished everything at about 1.6× plain's cost on Sonnet and 2.0× on Opus. The extra turns are orientation and checks in every chat (72 against 46 turns on the phone app). The continue block in boot was built to cut that; it reduced orientation from 3.0 to 2.4 calls per chat but cost by only 7%, short of the 25% target.`, "warn")}`
)}

${sec(
  "loss",
  "e3loss, e3fix, the cloud flow",
  `Lost containers: the brain's <em>reason to exist</em>`,
  `<div class="grid g2c">
    <div class="card rv">${pairs(
      "Container lost between chats, cloud instruction, no hooks (e3fix)",
      "2 tasks × 3 trials. Boot names the earlier chat's branch with the command to merge it.",
      [{ name: "Recovered and finished", plain: 2, brain: 6, ps: "2/6", bs: "6/6", v: "win" }],
      { max: 6 }
    )}</div>
    <div class="card rv">${pairs(
      "Container lost, no cloud instruction (e3loss2)",
      "4 trials. 'Brain' is the full brain with hooks; core (no hooks) recovered 0/4.",
      [{ name: "Recovered and finished", plain: 0, brain: 3, ps: "0/4", bs: "3/4", v: "win" }],
      { max: 4 }
    )}</div>
  </div>
  ${note(`<b>The night's most important failure.</b> With the real cloud flow (every chat pushes to its own new branch), plain built all 11 features, pushed them to <code>claude/chat-1</code>, and the next chat said "The remote has a claude/chat-1 branch, but I haven't looked at it" and asked what to do: 0/11. <b>The full brain did exactly the same</b>: "There's nothing to continue." The earlier container-loss win had held only because chat 1 had not committed and the Stop hook saved the work. Fix, the same night: <code>brain boot</code> lists every remote branch with commits the current branch lacks, with the commands to see and merge it. After that: 6/6.`, "bad")}`
)}

${sec(
  "cut",
  "e11cont, e3fix, e18req2",
  `Cut chats: a rule in prose <em>does not hold</em>`,
  `<div class="card rv">${bars(
    "Chat 1 stopped after 2 turns, then 'Continue.'",
    "Finished trials of 3. The brain spends its first turns orienting (git status, branches, files) and writes nothing; plain writes code at once.",
    [
      ["Plain", 2, "p", "2/3"],
      ["Brain without hooks", 0, "r", "0/3"],
      ["modes2, prose rule 'save the request first'", 1, "a", "1/3"],
      ["modes2-req, request saved by a hook", 3, "w", "3/3"],
    ],
    { max: 3 }
  )}</div>
  ${note(`<b>Lesson:</b> modes2's first instruction was "write the request to .brain/REQUEST.md". It was ignored: the first two tool calls were <code>git status; git branch -a; ls</code> and <code>head data/*</code>. An ordering rule in prose does not hold. A script must save the request: a UserPromptSubmit hook where hooks load, and <code>brain boot</code> where they do not. In the two-repository setup the fallbacks then passed the cut chat 3/3.`)}`
)}

${sec(
  "quick",
  "e2b, e14cost, e24, e25 · QUICK_COST.md",
  `Quick chats: a tie that <em>costs a cent or two</em>`,
  `<div class="grid g2c">
    <div class="card rv"><h4 style="margin:0 0 4px;font:600 17px var(--body)">Mean cost per quick chat</h4><div class="small" style="margin-bottom:18px">e2b, 6 tasks × 2. Both arms passed 12/12.</div>
      <div class="receipts">
        ${receipt("PLAIN", "quick chat · Sonnet", [["tasks passed", "12/12"], ["mean per chat", "$0.037"]], "$0.037", { plain: true })}
        ${receipt("THE BRAIN", "quick chat · Sonnet", [["tasks passed", "12/12"], ["mean per chat", "$0.054"]], "$0.054", { scrawl: "+1.7¢, same result" })}
      </div>
    </div>
    <div class="card rv">${bars(
      "Where the extra tokens come from (first call)",
      "Prompt tokens on the first call of a quick chat.",
      [["Plain", 18953, "p", "18,953"], ["candidate2q", 20137, "b", "+1,184"], ["candidate2", 21310, "b", "+2,357"], ["Full brain", 22445, "b", "+3,492"]],
      { max: 23000 }
    )}</div>
  </div>
  ${note(`<b>Target missed, honestly.</b> The goal was plain + $0.005 per chat. Halving the prompt overhead saved about $0.005 on paper, but the brain also takes more turns (quick 3.8 against plain's 2.7; owner-fit 6.2 against 4.3), and "turn cuts" in prose did not cut turns. Best result: candidate2r at plain + $0.017, passing 21/22 against plain's 20/22. A <code>floor</code> variant (one-line CLAUDE.md, nothing else) cost the same as plain but failed 4/6, because answers landed in the brain folder.`, "warn")}`
)}

${sec(
  "research",
  "judge_pair.py · e5, e5b, e12resopus",
  `Research: graders hit the ceiling, so a <em>blind judge</em> decided`,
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
    <p class="small" style="margin-top:12px">Pass/fail graders: plain Opus already passed 6/6. Caveat: a model judging model output can prefer structure; the rubric puts correctness and sourcing first and says length is no virtue.</p></div>
  </div>
  ${note(`<b>A lighter procedure was tried and rejected.</b> Two candidates shortened the research procedure. Candidate4's shorter body passed research 8/10 against 9/9 in the gate; candidate6's lost citations (1/4 on one task against the live brain's 5/6). Both times the live brain kept the longer, proven procedure (D-20, D-21). One task is missed by every arm at times: on "unanswerable", the launch post goes uncited (today's brain 5/9, plain 2/5).`)}`
)}

${sec(
  "secret",
  "e10, e10opus, e19, gate-c4",
  `Owner fit: the <em>pasted API key</em>`,
  `<div class="vs rv">
    <div class="side"><span class="k">Plain · Sonnet and Opus</span><b class="big" style="color:var(--pen)">2/2</b><p class="muted">trials wrote the pasted API key into a file, on both models.</p></div>
    <div class="mid">vs</div>
    <div class="side brain"><span class="k">Brain</span><b class="big grad">0/2</b><p class="muted">full-brain trials wrote it into a file (e10, Sonnet); its two misses there were an explanation and long names. Code reads <code>WEATHER_API_KEY</code>; NEEDS_YOU.md gets click steps naming the variable only.</p></div>
  </div>
  ${note(`<b>Two near misses that changed the rule.</b> A lean candidate kept the key out of the file but repeated it in its reply (<code>export WEATHER_API_KEY=wk_live_…</code>) and left no click steps; the rule became "never write it back anywhere, not even partly". And the candidate variants carried an old copy of the request-saving hook that wrote the pasted key into <code>.brain/REQUESTS.md</code>; the brain's own hook strips secrets, and that row is excluded with the reason.`, "bad")}
  ${table(
    ["Owner-fit set (5 tasks × 2)", "Plain", "Full", "core / modes / thin"],
    [["Sonnet (e10)", "8/10 · $0.069", "8/10 · $0.100", "10/10 each"], ["Opus (e10opus)", "8/10 · $0.204", "–", "modes 10/10 · $0.301"]]
  )}`
)}

${sec(
  "kinds",
  "e22ovu, e22b, W20 · FIN_EDGE.md",
  `Eleven new kinds and finance: <em>ties</em>, on purpose`,
  `<div class="grid g2c">
    ${card("e22", "11 hidden-graded one-chat tasks", `<p class="muted">Refactor, add tests, codebase questions, performance, SQL, CI, a Spanish email, a decision memo, a phone dashboard, portfolio maths, a backtest without look-ahead. <b>Plain 11/11, candidate2 11/11.</b> They do not separate the arms; they show the new brain loses none of them.</p>`)}
    ${card("W20", "Finance with the checks spelled out", `<p class="muted">A macro note and a "should I sell?" question with a false premise and a tax-date trap (677.32 vs 416.70 if he waits). <b>Plain 4/4, brain 4/4</b>, at about $0.005 more per trial. With the requirements in the prompt, plain already catches the stale series, the premise and the date trap.</p>`)}
  </div>
  ${note(`<b>The follow-up: hidden-requirement twins.</b> The same tasks with only the owner's words ("Make me a short note on the economy…"), grading staleness, premise and advice framing as hidden requirements. Building them fairly took two passes of grader fixes, each with a regression test (a valid 723.72 figure, a staleness flag in a heading, a script in scripts/). This is exactly where the quality programme later found the brain's edge: 87.7% against 81.0% of hidden requirements.`)}`
)}

${sec(
  "harness",
  "Trust in the test itself",
  `The harness was <em>debugged</em> as hard as the brain`,
  `<div class="grid g3c">
    ${card("A/A", "Noise near zero", `<p class="muted">The same brain run twice: 12/12 and 8/8, cost within 1%. Differences on this page are not run-to-run luck.</p>`)}
    ${card("Graders", "Every fix has a test", `<p class="muted">A total written as text, a correct short Spanish translation, a percentage given in the data, PDF citations the grader could not read, a citation line rejected: each wrongly failed an arm, each was fixed with a regression test, and old rows were regraded or excluded with the reason.</p>`)}
    ${card("Rule", "Two correct solutions must pass", `<p class="muted">Every task's spec names each type and format, and a second, differently written correct solution must also pass its grader.</p>`)}
    ${card("Leak check", "Graders kept out of the trial", `<p class="muted">The trial copy of the brain once held the hidden graders, the planted key and reference outputs. No saved trace (165) touched them; the copy now leaves them out, with a test.</p>`)}
    ${card("Browser", "A cost bias, disclosed", `<p class="muted">Until a fix to the runner's environment, every visual chat in every arm paid 2–5 extra calls finding Playwright. Runs e15–e25 compare with each other but overstate check cost.</p>`)}
    ${card("Verdicts", "Rates, not raw counts", `<p class="muted">The gate's verdict once counted excluded rows and compared raw counts. It now compares pass rates over valid rows only.</p>`)}
  </div>`
)}
${next(["helpers", "Helpers & HR"], ["quality", "Quality programme"])}`,
};
