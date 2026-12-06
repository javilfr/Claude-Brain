import { pageHead, sec, card, note, next } from "../ui.js";

export default {
  id: "limits",
  nav: "Limits",
  dish: "what is still worse, and unknown",
  title: "Limits",
  render: () => `
${pageHead(
  "Limits · what is not known",
  `What the brain still does <em class="grad">worse</em>, and what nobody knows yet`,
  "A study that only shows its wins is an advertisement. These are the losses, the open questions and the caveats that every number on this site carries.",
  [["worse", "Still worse than plain"], ["unknown", "Not known yet"], ["caveats", "Caveats on every number"], ["next", "What comes next"]]
)}

${sec(
  "worse",
  "Measured losses",
  `Where plain is <em>still ahead</em>`,
  `<div class="grid g2c">
    ${card("Cost", "Every run costs more", `<p class="muted">About 1–2 cents more per quick chat (best: plain + $0.017 against a target of + $0.005), 1.36× on quality tasks, about 1.6× on Sonnet long projects and 2.0× on Opus. Prose rules meant to cut turns did not cut turns.</p>`)}
    ${card("Cut chats", "Orienting before writing", `<p class="muted">With rules alone, a chat cut in its first two turns left nothing (0/3 against plain's 2/3). Only a script that saves the request fixes it, and in two-repository chats that depends on boot being called.</p>`)}
    ${card("Scope", "The expert pass overreaches a little", `<p class="muted">Scope discipline −0.5 and fit to the request −0.4 on the judged criteria, the price of more tests and extras.</p>`)}
    ${card("Opus long projects", "Plain Opus keeps more of its work", `<p class="muted">Opus plain finished 3 of 4 long projects; the brain's edge there is one project, at twice the cost.</p>`)}
  </div>`
)}

${sec(
  "unknown",
  "Open questions",
  `Not <em>known</em> yet`,
  `<div class="grid g2c">
    ${card("", "Does the judge agree with the owner?", `<p class="muted">The quality judge was validated on ladders of known order, with high agreement between criteria, but never against the owner's own ratings. A model grading a model may prefer structure.</p>`)}
    ${card("", "Does it hold with more trials?", `<p class="muted">Many rows are one trial per task and arm (n = 1). Long-project wins repeat across two Sonnet rounds and one Opus round; other results need confirmation runs.</p>`)}
    ${card("", "Does learning help yet?", `<p class="muted">The loop is built and guarded, but too few sessions have followed lessons for the statistics to say whether any lesson improves first-try gate passes. The model-choice learner has never chosen anything.</p>`)}
    ${card("", "Readiness is not proof", `<p class="muted">98.8% of 500 kinds of request have a procedure, a definition of done and a check. That says the brain knows what to do, not that a trial proved it does it better than plain.</p>`)}
  </div>`
)}

${sec(
  "caveats",
  "Read every number with these",
  `Caveats on <em>every</em> chart`,
  `${note(`<b>Models.</b> Behaviour trials mostly ran on Sonnet at medium effort; the quality programme on Opus at medium; the owner's real chats run on Opus. Results on one model do not transfer automatically to another.`, "warn")}
  ${note(`<b>Harness.</b> Runs e15–e25 ran without the browser setup a real cloud chat has, so every visual chat in every arm paid extra calls; they compare with each other but overstate check cost. Rows found defective were excluded with the reason, never deleted.`, "warn")}
  ${note(`<b>Tasks.</b> The tasks were written by the same system that is being tested. Each task's spec names types and formats, and a second, differently written correct solution must pass its grader, but the task set still reflects what its authors thought mattered.`, "warn")}
  ${note(`<b>One owner.</b> The brain is tuned for one person who works from a phone, in his languages, with his standing instructions. Nothing here shows it fits anyone else.`, "warn")}`
)}

${sec(
  "next",
  "Queued",
  `What <em>comes next</em>`,
  `<div class="grid g3c">
    ${card("1", "Cheaper orientation", `<p class="muted">The continue block cut orientation by 7%, short of 25%. Boot printing more of the state so the model reads less is the next attempt.</p>`)}
    ${card("2", "Hidden-requirement trials", `<p class="muted">Tasks that give only the owner's words, where the quality programme found the brain's real edge, across finance, documents and code.</p>`)}
    ${card("3", "Re-check helpers' work", `<p class="muted">From the outside study: the lead reruns a helper's check before reporting it, and says what it checked, repeated, or left unchecked. To be tested on seeded defects first.</p>`)}
    ${card("4", "Calibrate the judge twice", `<p class="muted">Run the judge twice on the same items and report its self-agreement; tell it which writes the process requires.</p>`)}
    ${card("5", "Feed the learner", `<p class="muted">Designed paired experiments with different models and efforts, the only data that can teach the model-choice learner anything.</p>`)}
    ${card("6", "Lock the learned zone", `<p class="muted">At brain-v1.0.0, after the live checks, learning changes only through brain learn apply.</p>`)}
  </div>`
)}
${next(["decisions", "Decisions"], ["taller", "El taller"])}`,
};
