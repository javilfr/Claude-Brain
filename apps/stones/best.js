// The best throws, on this phone. Eight of them: more skips first, then further. Where a page may keep nothing they last as long as it is open.
const KEY = 'stones.best';
export const MOST = 8;
export const better = (a, b) => b.n - a.n || b.m - a.m;
const good = (t) => t && Number.isFinite(t.n) && t.n > 0 && Number.isFinite(t.m) && Array.isArray(t.at) && t.at.length === t.n && t.at.every(Number.isFinite) && /^stone-[123]$/.test(t.stone);
let here = null;
const mine = () => { try { return globalThis.localStorage || null; } catch { return null; } };

export function read(store = mine()) {
  try { const all = JSON.parse(store.getItem(KEY)); return Array.isArray(all) ? all.filter(good).sort(better).slice(0, MOST) : []; } catch { return here || []; }
}
// -> the place it got, 0 for the best of all, or -1 when it was not good enough
export function keep(throw_, stone, when = Date.now(), store = mine()) {
  if (!throw_.skips.length) return -1;
  const one = { n: throw_.skips.length, m: Math.round(throw_.metres * 10) / 10, at: throw_.skips.map((k) => Math.round(k.s * 10) / 10), stone, when };
  const all = [...read(store), one].sort(better), i = all.indexOf(one);
  if (i >= MOST) return -1;
  here = all.slice(0, MOST);
  try { store.setItem(KEY, JSON.stringify(here)); } catch { /* it stays in here */ }
  return i;
}
