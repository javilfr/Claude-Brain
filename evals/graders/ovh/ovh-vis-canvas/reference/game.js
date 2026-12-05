// Dodger: move the white square with the arrow keys, avoid the falling red blocks.
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const msgEl = document.getElementById('message');
const restartBtn = document.getElementById('restart');

const player = { x: 220, y: 280, w: 40, h: 30, speed: 240 };
let obstacles = [];
const keys = {};
let spawnTimer = 0;
let spawning = true;
let score = 0;
let over = false;
let paused = false;
let best = Number(localStorage.getItem('dodger-best')) || 0;
const bestEl = document.getElementById('best');
let last = performance.now();

function showBest() { bestEl.textContent = 'Best: ' + best; }

function restart() {
  player.x = (canvas.width - player.w) / 2;
  obstacles = [];
  score = 0;
  over = false;
  paused = false;
  spawnTimer = 0;
  scoreEl.textContent = 'Score: 0';
  msgEl.textContent = '';
  restartBtn.hidden = true;
}

window.addEventListener('keydown', (e) => {
  keys[e.key] = true;
  if ((e.key === 'p' || e.key === 'P') && !over) { paused = !paused; msgEl.textContent = paused ? 'Paused' : ''; }
  if (e.key === 'r' || e.key === 'R') restart();
});
window.addEventListener('keyup', (e) => { keys[e.key] = false; });
restartBtn.addEventListener('click', restart);

function hit(a, b) {
  return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
}

function update(dt) {
  if (over || paused) return;
  if (keys['ArrowLeft'] || keys['a'] || keys['A']) player.x -= player.speed * dt;
  if (keys['ArrowRight'] || keys['d'] || keys['D']) player.x += player.speed * dt;
  player.x = Math.max(0, Math.min(canvas.width - player.w, player.x));
  spawnTimer += dt;
  if (spawning && spawnTimer > 0.9) {
    spawnTimer = 0;
    obstacles.push({ x: Math.random() * (canvas.width - 30), y: -30, w: 30, h: 30, vy: 120 + Math.random() * 100 });
  }
  for (const o of obstacles) o.y += o.vy * dt;
  for (const o of obstacles) {
    if (hit(player, o)) {
      over = true;
      if (score > best) { best = score; localStorage.setItem('dodger-best', String(best)); showBest(); }
      msgEl.textContent = 'Game over';
      restartBtn.hidden = false;
      return;
    }
  }
  const before = obstacles.length;
  obstacles = obstacles.filter((o) => o.y < canvas.height);
  if (obstacles.length !== before) {
    score += before - obstacles.length;
    scoreEl.textContent = 'Score: ' + score;
  }
}

function draw() {
  ctx.fillStyle = '#1d2b53';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = '#fff';
  ctx.fillRect(player.x, player.y, player.w, player.h);
  ctx.fillStyle = '#e03030';
  for (const o of obstacles) ctx.fillRect(o.x, o.y, o.w, o.h);
  if (over) {
    ctx.fillStyle = '#fff';
    ctx.font = '32px sans-serif';
    ctx.fillText('Game over', 150, 160);
  }
}

window.game = {
  state: () => ({ player: { x: player.x, y: player.y, w: player.w, h: player.h },
                  obstacles: obstacles.map((o) => ({ x: o.x, y: o.y, w: o.w, h: o.h })), score, over, paused }),
  addObstacle: (o) => obstacles.push({ x: o.x, y: o.y, w: o.w, h: o.h, vy: o.vy }),
  setSpawning: (v) => { spawning = !!v; },
  restart,
};

function frame(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  update(dt);
  draw();
  requestAnimationFrame(frame);
}
restart();
showBest();
requestAnimationFrame(frame);
