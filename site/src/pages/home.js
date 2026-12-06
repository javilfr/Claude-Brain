import { sec, note, pairs, next, receipt } from "../ui.js";

export default {
  id: "",
  nav: "Overview",
  dish: "a claim, corrected in red ink",
  title: "",
  render: () => `
<div class="wrap hero">
  <div class="slip"><span><b>Ensayo emparejado</b> · a paired trial</span><span>arm A: plain Claude Code</span><span>arm B: the brain</span><span>grader: hidden checks + a blind judge</span><span>v0.11.0</span></div>
  <h1 class="claim">The brain makes Claude&nbsp;Code <span class="strike">better</span>.</h1>
  <p class="correction">Only where work can be lost: 8/8 long projects vs 3/8. A tie on quick chats. And it costs more.</p>

  <div class="hero-split">
    <div class="raw">
      <span class="arm-label">Arm A · plain</span>
      <h3>A chat starts from nothing</h3>
      <p>A cloud chat runs in a container that is thrown away. It can be cut off at any call. When the container went, plain Claude Code usually lost the work, and in the trials it often did not even look for the branch the last chat had pushed.</p>
      <p><a href="#/evidence">What happened in the trials</a></p>
    </div>
    <div>
      <span class="arm-label">Arm B · the brain</span>
      <h3 style="font:400 28px/1.1 var(--display);margin:0 0 10px">A repository that sits beside the project</h3>
      <p class="muted">One short <code>CLAUDE.md</code>, nine skills, six helper agents and a 30-module engine. It sorts each request into one of fifteen modes, keeps the project's memory in files, checks its own work, ships to <code>main</code> on a green gate, and learns only what the evidence lets it learn. Every rule had to survive a paired trial, or it was cut.</p>
      <div class="cta"><a class="btn primary" href="#/evidence">The evidence</a><a class="btn" href="#/how">How it works</a><a class="btn" href="#/taller">How this page was made</a></div>
    </div>
  </div>

  <div class="ticker">
    <div><b>8/8</b><span>long projects finished by the brain over two Sonnet rounds. Plain finished 3/8.</span></div>
    <div><b data-count="86.1">86.1</b><span>blind quality score, against plain's 64.0, on eight tasks</span></div>
    <div><b>6–0</b><span>blind pairwise verdicts for the brain, with 2 ties</span></div>
    <div><b data-count="926">926</b><span>engine tests passing at the last full run</span></div>
    <div><b>1.36×</b><span>what that quality costs, against plain</span></div>
  </div>
</div>

${sec(
  "headline",
  "evals/runs/e15–e20 · docs/plan/quality",
  `Large wins where work can be <em>lost</em>. Ties where it cannot.`,
  `<div class="grid g2c">
    <div class="card rv">${pairs(
      "Long projects: four chats, the container thrown away between each",
      "One square per requirement. Hollow red squares are requirements whose work was lost.",
      [
        { name: "Requirements met, Sonnet, 8 projects", plain: 72, brain: 110, ps: "72/110", bs: "110/110", v: "win" },
        { name: "Requirements met, Opus, 4 projects", plain: 45, brain: 55, ps: "45/55", bs: "55/55", v: "win" },
      ]
    )}</div>
    <div class="card rv">${pairs(
      "Quality, judged blind",
      "Eight quality tasks, Opus at medium effort, judged by Opus at high effort without arm names.",
      [
        { name: "Quality score (0–100)", plain: 64.0, brain: 86.1, v: "win" },
        { name: "Hidden requirements met", plain: 81.0, brain: 87.7, ps: "81.0%", bs: "87.7%", v: "win" },
      ],
      { max: 100 }
    )}</div>
  </div>
  <div class="receipts" style="margin-top:30px">
    ${receipt("PLAIN", "one long project · Opus · 4 chats", [["chats 1–4", "$1.60"], ["requirements", "45/55"], ["false 'done'", "2"]], "$1.60", { plain: true })}
    ${receipt("THE BRAIN", "one long project · Opus · 4 chats", [["chats 1–4", "$3.26"], ["requirements", "55/55"], ["false 'done'", "0"]], "$3.26", { scrawl: "2.0× the price" })}
  </div>
  <p class="small">Mean cost per project over the four Opus projects (e17, e20). Plain's two false "done" claims were on the statistics project.</p>
  ${note(`<b>The honest summary.</b> On one-chat builds, quick questions, finance with the checks spelled out and eleven extra kinds of task, plain Claude Code and the brain <b>tie</b>: plain was already good enough. The brain earns its keep where chats are lost or cut, where requirements are hidden, and where a blind judge compares the finish. It costs more every time: about 1–2 cents more per quick chat, about 1.6× on Sonnet long projects and 2× on Opus.`)}`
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
      ["evidence", "Evidence", "Every behaviour trial: long projects, lost containers, cut chats, quick chats, research, secrets."],
      ["quality", "Quality", "How the measure was validated, the baseline loss on code, and the changes that turned it into a lead."],
      ["research", "Research", "Five rounds of research memos and what each one changed."],
      ["decisions", "Decisions", "All 21 decisions, with the reason and what reversing each would mean."],
      ["limits", "Limits", "What is not known, what failed, and what the brain still does worse than plain."],
      ["taller", "El taller", "How this design was made: a creative audit, what it refused to copy, and its techniques."],
    ]
      .map(([id, t, d], i) => `<a class="card rv" href="#/${id}"><span class="k">${String(i + 2).padStart(2, "0")} →</span><h3 style="font:400 26px/1.1 var(--display)">${t}</h3><p class="muted">${d}</p></a>`)
      .join("")}
  </div>`
)}
${next(null, ["how", "How it works"])}`,
};
