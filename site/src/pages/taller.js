import { pageHead, sec, card, note, table, next } from "../ui.js";

const KILL = [
  ["A dark background with a violet-to-cyan gradient", "Newsprint, iron-gall ink, and one red: the grader's pen"],
  ["Frosted-glass cards with blur and round corners", "Index cards ruled with hairlines, square corners, sharing their borders"],
  ["An animated 'neural network' of particles behind everything", "Nothing behind the text but paper grain"],
  ["Headline words filled with a gradient", "Emphasis in italic, in the red of the pen"],
  ["Glowing pill buttons", "Square typeset buttons that butt against each other like a printed form"],
  ["The same mono label with a dash above every section", "A § number and the source file in the margin, as in a lab notebook"],
  ["Rows of equal 'stat tiles'", "A bill of five numbers, ruled like a ledger"],
  ["Rounded progress bars as the only chart", "Tally squares you can count, hatched for plain, solid ink for the brain, hollow red for lost work"],
  ["Every block fading up as it scrolls in", "Motion only where it means something: the pen circles a word, squares are counted, a stamp lands"],
  ["Inter, the default of a thousand dashboards", "Young Serif, Literata, Martian Mono, Caveat for the grader's hand, and the browser's own Times for the plain arm"],
];

const TECH = [
  ["Deconstrucción", "Keep the flavour, change the form", "The flavour of the brain is a paired trial judged honestly. Its form here: every page sets two arms side by side, and a grader marks them.", "Hero, versus blocks, every paired chart"],
  ["Frío-caliente", "Two temperatures on one plate", "The plain arm is set in the browser's raw default stylesheet (Times, link blue, no margins designed); the brain arm is composed. The contrast is the argument.", "Home, the secrets duel, chart labels"],
  ["La comprobación", "The claim checked in front of you", "The hero makes the claim a marketing page would make, and the red pen circles it and writes the blind result that proves it beneath.", "Home hero"],
  ["Esferificación del dato", "A number given a body", "Requirements become squares you can count: 72 of 110 is 38 hollow red squares you can see.", "Long projects, overview"],
  ["El ticket", "The price on paper", "What the quality costs is printed on till receipts, with the grader's scrawl on what it bought.", "Overview, evidence"],
  ["El sello", "A verdict that lands", "Wins, ties and losses are rubber stamps: red for the brain, blue-black for plain, dashed for a tie.", "Every chart and the scoreboard"],
  ["El margen", "The source beside the claim", "Each section carries its § number and its source file in a margin column, where a grader writes.", "Every section"],
  ["La carta", "The site as a tasting menu", "The index is a menu card of eleven courses, each with one line that says what is on the plate.", "The menu button"],
];

export default {
  id: "taller",
  nav: "El taller",
  dish: "how this page was made, and what it refused to copy",
  title: "El taller",
  render: () => `
${pageHead(
  "El taller · the workshop",
  `“Crear es no <em>copiar</em>”`,
  "Ferran Adrià closed elBulli for half of every year to create in a workshop, with a method: audit what already exists, refuse to copy it, take the dish apart to its flavour, and give that flavour a new form through a catalogue of techniques. This site went through the same process. Its first version was competent and completely generic. This page shows why, and what replaced it.",
  [["copia", "1 · The copy"], ["sabor", "2 · The flavour"], ["busqueda", "3 · The search"], ["concepto", "4 · The concept"], ["tecnicas", "5 · Techniques"], ["sexto", "6 · The sixth sense"], ["mapa", "7 · Evolution"], ["prueba", "8 · The tasting"]]
)}

${sec(
  "copia",
  "auditoría creativa",
  `First, admit the <em>copy</em>`,
  `<p>Version 1 of this site was built quickly, and it looked like every page an AI is asked to make about AI. Nothing in it was wrong, and nothing in it was ours. The audit lists every borrowed gesture and what replaced it.</p>
  <div class="grid g2c" style="margin:20px 0 26px">
    <figure class="specimen rv" style="margin:0"><img src="/taller/v1-home.png" alt="Version 1 of the home page: dark background, gradient headline, glowing buttons" loading="lazy"/><span class="x"></span><figcaption>v1, the home page. Dark, violet-to-cyan, a particle network behind it.</figcaption></figure>
    <figure class="specimen rv" style="margin:0"><img src="/taller/v1-chart.png" alt="Version 1 chart: rounded gradient progress bars in a glass card" loading="lazy"/><span class="x"></span><figcaption>v1, a chart. Rounded gradient bars in a glass card: correct, and anonymous.</figcaption></figure>
  </div>
  <ol class="kill rv">${KILL.map(([a, b]) => `<li><s>${a}</s><span>${b}</span></li>`).join("")}</ol>`
)}

${sec(
  "sabor",
  "deconstrucción",
  `Take it apart to the <em>flavour</em>`,
  `<p>Adrià's deconstruction keeps the taste of a dish and changes everything else about it. So the question was not "what should a site about AI look like?" but "what does the brain taste of?". Three answers survived:</p>
  <div class="grid g3c">
    ${card("sabor 1", "It is paired", `<p>Nothing the brain claims stands alone. Every claim was made twice, once by plain Claude Code and once by the brain, on the same task.</p>`)}
    ${card("sabor 2", "It is graded", `<p>A hidden checker and a blind judge decide, not the author. The brain's own opinion of its work never counts.</p>`)}
    ${card("sabor 3", "It admits losses", `<p>It cut its own HR department when a trial went against it, and it prints its costs. The truth is often a smaller claim than the first one.</p>`)}
  </div>`
)}

${sec(
  "busqueda",
  "búsqueda",
  `Look <em>outside</em> the genre`,
  `<p>Inspiration taken from other websites is how the copy happens. So the search avoided web design and looked at objects that already carry these three flavours:</p>
  <div class="grid g2c">
    ${card("", "A teacher's red pen", `<p>The grader's hand: a strike through an overclaim, a circle round the right figure, a tick, a cross, a scrawl.</p>`)}
    ${card("", "A laboratory notebook", `<p>Numbered sections, a ruled margin for the source and the date, nothing decorative, every result signed.</p>`)}
    ${card("", "A till receipt", `<p>The cheapest paper in a restaurant, and the most honest: it says what you paid. Cost belongs there.</p>`)}
    ${card("", "The browser's default stylesheet", `<p>Times, link blue, no margins designed: the look of a page nobody styled. It is the perfect costume for the plain arm.</p>`)}
    ${card("", "A tally sheet", `<p>Marks you can count, one per item. A lost requirement is a square left empty, not a shorter bar.</p>`)}
    ${card("", "A tasting-menu card", `<p>A sequence of small courses, each named in one line. The site's eleven pages are served the same way.</p>`)}
  </div>`
)}

${sec(
  "concepto",
  "concepto",
  `The page <em>is</em> the trial`,
  `<div class="vs rv">
    <div class="side"><span class="k">Arm A</span><b class="big">plain</b><p>set in your browser's default type, hatched in the charts, no design at all, because that is what plain means.</p></div>
    <div class="mid">vs</div>
    <div class="side brain"><span class="k">Arm B</span><b class="big">brain</b><p class="muted">set in composed type, solid ink in the charts.</p></div>
  </div>
  ${note(`<b>And the grader.</b> One colour on the whole site, the red of the pen, used only for what a grader does: strike, circle, stamp, correct, and point to the source. If something is red, it is a judgement.`)}`
)}

${sec(
  "tecnicas",
  "técnicas y conceptos",
  `A <em>catalogue</em> of techniques`,
  `<p>elBulli published every season's techniques and concepts as a catalogue. These are this site's, and where each is served.</p>
  ${table(["Technique", "What it means", "How it is used here", "Where"], TECH.map(([a, b, c, d]) => [`<b style="font:italic 400 19px var(--display)">${a}</b>`, b, c, `<span class="small">${d}</span>`]))}`
)}

${sec(
  "sexto",
  "el sexto sentido",
  `The sixth sense: <em>irony</em>, in small doses`,
  `<p>Adrià named humour and provocation as a sense a dish can appeal to. Here it is kept to three moments, so it never gets in the way of the numbers:</p>
  <div class="grid g3c">
    ${card("", "The hero is graded", `<p>The page opens with the claim every product page makes, and the grader circles it and writes the blind score beside it before you finish reading.</p>`)}
    ${card("", "The bill arrives", `<p>Right after the best result on the site comes the receipt for it, with the grader's scrawl: +25 points for +23%.</p>`)}
    ${card("", "Plain dressed as plain", `<p>The plain arm is literally unstyled. It is not mocked; it is shown as it is.</p>`)}
  </div>`
)}

${sec(
  "mapa",
  "mapa evolutivo",
  `From the copy to the <em>dish</em>`,
  table(
    ["Element", "v1, the copy", "v2, created"],
    [
      ["Palette", "Dark, violet → cyan gradients", "Newsprint and ink, one red"],
      ["Type", "Inter, gradient headline words", "Young Serif, Literata, Martian Mono, Caveat; Times for plain"],
      ["Charts", "Rounded gradient bars", "Tally squares, hatched vs solid engraved bars, receipts, stamps"],
      ["Structure", "Glass cards floating on a canvas", "A notebook page: § and source in the margin, ruled cells"],
      ["Navigation", "A row of pills", "A tasting-menu card of eleven courses"],
      ["Motion", "Everything fades up", "A pen circle, a handwritten score, squares counted, stamps landing"],
      ["Opening", "A big headline and five stat tiles", "A claim, struck out and corrected by the grader"],
    ]
  )
)}

${sec(
  "prueba",
  "la prueba",
  `The tasting: the dish is <em>tested</em>, not admired`,
  `<p>A design that looks right can still fail on a phone. Every version is served to a real browser before it ships:</p>
  <div class="grid g2c">
    ${card("", "npm run check", `<p>Unit tests for the chart scales (a fraction is drawn out of its own total, bars never exceed their track), a production build, then Playwright opens every page at 390 px and 1280 px: content present, no sideways scroll, every block reached, every bar and square filled, the menu card and the mode picker working, no console errors.</p>`)}
    ${card("", "What the tasting caught", `<p>On v1, blocks taller than the screen never appeared, because the reveal waited for 12% of them to be visible. Paired charts shared one scale, so 2/4 against 4/4 looked like nothing next to 55/55. Headers lost their side margin on phones. All three were fixed, and the scale rule has its own tests.</p>`)}
  </div>`
)}
${next(["limits", "What’s next"], ["", "Back to the overview"])}`,
};
