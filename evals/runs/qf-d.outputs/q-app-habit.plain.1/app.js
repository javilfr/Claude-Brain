(function () {
  'use strict';

  const { toKey, fromKey, addDays, currentStreak, bestStreak } = window.Streaks;

  const STORAGE_KEY = 'habitos:v1';
  const DAY_NAMES = ['D', 'L', 'M', 'X', 'J', 'V', 'S'];

  // ---- Persistencia (localStorage, en el propio teléfono) ----
  // Formato: { habits: [{ id, name, createdAt, done: ["YYYY-MM-DD", ...] }] }
  function load() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return { habits: [] };
      const data = JSON.parse(raw);
      if (!data || !Array.isArray(data.habits)) return { habits: [] };
      return data;
    } catch (e) {
      console.error('No se pudieron leer los datos', e);
      return { habits: [] };
    }
  }

  function save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {
      alert('No se pudieron guardar los datos en el dispositivo.');
    }
  }

  const state = load();

  // Pide al navegador que no borre el almacenamiento automáticamente.
  if (navigator.storage && navigator.storage.persist) {
    navigator.storage.persist().catch(() => {});
  }

  function newId() {
    return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  }

  function toggleDay(habit, key) {
    const set = new Set(habit.done);
    if (set.has(key)) set.delete(key);
    else set.add(key);
    habit.done = [...set].sort();
    save();
    render();
  }

  // ---- Interfaz ----
  const listEl = document.getElementById('habit-list');
  const emptyEl = document.getElementById('empty');
  const progressEl = document.getElementById('progress');
  const todayLabelEl = document.getElementById('today-label');
  const dialog = document.getElementById('habit-dialog');
  const form = document.getElementById('habit-form');
  const nameInput = document.getElementById('habit-name');
  const dialogTitle = document.getElementById('dialog-title');
  const deleteBtn = document.getElementById('delete-btn');
  let editingId = null;
  let renderedDay = null;

  function el(tag, props, children) {
    const node = document.createElement(tag);
    if (props) {
      for (const [k, v] of Object.entries(props)) {
        if (k === 'class') node.className = v;
        else if (k === 'text') node.textContent = v;
        else if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, v);
      }
    }
    (children || []).forEach((c) => node.append(c));
    return node;
  }

  function plural(n) {
    return n === 1 ? '1 día' : `${n} días`;
  }

  function render() {
    const today = toKey(new Date());
    renderedDay = today;

    todayLabelEl.textContent = new Date().toLocaleDateString('es-ES', {
      weekday: 'long', day: 'numeric', month: 'long',
    });

    listEl.replaceChildren();
    emptyEl.hidden = state.habits.length > 0;

    let doneToday = 0;
    for (const habit of state.habits) {
      const done = new Set(habit.done);
      const isDone = done.has(today);
      if (isDone) doneToday++;

      const cur = currentStreak(done, today);
      const best = bestStreak(done);

      const check = el('button', {
        class: 'check',
        'aria-pressed': String(isDone),
        'aria-label': `${isDone ? 'Desmarcar' : 'Marcar'} "${habit.name}" como hecho hoy`,
        text: '✓',
        onclick: () => toggleDay(habit, today),
      });

      const info = el('div', { class: 'habit-info' }, [
        el('p', { class: 'habit-name', text: habit.name }),
        el('div', { class: 'stats' }, [
          el('span', {}, ['🔥 Racha: ', el('strong', { text: plural(cur) })]),
          el('span', {}, ['🏆 Mejor: ', el('strong', { text: plural(best) })]),
        ]),
      ]);

      const edit = el('button', {
        class: 'edit',
        'aria-label': `Editar "${habit.name}"`,
        text: '⋯',
        onclick: () => openDialog(habit),
      });

      // Últimos 7 días, para poder marcar días pasados que se olvidaron.
      const week = el('div', { class: 'week' });
      for (let i = 6; i >= 0; i--) {
        const key = addDays(today, -i);
        const date = fromKey(key);
        const on = done.has(key);
        week.append(el('button', {
          class: 'day' + (i === 0 ? ' today' : ''),
          'aria-pressed': String(on),
          'aria-label': `${date.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' })}: ${on ? 'hecho' : 'sin hacer'}`,
          onclick: () => toggleDay(habit, key),
        }, [
          el('span', { text: DAY_NAMES[date.getDay()] }),
          el('span', { class: 'num', text: String(date.getDate()) }),
        ]));
      }

      listEl.append(el('li', { class: 'habit' }, [
        el('div', { class: 'habit-main' }, [check, info, edit]),
        week,
      ]));
    }

    progressEl.textContent = state.habits.length
      ? `${doneToday}/${state.habits.length} hoy`
      : '';
  }

  function openDialog(habit) {
    editingId = habit ? habit.id : null;
    dialogTitle.textContent = habit ? 'Editar hábito' : 'Nuevo hábito';
    nameInput.value = habit ? habit.name : '';
    deleteBtn.hidden = !habit;
    dialog.showModal();
    nameInput.focus();
  }

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const name = nameInput.value.trim();
    if (!name) return;
    if (editingId) {
      const habit = state.habits.find((h) => h.id === editingId);
      if (habit) habit.name = name;
    } else {
      state.habits.push({ id: newId(), name, createdAt: toKey(new Date()), done: [] });
    }
    save();
    dialog.close();
    render();
  });

  deleteBtn.addEventListener('click', () => {
    const habit = state.habits.find((h) => h.id === editingId);
    if (!habit) return;
    if (!confirm(`¿Eliminar "${habit.name}" y todo su historial?`)) return;
    state.habits = state.habits.filter((h) => h.id !== editingId);
    save();
    dialog.close();
    render();
  });

  document.getElementById('cancel-btn').addEventListener('click', () => dialog.close());
  document.getElementById('add-btn').addEventListener('click', () => openDialog(null));

  // Si la app queda abierta y cambia el día (o vuelve de segundo plano), refrescar.
  function refreshIfNewDay() {
    if (toKey(new Date()) !== renderedDay) render();
  }
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) refreshIfNewDay();
  });
  setInterval(refreshIfNewDay, 60 * 1000);

  // Sincroniza si se edita en otra pestaña.
  window.addEventListener('storage', (e) => {
    if (e.key === STORAGE_KEY) {
      Object.assign(state, load());
      render();
    }
  });

  render();

  // ---- Modo sin conexión ----
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('sw.js').catch((e) => console.warn('SW no registrado', e));
    });
  }
})();
