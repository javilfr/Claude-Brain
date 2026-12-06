import { sec, card, note, pairs, next } from "../ui.js";

export default {
  id: "",
  nav: "Overview",
  title: "",
  render: () => `
<div class="wrap hero">
  <span class="eyebrow">An open, measured study · version 0.11.0</span>
  <h1>A brain for <em class="grad">Claude Code</em>,<br/>tested against itself.</h1>
  <p class="lead">The Brain is a repository that sits next to any project and turns Claude Code into a disciplined
  co-worker for one person who works from his phone. It picks a way of working for each request, keeps the project's
  memory in files, checks its own work, ships to <code>main</code>, and learns only what the evidence lets it learn.
  This site explains every part of it and shows what hundreds of paired trials against plain Claude Code actually found:
  the wins, the ties and the losses.</p>
  <div class="cta">
    <a class="btn primary" href="#/evidence">See the evidence →</a>
    <a class="btn" href="#/how">How it works</a>
  </div>
  <div class="ticker">
    <div><b data-count="8">8/8</b><span>long projects finished by the brain (Sonnet, two rounds). Plain finished 3/8.</span></div>
    <div><b data-count="86.1">86.1</b><span>quality score against plain's 64.0 on eight blind-judged tasks</span></div>
    <div><b>6–0</b><span>blind pairwise verdicts, with 2 ties</span></div>
    <div><b data-count="926">926</b><span>engine tests passing at the last full run, over 30 Python modules</span></div>
    <div><b>1.36×</b><span>what that quality costs, against plain</span></div>
  </div>
</div>

${sec(
  "idea",
  "The question",
  `Can one written way of working make an AI agent <em>reliably</em> better?`,
  `<div class="grid g3c">
    ${card("The owner", "One person, a phone, no terminal", `<p class="muted">He types a request in the Claude app and expects finished work with evidence: an app visible on his phone, a memo with sources, a fix merged in <code>main</code>. He never merges, never opens a pull request, never sees a shell.</p>`)}
    ${card("The problem", "Every chat starts from nothing", `<p class="muted">A cloud chat runs in a container that is thrown away. A chat can be cut off at any call. Plain Claude Code that loses its container loses the work, and in the trials it often did not even look for the work the last chat pushed.</p>`)}
    ${card("The answer", "A brain in its own repository", `<p class="muted">One short <code>CLAUDE.md</code>, nine skills, six helper agents and a 30-module Python engine. It keeps no project's data: each project keeps its own state in <code>.brain/</code>. Every rule had to survive a paired trial, or it was cut.</p>`)}
  </div>`
)}

${sec(
  "headline",
  "What the trials showed",
  `Large wins where work can be <em>lost</em>. Ties where it cannot.`,
  `<div class="grid g2c">
    <div class="card rv">${pairs(
      "Long projects: four chats, container thrown away between each",
      "Projects fully finished. Sonnet: two rounds of four projects each. Opus: one round.",
      [
        { name: "Sonnet, 8 projects", plain: 3, brain: 8, ps: "3/8", bs: "8/8", v: "win" },
        { name: "Opus, 4 projects", plain: 3, brain: 4, ps: "3/4", bs: "4/4", v: "win" },
        { name: "Requirements met, Sonnet", plain: 72, brain: 110, ps: "72/110", bs: "110/110", v: "win" },
      ],
      { max: 110 }
    )}</div>
    <div class="card rv">${pairs(
      "Quality, judged blind",
      "Eight quality tasks, Opus at medium effort, judged by Opus at high effort without arm names.",
      [
        { name: "Quality score (0–100)", plain: 64.0, brain: 86.1, v: "win" },
        { name: "Hidden requirements met", plain: 81.0, brain: 87.7, ps: "81.0%", bs: "87.7%", v: "win" },
        { name: "Cost per task (plain = 1)", plain: 1, brain: 1.36, ps: "1.00×", bs: "1.36×", v: "loss" },
      ],
      { max: 100 }
    )}</div>
  </div>
  ${note(`<b>The honest summary.</b> On one-chat builds, quick questions, finance with the checks spelled out and the eleven extra kinds of task, plain Claude Code and the brain <b>tie</b>: plain was already good enough. The brain earns its keep where chats are lost or cut, where requirements are hidden, and where a blind judge compares the finish. It costs more every time: about 1–2 cents more per quick chat, and about 1.6× (Sonnet) to 2× (Opus) on long projects.`)}`
)}

${sec(
  "tour",
  "The site",
  `Ten pages, from the <em>idea</em> to the raw numbers`,
  `<div class="grid g3c">
    ${[
      ["how", "How it works", "The fifteen modes, the life of one request, and how two repositories work together in one chat."],
      ["engine", "The engine", "30 modules and 37 commands, which ones a session really uses, and how well their tests catch planted bugs."],
      ["memory", "Memory & learning", "How a lesson earns its place, why most never do, and the safety limits on every change."],
      ["helpers", "Helpers & HR", "Six agents on four models, the HR department that was built, tested and cut back."],
      ["evidence", "Evidence", "Every behaviour trial: long projects, lost containers, cut chats, quick chats, research, secrets."],
      ["quality", "Quality programme", "How the measure was validated, the baseline loss on code, and the changes that turned it into a lead."],
      ["research", "Research", "Five rounds of research memos and what each one changed."],
      ["decisions", "Decisions", "All 21 decisions, D-01 to D-21, with the reason and what reversing each would mean."],
      ["limits", "Limits", "What is not known, what failed, and what the brain still does worse than plain."],
    ]
      .map(([id, t, d]) => `<a class="card rv" href="#/${id}" style="text-decoration:none"><span class="k">→ ${t}</span><p class="muted">${d}</p></a>`)
      .join("")}
  </div>`
)}
${next(null, ["how", "How it works"])}`,
};
