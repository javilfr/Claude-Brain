// The few HTML builders the pages share. Each returns a string.
export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

export const head = (title, lead) => `<header class="wrap head"><h1>${title}</h1><p class="lead">${lead}</p></header>`;

// A section: the heading at the side on a wide screen, above on a phone.
export const sec = (id, title, body) => `<section id="${id}" class="wrap sec"><h2>${title}</h2><div class="body">${body}</div></section>`;

export const rows = (items) => `<dl class="rows">${items.map(([t, d]) => `<div><dt>${t}</dt><dd>${d}</dd></div>`).join("")}</dl>`;

export const table = (cols, data, { num = [], caption = "" } = {}) => `<table>${caption ? `<caption>${caption}</caption>` : ""}
<thead><tr>${cols.map((h, i) => `<th scope="col"${num.includes(i) ? ' class="num"' : ""}>${h}</th>`).join("")}</tr></thead>
<tbody>${data.map((r) => `<tr>${r.map((c, i) => (i ? `<td${num.includes(i) ? ' class="num"' : ""}>${c}</td>` : `<th scope="row">${c}</th>`)).join("")}</tr>`).join("")}</tbody></table>`;

// One square for each unit, so that a count can be counted.
export const squares = (n, of) => `<span class="sq" aria-hidden="true">${Array.from({ length: of }, (_, i) => `<i${i < n ? ' class="on"' : ""}></i>`).join("")}</span>`;

export const counts = (items) => `<div class="counts">${items.map(([name, n, of, cls = ""]) => `<div class="${cls}"><span class="name">${name}</span>${squares(n, of)}<b>${n} of ${of}</b></div>`).join("")}</div>`;

export const more = (links) => `<nav class="wrap more" aria-label="Read on">${links.map(([href, t, d]) => `<a href="#/${href}"><b>${t}</b><span>${d}</span></a>`).join("")}</nav>`;
