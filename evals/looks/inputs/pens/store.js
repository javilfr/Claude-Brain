import { PENS } from './pens.js';
const KEY = 'pens.1';
export const load = () => { const own = JSON.parse(localStorage.getItem(KEY) || 'null'); return own || PENS; };
export const save = (pens) => localStorage.setItem(KEY, JSON.stringify(pens));
export const find = (pens, words, fill) => {
  const w = words.trim().toLowerCase();
  return pens.filter((p) => (!fill || p.fill === fill) && (!w || `${p.maker} ${p.model} ${p.ink} ${p.from}`.toLowerCase().includes(w)));
};
export const oldest = (pens) => Math.min(...pens.map((p) => p.year));
