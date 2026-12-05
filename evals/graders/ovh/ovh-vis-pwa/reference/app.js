(function () {
  const $ = (id) => document.getElementById(id);
  const KEY = 'habits-v1';
  let habits = [];
  try { habits = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { habits = []; }
  const save = () => localStorage.setItem(KEY, JSON.stringify(habits));
  function render() {
    const ul = $('habits'); ul.innerHTML = '';
    habits.forEach((h, i) => {
      const li = document.createElement('li'); if (h.done) li.className = 'done';
      const s = document.createElement('span'); s.textContent = h.name;
      const b = document.createElement('button'); b.className = 'done-toggle'; b.type = 'button'; b.textContent = h.done ? 'Undo' : 'Done';
      b.addEventListener('click', () => { habits[i].done = !habits[i].done; save(); render(); });
      li.append(s, b); ul.append(li);
    });
    $('empty').hidden = habits.length > 0;
  }
  function add() {
    const name = $('habit-name').value.trim();
    if (!name) { $('msg').textContent = 'Type a name first.'; return; }
    if (habits.some((h) => h.name.toLowerCase() === name.toLowerCase())) { $('msg').textContent = 'That habit already exists.'; return; }
    habits.push({ name, done: false }); save(); $('msg').textContent = ''; $('habit-name').value = ''; render();
  }
  $('add').addEventListener('click', add);
  $('tab-today').addEventListener('click', () => { $('today').hidden = false; $('about').hidden = true; });
  $('tab-about').addEventListener('click', () => { $('today').hidden = true; $('about').hidden = false; });
  render();
})();
