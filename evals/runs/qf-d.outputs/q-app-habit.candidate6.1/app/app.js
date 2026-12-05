(function () {
  'use strict';
  var L = window.HabitLogic;
  var KEY = 'habitos.v1';
  var DAYS = ['D', 'L', 'M', 'X', 'J', 'V', 'S'];
  var $ = function (id) { return document.getElementById(id); };
  var state = load();
  var today = L.dayKey(new Date());

  function load() {
    try { return L.normalize(JSON.parse(localStorage.getItem(KEY))) || { version: 1, habits: [] }; }
    catch (e) { return { version: 1, habits: [] }; }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); return true; }
    catch (e) { msg('No se pudo guardar: el almacenamiento del teléfono está lleno o bloqueado.'); return false; }
  }
  function msg(t) { $('form-msg').textContent = t || ''; }
  function plural(n) { return n + (n === 1 ? ' día' : ' días'); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

  function render() {
    var d = new Date();
    $('today').textContent = d.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' });
    var list = $('list');
    list.textContent = '';
    $('empty').hidden = state.habits.length > 0;
    var doneToday = 0;
    state.habits.forEach(function (h) {
      var isDone = h.done.indexOf(today) >= 0;
      if (isDone) doneToday++;
      var li = el('li', 'habit'); li.dataset.id = h.id;
      var top = el('div', 'top');
      var info = el('div', 'info');
      info.appendChild(el('div', 'name', h.name));
      var st = el('div', 'streaks');
      var cur = el('span'); cur.append('Racha: '); var cb = el('b', 'cur', plural(L.currentStreak(h.done, today))); cur.appendChild(cb);
      var best = el('span'); best.append('Mejor: '); var bb = el('b', 'best', plural(L.bestStreak(h.done, today))); best.appendChild(bb);
      st.append(cur, best); info.appendChild(st);
      var check = el('button', 'check', isDone ? '✓' : '');
      check.type = 'button'; check.dataset.day = today;
      check.setAttribute('aria-pressed', String(isDone));
      check.setAttribute('aria-label', (isDone ? 'Desmarcar hoy: ' : 'Marcar hoy: ') + h.name);
      top.append(info, check); li.appendChild(top);
      var week = el('div', 'week');
      for (var i = 6; i >= 0; i--) {
        var k = L.addDays(today, -i);
        var p = k.split('-'); var wd = new Date(+p[0], +p[1] - 1, +p[2]).getDay();
        var on = h.done.indexOf(k) >= 0;
        var b = el('button', 'day' + (i === 0 ? ' is-today' : ''));
        b.type = 'button'; b.dataset.day = k;
        b.setAttribute('aria-pressed', String(on));
        b.setAttribute('aria-label', h.name + ', ' + k + (on ? ', hecho' : ', no hecho'));
        b.append(DAYS[wd]); b.appendChild(el('span', null, on ? '✓' : +p[2]));
        week.appendChild(b);
      }
      li.appendChild(week);
      var actions = el('div', 'actions');
      var ren = el('button', 'link rename', 'Renombrar'); ren.type = 'button';
      var del = el('button', 'link danger delete', 'Borrar'); del.type = 'button';
      actions.append(ren, del); li.appendChild(actions);
      list.appendChild(li);
    });
    $('summary').textContent = state.habits.length ? 'Hoy: ' + doneToday + ' de ' + state.habits.length + ' hechos' : '';
  }

  function find(id) { return state.habits.filter(function (h) { return h.id === id; })[0]; }
  function nameTaken(name, exceptId) {
    var n = name.toLocaleLowerCase('es');
    return state.habits.some(function (h) { return h.id !== exceptId && h.name.toLocaleLowerCase('es') === n; });
  }

  $('add-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var name = L.cleanName($('new-name').value);
    if (!name) { msg('Escribe un nombre para el hábito.'); return; }
    if (nameTaken(name)) { msg('Ya tienes un hábito con ese nombre.'); return; }
    state.habits.push({ id: 'h' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), name: name, created: today, done: [] });
    if (save()) { msg(''); $('new-name').value = ''; }
    render();
  });

  $('list').addEventListener('click', function (e) {
    var btn = e.target.closest('button'); if (!btn) return;
    var h = find(btn.closest('.habit').dataset.id); if (!h) return;
    if (btn.dataset.day) {
      h.done = L.toggle(h.done, btn.dataset.day);
      if (navigator.vibrate) try { navigator.vibrate(10); } catch (_) {}
    } else if (btn.classList.contains('delete')) {
      if (!confirm('¿Borrar «' + h.name + '» y todo su historial?')) return;
      state.habits = state.habits.filter(function (x) { return x !== h; });
    } else if (btn.classList.contains('rename')) {
      var n = L.cleanName(prompt('Nuevo nombre:', h.name));
      if (!n || n === h.name) return;
      if (nameTaken(n, h.id)) { alert('Ya tienes un hábito con ese nombre.'); return; }
      h.name = n;
    }
    save(); render();
  });

  $('export-btn').addEventListener('click', function () {
    var blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'habitos-' + today + '.json';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });
  $('import-file').addEventListener('change', function (e) {
    var f = e.target.files[0]; if (!f) return;
    f.text().then(function (txt) {
      var data = null; try { data = L.normalize(JSON.parse(txt)); } catch (_) {}
      if (!data) { alert('Ese archivo no es una copia válida de Hábitos.'); return; }
      if (!confirm('Esto sustituye tus datos actuales por la copia (' + data.habits.length + ' hábitos). ¿Seguir?')) return;
      state = data; save(); render();
    }).finally(function () { e.target.value = ''; });
  });

  // Day rollover: if the app stays open past midnight or comes back the next day.
  function refreshDay() { var t = L.dayKey(new Date()); if (t !== today) { today = t; render(); } }
  document.addEventListener('visibilitychange', function () { if (!document.hidden) { state = load(); today = L.dayKey(new Date()); render(); } });
  setInterval(refreshDay, 60000);
  // Other tabs editing the same data.
  window.addEventListener('storage', function (e) { if (e.key === KEY) { state = load(); render(); } });

  render();

  if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    navigator.serviceWorker.register('sw.js').then(function () {
      $('offline-note').textContent = 'Lista para usar sin conexión.';
    }).catch(function () {});
  }
})();
