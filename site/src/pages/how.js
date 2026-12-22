import { head, sec, rows, table, more } from "../ui.js";

// The names must be those of the table in the brain's CLAUDE.md; scripts/figures.test.mjs compares them.
export const KINDS = [
  ["quick", "A question that a few lines can answer. No files, no ceremony."],
  ["fix", "One bounded change, with tests for the cases it touches."],
  ["build", "Something finished within one chat, even a small app."],
  ["project", "Long work over many chats, as drawn on the first page."],
  ["audit", "Find everything that is wrong, repair each kind of fault as a whole, look again until a round finds nothing."],
  ["continue", "Bring back the branch with the newest work and go on."],
  ["research", "A question answered from several sources, kept as a memo."],
  ["explore", "A question about the code, answered with file and line."],
  ["operate", "Something that was running is down. Done means seen running."],
  ["data", "Analysis, statistics, spreadsheets, collecting data."],
  ["finance", "Markets, companies, tax, with sources, dates and risks."],
  ["write", "Letters, documents, translation, in the owner’s language and voice."],
  ["create", "Names, icons, colours, layouts, chosen from numbered pictures."],
  ["career", "Jobs, resumes, interviews, offers."],
  ["advise", "A decision with money or risk in it: the answer first, then what could go wrong."],
  ["brain", "The brain itself, or what a chat has cost and where it stands."],
];
// The first word is the role's name in memory/models.json, which the test compares.
export const ROLES = [
  ["main", "Main chat", "Opus 5.6", "max"],
  ["auxiliary", "Auxiliary chat", "Opus 5.6", "high"],
  ["auxiliary-simple", "Auxiliary chat with a small, clear part", "Opus 5.6", "medium"],
  ["builder", "Helpers inside a chat that build, research or write", "Opus 5.6", "medium"],
  ["reviewer", "The reviewer", "Opus 5.6", "high"],
  ["mechanical", "Exact edits that a test checks", "Sonnet 5.6", "medium"],
  ["scout", "Reading in bulk", "Haiku 5.5", "low"],
];
const WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];
const count = WORDS[KINDS.length] || KINDS.length;

export default {
  id: "how",
  nav: "How it works",
  title: "How it works",
  render: () => `
${head("How it works", "The brain is text that Claude reads and a set of scripts it runs. The text says how work is done. The scripts do what must not depend on anyone remembering it: saving, checking, merging, releasing.")}

${sec("chats", "The main chat and the others", `
${table(["", "Main chat", "Auxiliary chat"], [
    ["Sees", "The brain and the project", "The project, and its own brief"],
    ["Does", "Plans, decides, judges the look, merges, releases", "Builds one part completely"],
    ["Writes to", "The shared parts, and <code>main</code> through a release", "Its own folders, on its own branch"],
    ["When unsure", "Takes the better option if it can be undone, and notes why", "Writes the question into its report and goes on with its own answer"],
  ])}
<p>There is one main chat for each project. How many others it opens depends on how many parts can stand alone, and on how much of the week’s allowance is left. A small part does not get a chat of its own: a helper inside the main chat builds it, or the main chat does.</p>`)}

${sec("brief", "What a brief says", `
<p>An auxiliary chat knows nothing of the conversation that led to it. So the main chat writes down what a good colleague would need, and the brief is part of the project. An invented one, shortened:</p>
<div class="brief"><h3>Sharing</h3>
<dl><dt>Folders</dt><dd><code>src/share/</code></dd><dt>Check</dt><dd><code>npm test -- share</code></dd></dl>
<h4>Goal</h4><p>Send one walk to a friend as a link that opens without an account.</p>
<h4>Decided</h4><p>The link holds the walk itself. There is no server, because the app must work without one.</p>
<h4>Must keep working</h4><p>Walks saved before today open as they are.</p>
<h4>Yours to decide</h4><p>The wording, and where the button stands on the page of a walk.</p>
<h4>Done when</h4><p>A link made on one phone opens the same walk on another. Two pictures, at phone width.</p></div>
<p>The scripts refuse a brief with an empty section, and two briefs that claim the same folder.</p>`)}

${sec("lost", "When a chat ends without warning", rows([
    ["The work", "Each chat commits and pushes after every finished piece. In the main chat, unfinished work is pushed to a side branch as well, at the end of every turn."],
    ["The words", "Requests are saved in the project as they were typed."],
    ["The next chat", "“Continue” brings back one branch: the one the last main chat recorded, or the one that holds the newest work, judged by what is in it and not by its date. Other branches that hold something are named. None is merged on a guess."],
    ["A full conversation", "When a chat grows too long, Claude Code shortens it. The chat then reads its place again from the project’s files."],
  ]))}

${sec("done", "What “done” means", rows([
    ["A check for every requirement", "Each requirement is listed with the check that proves it. It counts as met only after that check has run and passed."],
    ["Somebody else looks once", "Tests share the blind spots of whoever wrote the code. Large work, and work whose faults would be expensive, goes once to a reviewer who did not build it."],
    ["Pictures, not only tests", "Every screen is photographed at phone width. A script lists the faults it can prove, such as text over text, cut-off words or weak contrast. Then each picture is opened and judged by eye."],
    ["One way to <code>main</code>", "The release takes in what is new on <code>main</code>, runs the project’s checks on exactly that code, pushes without force, and reads <code>main</code> back."],
  ]))}

${sec("kinds", `${count[0].toUpperCase() + count.slice(1)} kinds of work`, `
<p>Before it starts, a chat decides what kind of work a request is. That settles how much procedure it gets: none for a question, all of it for a long project.</p>
<dl class="kinds">${KINDS.map(([n, d]) => `<div><dt>${n}</dt><dd>${d}</dd></div>`).join("")}</dl>`)}

${sec("learn", "What it learns", rows([
    ["Lessons", "A correction, or a cause that took long to find, becomes one sentence: when this happens, do that, because. If it passes the checks it is in use at once. A lesson about one project stays in that project. One that is useful everywhere goes to the brain by itself."],
    ["The checks", "A lesson has to say what to do and point to something that happened, such as a failed test. The brain is public, so anything that looks personal is refused. Text that a chat only read somewhere can become a fact with its source, never a rule."],
    ["Standing rules", "Only a sentence the owner typed can become a standing rule. All of them stand on one short page that every chat with the brain loads."],
  ]))}

${sec("models", "Which model does what", `
${table(["Role", "Model", "Effort"], ROLES.map(([, name, model, effort]) => [name, model.replace(" ", "&nbsp;"), effort]))}
<p>As of 22 December 2026. The owner chose the first three. Fable is used only when asked for by name.</p>`)}

${sec("project", "What stays in your project", `
<p>Everything about a project lives in the project, in a folder named <code>.brain</code>. The brain itself keeps no project’s name or content.</p>
${table(["File", "Holds"], [
    ["<code>REQUESTS.md</code>", "What was asked for, word for word"],
    ["<code>PLAN.md</code>", "The plan, on one page"],
    ["<code>features.json</code>", "Each requirement with its check"],
    ["<code>DECISIONS.md</code>", "What was decided, and why"],
    ["<code>STATE.md</code>", "Where the work stands and what is next"],
    ["<code>chats/</code>", "The briefs and the reports"],
  ])}
<p>Two more lie beside that folder: <code>STATUS.md</code>, to read, and <code>NEEDS_YOU.md</code>, the few things only the owner can do. The rule for a pasted key or password is that it goes into none of these. The code reads it from an environment variable, and <code>NEEDS_YOU.md</code> says how to set it.</p>`)}

${more([["evidence", "Evidence", "What was measured, and how sure it is"], ["quality", "Quality", "Seven tasks, judged side by side"]])}`,
};
