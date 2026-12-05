(function () {
  const KEY = 'chores-v1';
  const $ = (id) => document.getElementById(id);
  let S = { members: [], chores: [], turn: 0, counts: {}, history: [] };
  try { S = Object.assign(S, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) { /* fresh */ }
  const save = () => localStorage.setItem(KEY, JSON.stringify(S));
  const msg = (t) => { $('msg').textContent = t || ''; };
  const has = (list, n) => list.some((x) => (x.name || x).toLowerCase() === n.toLowerCase());
  function li(parent, html) { const e = document.createElement('li'); e.innerHTML = html; parent.appendChild(e); return e; }
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function render() {
    $('members').innerHTML = ''; $('chores').innerHTML = ''; $('history').innerHTML = '';
    S.members.forEach((m) => li($('members'), `<span>${esc(m)}</span> <span class="count">${S.counts[m] || 0}</span>`));
    S.chores.forEach((c, i) => {
      const e = li($('chores'), `<span>${esc(c.name)}</span> <span class="assignee">${esc(c.who)}</span> <button class="done-btn">Done</button>`);
      e.querySelector('.done-btn').onclick = () => done(i);
    });
    S.history.forEach((h) => li($('history'), `${esc(h.chore)} — ${esc(h.member)}`));
  }
  function done(i) {
    const c = S.chores[i], who = c.who;
    S.counts[who] = (S.counts[who] || 0) + 1;
    S.history.unshift({ chore: c.name, member: who });
    let best = S.members[0];
    for (const m of S.members) if ((S.counts[m] || 0) < (S.counts[best] || 0)) best = m;
    c.who = best; save(); render();
  }
  function add(inputId, list, make) {
    const n = $(inputId).value.trim();
    if (!n) return msg('Type a name first');
    if (has(list, n)) return msg(n + ' is already there');
    if (make(n) === false) return;
    $(inputId).value = ''; msg(''); save(); render();
  }
  $('add-member').onclick = () => add('member-name', S.members, (n) => { S.members.push(n); });
  $('add-chore').onclick = () => add('chore-name', S.chores, (n) => {
    if (!S.members.length) { msg('Add a person first'); return false; }
    S.chores.push({ name: n, who: S.members[S.turn % S.members.length] }); S.turn += 1;
  });
  $('clear-history').onclick = () => { S.history = []; save(); render(); };
  const views = { chores: 'chores-view', people: 'people-view', history: 'history-view' };
  function show(k) { for (const v in views) $(views[v]).hidden = v !== k; }
  for (const k in views) $('tab-' + k).onclick = () => show(k);
  show('chores'); render();
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js');
})();
