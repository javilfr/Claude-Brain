(function () {
  const L = window.HabitLogic;
  const KEY = 'habits-v1';
  const $ = s => document.querySelector(s);
  let state = load();

  function load() {
    try { return L.sanitize(JSON.parse(localStorage.getItem(KEY) || '{}')); }
    catch (e) { return { habits: [] }; }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); }
    catch (e) { alert('No se pudo guardar: el almacenamiento del teléfono está lleno o bloqueado.'); }
  }
  const today = () => L.dayKey(new Date());
  const WD = ['D', 'L', 'M', 'X', 'J', 'V', 'S'];

  function render() {
    const t = today();
    $('#today').textContent = new Date().toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' });
    const list = $('#list');
    list.textContent = '';
    $('#empty').hidden = state.habits.length > 0;
    for (const h of state.habits) {
      const li = $('#tpl').content.firstElementChild.cloneNode(true);
      li.dataset.id = h.id;
      li.querySelector('.hname').textContent = h.name;
      const days = li.querySelector('.days');
      for (let i = 6; i >= 0; i--) {
        const k = L.addDays(t, -i);
        const [y, m, d] = k.split('-').map(Number);
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'day' + (h.done.includes(k) ? ' on' : '') + (i === 0 ? ' today' : '');
        b.dataset.day = k;
        b.setAttribute('aria-pressed', h.done.includes(k));
        b.setAttribute('aria-label', (i === 0 ? 'Hoy' : k) + (h.done.includes(k) ? ', hecho' : ', sin hacer'));
        b.innerHTML = '<span>' + WD[new Date(y, m - 1, d).getDay()] + '</span><b>' + d + '</b>';
        days.appendChild(b);
      }
      li.querySelector('.cur').textContent = L.currentStreak(h.done, t) + ' ' + plural(L.currentStreak(h.done, t));
      li.querySelector('.best').textContent = L.bestStreak(h.done) + ' ' + plural(L.bestStreak(h.done));
      list.appendChild(li);
    }
  }
  const plural = n => (n === 1 ? 'día' : 'días');

  $('#add').addEventListener('submit', e => {
    e.preventDefault();
    const name = $('#name').value.trim();
    if (!name) return;
    state.habits.push({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), name: name.slice(0, 60), done: [] });
    $('#name').value = '';
    save(); render();
  });
  $('#list').addEventListener('click', e => {
    const li = e.target.closest('.habit'); if (!li) return;
    const h = state.habits.find(x => x.id === li.dataset.id); if (!h) return;
    const day = e.target.closest('.day');
    if (day) { h.done = L.toggle(h.done, day.dataset.day); save(); render(); return; }
    if (e.target.closest('.del') && confirm('¿Borrar "' + h.name + '" y todo su historial?')) {
      state.habits = state.habits.filter(x => x !== h); save(); render();
    }
  });
  $('#export').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'habitos-' + today() + '.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  $('#import').addEventListener('change', async e => {
    const f = e.target.files[0]; if (!f) return;
    try {
      const data = L.sanitize(JSON.parse(await f.text()));
      if (confirm('Esto reemplaza tus datos actuales por ' + data.habits.length + ' hábitos de la copia. ¿Seguir?')) {
        state = data; save(); render();
      }
    } catch (err) { alert('Ese archivo no es una copia válida.'); }
    e.target.value = '';
  });

  // Re-render when the day changes or the app comes back to the foreground.
  let shown = today();
  setInterval(() => { if (today() !== shown) { shown = today(); render(); } }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { shown = today(); render(); } });

  if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  render();
})();
