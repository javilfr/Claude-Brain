import { load, save, find, oldest } from './store.js';
const $ = (s) => document.querySelector(s);
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
let pens = load(), fill = '';

function card(p, i) {
  const c = el('article', '', 'card');
  c.append(el('span', `${String(i + 1).padStart(2, '0')} · ${p.fill.toUpperCase()}`, 'eyebrow'), el('h3', `${p.maker} ${p.model}`), el('p', `${p.year} · ${p.nib}`, 'meta'));
  const b = el('button', p.inked ? '🖋️ Open' : 'Open');
  b.onclick = () => open(p.id);
  c.append(b);
  return c;
}
function open(id) {
  const p = pens.find((x) => x.id === id), s = $('#pen');
  s.replaceChildren(); s.className = 'card'; s.hidden = false; $('#list').hidden = true;
  const facts = el('dl');
  for (const [k, v] of [['Year', p.year], ['Nib', p.nib], ['Fills by', p.fill], ['Length', p.length ? `${p.length} mm` : 'not measured'], ['From', p.from || 'not written down'], ['Ink', p.inked ? p.ink || 'not written down' : 'dry']]) facts.append(el('dt', k), el('dd', String(v)));
  const ink = el('button', p.inked ? 'Clean it' : 'Ink it');
  ink.onclick = () => {
    const name = p.inked ? '' : prompt('Which ink?') ?? '';
    if (!p.inked && !name) return;
    pens = pens.map((x) => (x.id === id ? { ...x, inked: !p.inked, ink: name } : x)); save(pens); open(id); head();
  };
  const back = el('button', '← Back'); back.onclick = () => { s.hidden = true; $('#list').hidden = false; render(); };
  s.append(el('span', 'THE PEN', 'eyebrow'), el('h2', `${p.maker} ${p.model}`), facts, el('p', p.note), ink, document.createTextNode(' '), back);
}
function head() {
  $('#count').textContent = pens.length; $('#inked').textContent = pens.filter((p) => p.inked).length; $('#oldest').textContent = oldest(pens);
}
function render() {
  head();
  const rows = find(pens, $('#search').value, fill);
  $('#list').replaceChildren(...(rows.length ? rows.map(card) : [el('p', 'No pen matches.', 'meta')]));
  $('#fills').replaceChildren(...['', ...new Set(pens.map((p) => p.fill))].map((f) => {
    const b = el('button', f || 'all'); b.setAttribute('aria-pressed', String(f === fill)); b.onclick = () => { fill = f; render(); }; return b;
  }));
}
$('#search').oninput = render;
$('#add').onsubmit = (e) => {
  e.preventDefault();
  const f = Object.fromEntries(new FormData(e.target));
  pens = [...pens, { id: `own-${Date.now()}`, ...f, year: Number(f.year), length: 0, barrel: '', trim: '', ink: '', inked: false, from: '', note: '' }];
  save(pens); e.target.reset(); render();
};
render();
