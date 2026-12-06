import { sec, note, pairs, next, receipt } from "../ui.js";

export default {
  id: "",
  nav: "Overview",
  dish: "a claim, checked in red ink",
  title: "",
  render: () => `
<div class="wrap hero">
  <div class="slip"><span><b>Ensayo emparejado</b> · a paired trial</span><span>arm A: plain Claude Code</span><span>arm B: the brain</span><span>grader: hidden checks + a blind judge</span><span>v0.11.0</span></div>
  <h1 class="claim">The brain makes Claude&nbsp;Code <span class="ring">better</span>.</h1>
  <p class="correction">Checked blind: 86.1 vs 64.0 on quality, 6 wins, 0 losses.</p>

  <div class="hero-split">
    <div class="raw">
      <span class="arm-label">Arm A · plain</span>
      <h3>A capable model, starting from nothing</h3>
      <p>Plain Claude Code is good. But every cloud chat starts in a fresh container that is thrown away afterwards, with no memory of the last chat, no standing rules about the owner, and no habit of adding the tests and caveats an expert would add unasked.</p>
      <p><a href="#/evidence">What the trials showed</a></p>
    </div>
    <div>
      <span class="arm-label">Arm B · the brain</span>
      <h3 style="font:400 28px/1.1 var(--display);margin:0 0 10px">A repository that sits beside the project</h3>
      <p class="muted">One short <code>CLAUDE.md</code>, nine skills, six helper agents and a 30-module engine. It sorts each request into one of fifteen modes, keeps the project's memory in files, takes an expert's pass before calling work done, ships to <code>main</code> on a green gate, and learns only what the evidence lets it learn. Every rule had to win a paired trial to stay.</p>
      <div class="cta"><a class="btn primary" href="#/quality">The latest results</a><a class="btn" href="#/how">How it works</a><a class="btn" href="#/taller">How this page was made</a></div>
    </div>
  </div>

  <div class="ticker">
    <div><b data-count="86.1">86.1</b><span>blind quality score for the live brain, against plain's 64.0</span></div>
    <div><b>6–0</b><span>blind side-by-side verdicts, with 2 ties and no losses</span></div>
    <div><b>87.7%</b><span>hidden requirements met, against plain's 81.0%</span></div>
    <div><b>8/8</b><span>two-repository trials where a cut chat or a lost container still finished</span></div>
    <div><b data-count="926">926</b><span>engine tests passing at the last full run</span></div>
  </div>
</div>

${sec(
  "headline",
  "D-21 · the brain live in main · 5 Dec 2026",
  `Better on <em>every kind</em> of work it was tested on`,
  `<div class="grid g2c">
    <div class="card rv">${pairs(
      "The live brain against plain, eight new quality tasks",
      "Opus 5.5 at medium effort in both arms; a separate Opus judge graded every build blind.",
      [
        { name: "Quality score (0–100)", plain: 64.0, brain: 86.1, v: "win" },
        { name: "Hidden requirements met", plain: 81.0, brain: 87.7, ps: "81.0%", bs: "87.7%", v: "win" },
        { name: "Judged criteria (0–10)", plain: 7.3, brain: 7.9, max: 10, v: "win" },
      ],
      { max: 100 }
    )}</div>
    <div class="card rv">${pairs(
      "Quality by kind of work",
      "The tested build that went live (candidate6), quality 0–100, one build per arm and task.",
      [
        { name: "Finance: portfolio and tax", plain: 54, brain: 95, v: "win" },
        { name: "Data and statistics", plain: 70, brain: 92, v: "win" },
        { name: "Code refactor", plain: 67, brain: 90, v: "win" },
        { name: "Research comparison", plain: 66, brain: 89, v: "win" },
        { name: "Spanish memo", plain: 56, brain: 81, v: "win" },
        { name: "Apps and sites", plain: 53, brain: 81, v: "win" },
      ],
      { max: 100 }
    )}</div>
  </div>
  <div class="receipts" style="margin-top:30px">
    ${receipt("PLAIN", "seven quality tasks · Opus", [["quality", "62.5 / 100"], ["blind wins", "0"], ["time per task", "74 s"]], "$2.65", { plain: true })}
    ${receipt("THE BRAIN", "seven quality tasks · Opus", [["quality", "87.2 / 100"], ["blind wins", "7 of 7"], ["time per task", "89 s"]], "$3.27", { scrawl: "+25 points for +23%" })}
  </div>
  <p class="small">Receipts: candidate6's final round, the build that went live with two safety steps added. The live brain measured 1.36× plain's cost and lost no kind of work against the morning's brain.</p>
  ${note(`<b>Why it wins.</b> Before calling anything done, the brain takes an expert's pass: the edge cases, tests, caveats and extras a senior specialist would add unasked, then replies result first. The judge's criteria show it: tests written +1.5, test quality +1.5, reproducibility +1.4, dates given +1.0. Around that sit the things plain cannot do alone: memory across chats, a request that survives a cut chat, a branch that survives a lost container, and one call to merge into <code>main</code>.`)}`
)}

${sec(
  "tour",
  "the menu",
  `Eleven courses, from the <em>idea</em> to the raw numbers`,
  `<div class="grid g3c">
    ${[
      ["how", "How it works", "The fifteen modes, the life of one request, and how two repositories work together in one chat."],
      ["engine", "The engine", "30 modules and 37 commands, which ones a session really uses, and how many planted bugs their tests catch."],
      ["memory", "Memory & learning", "How a lesson earns its place, why most never do, and the safety limits on every change."],
      ["helpers", "Helpers & HR", "Six agents on four models, and the HR department that was built, tested and cut back."],
      ["evidence", "Evidence", "The behaviour trials behind the live brain: long projects, lost containers, cut chats, research, secrets."],
      ["quality", "Quality", "The latest results: how the measure was validated, task by task, and the changes that built the lead."],
      ["research", "Research", "Five rounds of research memos and what each one changed."],
      ["decisions", "Decisions", "All 21 decisions, with the reason and what reversing each would mean."],
      ["limits", "What’s next", "The roadmap, and how to read the numbers on this site."],
      ["taller", "El taller", "How this design was made: a creative audit, what it refused to copy, and its techniques."],
    ]
      .map(([id, t, d], i) => `<a class="card rv" href="#/${id}"><span class="k">${String(i + 2).padStart(2, "0")} →</span><h3 style="font:400 26px/1.1 var(--display)">${t}</h3><p class="muted">${d}</p></a>`)
      .join("")}
  </div>`
)}
${next(null, ["how", "How it works"])}`,
};
