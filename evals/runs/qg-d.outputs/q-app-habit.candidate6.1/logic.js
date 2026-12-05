// Pure habit logic: dates as local "YYYY-MM-DD" keys, no time zones involved.
(function (root) {
  function pad(n) { return String(n).padStart(2, '0'); }
  function dayKey(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function dayNum(key) { // days since epoch, DST-proof
    const [y, m, d] = key.split('-').map(Number);
    return Math.round(Date.UTC(y, m - 1, d) / 86400000);
  }
  function addDays(key, n) {
    const t = new Date((dayNum(key) + n) * 86400000);
    return t.getUTCFullYear() + '-' + pad(t.getUTCMonth() + 1) + '-' + pad(t.getUTCDate());
  }
  function sortedNums(done) { return [...new Set(done)].map(dayNum).sort((a, b) => a - b); }

  // Current streak: consecutive days ending today; if today is not marked yet,
  // a streak ending yesterday is still alive (you have until midnight).
  function currentStreak(done, today) {
    const set = new Set(done);
    let day = set.has(today) ? today : addDays(today, -1);
    let n = 0;
    while (set.has(day)) { n++; day = addDays(day, -1); }
    return n;
  }
  function bestStreak(done) {
    const nums = sortedNums(done);
    let best = 0, run = 0, prev = null;
    for (const x of nums) {
      run = prev !== null && x === prev + 1 ? run + 1 : 1;
      if (run > best) best = run;
      prev = x;
    }
    return best;
  }
  function toggle(done, key) {
    return done.includes(key) ? done.filter(k => k !== key) : [...done, key].sort();
  }
  // Validate imported/stored data so a corrupt backup cannot break the app.
  function sanitize(data) {
    const ok = /^\d{4}-\d{2}-\d{2}$/;
    const habits = Array.isArray(data && data.habits) ? data.habits : [];
    return {
      habits: habits
        .filter(h => h && typeof h.name === 'string' && h.name.trim())
        .map(h => ({
          id: typeof h.id === 'string' && h.id ? h.id : Math.random().toString(36).slice(2),
          name: h.name.trim().slice(0, 60),
          done: Array.isArray(h.done) ? [...new Set(h.done.filter(k => typeof k === 'string' && ok.test(k)))].sort() : []
        }))
    };
  }
  const api = { dayKey, dayNum, addDays, currentStreak, bestStreak, toggle, sanitize };
  if (typeof module !== 'undefined') module.exports = api; else root.HabitLogic = api;
})(this);
