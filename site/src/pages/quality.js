import { head, sec, rows, table, more } from "../ui.js";
import { QUALITY, score, quality, part, pairShare, leadWithoutPairs } from "../data/measured.js";

const f1 = (n) => n.toFixed(1);
const bar = (cls, name, [c, r, p]) => `<div class="stack ${cls}"><span class="name">${name}</span><span class="track"><i class="c" style="width:${0.5 * c}%"></i><i class="r" style="width:${3 * r}%"></i><i class="p" style="width:${0.2 * p}%"></i></span><b>${f1(score([c, r, p]))}</b></div>`;
const means = (arm) => [0, 1, 2].map((i) => part(arm, i));
const gap = quality("brain") - quality("plain");

export default {
  id: "quality",
  nav: "Quality",
  title: "Quality",
  render: () => `
${head("Seven tasks, judged side by side", `One build of each task with the brain and one without, on Opus 5.5 at medium effort, 5&nbsp;December 2026. The brain scored ${f1(quality("brain"))} of 100 and plain Claude Code ${f1(quality("plain"))}. Of that lead of ${Math.round(gap)} points, ${Math.round(pairShare())} come from the part where a judge compares the two directly. Without it the lead is about ${Math.round(leadWithoutPairs())}.`)}

${sec("tasks", "Task by task", `
<div class="key"><span><i class="c"></i>hidden checks, up to 50</span><span><i class="r"></i>judge’s marks, up to 30</span><span><i class="p"></i>side by side, up to 20</span></div>
<div class="stacks"><div class="all"><h3>Mean of the seven</h3>${bar("plain", "Plain", means("plain"))}${bar("", "Brain", means("brain"))}</div>
${QUALITY.map((t) => `<div><h3>${t.name}</h3>${bar("plain", "Plain", t.plain)}${bar("", "Brain", t.brain)}</div>`).join("")}</div>`)}

${sec("score", "How the score is made", rows([
    ["Hidden checks, half", "A script tests each requirement. The chat that builds never sees it."],
    ["The judge’s marks, 30 of 100", "Opus at high effort marks the result on five points and gives a reason for each. It does not know who made it."],
    ["Side by side, 20 of 100", "The judge sees both results and picks one, then again in the other order. All 20 points go to the winner, or 10 to each if the answer changes. A small but steady preference therefore weighs a lot: the brain won six of the seven pairs, and the memo was a tie."],
  ]))}

${sec("parts", "The three parts", `
${table(["", "Plain", "Brain"], [
    ["Hidden checks met", `${f1(part("plain", 0))}%`, `${f1(part("brain", 0))}%`],
    ["Judge’s marks, 0 to 10", f1(part("plain", 1)), f1(part("brain", 1))],
    ["Side-by-side points", f1(part("plain", 2)), f1(part("brain", 2))],
  ], { num: [1, 2] })}
<p>An eighth task, a habit tracker, is left out because its check could not operate one of the two apps. Its side-by-side verdict was a tie.</p>`)}

${sec("limits", "What this does not show", `
<p>With one build for each side, a single task can go either way. The tasks take one short chat. For long projects, and for how sure the numbers are, see the <a href="#/evidence#long">evidence</a>.</p>
<p>The judge is a model. It put a set of results of known quality in the right order, but it has not been compared with the owner’s own taste.</p>`)}

${more([["evidence", "Evidence", "Long projects, lost containers, costs"], ["how", "How it works", "The brief, the merge, the kinds of work"]])}`,
};
