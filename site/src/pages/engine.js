import { pageHead, sec, card, note, bars, table, next, stat } from "../ui.js";

const CORE = [
  ["boot", "short orientation at the start of a session; saves the request; names earlier chats' branches"],
  ["detect", "which project is beside the brain and in what state"],
  ["init", "install the contract in an empty project folder"],
  ["adopt", "add the contract to an existing codebase without touching its files"],
  ["validate", "check a project's contract files"],
  ["migrate", "bring a project to the current contract version"],
  ["save", "push every changed project's unsaved work to its brain/wip side branch"],
  ["checkpoint", "record where the project stands (the single state file)"],
  ["resume", "restate where the work stands after the context was compacted, in at most 12 lines"],
  ["status", "regenerate and print the owner's STATUS.md"],
  ["handover", "write the handover note and check both repositories are clean and pushed"],
  ["req", "the requirements ledger: add, list, evidence, verify, drop, check"],
  ["run", "run a command; keep the full output in a file, print only the result"],
  ["gate", "run the project's gates and record each exit code"],
  ["release", "push to the release branch only on a recorded green gate; never force"],
  ["recall", "find and pack the few memory items relevant to a task"],
  ["close", "end-of-session capture: run record, ledger, outcomes"],
  ["learn", "note lessons with evidence, consolidate, apply, decay, verify"],
  ["doctor", "self-check of the installation"],
  ["check", "run one feature's check and record whether it passed"],
];
const ADDONS = [
  ["hr", "hire a helper: template, model, effort and a token wage (optional since D-18)"],
  ["ml", "Thompson-sampling suggestions for model and effort"],
  ["radar", "watch official and community sources for news (off at boot unless BRAIN_RADAR=1)"],
  ["route", "size a request and suggest the lead model and effort"],
  ["plan", "schedule parallel work and assign models under a budget (simulated annealing)"],
  ["map", "ranked outline of a source tree (PageRank over references)"],
  ["timebox", "learned time budgets: target = median, stop = 90th percentile × safety"],
  ["budget", "check the size caps on always-loaded text"],
  ["ablate", "turn parts of the brain off to measure what they add"],
  ["eval", "run evaluation sets"],
  ["jobs", "job-search kit: uses, rank, init, track"],
  ["lint", "style checks on brain text"],
  ["skill-audit", "audit skill descriptions and listing budget"],
  ["ledger", "real token use and cost of a session"],
  ["items", "check memory items against the schema"],
  ["guard", "block hand edits to the learned zone"],
  ["hooks", "install or inspect user-level hooks"],
];

export default {
  id: "engine",
  nav: "Engine",
  line: "thirty modules, tested with planted bugs",
  title: "The engine",
  render: () => `
${pageHead(
  "The engine · bin/brain",
  `Thirty modules, <em class="grad">thirty-seven</em> commands`,
  "The brain's procedures are not only prose. Anything that must happen reliably is a script: saving work, refusing to ship on red, recording cost, checking that a lesson has evidence. A model can forget an instruction. It cannot forget to run a command whose output it needs.",
  [["core", "Core path"], ["addons", "Add-ons"], ["tests", "How well it is tested"], ["audit", "Lifecycle audit"]]
)}

<section><div class="wrap"><div class="grid g4c">
  ${stat("30", "Python modules in engine/", 30)}
  ${stat("15.7k", "lines of engine code")}
  ${stat("926", "tests passing at the last full run", 926)}
  ${stat("0.23–0.46s", "time any command took in the lifecycle audit")}
</div></div></section>

${sec(
  "core",
  "What a session really uses",
  `The <em>core path</em>`,
  `<p class="muted">D-18 cut the default path to what paid. A working session uses about a dozen commands plus project setup. Everything else stays installed and tested, but out of the way.</p>
  ${table(["Command", "What it does"], CORE.map(([c, d]) => [`<code>${c}</code>`, d]))}`
)}

${sec(
  "addons",
  "Installed, tested, optional",
  `The <em>add-ons</em>, and why they were demoted`,
  `${table(["Command", "What it does"], ADDONS.map(([c, d]) => [`<code>${c}</code>`, d]))}
  ${note(`<b>Why the model-choice learner never chose anything.</b> All 80 recorded outcomes were eligible for a cheaper model. Asked directly, the learner tries one step cheaper about 20% of the time, as designed. But it was consulted only inside <code>brain hr hire</code>, which sessions rarely used, and the outcomes were recorded for work where the lead had already chosen Opus at medium. As built it could never collect the comparisons it needs; it has to be fed by designed paired experiments.`, "warn")}
  ${note(`<b>"Quantum" and "machine learning", honestly.</b> No quantum hardware is reachable, so "quantum logic" is one simulated-annealing step in the scheduler, labelled quantum-inspired: greedy packing already reaches 99.1% of optimum, and annealing helps scheduling (0–2.3% above the best possible, against 4–7.5%). Model weights cannot be trained from a repository, so "machine learning" is a file-based learning loop plus Thompson sampling (D-02, D-03).`)}`
)}

${sec(
  "tests",
  "Unit audit",
  `Coverage says what ran. <em>Mutation</em> says what would be caught.`,
  `<div class="grid g2c">
    <div class="card rv">${bars(
      "Line coverage by module",
      "85% of 9,741 statements over the full suite. The core path was the least covered part.",
      [
        ["doctor", 22, "r", "22%"],
        ["contract", 71, "a", "71%"],
        ["gate", 80, "b", "80%"],
        ["req", 81, "b", "81%"],
        ["state", 82, "b", "82%"],
        ["detect", 84, "b", "84%"],
        ["recall", 94, "b", "94%"],
        ["mlearn (add-on)", 98, "p", "98%"],
      ],
      { max: 100 }
    )}</div>
    <div class="card rv">${bars(
      "Planted bugs caught, of 20, before the new tests",
      "evals/mutate.py plants one small bug at a time and runs the module's tests against it.",
      [
        ["guard", 17], ["learn", 16], ["recall", 15], ["gate", 12], ["state", 12],
        ["items", 12], ["detect", 9, "a"], ["ledger", 9, "a"], ["req", 8, "r"], ["contract", 7, "r"],
      ],
      { max: 20, fmt: (v) => `${v}/20` }
    )}</div>
  </div>
  <div class="card rv" style="margin-top:16px">${bars(
    "After 61 targeted tests (same seed, same mutants)",
    "Before figures are from the fixed-seed re-run, so three differ slightly from the first table. No engine code changed and no real bug was found; the remaining survivors are equivalent mutants.",
    [
      ["contract", 20, "w", "6 → 20/20"],
      ["ledger", 20, "w", "12 → 20/20"],
      ["detect", 19, "w", "7 → 19/20"],
      ["req", 18, "w", "8 → 18/20"],
    ],
    { max: 20 }
  )}</div>`
)}

${sec(
  "audit",
  "A whole project life, on throwaway copies",
  `The <em>lifecycle</em> audit`,
  `<div class="grid g3c">
    ${card("Result", "32 of 35 steps as expected", `<p class="muted">Two of the three misses were mistakes in the audit script itself (it marked requirements done without the required "passes when"). Every command printed 24–894 bytes, so the scripts cost almost nothing in tokens.</p>`)}
    ${card("Faults injected", "No crash", `<p class="muted">A deleted STATE.md, a corrupt project.json, a broken requirements line, an unreachable remote and four checkpoints at once all ended with a clear message.</p>`)}
    ${card("Real gap found", "Unreleased work could be lost", `<p class="muted">In a project that releases from main on green, checkpoint committed bookkeeping but did not push while unreleased work sat on main. If the chat ended first, the work was gone. Fixed: every checkpoint now also pushes to <code>brain/wip/&lt;session&gt;</code>, and the next chat's boot names it.</p>`, "glow-b")}
  </div>`
)}
${next(["how", "How it works"], ["memory", "Memory & learning"])}`,
};
