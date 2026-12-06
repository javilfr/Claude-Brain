import { pageHead, sec, card, note, table, next } from "../ui.js";

// What a generic AI-made site does, and what this one does instead.
const REFUSED = [
  ["A dark background with a violet-to-cyan gradient", "A bone ground and one colour, Klein blue, that means one thing: it persists"],
  ["Glass cards, glow and soft shadows", "Flat planes with hairline joints; depth only where the brain is taken apart"],
  ["An animated neural network of particles", "No decoration that is not data: every moving thing is a measured result"],
  ["Inter, or any default sans, at one weight", "One variable typeface whose weight and width are the argument"],
  ["Every block fading up on scroll, the same way", "Motion with a meaning: words lose or gain weight, squares survive or evaporate"],
  ["Stat tiles in a row of equal boxes", "Figures set large, scrubbed by your own scroll from plain's number to the brain's"],
  ["A hero with a mock chat window", "A hero that says the whole idea in four lines, and acts it out"],
  ["Our own previous design: paper, a red pen, stamps", "Nothing kept from it: creating is not copying, not even yourself"],
];

// Concepts searched before one was chosen.
const SEARCH = [
  ["A courtroom: evidence, verdicts", "Rejected", "Adversarial and heavy; the brain is not on trial, it is a tool that works."],
  ["A lab notebook, marked by a grader", "Rejected", "It was the previous design. Repeating it would be copying."],
  ["A circuit board, a neural net", "Rejected", "The first image of every AI site."],
  ["Geological strata", "Rejected", "Layers explain the parts but not why they matter."],
  ["A flight recorder", "Kept, as one detail", "What survives the crash: it became the log beside the hero."],
  ["A sand mandala, swept away", "Kept, as its opposite", "The plain arm: careful work that is wiped when the chat ends."],
  ["What persists", "Chosen", "The real difference between plain Claude Code and the brain: every chat is a container that is thrown away, and the brain is what remains."],
];

const TECH = [
  ["01", "Weight is memory", "Text arrives thin, condensed and grey, and settles heavy and wide as it enters memory. Lost things lose weight.", "Hero, every heading, the index, chapter links, the modes"],
  ["02", "The container", "A replay of a real four-chat project: squares are requirements, a sweep is the container being thrown away.", "Home"],
  ["03", "The site remembers", "It keeps what you have read, offers to continue where you were, and marks read chapters with a blue square.", "Header, index, a toast when you return"],
  ["04", "Taken apart", "The brain's five layers separate as you scroll, and each lights up with its explanation.", "Home"],
  ["05", "Ghost and solid", "Plain is drawn as an outline, the brain as solid blue, lost work as dashed squares that evaporate.", "Every chart"],
  ["06", "Scrubbed figures", "Your scroll turns plain's score into the brain's, gaining weight as it grows.", "Home"],
  ["07", "The plain switch", "One tap turns this whole site into plain HTML, every stylesheet off. Tap Brain to bring it back.", "The header, on every page"],
];

export default {
  id: "process",
  nav: "The process",
  line: "how this site was designed, and what it refused to copy",
  title: "The process",
  render: () => `
${pageHead(
  "The process · after Ferran Adrià",
  `Creating is <em>not copying</em>`,
  "Ferran Adrià's method has a few hard rules: do not copy anyone, including yourself; separate the search from the making; find a concept before a form; use named creative methods; record every technique; and keep a map of how the work evolved. This site was made that way, three times.",
  [["rule", "The rule"], ["destroy", "Destroy to create"], ["search", "The search"], ["methods", "The methods"], ["catalogue", "The catalogue"], ["map", "The map"], ["test", "The test"]]
)}

${sec(
  "rule",
  "the first rule",
  `What the site <em>refused</em> to do`,
  `<p class="muted" style="max-width:760px">Before drawing anything, every move a generic AI-made site makes was written down, so that none of them could slip in by habit. Then the previous version of this site was added to the list.</p>
  <ol class="kill">${REFUSED.map(([a, b]) => `<li><s>${a}</s><span>${b}</span></li>`).join("")}</ol>`
)}

${sec(
  "destroy",
  "v1 → v2 → v3",
  `Destroy to <em>create</em>`,
  `<div class="grid g2c">
    <figure class="specimen rv"><img src="/process/v1-home.jpg" alt="The first version: a dark page with violet gradients" loading="lazy" /><figcaption>v1 · the generic AI look: dark, gradients, glass. Thrown away.</figcaption></figure>
    <figure class="specimen rv"><img src="/process/v2-home.jpg" alt="The second version: paper, a serif headline and a red pen circle" loading="lazy" /><figcaption>v2 · paper and a grader's red pen. Original, but its concept was the trial, not the brain. Thrown away.</figcaption></figure>
  </div>
  ${note(`<b>Why throw away a design that worked?</b> Adrià closed the most famous restaurant in the world to keep creating. Version 2 told the story of the experiment. The owner asked for the story of the brain. So the question changed from "how was it tested?" to "what is it?", and that needed a new concept, not a new coat of paint.`)}`
)}

${sec(
  "search",
  "the search, kept apart from the making",
  `Seven concepts, <em>one</em> chosen`,
  `${table(["Concept", "Verdict", "Why"], SEARCH.map(([a, v, w]) => [`<b>${a}</b>`, v === "Chosen" ? `<span class="hi">${v}</span>` : v, w]))}
  ${note(`<b>The concept in one line.</b> Every chat forgets; the brain remembers. So the site has two states of matter: <b>ghost</b> (thin, grey, outlined: what is lost when a chat ends) and <b>solid</b> (heavy, wide, Klein blue: what persists).`)}`
)}

${sec(
  "methods",
  "Adrià's creative methods, applied",
  `Seven ways to <em>reach</em> an idea`,
  `<div class="grid g3c">
    ${card("Association", "Weight ↔ memory", `<p class="muted">Things that last are heavy; things that pass are light. A variable typeface can move between the two, so a word can be seen to forget or remember.</p>`)}
    ${card("Inspiration", "Yves Klein's blue", `<p class="muted">An artist who made one colour his own, and painted with nothing else. The brain is the one thing in a chat that is kept, so it gets the one colour.</p>`)}
    ${card("Adaptation", "The brain's own mechanisms", `<p class="muted">Memory in files becomes memory in your browser; boot's "continue" becomes "Restored from memory"; a context window becomes the thin blue line under the header.</p>`)}
    ${card("Deconstruction", "The paired trial, rebuilt in time", `<p class="muted">The essence stays: two arms, one task. The form changes: not two columns side by side, but two lanes moving through four chats.</p>`)}
    ${card("Minimalism", "One typeface, one colour", `<p class="muted">Archivo for everything that speaks, a mono for data, Klein blue for what persists. No images except evidence of the process.</p>`)}
    ${card("Technique-concept", "One technique, used everywhere", `<p class="muted">A new technique, weight as memory, is found once and then applied across the hero, headings, the index, links, modes and figures.</p>`)}
    ${card("The sixth sense", "Irony and play", `<p class="muted">The header has a switch that turns this very site into plain HTML. The argument of the whole site, felt in one tap.</p>`)}
  </div>`
)}

${sec(
  "catalogue",
  "every technique, numbered",
  `The <em>catalogue</em>`,
  `<p class="muted" style="max-width:760px">Adrià recorded every technique and concept in a numbered catalogue, so nothing would be repeated by accident. These are this site's, and where each one is used.</p>
  ${table(["No.", "Technique", "What it does", "Where"], TECH.map(([n, t, d, w]) => [`<span class="hi">${n}</span>`, `<b>${t}</b>`, d, `<span class="small">${w}</span>`]))}`
)}

${sec(
  "map",
  "the evolutionary map",
  `From the first draft to <em>this one</em>`,
  table(
    ["", "v1", "v2", "v3, this site"],
    [
      ["Concept", "None: the default AI look", "A paired trial, marked by a grader", "What persists when every chat forgets"],
      ["Colour", "Violet-to-cyan gradients", "Newsprint and a red pen", "Bone, ink, and Klein blue for what persists"],
      ["Type", "Inter", "A serif, a hand, the browser's Times", "One variable typeface; weight carries meaning"],
      ["Charts", "Rounded gradient bars", "Hatched tallies and rubber stamps", "Ghost outlines against solid blue; evaporating squares"],
      ["Motion", "Everything fades up", "A pen circles a word", "Words lose or gain weight; a project replays; layers separate"],
      ["Interaction", "None", "A mode picker", "Memory, a continue prompt, a plain switch, scrubbed figures"],
    ]
  )
)}

${sec(
  "test",
  "nothing ships on a feeling",
  `The <em>test</em>`,
  `<div class="grid g3c">
    ${card("Every page, two widths", "390 px and 1280 px", `<p class="muted">A browser script opens all eleven pages at phone and desktop width and fails on missing content, sideways scrolling, an unrevealed block or an empty chart.</p>`)}
    ${card("Every interaction", "Index, modes, replay", `<p class="muted">It opens the index on a phone and navigates, switches modes and checks that the replay ends at 5 and 15 of 15.</p>`)}
    ${card("Every number", "From the result files", `<p class="muted">Figures come from evals/runs/, docs/plan/ and the decision log. Unit tests check how charts scale every kind of figure.</p>`)}
  </div>`
)}
${next(["limits", "What’s next"], ["", "Back to the overview"])}`,
};
