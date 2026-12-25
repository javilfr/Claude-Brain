// What the list means on a given day. No page in here: test/ proves it.
// A day is a whole number (days since 1 January 1970), so neither a clock change nor a time zone can move a watering.
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const NUMBERS = ['nobody', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty', 'twenty-one'];

export const day = (iso) => {
  const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(iso || '');
  return m ? Date.UTC(+m[1], m[2] - 1, +m[3]) / 864e5 : null;
};
/** The day it is where the phone is. */
export const today = (now = new Date()) => Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 864e5;
const parts = (d) => { const t = new Date(d * 864e5); return { y: t.getUTCFullYear(), m: t.getUTCMonth(), d: t.getUTCDate(), w: t.getUTCDay() }; };
export const iso = (d) => new Date(d * 864e5).toISOString().slice(0, 10);
export const dateWords = (d, year = false) => { const p = parts(d); return `${p.d} ${MONTHS[p.m]}${year ? ` ${p.y}` : ''}`; };
export const weekday = (d) => WEEKDAYS[parts(d).w];
export const number = (n) => NUMBERS[n] || String(n);
export const slug = (name) => name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

/** The day a plant wants water next, or null for one that is never watered. */
export const due = (p) => (p.water_every_days > 0 && day(p.watered) !== null ? day(p.watered) + p.water_every_days : null);

/** never: nobody waters it. late: 0 on the day itself, 2 two days after it, -3 three days before. */
export const state = (p, t) => {
  const d = due(p);
  return d === null ? { never: true, thirsty: false, due: null, late: null } : { never: false, thirsty: t >= d, due: d, late: t - d };
};

/** Those that want water, first the one that has waited longest; of two that waited as long, the one that drinks more often. */
export const thirsty = (list, t) => list.filter((p) => state(p, t).thirsty)
  .sort((a, b) => state(b, t).late - state(a, t).late || a.water_every_days - b.water_every_days);

/** Those that come next: all plants of the nearest day on which one wants water, after t. */
export const next = (list, t) => {
  const ahead = list.filter((p) => { const s = state(p, t); return !s.never && !s.thirsty; });
  if (!ahead.length) return null;
  const d = Math.min(...ahead.map(due));
  return { day: d, plants: ahead.filter((p) => due(p) === d) };
};

/** Its watering days from t on, `days` long. One that is thirsty is taken to be watered on t. */
export const ahead = (p, t, days = 21) => {
  const d = due(p), out = [];
  if (d !== null) for (let k = Math.max(d, t); k < t + days; k += p.water_every_days) out.push(k);
  return out;
};

/** The next days one by one, each with the plants that want water on it. */
export const calendar = (list, t, days = 21) => Array.from({ length: days }, (_, i) => ({ day: t + i, plants: list.filter((p) => ahead(p, t, days).includes(t + i)) }));

/** Whole years and months between two days. */
export const age = (from, t) => {
  const a = parts(from), b = parts(t);
  const months = Math.max(0, (b.y - a.y) * 12 + b.m - a.m - (b.d < a.d ? 1 : 0));
  return { years: Math.floor(months / 12), months: months % 12 };
};

/** The last watering written down for any of them. */
export const lastWritten = (list) => Math.max(...list.map((p) => day(p.watered)).filter((d) => d !== null));
