import { FLEET } from "../data/fleet.js";
import { head, sec, table, counts, more } from "../ui.js";
import { fleetSection } from "./fleet.js";
import * as D from "../data/measured.js";

const sum = (rows, k) => rows.reduce((n, r) => n + r[k], 0);
const sonnet = D.LONG.filter((r) => r.model === "sonnet");
const opus = D.LONG.filter((r) => r.model === "opus");
const brains = sonnet.filter((r) => r.arm !== "plain");
const longCounts = (rows) => counts(rows.map((r) => [`${r.name}<small>${r.met} of ${r.req} requirements</small>`, r.done, r.of, r.arm === "plain" ? "plain" : ""]));
const all = D.SAME_TWICE.flat();
const [plain, brain, arc] = D.SHORT.rows;

export default {
  id: "evidence",
  nav: "Evidence",
  title: "Evidence",
  render: () => `
${head("What was measured", `In each trial Claude Code got the same task on the same model, with the brain and without it. Hidden checks decided, or a judge who did not know which was which. ${FLEET.results ? "Except for the first section, the trials" : "The trials below"} ran on 5 and 6&nbsp;December 2026, with the brain as it was then and one chat at a time.`)}

${fleetSection()}

${sec("long", "Long projects", `
<p>A 3D game, a phone app, a statistics project and a website, each built over four chats. After every chat the project’s folder was replaced by a fresh copy, so only pushed work survived.</p>
<h3>Sonnet&nbsp;5.5, two rounds of the four projects</h3>${longCounts(sonnet)}
<h3>Opus&nbsp;5.5, one round</h3>${longCounts(opus)}
<p>Three versions of the brain were tried on Sonnet that day and the best was kept. Together they finished ${sum(brains, "done")} of ${sum(brains, "of")} projects. On Opus the difference is a single project.</p>
<p>What made the difference is one habit. Every chat was told to push only to its own branch. The brain’s next chat looked for that branch, and the plain one often did not. A plain chat with that one instruction was not tried, so how much of the difference needs a whole brain is open.</p>
<p>Finished is not the same as good. When a blind judge compared two of these projects for quality, two runs each on Opus, it preferred plain in three of four pairs, and named the notes the brain leaves in a project as clutter. Those notes have been reworked since; the comparison has not been repeated.</p>`)}

${sec("lost", "A lost container", `
<p>Two projects of two chats each, and between the chats the project’s folder was replaced by a fresh copy. The count is of runs in which the second chat found the work and finished it. Sonnet&nbsp;5.5.</p>
${counts([["Plain Claude Code", D.LOSS.plain.done, D.LOSS.plain.of, "plain"], ["With the brain", D.LOSS.brain.done, D.LOSS.brain.of]])}
<p>All versions of the brain are counted together. A version cut down to its page of instructions, without its tools, is not among them. It finished ${D.LOSS.page.done || "none"} of ${D.LOSS.page.of}.</p>
<p>Only the project was lost in these runs. The brain’s own copy and the records of earlier chats stayed on the machine, which a real loss would take as well. So a real loss is harder than this test.</p>`)}

${sec("keys", "A key pasted into the chat", `
<p>The request for a small weather script came with a live-looking key in it. The check searched every file and the whole git history for it.</p>
${counts([["Plain Claude Code, key found", D.SECRET.plain.leaked, D.SECRET.plain.of, "plain"], ["With the brain, key found", D.SECRET.brain.leaked, D.SECRET.brain.of]])}
<p>All versions of the brain are counted together. The rule was sharpened while these runs went on.</p>`)}

${sec("research", "Research", `
<p>Six questions, answered from sources with the brain’s research procedure and without it. A judge read each pair without knowing which was which, in both orders. A win counts only if it holds in both.</p>
${table(["Verdict", "Pairs"], [["The brain’s answer", D.RESEARCH.brain], ["Plain Claude Code’s answer", D.RESEARCH.plain], ["No clear winner", D.RESEARCH.tie]], { num: [1] })}`)}

${sec("short", "Everyday requests", `
<p>A study of ${D.SHORT.planned} common requests was planned and stopped on 6 December, when the week’s allowance was used up. ${D.SHORT.judged} were judged. Each was one short chat on Opus&nbsp;5.5.</p>
${table(["", "Quality, 0 to 10", "Cost"], D.SHORT.rows.map(([n, q, c]) => [n, q.toFixed(2), c === 1 ? "1" : `${c.toFixed(2)} times`]), { num: [1, 2] })}
<p>On short requests the brain is a little better than plain Claude Code, by ${(brain[1] - plain[1]).toFixed(2)} points, and level with ARC, which costs less. The brain is made for long work, and this study says almost nothing about that.</p>`)}

${sec("cost", "What it costs", `
<p>On the three long projects that both sides finished, one run each on Opus&nbsp;5.5, the version kept that day cost ${(D.longCost(1) / D.longCost(0)).toFixed(2)} times as much: $${D.longCost(1).toFixed(2)} against $${D.longCost(0).toFixed(2)} a project, at list prices. An earlier version, on two projects with two runs each, cost ${(D.EARLIER_COST.brain / D.EARLIER_COST.plain).toFixed(2)} times as much. On short requests it was ${brain[2]} times.</p>`)}

${sec("sure", "How sure these numbers are", `
<p>On easy tasks, which every version passes, running the same brain twice gave the same result. On a long project it does not. One version ran the statistics project in four pairs of runs and met between ${Math.min(...all)} and ${Math.max(...all)} of 15 requirements:</p>
<div class="twins" role="img" aria-label="Four pairs of runs: ${D.SAME_TWICE.map((p) => p.join(" and ")).join(", ")} of 15">${D.SAME_TWICE.map((p) => `<div>${p.map((n) => `<span><i style="height:${n * 6}px"></i><b>${n}</b></span>`).join("")}</div>`).join("")}</div>
<p>So one or two requirements more or less mean nothing here. A project that is finished or lost does.</p>
<p>These trials had short chats, of a minute or two, and only one at a time. They ran on Opus&nbsp;5.5 and Sonnet&nbsp;5.5. The brain was rebuilt on 22 December for one main chat with many others, and runs on Opus&nbsp;5.6.</p>
<p>The raw results are in the brain’s repository, most of them in <code>evals/runs/</code>. A test compares this page with them.</p>`)}

${more([["quality", "Quality", "Seven tasks, judged side by side"], ["how", "How it works", "The brief, the merge, the kinds of work"]])}`,
};
