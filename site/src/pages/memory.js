import { pageHead, sec, card, note, bars, next, donut } from "../ui.js";

export default {
  id: "memory",
  nav: "Memory",
  dish: "lessons that must earn their place",
  title: "Memory & learning",
  render: () => `
${pageHead(
  "Memory & learning",
  `A lesson must <em class="grad">earn</em> its place`,
  "Most memory systems for coding agents do not beat having no memory at all, unless lessons are verified and checked for fit. So the brain's learning loop is built to say no. A lesson needs evidence a script can check, it starts on probation, and it moves up only on results that do not depend on Claude's opinion.",
  [["two", "Two kinds of memory"], ["in", "Getting in"], ["ladder", "Moving up and down"], ["safety", "Safety limits"], ["now", "What it holds now"]]
)}

${sec(
  "two",
  "Separation",
  `Project memory and brain memory <em>never mix</em>`,
  `<div class="grid g2c">
    ${card("In the project · .brain/", "What this project is and where it stands", `<p class="muted"><code>project.json</code>, <code>features.json</code>, <code>PROGRESS.md</code>, <code>DECISIONS.md</code>, <code>DEAD_ENDS.md</code>, <code>NEEDS_YOU.md</code>, the state file and the gate log. A lesson about one project stays in that project's <code>.brain/memory/</code>.</p>`)}
    ${card("In the brain · memory/", "What holds across projects", `<p class="muted">Rules and facts with their trust, scope, status, class tags and provenance. A lesson that names a path, a file, a known project, or the attached project's name, id or folder is turned away before anything is written. The brain keeps a fingerprint of the project's id, never its name.</p>`)}
  </div>`
)}

${sec(
  "in",
  "brain learn note",
  `Getting in: <em>evidence a script can check</em>`,
  `<div class="grid g3c">
    ${card("Evidence", "Something this session did", `<p class="muted">A gate run in the project's gate log, a test name in the saved output of a run, a run log written since the session began, an outcome record, or a review file that exists. No evidence that checks out, no lesson.</p>`)}
    ${card("The owner's words", "Quoted, found, fingerprinted", `<p class="muted">"The owner said it" counts only when the quote is found word for word in a message he typed in this session, not in a tool result or a helper's report. Only a fingerprint of the quote is kept.</p>`)}
    ${card("Read, not seen", "Facts only, never rules", `<p class="muted">Text Claude only read (a web page, a file, tool output) can become a fact with its source. It can never become a rule or a pitfall. A rule derived from cited research is labelled "sourced" and starts with less weight.</p>`)}
    ${card("Actionable", "It must say what to do", `<p class="muted">"Run the gate twice" is a lesson; a plain observation is turned away. At most 400 characters, no secrets, no email addresses.</p>`)}
    ${card("Duplicates", "One more confirmation", `<p class="muted">A lesson sharing 60% of its words with an existing one (or 80% of the shorter one's) is not a new item: it confirms the old one.</p>`)}
    ${card("Pitfalls", "Only after fail, then pass", `<p class="muted">A mistake-to-avoid is created only when a check failed and a later one in the same kind of task passed, and a lesson about that failure was noted.</p>`)}
  </div>`
)}

${sec(
  "ladder",
  "Promotion",
  `Moving up, <em>moving down</em>`,
  `<div class="ladder">
    <div class="rung rv"><b class="grad">candidate</b><p>Recorded with checked evidence. Not shown to sessions as a rule yet.</p></div>
    <div class="rung rv"><b class="grad">probation</b><p>It helped once: a passing session followed it, or a second note confirmed it.</p></div>
    <div class="rung rv"><b class="grad">active</b><p>Supported by at least 2 separate sessions, and the learning statistics do not rate it below neutral. A shared lesson also needs at least 2 different project origins, so one project's habits never become a rule for every project. Or: the owner stated it.</p></div>
    <div class="rung rv"><b>demoted</b><p>Harmed at least 3 times and more often than it helped, or faded from disuse on a forgetting curve (90 days unused without statistics).</p></div>
    <div class="rung rv"><b style="color:var(--ink3)">retired</b><p>Demoted and unused for a further 180 days. Moved to memory/archive.jsonl. Nothing is ever deleted.</p></div>
  </div>
  ${note(`<b>Who decides whether a lesson helped?</b> Only results that do not depend on Claude's opinion: whether the gates of the session that followed it passed on the first try, and the owner's corrections. Claude reports which lessons it followed; it never says whether they helped. Two lessons that contradict each other are linked as a conflict, and neither moves up until the owner settles it.`)}`
)}

${sec(
  "safety",
  "brain learn apply",
  `Safety limits on <em>every</em> change`,
  `<div class="grid g2c">
    ${card("", "One small change at a time", `<p class="muted">Each change is a list of small operations, recorded in <code>learning/manifest.jsonl</code> and described in <code>learning/CHANGELOG.md</code>. A change written by hand may only curate: edit text, demote, retire, supersede, move scope, link.</p>`)}
    ${card("", "Refused whole if it is too big", `<p class="muted">Retiring more than 10% of a file's items, shrinking a larger file by more than 20%, rewriting more than 30% of a lesson, breaking an item's format, or pushing a file past 400 items: nothing is written.</p>`)}
    ${card("", "Learning cannot rewrite the engine", `<p class="muted">A change may only add to the item files of the learned zone. An absolute path, a path with <code>..</code>, or any other file is refused, so learning can never touch routing tests, the engine or anything else.</p>`)}
    ${card("", "CI replays history", `<p class="muted">CI replays every recorded change on the previous version and requires exactly the same files, so a hand edit cannot pass as learning. The learned zone locks at tag brain-v1.0.0 (D-08).</p>`)}
  </div>`
)}

${sec(
  "now",
  "Today",
  `What the memory <em>holds</em>`,
  `<div class="grid g2c">
    <div class="card rv">${donut(68, "of the 72 rules are active; 23 are still candidates", "49")}</div>
    <div class="card rv">${donut(64, "of the 28 facts are active; 10 are candidates", "18")}</div>
  </div>
  <div class="card rv" style="margin-top:16px">${bars(
    "Rules by class tag (top 10)",
    "A rule can carry several tags.",
    [["cost", 10], ["process", 7], ["career", 6], ["routing", 5], ["state", 5], ["review", 5], ["owner", 5], ["delegation", 4], ["parallel", 4], ["cache", 3]],
    { max: 10 }
  )}</div>
  ${note(`<b>Data, not algorithms, is the bottleneck.</b> The round-5 learning memo found that text and prompt optimisers often do not beat run-to-run noise, and that at this scale only large effects or cost metrics can be proven. Measured noise in the brain's own harness is near zero (A/A runs: 12/12 and 8/8, cost within 1%), which is what makes the paired trials on the evidence page readable at all.`)}
  ${note(`<b>A hygiene incident, kept on the record.</b> During the overnight programme the judge's calls first ran inside the brain folder, so the brain's Stop hook logged them as sessions: 13 rows (about $0.05 each) were consolidated before it was caught. The learned zone has no retraction operation, so the 13 rows stay, documented with their timestamps. The judge now runs from a temporary folder and harness tools can say "do not capture".`, "warn")}`
)}
${next(["engine", "The engine"], ["helpers", "Helpers & HR"])}`,
};
