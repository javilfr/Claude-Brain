// The drawing of a long project, made the way Charles Minard drew armies and
// freight: a band's width is a quantity. Here it is finished features, five
// units of width for each. Pale: built, saved on a chat's own branch. Solid:
// merged by the main chat. Dashed: built in a chat but not pushed when its
// machine went away. The example is invented; page text says so.
export const UNIT = 5;
export const W = 350;
export const H = 560;
const CX = 175;
const BASE = 2; // features the main chat builds before it opens the others
const END = 524;

// y values: `from` where the hairline leaves the main chat, `steps` one per
// pushed feature, `turn` where the finished branch leaves its column, `join`
// where it is part of the main chat's work.
export const CHATS = [
  { name: "Search", x: 264, from: 62, start: 104, steps: [104, 124, 144, 164], turn: 186, join: 230 },
  { name: "Photos", x: 88, from: 62, start: 104, steps: [104, 146, 184], turn: 214, join: 262 },
  { name: "Map", x: 28, from: 44, start: 104, steps: [104, 152, 196, 234], turn: 272, join: 328 },
  { name: "Sharing", x: 326, from: 44, start: 104, steps: [104, 156], lost: { from: 206, to: 236 }, again: 258, more: [280, 304, 328], turn: 354, join: 412 },
];
export const HANDOVER = 462; // where the main chat's own machine ends

export const features = (c) => c.steps.length + (c.more ? c.more.length : 0);
export const TOTAL = BASE + CHATS.reduce((n, c) => n + features(c), 0);

const r = (n) => Math.round(n * 10) / 10;
const box = (cls, x, y, w, h) => `<rect class="${cls}" x="${r(x)}" y="${r(y)}" width="${r(w)}" height="${r(h)}"/>`;
const text = (cls, x, y, t, anchor = "start") => `<text class="${cls}" x="${r(x)}" y="${r(y)}" text-anchor="${anchor}">${t}</text>`;

function chat(c, main) {
  const left = c.x < CX;
  const n = features(c);
  const w = n * UNIT;
  const out = [`<path class="hair" d="M${CX},${c.from}L${c.x},${c.start}"/>`, text("lab", c.x + (left ? 9 : -9), c.start + 13, c.name, left ? "start" : "end")];
  const grow = (ys, first, end) => ys.forEach((y, i) => out.push(box("aux", c.x - ((first + i) * UNIT) / 2, y, (first + i) * UNIT, (ys[i + 1] ?? end) - y + 0.6)));
  if (c.lost) {
    grow(c.steps, 1, c.lost.to);
    const g = (c.steps.length + 1) * UNIT;
    out.push(`<path class="gone" d="M${c.x - g / 2},${c.lost.from}h${g}V${c.lost.to}h${-g}Z"/>`);
    grow([c.again, ...c.more], c.steps.length, c.turn);
  } else grow(c.steps, 1, c.turn);
  // the strip this chat's work becomes in the main band
  const mx = left ? main.l - w / 2 : main.r + w / 2;
  if (left) main.l -= w; else main.r += w;
  main.n += n;
  out.push(`<path class="aux-turn" stroke-width="${w}" d="M${c.x},${c.turn - 1}V${c.turn}L${r(mx)},${c.join}V${c.join + w}"/>`);
  const dx = mx - c.x, dy = c.join - c.turn, len = Math.hypot(dx, dy);
  const slope = dx / len / (dy / len + 1);
  // one unit further in, under the older strips, so that no seam shows
  const x0 = mx - w / 2 - (left ? 0 : 1), x1 = mx + w / 2 + (left ? 1 : 0);
  const strip = `<path class="main" d="M${r(x0)},${r(c.join - (x0 - mx) * slope)}L${r(x1)},${r(c.join - (x1 - mx) * slope)}V${END}H${r(x0)}Z"/>`;
  const count = text("num", (main.l + main.r) / 2, c.join + Math.max(18, w * 0.9), main.n, "middle");
  out.push(text("num-aux", c.x, c.turn - 5, n, "middle"));
  return { under: out.join(""), strip, count };
}

export function flow({ view = [0, 0, W, H], cls = "", label = "" } = {}) {
  const main = { l: CX - (BASE * UNIT) / 2, r: CX + (BASE * UNIT) / 2, n: BASE };
  const parts = CHATS.map((c) => chat(c, main));
  return `<svg class="flow ${cls}" viewBox="${view.join(" ")}" ${label ? `role="img" aria-label="${label}"` : 'aria-hidden="true"'}>
  ${parts.map((p) => p.under).join("")}
  ${box("main", CX - (BASE * UNIT) / 2, 20, BASE * UNIT, END - 20)}
  ${parts.map((p) => p.strip).join("")}${parts.map((p) => p.count).join("")}
  ${box("cut", 0, HANDOVER, W, 5)}
  <path class="hair" d="M0,${HANDOVER + 2.5}H${main.l - 4}"/>
  ${text("lab strong", CX + 14, 29, "Main chat")}
  ${text("lab", 308, 251, "machine lost,", "end")}${text("lab", 308, 266, "pushed work kept", "end")}
  ${text("lab", 0, HANDOVER - 7, "main chat lost too")}${text("lab", 0, HANDOVER + 19, "a new one reads the")}${text("lab", 0, HANDOVER + 34, "files and goes on")}
  <path class="rule" d="M0,${END}H${W}"/>
  ${text("lab strong", main.l, END + 22, "One release")}${text("lab", main.l + 82, END + 22, `with all ${TOTAL} features`)}
</svg>`;
}
