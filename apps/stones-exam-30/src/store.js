// The best throws. Each one is kept as the thumb gave it (stone, speed, angle, spin); its way is worked out again from that.
const KEY = 'stones.v1';
export const KEEP = 10;
const better = (a, b) => b.skips - a.skips || b.distance - a.distance || a.when - b.when;
const sound = (t) => t && typeof t === 'object' && ['skips', 'distance', 'when'].every((k) => Number.isFinite(t[k])) && t.launch && ['speed', 'angle', 'spin'].every((k) => Number.isFinite(t.launch[k])) && typeof t.stone === 'string';

export function openStore(box) {
  let mem = { best: [], thrown: 0, quiet: true };
  try {
    const raw = JSON.parse(box.getItem(KEY) || 'null');
    if (raw) mem = { best: (Array.isArray(raw.best) ? raw.best : []).filter(sound).sort(better).slice(0, KEEP), thrown: Number(raw.thrown) || 0, quiet: raw.quiet !== false };
  } catch { /* private mode or a damaged record: play on, keep in memory */ }
  const save = () => { try { box.setItem(KEY, JSON.stringify(mem)); return true; } catch { return false; } };
  return {
    get best() { return mem.best; },
    get thrown() { return mem.thrown; },
    get quiet() { return mem.quiet; },
    set quiet(v) { mem.quiet = v; save(); },
    get longest() { return mem.best.reduce((m, t) => Math.max(m, t.distance), 0); },
    /** Counts the throw and keeps it when it is among the best. Returns its place, 1 for the best, or 0. */
    add(t) {
      mem.thrown += 1;
      let place = 0;
      if (t.skips > 0) {
        const list = [...mem.best, t].sort(better).slice(0, KEEP);
        place = list.indexOf(t) + 1;
        mem.best = list;
      }
      save();
      return place;
    },
  };
}
