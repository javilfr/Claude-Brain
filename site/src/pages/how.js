import { pageHead, sec, card, note, table, next } from "../ui.js";

const MODES = [
  ["quick", 0, "Any question answerable in a few lines, any topic", "Answer in one reply; no git, no files, no brain commands.", "Quick answers stay quick: no git, no files. Both arms passed 12/12."],
  ["fix", 1, "One bounded change in any repo", "Read, edit, add tests for the edge cases the change touches, then one call that runs the check, commits and pushes.", "Edge-case tests on every fix: the judged score for tests written rose 1.5 points (D-21)."],
  ["build", 2, "A one-chat deliverable, even an app", "The brain-project skill; a browser check for visual work.", "Visual work needs one short Playwright script at 390 px wide: not blank, no sideways scroll, main interaction drives a state change."],
  ["project", 3, "Long work over many chats", "The brain-project skill: features with checks, checkpoints.", "This is where the brain wins most: 8/8 long projects against plain's 3/8 on Sonnet."],
  ["continue", 2, "\"Continue\", open work", "First call boot --restore: it merges the earlier chat's branch and prints the state. No re-deriving.", "Boot merges the earlier chat's branch and prints the state: 8/8 two-repository trials finished after a cut chat or a lost container."],
  ["research", 2, "\"Go deep:\", \"Research\", \"Compare\"", "The brain-research skill: recall, scope, search, synthesise a memo, keep facts.", "Blind judge: the research procedure won 11 to 2, with 5 ties; the newest research task scored 89 against 66."],
  ["explore", "0–1", "Needs reading this repo's files", "Answer with file:line.", "Part of the W12 split between quick, advise and explore by stakes."],
  ["operate", 1, "Something that was running is down", "Done means observed running.", "Added with the 500-kinds readiness work."],
  ["data", "1–2", "Analysis, statistics, spreadsheets, scraping", "The brain-data skill.", "Survey statistics rerun on unseen data: 92 against plain's 70. Plain lost the statistics long project's scripts in three rounds; the brain kept them every time."],
  ["finance", "1 (2 backtest)", "Markets, companies, funds, tax", "The brain-finance skill.", "The largest gap measured: portfolio and tax analysis 95 against plain's 54."],
  ["write", "1 (2 long)", "Documents, emails, translation", "His language and voice.", "Replies follow the language of the message; one early variant answered Spanish to English and was fixed."],
  ["create", 1, "Names, icons, palettes, layouts", "The brain-create skill: numbered options to choose from.", ""],
  ["career", "1–2", "Jobs, resumes, interviews, offers", "The brain-career skill.", "D-17: a catalogue of 1,145 uses of Claude, feeds from ten applicant-tracking systems, a Word writer."],
  ["advise", "0 (1 sources)", "A decision with risks or money at stake", "Key point first, then risks.", ""],
  ["brain", "0–1", "The brain itself, or this chat's status, cost, handover", "brain-status, brain-handover, brain-learn.", ""],
];

export default {
  id: "how",
  nav: "How it works",
  line: "fifteen modes, and the life of one request",
  title: "How it works",
  render: () => `
${pageHead(
  "How it works",
  `One request, <em class="grad">one mode</em>, one finish line`,
  "Every request is sorted into one of fifteen modes and a size from 0 to 3 before any work starts. The mode decides how much ceremony the work gets: none for a question, a feature list with checks for a long project. Everything ends merged in main by the brain itself.",
  [["modes", "The fifteen modes"], ["life", "Life of a request"], ["layers", "The layers"], ["tworepo", "Two repositories"], ["rules", "Always-on rules"]]
)}

${sec(
  "modes",
  "Step 1 · pick a mode",
  `Fifteen modes, <em>four</em> sizes`,
  `<p class="muted">Size 0 is an answer, 1 a task, 2 a one-chat deliverable, 3 many chats. A first word can force a mode ("Quick:", "Go deep:", "Continue"). Tap a mode.</p>
  <div class="modes" id="modes">${MODES.map((m, i) => `<button class="mode ${i === 0 ? "on" : ""}" data-i="${i}"><b>${m[0]}</b><span>size ${m[1]}</span></button>`).join("")}</div>
  <div class="card mode-detail glow-b" id="mode-detail"></div>
  ${note(`<b>How well is the table followed?</b> Sonnet reading the mode table picked the expected mode for <b>83%</b> of 251 held-out kinds of request and the expected size for <b>68%</b>; its errors lean towards too big (W12). A scripted request sorter reached 68% on the held-out half (from 42%), and a learned classifier added nothing (67.7%), so it was not merged (W10, W13).`)}`
)}

${sec(
  "life",
  "Step 2 · do the work",
  `The life of one <em>project</em> request`,
  `<div class="flow rv">
    <div class="st">boot<small>brain boot "&lt;request&gt;"</small></div><span class="ar">→</span>
    <div class="st">init / adopt<small>new or existing repo</small></div><span class="ar">→</span>
    <div class="st">features.json<small>every requirement, passes:false</small></div><span class="ar">→</span>
    <div class="st">build + check<small>brain check &lt;id&gt; -- cmd</small></div><span class="ar">→</span>
    <div class="st">checkpoint<small>wip branch pushed</small></div><span class="ar">→</span>
    <div class="st">release<small>green gate → main</small></div><span class="ar">→</span>
    <div class="st">close<small>ledger, outcomes</small></div>
  </div>
  <div class="grid g3c" style="margin-top:22px">
    ${card("boot", "Orient in one call", `<p class="muted">Boot says which project is beside the brain and in what state, saves the request, lists any earlier chat's branch with the commands to merge it, and prints whether hooks are on. On Continue it names the next failing feature and the last check result, so the model need not rediscover them.</p>`)}
    ${card("features.json", "A requirement is false until a check passes", `<p class="muted">Each requirement is <code>{id, description, check, passes}</code>. <code>passes</code> turns true only right after its check ran and passed in this chat. A feature is never reworded to make it pass.</p>`)}
    ${card("save", "A chat can end at any call", `<p class="muted">Every call that writes project files ends with <code>brain save</code>, which pushes unfinished work to a <code>brain/wip/&lt;session&gt;</code> side branch. The next chat finds it.</p>`)}
    ${card("gate", "Ship on green only", `<p class="muted"><code>brain release --run-gates --push</code> runs the project's gates, records each exit code, and pushes to the release branch only on a recorded green gate. It never forces. In any repository it is one call.</p>`)}
    ${card("checks once", "Run the suite once, at the end", `<p class="muted">Not after every step, and not at the start when boot says it passed on this code. One-chat builds checkpoint every two or three features instead of after each.</p>`)}
    ${card("expert pass", "Before calling it done", `<p class="muted">A senior specialist's pass: the edge cases, tests, caveats and extras a pro would add unasked. Then the result first, short and plain. This line moved the blind quality score most (D-21).</p>`)}
  </div>`
)}

${sec(
  "layers",
  "Structure",
  `Five layers, <em>thinnest</em> on top`,
  `<div class="stack">
    ${[
      ["4", "Always loaded: CLAUDE.md", "About 1,120 tokens. The mode table, secrets rule, and four 'always' lines. Cut from about 1,490 when the default path was trimmed to what paid (D-18)."],
      ["3", "Loaded on demand: skills and agents", "Nine skills (project, research, data, finance, create, career, status, handover, learn) and six helper agents. Only their one-line descriptions are always in context."],
      ["2", "Method and playbooks", "method/ (routing, models, quality, efficiency, lifecycle, definitions of done) and playbooks/ per domain. Read when a mode needs them, never by default."],
      ["1", "The engine: bin/brain", "30 Python modules behind 37 commands. A session uses about a dozen; the rest are tested add-ons."],
      ["0", "Memory and evidence", "memory/ (72 rules, 28 facts), learning/ (deltas, manifest, changelog), stats/ledger, evals/ (trial rows, graders, pre-registrations)."],
    ]
      .map(([n, t, d]) => `<div class="layer rv"><div class="n">${n}</div><div><h3>${t}</h3><p>${d}</p></div></div>`)
      .join("")}
  </div>`
)}

${sec(
  "tworepo",
  "The owner's real setup",
  `Two repositories in <em>one chat</em>`,
  `<p class="muted">The owner's chats attach the brain and a project. The brain holds no project's data (D-07); the project keeps everything in its own <code>.brain/</code>. That setup has one big catch, found in the official documentation and confirmed by trial:</p>
  ${table(
    ["Part of a repository", "One repo attached", "Two repos attached"],
    [
      ["CLAUDE.md", "loads", "loads, for each repository"],
      [".claude/skills, .claude/agents", "load", "load, for each repository"],
      [".claude/settings.json hooks", "run", `<span class="lo">do not run</span>, for either repository`],
      ["~/.claude/settings.json (user) hooks", "run", "run"],
    ]
  )}
  <div class="grid g2c" style="margin-top:18px">
    ${card("So", "Every hook has a fallback in a command", `<p class="muted">The request is saved by <code>boot</code>; unsaved work is pushed by <code>checkpoint</code>; the session is recorded by <code>close</code>; hand edits to the learned zone are flagged by <code>checkpoint</code>. Boot prints <code>hooks: off (two-repository chat?) — fallbacks on</code>.</p>`)}
    ${card("Proof", "T1: 8 of 8 two-repository trials", `<p class="muted">Without any hook, the fallbacks passed the cut-short chat and the lost container 3/3 each (before: 0/3 on the cut chat). Seven two-repository defects were fixed with tests. A defect found on the way: with the brain attached, Claude starts in the brain folder, so early answers landed there. One sentence in CLAUDE.md fixed it.</p>`)}
  </div>`
)}

${sec(
  "rules",
  "Always on",
  `Rules that apply in <em>every</em> mode`,
  `<div class="grid g2c">
    ${card("Secrets", "Never write a key back", `<p class="muted">Not in a file, commit, command, reply or export line, not even partly. Code reads it from an environment variable; NEEDS_YOU.md gets the click steps naming the variable only. In trials, <b>plain wrote the pasted API key into a file in both trials, on Sonnet and on Opus.</b> An early lean candidate repeated the key in its reply; the rule was rewritten.</p>`)}
    ${card("Evidence", "Claims rest on tool results", `<p class="muted">No "it works" without a check that ran in this chat. Helpers end with <code>RESULT: verified</code>, <code>done, not verified</code> or <code>not done</code>.</p>`)}
    ${card("Don't ask", "Decide and record", `<p class="muted">Assumptions go in .brain/DECISIONS.md. What only the owner can do goes in NEEDS_YOU.md as click steps. Deleting, spending and publishing wait for his yes (D-14).</p>`)}
    ${card("Finish", "Merged in main, visible on his phone", `<p class="muted">Finished work ends merged in <code>main</code> by the brain, in every project, through one call. He is never asked to merge or tap anything.</p>`)}
  </div>`
)}
${next(["", "Overview"], ["engine", "The engine"])}`,
  mount(root) {
    const det = root.querySelector("#mode-detail");
    const show = (i) => {
      const [name, size, when, todo, ev] = MODES[i];
      det.innerHTML = `<span class="k">mode · size ${size}</span><h3 style="font-size:26px">${name}</h3>
        <p><b>When:</b> <span class="muted">${when}</span></p><p><b>Does:</b> <span class="muted">${todo}</span></p>
        ${ev ? `<p class="small" style="margin-top:10px">Evidence: ${ev}</p>` : ""}`;
      root.querySelectorAll(".mode").forEach((b) => b.classList.toggle("on", +b.dataset.i === i));
    };
    root.querySelector("#modes").addEventListener("click", (e) => {
      const b = e.target.closest(".mode");
      if (b) show(+b.dataset.i);
    });
    show(0);
  },
};
