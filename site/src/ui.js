// HTML builders shared by every page. The visual grammar of the paired trial:
//   plain arm  = the browser's default stylesheet, hatched marks
//   brain arm  = composed type, solid ink
//   grader     = the red pen: stamps, circles, corrections
// Everything returns a string; main.js wires the motion.

export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

export const pageHead = (eyebrow, title, lead, toc = []) => `
<div class="wrap ph">
  <span class="eyebrow">${eyebrow}</span>
  <h1>${title}</h1>
  <p class="lead">${lead}</p>
  ${toc.length ? `<div class="toc">${toc.map(([id, t]) => `<a href="#${id}" data-anchor>${t}</a>`).join("")}</div>` : ""}
</div>`;

// A section is a notebook page: § number and source in the margin, the argument in the body.
export const sec = (id, eyebrow, title, body, intro = "") => `
<section id="${id}"><div class="wrap">
  <div><span class="eyebrow">${eyebrow}</span></div>
  <div><h2 class="sec-h">${title}</h2>${intro ? `<p class="lead">${intro}</p>` : ""}${body}</div>
</div></section>`;

export const card = (k, title, body, cls = "") => `
<div class="card ${cls} rv">${k ? `<span class="k">${k}</span>` : ""}${title ? `<h3>${title}</h3>` : ""}${body}</div>`;

export const verdict = (v) => {
  const map = { win: "Brain ahead", tie: "Tie", loss: "Plain ahead", info: "Finding" };
  return `<span class="verdict ${v}">${map[v] || v}</span>`;
};

// rows: [label, value, cls, shown]; plain rows use class "p" (hatched)
export const bars = (title, sub, rows, { max, fmt = (v) => v } = {}) => {
  const m = max ?? Math.max(...rows.map((r) => r[1]));
  return `<div class="chart rv">${title ? `<h4>${title}</h4>` : ""}${sub ? `<div class="sub">${sub}</div>` : ""}
  ${rows
    .map(
      ([l, v, c = "b", shown]) => `<div class="bar-row"><div class="lbl">${l}</div>
      <div class="bar-track"><div class="bar-fill ${c}" data-w="${Math.min(100, Math.max(1.5, (v / m) * 100))}"></div></div>
      <div class="bar-val">${shown ?? fmt(v)}</div></div>`
    )
    .join("")}</div>`;
};

// Each group gets its own scale, because groups mix counts, percentages and dollars:
// an explicit g.max, else the denominator of an "x/y" label, else 100 for percentages,
// else the shared max when it fits the group, else the group's own largest value.
export const groupMax = (g, shared) => {
  const den = `${g.bs ?? ""} ${g.ps ?? ""}`.match(/\/\s*(\d+(?:\.\d+)?)/);
  if (g.max) return g.max;
  if (den) return parseFloat(den[1]);
  if (/%/.test(`${g.bs ?? ""}${g.ps ?? ""}`)) return 100;
  const top = Math.max(g.plain, g.brain);
  if (shared && top <= shared && top > shared / 3) return shared;
  return top * 1.1;
};

// A whole-number fraction small enough to count gets one square per unit (a tally);
// anything else is drawn as an engraved bar.
export const isTally = (g) => {
  const den = `${g.bs ?? ""} ${g.ps ?? ""}`.match(/\/\s*(\d+)\b/);
  return !!den && +den[1] <= 120 && Number.isInteger(g.plain) && Number.isInteger(g.brain);
};

export const tally = (n, total, { lostMark = true } = {}) =>
  `<div class="tally" aria-hidden="true">${Array.from({ length: total }, (_, i) => `<i class="${i < n ? "f" : lostMark ? "x" : ""}" style="transition-delay:${Math.min(i * 12, 900)}ms"></i>`).join("")}</div>`;

export const pairs = (title, sub, groups, { max, fmt = (v) => v, labels = ["Plain", "Brain"] } = {}) => {
  const barRow = (lab, v, m, c, shown, arm) => `<div class="bar-row ${arm}"><div class="lbl">${lab}</div>
    <div class="bar-track"><div class="bar-fill ${c}" data-w="${Math.min(100, Math.max(1.5, (v / m) * 100))}"></div></div>
    <div class="bar-val">${shown ?? fmt(v)}</div></div>`;
  const tallyRow = (lab, v, total, shown, arm) => `<div class="tally-row ${arm}"><div class="lbl">${lab}</div>
    ${tally(v, total)}<div class="tally-val ${v < total ? "lost" : ""}">${shown ?? `${v}/${total}`}</div></div>`;
  const group = (g) => {
    const m = groupMax(g, max);
    const inner = isTally(g)
      ? tallyRow(labels[0], g.plain, m, g.ps, "plain") + tallyRow(labels[1], g.brain, m, g.bs, "brain")
      : barRow(labels[0], g.plain, m, "p", g.ps, "plain") + barRow(labels[1], g.brain, m, "b", g.bs, "brain");
    return `<div class="pair"><div class="name"><span>${g.name}</span>${g.v ? verdict(g.v) : ""}</div>${inner}
      ${g.note ? `<div class="small">${g.note}</div>` : ""}</div>`;
  };
  return `<div class="chart rv">${title ? `<h4>${title}</h4>` : ""}${sub ? `<div class="sub">${sub}</div>` : ""}
  <div class="legend"><span><i class="p"></i>${labels[0]}</span><span><i class="b"></i>${labels[1]}</span><span style="color:var(--pen)">▢ dashed red = lost or missing</span></div>
  ${groups.map(group).join("")}</div>`;
};

export const table = (head, rows, { num = [] } = {}) => `
<div class="tbl-wrap rv"><table><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead>
<tbody>${rows.map((r) => `<tr>${r.map((c, i) => `<td class="${num.includes(i) ? "num" : ""}">${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;

export const note = (html, cls = "") => `<div class="note ${cls} rv">${html}</div>`;

export const stat = (value, label, count) =>
  `<div class="card stat rv"><b ${count != null ? `data-count="${count}"` : ""}>${value}</b><span>${label}</span></div>`;

// A count out of a total, drawn as squares you can count.
export const frac = (n, total, label) => `
<div class="frac rv"><b>${n}<span style="color:var(--ink3);font-size:.5em"> / ${total}</span></b>${tally(n, total, { lostMark: false })}<div class="muted">${label}</div></div>`;

// A till receipt. lines: [label, amount]; scrawl: the grader's note on it.
export const receipt = (title, sub, lines, total, { plain = false, scrawl = "" } = {}) => `
<div class="receipt ${plain ? "plain" : ""} rv"><h5>${title}</h5><div class="rc-sub">${sub}</div>
${lines.map(([l, a]) => `<div class="ln"><span>${l}</span><span>${a}</span></div>`).join("")}
<div class="tot"><span>TOTAL</span><span>${total}</span></div>${scrawl ? `<span class="scrawl">${scrawl}</span>` : ""}</div>`;

export const next = (prev, nxt) => `
<div class="wrap"><div class="next">
${prev ? `<a href="#/${prev[0]}"><small>← Previous course</small><b>${prev[1]}</b></a>` : ""}
${nxt ? `<a class="r" href="#/${nxt[0]}"><small>Next course →</small><b>${nxt[1]}</b></a>` : ""}
</div></div>`;

// kept for pages that still call it: a fraction instead of a ring
export const donut = (pct, label, big) => {
  const m = String(label).match(/of the (\d+)/);
  const total = m ? +m[1] : 100;
  return frac(+big, total, label);
};
