(function () {
  "use strict";
  const H = window.Habits;
  const KEY = "habitos.v1";
  const $ = (id) => document.getElementById(id);
  let habits = load();
  let lastRemoved = null;
  let toastTimer = 0;

  function load() {
    try {
      const data = JSON.parse(localStorage.getItem(KEY) || "[]");
      return Array.isArray(data) ? data.filter((h) => h && h.id && h.name) : [];
    } catch (e) {
      return [];
    }
  }

  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify(habits));
    } catch (e) {
      showError("No se pudo guardar en el teléfono (¿modo privado o sin espacio?).");
    }
  }

  function showError(text) {
    $("error").textContent = text;
    $("error").hidden = !text;
  }

  function today() {
    return H.dayKey(new Date());
  }

  function lastWeek(done, t) {
    const set = new Set(done);
    const out = [];
    for (let i = 6; i >= 0; i -= 1) {
      const d = H.addDays(t, -i);
      out.push({ d, on: set.has(d) });
    }
    return out;
  }

  function plural(n) {
    return n === 1 ? "día" : "días";
  }

  function render() {
    const t = today();
    $("today").textContent = new Date().toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" });
    const list = $("list");
    list.textContent = "";
    $("empty").hidden = habits.length > 0;
    for (const h of habits) {
      const doneToday = h.done.includes(t);
      const cur = H.currentStreak(h.done, t);
      const best = H.bestStreak(h.done);
      const li = document.createElement("li");
      li.className = "habit" + (doneToday ? " is-done" : "");

      const check = document.createElement("button");
      check.type = "button";
      check.className = "check";
      check.setAttribute("aria-pressed", String(doneToday));
      check.setAttribute("aria-label", `${doneToday ? "Desmarcar" : "Marcar"} ${h.name} como hecho hoy`);
      check.textContent = doneToday ? "✓" : "";
      check.addEventListener("click", () => {
        h.done = H.toggle(h.done, today());
        save();
        render();
      });

      const body = document.createElement("div");
      body.className = "body";
      const name = document.createElement("span");
      name.className = "name";
      name.textContent = h.name;
      const stats = document.createElement("span");
      stats.className = "stats";
      stats.textContent = `Racha ${cur} ${plural(cur)} · Mejor ${best}`;
      const week = document.createElement("span");
      week.className = "week";
      week.setAttribute("aria-hidden", "true");
      for (const w of lastWeek(h.done, t)) {
        const dot = document.createElement("i");
        if (w.on) dot.className = "on";
        week.appendChild(dot);
      }
      body.append(name, stats, week);

      const del = document.createElement("button");
      del.type = "button";
      del.className = "del";
      del.setAttribute("aria-label", `Borrar ${h.name}`);
      del.textContent = "×";
      del.addEventListener("click", () => remove(h.id));

      li.append(check, body, del);
      list.appendChild(li);
    }
  }

  function add(raw) {
    const name = H.cleanName(raw);
    if (!name) {
      showError("Escribe un nombre para el hábito.");
      return false;
    }
    if (habits.some((h) => h.name.toLowerCase() === name.toLowerCase())) {
      showError("Ya tienes un hábito con ese nombre.");
      return false;
    }
    showError("");
    habits.push({ id: String(Date.now()) + Math.random().toString(36).slice(2, 6), name, done: [], created: today() });
    save();
    render();
    return true;
  }

  function remove(id) {
    const i = habits.findIndex((h) => h.id === id);
    if (i < 0) return;
    lastRemoved = { habit: habits[i], index: i };
    habits.splice(i, 1);
    save();
    render();
    $("toast-text").textContent = `Borrado «${lastRemoved.habit.name}»`;
    $("toast").hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => ($("toast").hidden = true), 6000);
  }

  $("undo").addEventListener("click", () => {
    if (!lastRemoved) return;
    habits.splice(lastRemoved.index, 0, lastRemoved.habit);
    lastRemoved = null;
    save();
    render();
    $("toast").hidden = true;
  });

  $("add").addEventListener("submit", (e) => {
    e.preventDefault();
    if (add($("name").value)) $("name").value = "";
    $("name").focus();
  });

  // Another tab changed the data, or the phone woke up on a new day.
  window.addEventListener("storage", (e) => {
    if (e.key === KEY) {
      habits = load();
      render();
    }
  });
  let shownDay = today();
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && today() !== shownDay) {
      shownDay = today();
      render();
    }
  });
  setInterval(() => {
    if (today() !== shownDay) {
      shownDay = today();
      render();
    }
  }, 60000);

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
  render();
})();
