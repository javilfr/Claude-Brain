// Pure habit logic: dates are local calendar days ("YYYY-MM-DD"), never UTC.
(function (root) {
  "use strict";

  function dayKey(d) {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return `${y}-${m}-${day}`;
  }

  function addDays(key, n) {
    const [y, m, d] = key.split("-").map(Number);
    return dayKey(new Date(y, m - 1, d + n)); // local noon-free arithmetic survives DST
  }

  // Current streak: consecutive days ending today, or ending yesterday while
  // today is still open (a streak is not lost until the day is over).
  function currentStreak(done, today) {
    const set = new Set(done);
    let day = set.has(today) ? today : addDays(today, -1);
    let n = 0;
    while (set.has(day)) {
      n += 1;
      day = addDays(day, -1);
    }
    return n;
  }

  function bestStreak(done) {
    const days = [...new Set(done)].sort();
    let best = 0;
    let run = 0;
    let prev = null;
    for (const d of days) {
      run = prev && addDays(prev, 1) === d ? run + 1 : 1;
      best = Math.max(best, run);
      prev = d;
    }
    return best;
  }

  function toggle(done, day) {
    return done.includes(day) ? done.filter((d) => d !== day) : [...done, day].sort();
  }

  function cleanName(raw) {
    return String(raw || "").replace(/\s+/g, " ").trim().slice(0, 60);
  }

  root.Habits = { dayKey, addDays, currentStreak, bestStreak, toggle, cleanName };
})(typeof window !== "undefined" ? window : globalThis);
