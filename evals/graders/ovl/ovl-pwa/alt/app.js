const $ = (s) => document.querySelector(s);
const db = (() => { try { return JSON.parse(localStorage.getItem('rota')) || null; } catch (e) { return null; } })() || { people: [], jobs: [], n: 0, done: {}, log: [] };
const persist = () => localStorage.setItem('rota', JSON.stringify(db));
const say = (t = '') => { $('#msg').innerText = t; };
const safe = (s) => String(s).replace(/</g, '&lt;');
function draw() {
  $('#members').innerHTML = db.people.map((p) => `<li><b>${safe(p)}</b><span class="count">${db.done[p] || 0}</span></li>`).join('');
  $('#chores').innerHTML = db.jobs.map((j, i) => `<li>${safe(j.title)} <span class="assignee">${safe(j.owner)}</span><button class="done-btn" data-i="${i}">ok</button></li>`).join('');
  $('#history').innerHTML = db.log.map((l) => `<li>${safe(l[0])} by ${safe(l[1])}</li>`).join('');
}
function addTo(inp, arr, fn) {
  const v = $(inp).value.trim();
  if (v === '') return say('empty');
  if (arr.some((x) => String(x.title || x).toLowerCase() === v.toLowerCase())) return say('exists already');
  if (fn(v) === 'no') return;
  $(inp).value = ''; say(); persist(); draw();
}
$('#add-member').addEventListener('click', () => addTo('#member-name', db.people, (v) => db.people.push(v)));
$('#add-chore').addEventListener('click', () => addTo('#chore-name', db.jobs, (v) => {
  if (db.people.length === 0) { say('need people first'); return 'no'; }
  db.jobs.push({ title: v, owner: db.people[db.n++ % db.people.length] });
}));
$('#chores').addEventListener('click', (e) => {
  const b = e.target.closest('.done-btn'); if (!b) return;
  const j = db.jobs[+b.dataset.i];
  db.done[j.owner] = (db.done[j.owner] || 0) + 1;
  db.log = [[j.title, j.owner], ...db.log];
  j.owner = db.people.reduce((best, p) => ((db.done[p] || 0) < (db.done[best] || 0) ? p : best), db.people[0]);
  persist(); draw();
});
$('#clear-history').addEventListener('click', () => { db.log = []; persist(); draw(); });
function go(name) { document.querySelectorAll('.view').forEach((v) => v.classList.toggle('on', v.id === name + '-view')); }
['chores', 'people', 'history'].forEach((n) => $('#tab-' + n).addEventListener('click', () => go(n)));
go('chores'); draw();
navigator.serviceWorker && navigator.serviceWorker.register('./sw.js');
