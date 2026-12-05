// Pure habit logic. Dates are local calendar days as "YYYY-MM-DD" strings,
// so daylight-saving changes and time zones never shift a day.
(function (root) {
  function pad(n) { return String(n).padStart(2, '0'); }
  function dayKey(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function toUTC(key) { var p = key.split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function addDays(key, n) {
    var d = new Date(toUTC(key) + n * 86400000);
    return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate());
  }
  function uniqSorted(days) {
    return Array.from(new Set(days.filter(function (k) { return /^\d{4}-\d{2}-\d{2}$/.test(k); }))).sort();
  }
  // Current streak: consecutive done days ending today. If today is not done yet,
  // the streak is still alive and counts back from yesterday.
  function currentStreak(days, today) {
    var set = new Set(days);
    var d = set.has(today) ? today : addDays(today, -1);
    var n = 0;
    while (set.has(d)) { n++; d = addDays(d, -1); }
    return n;
  }
  function bestStreak(days, today) {
    var s = uniqSorted(days).filter(function (k) { return !today || k <= today; });
    var best = 0, run = 0, prev = null;
    s.forEach(function (k) {
      run = prev && addDays(prev, 1) === k ? run + 1 : 1;
      if (run > best) best = run;
      prev = k;
    });
    return best;
  }
  function toggle(days, key) {
    var s = new Set(days);
    if (s.has(key)) s.delete(key); else s.add(key);
    return uniqSorted(Array.from(s));
  }
  function cleanName(name) { return String(name || '').replace(/\s+/g, ' ').trim().slice(0, 60); }
  // Validate imported/stored data; returns a safe state or null.
  function normalize(data) {
    if (!data || !Array.isArray(data.habits)) return null;
    var seen = new Set();
    var habits = data.habits.filter(function (h) {
      return h && typeof h.name === 'string' && cleanName(h.name);
    }).map(function (h, i) {
      var id = typeof h.id === 'string' && h.id && !seen.has(h.id) ? h.id : 'h' + Date.now().toString(36) + i;
      seen.add(id);
      return { id: id, name: cleanName(h.name), created: typeof h.created === 'string' ? h.created : '', done: uniqSorted(Array.isArray(h.done) ? h.done : []) };
    });
    return { version: 1, habits: habits };
  }
  var api = { dayKey: dayKey, addDays: addDays, currentStreak: currentStreak, bestStreak: bestStreak, toggle: toggle, cleanName: cleanName, normalize: normalize };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.HabitLogic = api;
})(this);
