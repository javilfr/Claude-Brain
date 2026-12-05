// Utilidades de fechas y rachas. Las fechas se manejan como "YYYY-MM-DD" en hora local.
(function (root) {
  function toKey(date) {
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  }

  function fromKey(key) {
    const [y, m, d] = key.split('-').map(Number);
    return new Date(y, m - 1, d);
  }

  function addDays(key, n) {
    const date = fromKey(key);
    date.setDate(date.getDate() + n);
    return toKey(date);
  }

  // Racha actual: días consecutivos terminando hoy. Si hoy aún no está marcado,
  // la racha sigue viva contando desde ayer (el día no ha terminado).
  function currentStreak(doneSet, todayKey) {
    let day = doneSet.has(todayKey) ? todayKey : addDays(todayKey, -1);
    let count = 0;
    while (doneSet.has(day)) {
      count++;
      day = addDays(day, -1);
    }
    return count;
  }

  // Mejor racha: el tramo más largo de días consecutivos en todo el historial.
  function bestStreak(doneSet) {
    const days = [...doneSet].sort();
    let best = 0;
    let run = 0;
    let prev = null;
    for (const day of days) {
      run = prev !== null && addDays(prev, 1) === day ? run + 1 : 1;
      if (run > best) best = run;
      prev = day;
    }
    return best;
  }

  const api = { toKey, fromKey, addDays, currentStreak, bestStreak };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Streaks = api;
})(this);
