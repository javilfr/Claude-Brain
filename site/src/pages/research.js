import { pageHead, sec, card, note, next } from "../ui.js";

const ROUNDS = [
  {
    n: "Round 1",
    t: "Foundations",
    memos: [
      ["01 Models", "Lead and helper models, effort curves and cost per solved task; the source of the Opus-medium default (D-05)."],
      ["02 Claude Code platform", "What loads where: the finding that project hooks do not run with two repositories attached (D-01)."],
      ["03 Token efficiency", "Cache economics: keep one model per session, change effort instead of model."],
      ["04 Algorithms", "Greedy packing at 99.1% of optimum; annealing for scheduling; the honest 'quantum-inspired' label (D-02)."],
      ["05–06 Sample repo", "Lessons and machinery from an earlier brain-like project: what was built and never used (D-09)."],
      ["07 Past chats", "The owner's own history: 20 parallel agents produced nothing; usage windows exhausted (D-04). Stored without names or quotes (D-11)."],
      ["08 Learning system", "The design of the evidence-gated learning loop."],
      ["09 Quality system", "Review depth follows risk, not size; one reviewer, not a panel."],
      ["10 Architecture red team", "Found that the irreversible-action rule was missing from the always-loaded text (D-14)."],
    ],
  },
  {
    n: "Round 2",
    t: "Ten deep dives",
    memos: [
      ["01 Memory papers", "What memory for agents does and does not buy."],
      ["02 Context and tokens", "What always-loaded text costs and when it pays."],
      ["03 Routing and ML", "Thompson sampling for model and effort routing (D-03)."],
      ["04 Retrieval", "Full-text search within four points of vector search, 1,000× faster, no downloads at session start (D-06)."],
      ["05 Practitioner threads", "45 practitioner claims: bound helpers by rule and by number; helpers return summaries under 300 words."],
      ["06 Frameworks", "A survey of agent frameworks and what to borrow."],
      ["07 Evaluation", "Judge rules: score dimensions separately, swap positions, calibrate against hand labels, never let a judge decide a ship alone."],
      ["08 Online learning", "Usage-window forecasting: informational only until at least 3 observed stops."],
      ["09 Radar", "Which official and community sources to watch, and how often."],
      ["10 Audit", "A line-by-line audit of claims against sources; e.g. 'three times' corrected to 'twice'."],
    ],
  },
  {
    n: "Round 3",
    t: "Helpers and domains",
    memos: [
      ["01 Briefs and templates", "What a helper brief must carry."],
      ["02 Archetypes", "The six agent archetypes and the 100-template rack."],
      ["03 Selection and wages", "Token wages settled against the ledger (D-13)."],
      ["04 Domain methods", "Per-domain definitions of done: research claim tables, link checks, spot checks by a second helper."],
    ],
  },
  {
    n: "Round 4",
    t: "Re-checks",
    memos: [
      ["01 Facts re-check", "Prices, cache breakers and benchmark figures re-verified; four facts edited through the learning changelog."],
      ["02 Pointer vs inline brief", "Whether a helper brief should point to files or inline them."],
    ],
  },
  {
    n: "Round 5",
    t: "What works on current models",
    memos: [
      ["01 Anthropic", "'Less scaffolding, more checks.' Explicit verification steps, 'keep going' lines, emphasis and broad 'never' rules now cause over-work. For long projects: a JSON feature list with pass flags, a progress log, a failed-approaches log, a smoke check at each start, git. 16 hypotheses."],
      ["02 Community", "A thin always-loaded layer, state in files, 'done' tied to a real check. A public benchmark of five plugins found 2–5× the cost for 'basically identical' output; a 2026 study found context files raise cost over 20% without generally improving success. 18 hypotheses."],
      ["03 Learning", "Data, not algorithms, is the bottleneck. Most memory systems do not beat no memory unless lessons are verified and checked for fit. 16 hypotheses."],
      ["04 Research mode", "Success criteria first, a running notes file with confidence, multi-source verification, effort scaled to the question."],
    ],
  },
];

export default {
  id: "research",
  nav: "Research",
  line: "five rounds of reading, and what each changed",
  title: "Research",
  render: () => `
${pageHead(
  "Research · docs/research/",
  `Five rounds of <em class="grad">reading</em> before building`,
  "Every rule in the brain points to a reason. Most reasons are research memos: more than thirty of them across five rounds, each with labelled claims and sources, written before a decision and re-checked after. The memos also produced dozens of testable hypotheses, which became the trials on the evidence page.",
  ROUNDS.map((r, i) => [`r${i + 1}`, r.n])
)}
${ROUNDS.map((r, i) =>
  sec(
    `r${i + 1}`,
    r.n,
    `<em>${r.t}</em>`,
    `<div class="grid g2c">${r.memos.map(([t, d]) => card("", t, `<p class="muted">${d}</p>`)).join("")}</div>`
  )
).join("")}

${sec(
  "loop",
  "How research becomes a rule",
  `Read, <em>hypothesise</em>, pre-register, test, decide`,
  `<div class="flow rv">
    <div class="st">Memo<small>claims labelled, sourced</small></div><span class="ar">→</span>
    <div class="st">Hypothesis<small>change, prediction, metric</small></div><span class="ar">→</span>
    <div class="st">Pre-registration<small>evals/prereg/</small></div><span class="ar">→</span>
    <div class="st">Paired trial<small>evals/runs/</small></div><span class="ar">→</span>
    <div class="st">Decision<small>docs/DECISIONS.md</small></div>
  </div>
  ${note(`<b>Example.</b> Round 5's community memo predicted that context files and plugins mostly add cost. The brain tested itself the same way: the always-loaded text and the skill and helper lists turned out to be the whole extra cost of a quick chat (e14cost), which drove D-18's cut from about 1,490 to about 1,120 tokens. A held-out set is looked at once; pre-registration comes before any paired run.`)}
  ${note(`<b>Outside work is weighed, not copied.</b> When another study of agent workflows was read on 6 December (an open study of a role-agent setup), its ideas went to the brain's lead as hypotheses to test, not as rules: re-checking a helper's work before reporting it, resuming helpers stopped by a usage limit rather than restarting them, and calibrating an LLM judge by running it twice.`)}`
)}
${next(["quality", "Quality programme"], ["decisions", "Decisions"])}`,
};
