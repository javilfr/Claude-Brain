// Pure date and streak logic. Dates are local calendar days as "YYYY-MM-DD".
(function (root) {
  function pad(n) { return String(n).padStart(2, '0'); }
  function toKey(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  // Arithmetic on keys through UTC so daylight-saving changes never skip or repeat a day.
  function keyToUTC(k) { var p = k.split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function addDays(k, n) {
    var d = new Date(keyToUTC(k) + n * 86400000);
    return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate());
  }
  function uniqSorted(days) {
    var seen = {}, out = [];
    (days || []).forEach(function (k) { if (/^\d{4}-\d{2}-\d{2}$/.test(k) && !seen[k]) { seen[k] = 1; out.push(k); } });
    return out.sort();
  }
  // Current streak: consecutive done days ending today. If today is not marked yet,
  // a streak ending yesterday is still alive (the day is not over).
  function currentStreak(days, today) {
    var set = {}; uniqSorted(days).forEach(function (k) { set[k] = 1; });
    var k = set[today] ? today : addDays(today, -1);
    var n = 0;
    while (set[k]) { n++; k = addDays(k, -1); }
    return n;
  }
  // Best streak: longest run of consecutive days ever (future days ignored).
  function bestStreak(days, today) {
    var list = uniqSorted(days).filter(function (k) { return !today || k <= today; });
    var best = 0, run = 0, prev = null;
    list.forEach(function (k) {
      run = (prev && addDays(prev, 1) === k) ? run + 1 : 1;
      if (run > best) best = run;
      prev = k;
    });
    return best;
  }
  var api = { toKey: toKey, addDays: addDays, currentStreak: currentStreak, bestStreak: bestStreak, uniqSorted: uniqSorted };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Streaks = api;
})(this);
