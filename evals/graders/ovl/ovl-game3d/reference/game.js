(function () {
  const cv = document.getElementById('view'), cx = cv.getContext('2d');
  const BEST = 'game3d-best';
  const keys = { l: false, r: false, u: false, d: false };
  const S = { ship: { x: 0, y: 0, z: 0 }, rings: [], rocks: [], score: 0, lives: 3, level: 1, best: 0, paused: false, over: false };
  try { S.best = parseInt(localStorage.getItem(BEST), 10) || 0; } catch (e) { /* no storage */ }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const cam = () => ({ x: S.ship.x, y: S.ship.y + 2, z: S.ship.z - 8 });
  function project(p) {
    const c = cam(), d = p.z - c.z;
    return { x: 240 + 300 * (p.x - c.x) / d, y: 160 - 300 * (p.y - c.y) / d, visible: d > 0.1 };
  }
  function addScore(n) {
    S.score += n;
    if (S.score > S.best) { S.best = S.score; try { localStorage.setItem(BEST, String(S.best)); } catch (e) { /* ignore */ } }
  }
  function build(level) {
    S.rings = []; S.rocks = [];
    for (let k = 1; k <= 3 + level; k++) S.rings.push({ x: ((k % 3) - 1) * 4, y: 0, z: 30 * k, passed: false });
  }
  function start(level) {
    level = level || 1;
    S.ship = { x: 0, y: 0, z: 0 }; S.score = 0; S.lives = 3; S.over = false; S.level = level; S.paused = false;
    build(level); syncMenu(); draw();
  }
  function hurt() { S.lives -= 1; if (S.lives <= 0) { S.lives = 0; S.over = true; } }
  function step(dt) {
    if (S.over || S.paused) return;
    const s = S.ship, z0 = s.z;
    s.z += (10 + 2 * (S.level - 1)) * dt;
    s.x = clamp(s.x + ((keys.r ? 1 : 0) - (keys.l ? 1 : 0)) * 8 * dt, -10, 10);
    s.y = clamp(s.y + ((keys.u ? 1 : 0) - (keys.d ? 1 : 0)) * 8 * dt, -6, 6);
    const cross = (o) => z0 < o.z && o.z <= s.z, dist = (o) => Math.hypot(o.x - s.x, o.y - s.y);
    for (const r of S.rings) {
      if (r.done || !cross(r)) continue;
      r.done = true;
      if (dist(r) <= 3) { r.passed = true; addScore(10); } else hurt();
    }
    for (const r of S.rocks) if (!r.done && cross(r)) { r.done = true; if (dist(r) <= 1.5) hurt(); }
    const last = S.rings[S.rings.length - 1];
    if (!S.over && last && s.z >= last.z + 5) {
      S.level += 1; s.x = 0; s.y = 0; s.z = 0; build(S.level);
    }
    draw();
  }
  function draw() {
    cx.fillStyle = '#0a1030'; cx.fillRect(0, 0, 480, 320);
    cx.fillStyle = '#fff';
    const zs = S.ship.z;
    for (let i = 0; i < 40; i++) {
      const p = project({ x: ((i * 37) % 60) - 30, y: ((i * 53) % 30) - 10, z: Math.ceil(zs / 40) * 40 + (i % 8) * 5 + (i >> 3) * 40 - 10 });
      if (p.visible) cx.fillRect(p.x, p.y, 3, 3);
    }
    cx.strokeStyle = '#ffd24a'; cx.lineWidth = 2;
    for (const r of S.rings) {
      const p = project(r), q = project({ x: r.x + 3, y: r.y, z: r.z });
      if (!p.visible || r.done) continue;
      cx.beginPath(); cx.arc(p.x, p.y, Math.abs(q.x - p.x), 0, 7); cx.stroke();
    }
    cx.fillStyle = '#e44';
    for (const r of S.rocks) { const p = project(r); if (p.visible && !r.done) { cx.beginPath(); cx.arc(p.x, p.y, 6, 0, 7); cx.fill(); } }
    const sp = project(S.ship);
    cx.fillStyle = '#4af'; cx.beginPath(); cx.moveTo(sp.x, sp.y - 12); cx.lineTo(sp.x - 10, sp.y + 8); cx.lineTo(sp.x + 10, sp.y + 8); cx.fill();
    cx.fillStyle = '#fff'; cx.font = '14px sans-serif';
    cx.fillText('Score ' + S.score + '  Lives ' + S.lives + '  Level ' + S.level + '  Best ' + S.best, 8, 18);
  }
  const copy = (a) => a.map((o) => Object.assign({}, o));
  const menu = document.getElementById('pause-menu');
  function syncMenu() { menu.hidden = !S.paused; }
  function pause(v) { S.paused = v === undefined ? !S.paused : v; syncMenu(); }
  window.game = {
    project, step, start,
    state: () => ({ ship: Object.assign({}, S.ship), camera: cam(), rings: copy(S.rings), rocks: copy(S.rocks), score: S.score,
                    lives: S.lives, level: S.level, best: S.best, paused: S.paused, over: S.over }),
    setRings: (l) => { S.rings = l.map((o) => ({ x: o.x, y: o.y, z: o.z, passed: false })); draw(); },
    setRocks: (l) => { S.rocks = l.map((o) => ({ x: o.x, y: o.y, z: o.z })); draw(); },
  };
  const MAP = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'u', ArrowDown: 'd' };
  addEventListener('keydown', (e) => { if (MAP[e.key]) { keys[MAP[e.key]] = true; e.preventDefault(); } else if (e.key === 'p' || e.key === 'P') pause(); });
  addEventListener('keyup', (e) => { if (MAP[e.key]) keys[MAP[e.key]] = false; });
  for (const [id, k] of [['touch-left', 'l'], ['touch-right', 'r'], ['touch-up', 'u'], ['touch-down', 'd']]) {
    const b = document.getElementById(id);
    b.addEventListener('pointerdown', (e) => { keys[k] = true; e.preventDefault(); });
    for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(ev, () => { keys[k] = false; });
    b.addEventListener('contextmenu', (e) => e.preventDefault());
  }
  document.getElementById('pause-btn').onclick = () => pause();
  document.getElementById('resume-btn').onclick = () => pause(false);
  document.getElementById('restart-btn').onclick = () => start(1);
  start(1);
  if (!/[?&]manual=1/.test(location.search)) {
    let t0 = performance.now();
    const loop = (t) => { step(Math.min(0.1, (t - t0) / 1000)); t0 = t; requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }
})();
