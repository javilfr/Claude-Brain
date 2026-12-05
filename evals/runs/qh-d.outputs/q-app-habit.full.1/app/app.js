(function () {
  var KEY = 'habitos.v1';
  var S = window.Streaks;
  var DAYS = ['D', 'L', 'M', 'X', 'J', 'V', 'S'];
  var state = load();

  function load() {
    try {
      var d = JSON.parse(localStorage.getItem(KEY));
      if (d && Array.isArray(d.habits)) return d;
    } catch (e) {}
    return { habits: [] };
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); }
    catch (e) { toast('No se pudo guardar: almacenamiento lleno o bloqueado'); }
  }
  function today() { return S.toKey(new Date()); }
  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
  function toast(msg) {
    var t = document.getElementById('toast');
    t.textContent = msg; t.classList.add('show');
    clearTimeout(toast.t); toast.t = setTimeout(function () { t.classList.remove('show'); }, 2200);
  }
  function toggle(h, day) {
    var i = h.done.indexOf(day);
    if (i >= 0) h.done.splice(i, 1); else h.done.push(day);
    h.done = S.uniqSorted(h.done);
    save(); render();
  }

  function render() {
    var t = today();
    var d = new Date();
    document.getElementById('today').textContent = d.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' });
    var list = document.getElementById('list');
    list.innerHTML = '';
    document.getElementById('empty').hidden = state.habits.length > 0;
    state.habits.forEach(function (h) {
      var li = document.createElement('li');
      li.className = 'habit';
      li.dataset.id = h.id;
      var doneToday = h.done.indexOf(t) >= 0;
      var cur = S.currentStreak(h.done, t), best = S.bestStreak(h.done, t);

      var top = document.createElement('div'); top.className = 'top';
      var chk = document.createElement('button');
      chk.className = 'check'; chk.type = 'button';
      chk.setAttribute('aria-pressed', String(doneToday));
      chk.setAttribute('aria-label', (doneToday ? 'Desmarcar hoy: ' : 'Marcar hoy: ') + h.name);
      chk.textContent = doneToday ? '✓' : '';
      chk.onclick = function () { toggle(h, t); };
      var name = document.createElement('span'); name.className = 'name'; name.textContent = h.name;
      var del = document.createElement('button');
      del.className = 'del'; del.type = 'button'; del.textContent = '✕';
      del.setAttribute('aria-label', 'Borrar ' + h.name);
      del.onclick = function () {
        if (confirm('¿Borrar "' + h.name + '" y todo su historial?')) {
          state.habits = state.habits.filter(function (x) { return x.id !== h.id; });
          save(); render();
        }
      };
      top.append(chk, name, del);

      var stats = document.createElement('div'); stats.className = 'stats';
      stats.innerHTML = '<span>🔥 Racha actual: <b class="cur"></b></span><span>🏆 Mejor: <b class="best"></b></span>';
      stats.querySelector('.cur').textContent = cur + (cur === 1 ? ' día' : ' días');
      stats.querySelector('.best').textContent = best + (best === 1 ? ' día' : ' días');

      // Last 7 days, so a forgotten day can be marked afterwards.
      var week = document.createElement('div'); week.className = 'week';
      for (var i = 6; i >= 0; i--) {
        (function (k) {
          var p = k.split('-');
          var dt = new Date(+p[0], +p[1] - 1, +p[2]);
          var b = document.createElement('button');
          var on = h.done.indexOf(k) >= 0;
          b.type = 'button';
          b.className = 'day' + (on ? ' on' : '') + (k === t ? ' today' : '');
          b.dataset.day = k;
          b.setAttribute('aria-pressed', String(on));
          b.setAttribute('aria-label', dt.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric' }));
          b.innerHTML = DAYS[dt.getDay()] + '<br>' + dt.getDate();
          b.onclick = function () { toggle(h, k); };
          week.appendChild(b);
        })(S.addDays(t, -i));
      }
      li.append(top, stats, week);
      list.appendChild(li);
    });
  }

  document.getElementById('add-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var input = document.getElementById('habit-name');
    var name = input.value.trim().replace(/\s+/g, ' ');
    if (!name) return;
    if (state.habits.some(function (h) { return h.name.toLowerCase() === name.toLowerCase(); })) {
      toast('Ese hábito ya existe'); return;
    }
    state.habits.push({ id: uid(), name: name, created: today(), done: [] });
    input.value = '';
    save(); render();
  });

  document.getElementById('export').onclick = function () {
    var blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'habitos-' + today() + '.json';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  };
  document.getElementById('import').onchange = function (e) {
    var f = e.target.files[0]; if (!f) return;
    f.text().then(function (txt) {
      var d = JSON.parse(txt);
      if (!d || !Array.isArray(d.habits)) throw new Error('bad');
      var habits = d.habits.filter(function (h) { return h && typeof h.name === 'string'; }).map(function (h) {
        return { id: String(h.id || uid()), name: h.name.slice(0, 60), created: h.created || today(), done: S.uniqSorted(h.done) };
      });
      if (!confirm('¿Reemplazar tus datos por los ' + habits.length + ' hábitos de la copia?')) return;
      state = { habits: habits }; save(); render(); toast('Copia importada');
    }).catch(function () { toast('El archivo no es una copia válida'); });
    e.target.value = '';
  };

  // Re-render when the day changes while the app stays open, or when coming back to it.
  var shown = today();
  function maybeRollover() { if (today() !== shown) { shown = today(); render(); } }
  document.addEventListener('visibilitychange', maybeRollover);
  setInterval(maybeRollover, 60000);

  // Ask the browser not to evict the data under storage pressure.
  if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
  render();
})();
