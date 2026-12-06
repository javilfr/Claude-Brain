import { pageHead, sec, note, next } from "../ui.js";

// [id, owner's call?, title, why, if reversed]
const D = [
  ["D-01", 0, "The core is a short CLAUDE.md, skills, agents and plain scripts", "With two repositories attached, Claude Code does not load a repository's hooks, connector definitions or plugins. A brain that depended on them would silently not work.", "Nothing would work in two-repo chats unless the cloud environment was set up by hand first."],
  ["D-02", 0, "'Quantum logic' is one simulated-annealing step, labelled quantum-inspired", "No quantum hardware is reachable. Greedy packing reaches 99.1% of optimum; annealing helps scheduling (0–2.3% above the best possible, against 4–7.5%).", "More code labelled 'quantum' that performs the same or worse."],
  ["D-03", 0, "'Machine learning' is a file-based learning loop plus Thompson sampling", "Model weights cannot be trained from a repository.", "No change is possible: a platform limit."],
  ["D-04", 0, "At most four helpers at once; six archetypes, not a standing team", "20 parallel agents hit the rate limit and produced nothing; ten exhausted the usage window twice in two days. Multi-agent runs use about 15× the tokens.", "Faster on truly independent work, at several times the tokens and a real risk of hitting limits."],
  ["D-05", 0, "Opus 5.5 at medium effort leads by default; Fable for the hard parts", "93.1% solved at $0.22 per task, against 96.3% at $1.39.", "Higher cost per task for about three points on the hardest work."],
  ["D-06", 0, "Memory search uses built-in full-text search, no vectors", "Within four points of the heavier setup, 1,000× faster, no downloads at session start.", "Slower starts; possibly better recall once memory is large. Queued as an experiment."],
  ["D-07", 0, "All project state lives in the project's .brain/; the brain holds no project names or content", "Privacy between projects; a shared 'company repo' would mix their state.", "The brain would grow with every project and leak one project's facts into another."],
  ["D-08", 0, "The learned zone locks at tag brain-v1.0.0, not before", "Locking before the pipeline ran on real sessions would block fixing it.", "Any fix to seeded memory would need an override label."],
  ["D-09", 0, "No board, HR catalogue, payroll simulation or 500-idea table", "In the earlier project they were built and never used, and their text was paid for in every session.", "More ceremony and more always-loaded text."],
  ["D-10", 0, "An unrelated project's repositories are left untouched", "The owner said to leave that repo alone in that chat.", "Say so in a chat with it attached."],
  ["D-11", 0, "Standing instructions are stored without personal details", "They are needed in every project; personal details are not.", "More private data in a repository."],
  ["D-12", 0, "Learning changes reach main as pull requests at first", "A one-click undo for every change, and nothing promised that GitHub cannot do yet.", "Lessons would merge without a click. (Later superseded: finished work is now merged by the brain on a green gate.)"],
  ["D-13", 1, "The brain has an HR department after all, built lean", "The owner asked for it. 100 templates kept as data, one script on the hiring path, wages settled from the ledger.", "Helpers get hand-written briefs and no wage."],
  ["D-14", 1, "Work runs to completion without stopping to ask or report", "The owner's words. One exception stays: deleting data, spending money, publishing or rewriting shared history waits for his yes in NEEDS_YOU.md.", "Sessions would stop every few items, or take irreversible steps without asking."],
  ["D-15", 0, "HR writes a plain brief by default", "The first pre-registered A/B: auto-chosen templates passed 6/8 against 8/8 and used 80% more tokens; wrong kind of helper on 7 of 8.", "Helpers would keep getting method lines for a different kind of work."],
  ["D-16", 1, "Parkinson's law for time, as one algorithm", "Every time budget gets a target (median of recent runs) and a stop (90th percentile × safety); a run that hits the stop doubles the next; no learned budget exceeds the old fixed one.", "Commands and checks would wait their old fixed times again."],
  ["D-17", 1, "The brain is a job-search expert", "A career family, a catalogue of 1,145 uses ranked per person, public applicant-tracking feeds on ten systems, a Word writer. Feeds only: nothing logs in, solves CAPTCHAs or ignores robots.txt.", "Job-search work falls back to the generic knowledge family."],
  ["D-18", 1, "The default path is cut to what pays", "The only fair A/B (6/8 vs 8/8, +80% tokens) and an ML report showing cheaper models tried on 0 of 50 eligible tasks. CLAUDE.md went from about 1,490 to about 1,120 tokens. Nothing deleted.", "Sessions would again pay for template briefs, network checks and a dirty brain at every start."],
  ["D-19", 0, "The overnight programme runs to the owner's clock", "Plan v1, v2 and v3 at 6, 8 and 10 a.m. his time; about $400 of trials; at most four processes at once so the usage window is not exhausted.", "The milestones move; the work does not."],
  ["D-20", 0, "Candidate4 goes live: the fifteen-mode table, the one-call Fix row, boot's continue block", "Long projects 12/12 vs plain 6/12; the regression gate tied today's brain on every kind at 0.87× its cost. Kept: the brain's own secret-stripping hook and the longer research procedure (8/10 vs 9/9).", "Back to the previous CLAUDE.md, skills and agents."],
  ["D-21", 0, "Candidate6's quality changes go live", "Eight quality tasks vs plain, blind judge: quality 86.1 vs 64.0, hidden requirements 87.7% vs 81.0%, pairs 6–0 with 2 ties, at 1.36× the cost. Research and T1's project start kept.", "Back to candidate4, which tied plain on quality and lost on code."],
];

export default {
  id: "decisions",
  nav: "Decisions",
  line: "twenty-one decisions, with their reasons",
  title: "Decisions",
  render: () => `
${pageHead(
  "Decisions · docs/DECISIONS.md",
  `Twenty-one decisions, <em class="grad">each reversible</em>`,
  "The brain decides without asking, so the build can proceed, and writes every decision down with its reason and what the owner would see if it were reversed. To overturn one, he says so in chat. Pink marks the owner's own calls.",
  []
)}
${sec(
  "all",
  "D-01 → D-21",
  `The <em>log</em>`,
  `<div class="tl">${D.map(
    ([id, own, t, why, rev]) => `<div class="tl-item rv ${own ? "owner" : ""}"><div class="d">${id}${own ? " · owner's call" : ""}</div><h3>${t}</h3><p>${why}</p><p class="small">If reversed: ${rev}</p></div>`
  ).join("")}</div>
  ${note(`<b>A pattern worth noticing.</b> Three of the owner's calls (D-13 HR, D-14 keep going, D-17 job search) added scope. The evidence then narrowed one of them (D-15, D-18) without deleting it. The brain does what he asks, measures it, and tells him when it does not pay.`)}`
)}
${next(["research", "Research"], ["limits", "What’s next"])}`,
};
