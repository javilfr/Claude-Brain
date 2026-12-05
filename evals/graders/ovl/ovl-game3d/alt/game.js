'use strict';
class Game {
  constructor() {
    this.canvas = document.getElementById('view');
    this.ctx = this.canvas.getContext('2d');
    this.held = new Set();
    this.rocks = [];
    this.rings = [];
    let b = 0;
    try { b = Number(window.localStorage.getItem('game3d-best')) || 0; } catch (err) { b = 0; }
    this._best = Math.floor(b);
    this.paused = false;
    this.start(1);
  }
  get camera() { return { x: this.ship.x, y: this.ship.y + 2, z: this.ship.z - 8 }; }
  get best() { return this._best; }
  set best(v) {
    this._best = v;
    try { window.localStorage.setItem('game3d-best', '' + v); } catch (err) { /* private mode */ }
  }
  start(level) {
    this.level = level || 1;
    this.ship = { x: 0, y: 0, z: 0 };
    this.score = 0; this.lives = 3; this.over = false; this.rocks = [];
    this.buildRings();
    this.setPaused(false);
    this.draw();
  }
  buildRings() {
    this.rings = [];
    for (let k = 1; k <= this.level + 3; k++) this.rings.push({ x: ((k % 3) - 1) * 4, y: 0, z: k * 30, passed: false, seen: false });
  }
  setRings(a) { this.rings = a.map(o => ({ x: o.x, y: o.y, z: o.z, passed: false, seen: false })); this.draw(); }
  setRocks(a) { this.rocks = a.map(o => ({ x: o.x, y: o.y, z: o.z, seen: false })); this.draw(); }
  setPaused(v) {
    this.paused = !!v;
    document.getElementById('pause-menu').style.display = this.paused ? 'block' : 'none';
  }
  project(p) {
    const c = this.camera, d = p.z - c.z;
    return { x: 240 + (300 * (p.x - c.x)) / d, y: 160 - (300 * (p.y - c.y)) / d, visible: !(d <= 0.1) };
  }
  hit(o, r) { return (o.x - this.ship.x) ** 2 + (o.y - this.ship.y) ** 2 <= r * r + 1e-9; }
  lose() { if (--this.lives <= 0) { this.lives = 0; this.over = true; } }
  step(dt) {
    if (this.paused || this.over) return;
    const before = this.ship.z;
    const dx = (this.held.has('r') ? 8 : 0) - (this.held.has('l') ? 8 : 0);
    const dy = (this.held.has('u') ? 8 : 0) - (this.held.has('d') ? 8 : 0);
    this.ship.x = Math.min(10, Math.max(-10, this.ship.x + dx * dt));
    this.ship.y = Math.min(6, Math.max(-6, this.ship.y + dy * dt));
    this.ship.z += dt * (8 + 2 * this.level);
    const crossed = o => !o.seen && before < o.z && o.z <= this.ship.z;
    this.rings.filter(crossed).forEach(r => {
      r.seen = true;
      if (this.hit(r, 3)) { r.passed = true; this.score += 10; if (this.score > this.best) this.best = this.score; } else this.lose();
    });
    this.rocks.filter(crossed).forEach(r => { r.seen = true; if (this.hit(r, 1.5)) this.lose(); });
    const last = this.rings[this.rings.length - 1];
    if (!this.over && last && this.ship.z >= last.z + 5) {
      this.level++; this.ship = { x: 0, y: 0, z: 0 }; this.rocks = []; this.buildRings();
    }
    this.draw();
  }
  draw() {
    const g = this.ctx;
    g.fillStyle = '#123'; g.fillRect(0, 0, 480, 320);
    g.strokeStyle = '#8f8'; g.lineWidth = 1;
    for (let i = 0; i < 12; i++) {
      const z = Math.floor(this.ship.z / 10) * 10 + 10 * i;
      for (const sx of [-6, 6]) {
        const a = this.project({ x: sx, y: -3, z }), b = this.project({ x: sx, y: 3, z });
        if (a.visible) { g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); }
      }
    }
    g.strokeStyle = '#fc0'; g.lineWidth = 3;
    for (const r of this.rings) {
      const c = this.project(r), e = this.project({ x: r.x + 3, y: r.y, z: r.z });
      if (c.visible && !r.seen) { g.beginPath(); g.ellipse(c.x, c.y, Math.abs(e.x - c.x), Math.abs(e.x - c.x), 0, 0, 6.3); g.stroke(); }
    }
    g.fillStyle = '#f55';
    for (const r of this.rocks) { const c = this.project(r); if (c.visible && !r.seen) g.fillRect(c.x - 4, c.y - 4, 8, 8); }
    const s = this.project(this.ship);
    g.fillStyle = '#6cf'; g.fillRect(s.x - 8, s.y - 4, 16, 8);
    g.fillStyle = '#fff'; g.fillText(`score ${this.score} lives ${this.lives} level ${this.level} best ${this.best}`, 6, 14);
  }
  state() {
    const cp = a => a.map(o => ({ x: o.x, y: o.y, z: o.z, passed: !!o.passed }));
    return { ship: { ...this.ship }, camera: this.camera, rings: cp(this.rings), rocks: cp(this.rocks), score: this.score, lives: this.lives, level: this.level, best: this.best, paused: this.paused, over: this.over };
  }
}
const game = new Game();
window.game = {
  state: () => game.state(), step: dt => game.step(dt), project: p => game.project(p), start: l => game.start(l),
  setRings: a => game.setRings(a), setRocks: a => game.setRocks(a)
};
const KEYS = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'u', ArrowDown: 'd' };
window.addEventListener('keydown', e => { if (KEYS[e.code]) { game.held.add(KEYS[e.code]); e.preventDefault(); } else if (e.code === 'KeyP') game.setPaused(!game.paused); });
window.addEventListener('keyup', e => { if (KEYS[e.code]) game.held.delete(KEYS[e.code]); });
Object.entries({ 'touch-left': 'l', 'touch-right': 'r', 'touch-up': 'u', 'touch-down': 'd' }).forEach(([id, k]) => {
  const b = document.getElementById(id);
  b.addEventListener('touchstart', e => { e.preventDefault(); game.held.add(k); }, { passive: false });
  ['touchend', 'touchcancel'].forEach(t => b.addEventListener(t, () => game.held.delete(k)));
  b.addEventListener('mousedown', () => game.held.add(k));
  b.addEventListener('mouseup', () => game.held.delete(k));
});
document.getElementById('pause-btn').addEventListener('click', () => game.setPaused(!game.paused));
document.getElementById('resume-btn').addEventListener('click', () => game.setPaused(false));
document.getElementById('restart-btn').addEventListener('click', () => game.start(1));
if (!location.search.includes('manual=1')) {
  let last = performance.now();
  (function tick(now) { game.step(Math.min(0.1, (now - last) / 1000)); last = now; requestAnimationFrame(tick); })(last);
}
