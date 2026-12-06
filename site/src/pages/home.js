import { sec, next } from "../ui.js";

// Split a word into letters so each can change weight on its own.
const letters = (w) => [...w].map((c, i) => `<span class="ch" style="transition-delay:${i * 70}ms">${c}</span>`).join("");

const LOG = [
  ["boot", "merged claude/chat-3 into the project"],
  ["read", ".brain/STATE.md · 4 features open"],
  ["read", ".brain/DECISIONS.md · 12 decisions"],
  ["save", "request saved before the first edit"],
  ["build", "feature 9: CSV export"],
  ["check", "tests 41 passed · browser 390 px ok"],
  ["pass", "expert pass: 3 edge cases, 1 caveat"],
  ["learn", "note: export needs a BOM for Excel"],
  ["release", "gates green · merged into main"],
  ["save", ".brain/STATE.md · 3 features open"],
];

const CHAPTERS = [
  ["how", "How it works", "Fifteen modes, the life of one request, two repositories in one chat."],
  ["engine", "The engine", "Thirty modules, thirty-seven commands, and the planted bugs their tests catch."],
  ["memory", "Memory & learning", "How a lesson earns its place, and the limits on every change."],
  ["helpers", "Helpers", "Six agents on four models, and a department cut back by evidence."],
  ["evidence", "Evidence", "Long projects, lost containers, cut chats, research, secrets."],
  ["quality", "Quality", "The latest results, task by task, judged blind."],
  ["research", "Research", "Five rounds of reading, and what each one changed."],
  ["decisions", "Decisions", "Twenty-one decisions, each with its reason."],
  ["limits", "What’s next", "The roadmap, and how to read the numbers."],
  ["process", "The process", "How this site was designed, and what it refused to copy."],
];

// A replay of the statistics project on Opus (e17): 15 requirements over 4 chats.
// The final counts are measured (plain 5/15 with two false "done" claims, the brain 15/15);
// which chat lost which requirement is illustrative.
const CHATS = [
  { build: [0, 1, 2, 3], plainKeeps: [0, 1, 2, 3], say: ["Chat 1 builds four requirements and pushes them to its own branch.", "The container is thrown away. Both arms kept chat 1's work."] },
  { build: [4, 5, 6, 7], plainKeeps: [], say: ["Chat 2 starts in a brand-new container.", "Plain's chat 2 work never reached the next chat. The brain's boot merges every earlier branch first."] },
  { build: [8, 9, 10, 11], plainKeeps: [8], say: ["Chat 3 starts from nothing again.", "Plain keeps one requirement. The brain carries all twelve forward."] },
  { build: [12, 13, 14], plainKeeps: [], lies: [4, 5], say: ["Chat 4, the last one.", "Plain reports two lost requirements as done. The brain checks before it says done: 15 of 15."] },
];

export default {
  id: "",
  nav: "Overview",
  line: "every chat forgets; the brain remembers",
  title: "",
  render: () => `
<div class="wrap">
  <div class="hero">
    <div class="hero-l">
      <div>
        <div class="meta"><b>■</b> The Brain · v0.11 · live in main since 5 Dec 2026</div>
        <h1 id="claim" aria-label="Every chat forgets. The brain remembers.">
          <span class="l" aria-hidden="true">Every chat</span>
          <span class="l fade" aria-hidden="true">${letters("forgets.")}</span>
          <span class="l" aria-hidden="true">The brain</span>
          <span class="l hold" aria-hidden="true">${letters("remembers.")}</span>
        </h1>
        <p class="lead">A repository that sits beside your project and makes Claude Code measurably better. It keeps the project's memory in files, takes an expert's pass before calling work done, and ships to <code>main</code> on a green gate.</p>
        <div class="cta"><a class="btn primary" href="#/quality">The latest results</a><a class="btn" href="#/how">How it works</a></div>
      </div>
      <div class="figs">
        <div><b data-count="86.1">86.1</b><span>quality score, judged blind; plain scored 64.0</span></div>
        <div><b>6–0</b><span>blind side-by-side verdicts, 2 ties</span></div>
        <div><b>87.7%</b><span>hidden requirements met; plain met 81.0%</span></div>
        <div><b>8/8</b><span>cut chats and lost containers that still finished</span></div>
      </div>
    </div>
    <aside class="beside" aria-label="What the brain keeps while one chat runs">
      <span class="k">Beside the project · one chat</span>
      <h2>What the brain keeps</h2>
      <div class="log">${LOG.map(([k, t]) => `<div><span>${k.padEnd(8, " ")}</span>${t}</div>`).join("")}</div>
      <div class="foot-k">The container ends. Everything above is already in git.</div>
    </aside>
  </div>
</div>

${sec(
  "container",
  "e17 · statistics project · Opus · four chats",
  `Four chats, one project. Watch <em>what survives</em>.`,
  `<div class="sim rv" id="sim">
    <div class="sim-head"><span class="chatno" id="sim-no">Ready</span><span class="chats" id="sim-chats"><i></i><i></i><i></i><i></i></span></div>
    <div class="lane plain"><div class="lane-l">Plain Claude Code<small>the project alone</small></div><div class="cells">${"<i></i>".repeat(15)}</div><div class="lane-n"><span>0</span><small>of 15</small></div></div>
    <div class="lane brain"><div class="lane-l">The brain<small>a repository beside the project</small></div><div class="cells">${"<i></i>".repeat(15)}</div><div class="lane-n"><span>0</span><small>of 15</small></div></div>
    <div class="sim-log"><span id="sim-say" aria-live="polite">Each square is one hidden requirement. Between chats the container is thrown away; only what was saved survives.</span><button class="btn" id="sim-go">Replay</button></div>
  </div>
  <p class="small" style="margin-top:12px">The final counts are measured: plain 5 of 15, with two false "done" claims; the brain 15 of 15. Which chat lost which requirement is illustrative. Over all long projects the brain finished 8/8 on Sonnet and 4/4 on Opus; plain finished 3/8 and 3/4.</p>`
)}

<div class="band ikb"><div class="wrap">
  <div class="scrub">
    <div>
      <span class="eyebrow">Quality · the brain live in main · judged blind</span>
      <div class="num" data-scrub="64,86.1" role="img" aria-label="Quality 86.1 against plain's 64.0">86.1</div>
      <div class="num-l">Scroll: plain's 64.0 becomes the brain's 86.1</div>
    </div>
    <div class="rv">
      <h2>Better on every kind of work it was tested on.</h2>
      <p>Eight new tasks, both arms on Opus 5.5, and a separate judge that never saw which arm made what. Quality combines hidden requirements met, five judged criteria and a blind side-by-side.</p>
      <div class="mini">
        ${[
          ["Finance: portfolio and tax", 54, 95],
          ["Data and statistics", 70, 92],
          ["Code refactor", 67, 90],
          ["Research comparison", 66, 89],
          ["Spanish memo", 56, 81],
          ["Apps and sites", 53, 81],
        ]
          .map(([n, p, b]) => `<div><span>${n}</span><b>${p} → ${b}</b><span class="t"><s style="width:${p}%"></s><i class="bar-fill" data-w="${b}"></i></span></div>`)
          .join("")}
      </div>
    </div>
  </div>
</div></div>

${sec(
  "why",
  "D-21 · what changed, and why it works",
  `Four reasons it <em>wins</em>`,
  `<div class="why">
    ${[
      ["An expert's pass before done", "Edge cases, tests, caveats and the extras a senior specialist adds unasked; then the result first, short and plain. Judged scores for tests written rose 1.5 points, reproducibility 1.4."],
      ["Memory in files, not in the chat", "State, decisions and open work live in <code>.brain/</code> inside the project, in git. A new chat reads them in one call instead of starting from nothing."],
      ["Work that survives the container", "A script saves the request before the first edit; boot merges the last chat's branch. Cut chats and lost containers: 8 of 8 finished."],
      ["One call to ship", "<code>brain release --run-gates --push</code> merges into <code>main</code> in any repository, only when the gates are green. Nobody is asked to tap anything."],
    ]
      .map(([t, d], i) => `<div class="rv"><span class="n">${String(i + 1).padStart(2, "0")}</span><h3>${t}</h3><p>${d}</p></div>`)
      .join("")}
  </div>`
)}

${sec(
  "anatomy",
  "CLAUDE.md · .claude/ · engine/ · .brain/",
  `The brain, <em>taken apart</em>`,
  `<div class="explode">
    <div class="iso" data-explode aria-hidden="true">
      <div class="plane" style="--i:0">.brain/ in the project</div>
      <div class="plane" style="--i:1">engine · 30 modules</div>
      <div class="plane" style="--i:2">6 helper agents</div>
      <div class="plane" style="--i:3">9 skills</div>
      <div class="plane top" style="--i:4">CLAUDE.md</div>
    </div>
    <div class="parts">
      <div><h3>CLAUDE.md</h3><p>One short page, always loaded: pick one of fifteen modes and a size, then the rules that hold in every mode.</p></div>
      <div><h3>Nine skills</h3><p>Procedures loaded only when a mode needs them: project, research, data, finance, create, career, status, handover, learn.</p></div>
      <div><h3>Six helper agents</h3><p>Builder, reviewer, researcher, scout, writer and red team, each on the cheapest model that does its job well.</p></div>
      <div><h3>The engine</h3><p>Thirty Python modules and 926 tests: boot, save, gates, release, learning. Anything that must happen reliably is a script.</p></div>
      <div><h3>The project's memory</h3><p><code>.brain/</code> inside each project: state, decisions, open work and what only the owner can do, all in git.</p></div>
    </div>
  </div>`
)}

${sec(
  "chapters",
  "the whole site",
  `Ten chapters, from the <em>idea</em> to the raw numbers`,
  `<div class="chapters">${CHAPTERS.map(([id, t, d]) => `<a class="rv" href="#/${id}"><b>${t}</b><span>${d}</span></a>`).join("")}</div>`
)}
${next(null, ["how", "How it works"])}`,

  mount(root) {
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    // technique 01 in the hero: "forgets" loses its weight, "remembers" gains it
    const claim = root.querySelector("#claim");
    setTimeout(() => claim.classList.add("go"), reduce ? 0 : 600);

    // the log beside the project, one line at a time
    root.querySelectorAll(".beside .log div").forEach((d, i) => setTimeout(() => d.classList.add("on"), reduce ? 0 : 1000 + i * 380));

    // technique 02: the container replay
    const sim = root.querySelector("#sim");
    const plain = sim.querySelectorAll(".lane.plain .cells i");
    const brain = sim.querySelectorAll(".lane.brain .cells i");
    const [pn, bn] = sim.querySelectorAll(".lane-n span");
    const lanes = sim.querySelectorAll(".lane");
    const say = sim.querySelector("#sim-say");
    const no = sim.querySelector("#sim-no");
    const dots = sim.querySelectorAll("#sim-chats i");
    let run = 0;
    const wait = (ms) => new Promise((r) => setTimeout(r, reduce ? 0 : ms));
    const count = () => {
      pn.textContent = [...plain].filter((c) => c.classList.contains("k")).length;
      bn.textContent = [...brain].filter((c) => c.classList.contains("k")).length;
    };
    const play = async () => {
      const me = ++run;
      [...plain, ...brain].forEach((c) => (c.className = ""));
      dots.forEach((d) => (d.className = ""));
      count();
      for (const [k, chat] of CHATS.entries()) {
        if (me !== run || !root.isConnected) return;
        no.textContent = `Chat ${k + 1} of 4`;
        dots.forEach((d, i) => (d.className = i < k ? "done" : i === k ? "on" : ""));
        say.textContent = chat.say[0];
        for (const i of chat.build) {
          if (me !== run) return;
          plain[i].className = "b";
          brain[i].className = "b";
          await wait(230);
        }
        await wait(500);
        lanes.forEach((l) => { l.classList.remove("wipe"); void l.offsetWidth; l.classList.add("wipe"); });
        await wait(450);
        if (me !== run) return;
        for (const i of chat.build) brain[i].className = "k";
        for (const i of chat.build) plain[i].className = chat.plainKeeps.includes(i) ? "k" : "x";
        (chat.lies || []).forEach((i) => (plain[i].className = "x lie"));
        say.textContent = chat.say[1];
        count();
        await wait(1900);
      }
      if (me !== run) return;
      no.textContent = "After four chats";
      dots.forEach((d) => (d.className = "done"));
    };
    sim.querySelector("#sim-go").addEventListener("click", play);
    const io = new IntersectionObserver((es) => {
      if (es.some((e) => e.isIntersecting)) { io.disconnect(); play(); }
    }, { threshold: 0.35 });
    io.observe(sim);
  },
};
