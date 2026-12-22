import { sec, rows, more } from "../ui.js";
import { flow, TOTAL } from "../flow.js";
import { fourChats } from "./parts.js";
import { FOUR_CHATS, longCost } from "../data/measured.js";

const crop = (view) => `<span class="crop">${flow({ view, cls: "bare" })}</span>`;
const STEPS = [
  [[118, 14, 114, 114], "The main chat plans", "You say what you want in one chat. It writes a plan of one page, builds what all the parts share, and decides which parts other chats can build."],
  [[4, 98, 108, 108], "Many chats build at the same time", "Each gets a written brief, its own folders and its own branch, so no two of them change the same file. A question goes into a chat’s report together with the answer it went on with, and the work does not stop."],
  [[284, 184, 84, 84], "A machine disappears", "A cloud chat runs on a temporary machine, called a container. Every finished piece is pushed to git at once, so only the piece in progress is lost, and another chat goes on from there."],
  [[112, 208, 114, 114], "One chat merges", "The main chat takes in one finished branch after another. It accepts only files that belong to that part, runs the part’s check on the merged code, and undoes the merge if the check fails. Then it opens the result and looks at it."],
  [[104, 408, 152, 152], "One release", "When the project’s own checks pass, everything goes to <code>main</code> together. A branch that is left over has to be merged or explained before the project counts as finished."],
];

export default {
  id: "",
  nav: "",
  title: "",
  render: () => `
<div class="hero"><div class="wrap">
  <div class="say"><h1>One chat leads,<br> the others build.</h1>
  <p class="lead">The brain is a repository you attach beside your project in Claude Code. With it, one main chat divides a long project among many, keeps their work when a cloud machine disappears, and releases it as one.</p></div>
  <figure>${flow({ label: `A long project drawn as a band that grows. The main chat starts with 2 features and opens four chats: Map, Photos, Search and Sharing. Their work joins the main chat one after another, 6, 9, 13 and ${TOTAL} features. The Sharing chat loses its machine and goes on from its pushed work. Later the main chat is lost too, and a new one goes on. One release holds all ${TOTAL} features.` })}
  <figcaption>The wider a band, the more finished features it holds. Pale is work on a chat’s own branch, white is merged, dashed was never pushed. An invented example, drawn to scale.</figcaption></figure>
</div></div>

${sec("steps", "How a long project goes", `<ol class="steps">${STEPS.map(([v, t, d]) => `<li>${crop(v)}<div><h3>${t}</h3><p>${d}</p></div></li>`).join("")}</ol>`)}

${sec("you", "What it is like to use", rows([
  ["You talk to one chat", "The main chat answers you, also in the middle of other work. You can write in any other chat as well; your words reach the main chat with its report."],
  ["Your words are kept", "What you ask for is saved word for word in the project, also what you type while a chat is working. A new chat reads it there."],
  ["It decides what can be undone", "It takes the better option, writes down the reason and goes on. Deleting, spending and publishing wait for your yes."],
  ["You choose by looking", "For icons, layouts and names you get numbered pictures and one recommendation. Everything else goes on in the meantime."],
  ["You say a rule once", "“From now on …” becomes a standing rule in the same turn, and every later chat with the brain has it."],
]))}

${sec("measured", "One project, measured", `${fourChats()}
<p>That project cost $${FOUR_CHATS.cost.brain.toFixed(2)} with the brain and $${FOUR_CHATS.cost.plain.toFixed(2)} without. On three other long projects, which both finished, the brain cost ${(longCost(1) / longCost(0)).toFixed(2)} times as much.</p>`)}

${more([["how", "How it works", "The brief, the merge, the sixteen kinds of work, what stays in your project"], ["evidence", "Evidence", "What was measured, and how sure it is"], ["quality", "Quality", "Seven tasks, judged side by side"]])}`,
};
