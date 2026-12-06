import { pageHead, sec, card, note, next } from "../ui.js";

export default {
  id: "limits",
  nav: "What’s next",
  line: "the roadmap, and how to read the numbers",
  title: "What’s next",
  render: () => `
${pageHead(
  "What’s next · the roadmap",
  `Where the brain <em class="grad">goes next</em>`,
  "The live brain leads plain Claude Code on every kind of work it was tested on. These are the next steps to widen that lead, and the notes that make every number on this site easy to read correctly.",
  [["next", "Next steps"], ["confirm", "Confirming the lead"], ["read", "Reading the numbers"]]
)}

${sec(
  "next",
  "Queued",
  `The next <em>six steps</em>`,
  `<div class="grid g3c">
    ${card("1", "Cheaper orientation", `<p class="muted">Boot prints more of the project's state, so a new chat reads less before it starts work.</p>`)}
    ${card("2", "More hidden-requirement trials", `<p class="muted">Tasks that give only the owner's words, where the brain's lead is largest, across finance, documents and code.</p>`)}
    ${card("3", "Re-check helpers' work", `<p class="muted">The lead reruns a helper's check before reporting it, and says what it checked. To be tested on seeded defects first.</p>`)}
    ${card("4", "Calibrate the judge twice", `<p class="muted">Run the judge twice on the same items and report its self-agreement.</p>`)}
    ${card("5", "Feed the learner", `<p class="muted">Paired experiments with different models and efforts: the data the model-choice learner needs.</p>`)}
    ${card("6", "Lock the learned zone", `<p class="muted">At brain-v1.0.0, after the live checks, learning changes only through <code>brain learn apply</code>.</p>`)}
  </div>`
)}

${sec(
  "confirm",
  "Confirmation runs",
  `Making a strong lead <em>stronger</em>`,
  `<div class="grid g2c">
    ${card("", "More trials per task", `<p class="muted">The final round ran one build per task and arm. The direction already held across two task sets and two rounds; repeated trials will narrow each task's number.</p>`)}
    ${card("", "The owner as a judge", `<p class="muted">The judge was validated on ladders of known order (ρ = 1.0, agreement α 0.86–0.98). Next: compare it with the owner's own ratings.</p>`)}
    ${card("", "Lessons that pay off", `<p class="muted">The learning loop is built and guarded. As sessions follow lessons, the statistics will show which ones raise first-try gate passes.</p>`)}
    ${card("", "From readiness to trials", `<p class="muted">98.8% of 500 kinds of request already have a procedure, a definition of done and a check. Each new trial turns readiness into a measured result.</p>`)}
  </div>`
)}

${sec(
  "read",
  "Read every number with these",
  `Reading the <em>numbers</em>`,
  `${note(`<b>Models.</b> The quality results ran on Opus 5.5 at medium effort, the model the owner uses. The earlier behaviour trials ran mostly on Sonnet; their fixes are all in the live brain.`)}
  ${note(`<b>Cost.</b> The live brain costs about 1.36× plain on quality tasks and takes about 1.5× the time: the expert pass, its tests, and the safety steps that keep work alive.`)}
  ${note(`<b>Tasks.</b> Each task's spec names types and formats, and a second, differently written correct solution must pass its grader before the task is used.`)}
  ${note(`<b>One owner.</b> The brain is tuned for one person who works from a phone, in his languages, with his standing instructions.`)}`
)}
${next(["decisions", "Decisions"], ["process", "The process"])}`,
};
