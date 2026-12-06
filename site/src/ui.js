// Small HTML builders shared by every page. Everything is a string; main.js wires the motion.

export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

export const pageHead = (eyebrow, title, lead, toc = []) => `
<div class="wrap ph">
  <span class="eyebrow">${eyebrow}</span>
  <h1>${title}</h1>
  <p class="lead">${lead}</p>
  ${toc.length ? `<div class="toc">${toc.map(([id, t]) => `<a href="#${id}" data-anchor>${t}</a>`).join("")}</div>` : ""}
</div>`;

export const sec = (id, eyebrow, title, body, intro = "") => `
<section id="${id}"><div class="wrap">
  <div class="rv"><span class="eyebrow">${eyebrow}</span><h2>${title}</h2>${intro ? `<p class="lead">${intro}</p>` : ""}</div>
  <div>${body}</div>
</div></section>`;

export const card = (k, title, body, cls = "") => `
<div class="card ${cls} rv">${k ? `<span class="k">${k}</span>` : ""}${title ? `<h3>${title}</h3>` : ""}${body}</div>`;

export const verdict = (v) => {
  const map = { win: "Brain ahead", tie: "Tie", loss: "Plain ahead", info: "Finding" };
  return `<span class="verdict ${v}">${map[v] || v}</span>`;
};

// rows: [label, value, cls] ; max = scale ; fmt = value formatter
export const bars = (title, sub, rows, { max, fmt = (v) => v } = {}) => {
  const m = max ?? Math.max(...rows.map((r) => r[1]));
  return `<div class="chart">${title ? `<h4>${title}</h4>` : ""}${sub ? `<div class="sub">${sub}</div>` : ""}
  ${rows
    .map(
      ([l, v, c = "b", shown]) => `<div class="bar-row"><div class="lbl">${l}</div>
      <div class="bar-track"><div class="bar-fill ${c}" data-w="${Math.max(1.5, (v / m) * 100)}"></div></div>
      <div class="bar-val">${shown ?? fmt(v)}</div></div>`
    )
    .join("")}</div>`;
};

// groups: [{name, plain, brain, note}] ; paired plain vs brain bars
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

export const pairs = (title, sub, groups, { max, fmt = (v) => v, labels = ["Plain", "Brain"] } = {}) => {
  const row = (lab, v, m, c, shown) => `<div class="bar-row"><div class="lbl">${lab}</div>
    <div class="bar-track"><div class="bar-fill ${c}" data-w="${Math.min(100, Math.max(1.5, (v / m) * 100))}"></div></div>
    <div class="bar-val">${shown ?? fmt(v)}</div></div>`;
  return `<div class="chart">${title ? `<h4>${title}</h4>` : ""}${sub ? `<div class="sub">${sub}</div>` : ""}
  <div class="legend"><span><i style="background:#94a3b8"></i>${labels[0]}</span><span><i style="background:linear-gradient(90deg,#8b5cf6,#22d3ee)"></i>${labels[1]}</span></div>
  ${groups
    .map(
      (g) => `<div class="pair"><div class="name"><span>${g.name}</span>${g.v ? verdict(g.v) : ""}</div>
      ${((m) => row(labels[0], g.plain, m, "p", g.ps) + row(labels[1], g.brain, m, "b", g.bs))(groupMax(g, max))}
      ${g.note ? `<div class="small">${g.note}</div>` : ""}</div>`
    )
    .join("")}</div>`;
};

export const table = (head, rows, { num = [] } = {}) => `
<div class="tbl-wrap rv"><table><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead>
<tbody>${rows.map((r) => `<tr>${r.map((c, i) => `<td class="${num.includes(i) ? "num" : ""}">${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;

export const note = (html, cls = "") => `<div class="note ${cls} rv">${html}</div>`;

export const stat = (value, label, count) =>
  `<div class="card stat rv"><b class="grad" ${count != null ? `data-count="${count}"` : ""}>${value}</b><span>${label}</span></div>`;

export const donut = (pct, label, big) => `
<div class="donut"><svg viewBox="0 0 140 140"><defs><linearGradient id="dg"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>
<circle class="bg" cx="70" cy="70" r="56"/><circle class="fg" cx="70" cy="70" r="56" stroke-dasharray="351.86" stroke-dashoffset="351.86" data-pct="${pct}"/></svg>
<div><b style="font-size:40px;font-weight:800;letter-spacing:-.03em" class="grad">${big}</b><div class="muted" style="max-width:220px">${label}</div></div></div>`;

export const next = (prev, nxt) => `
<div class="wrap"><div class="next">
${prev ? `<a href="#/${prev[0]}"><small>Previous</small><b>${prev[1]}</b></a>` : ""}
${nxt ? `<a class="r" href="#/${nxt[0]}"><small>Next</small><b>${nxt[1]}</b></a>` : ""}
</div></div>`;
