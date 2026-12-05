// Dodger: move the white square with the arrow keys, avoid the falling red blocks.
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const player = { x: 220, y: 280, w: 40, h: 30, speed: 240 };
let obstacles = [];
const keys = {};
let spawnTimer = 0;
let last = performance.now();
window.addEventListener('keydown', (e) => { keys[e.key] = true; });
window.addEventListener('keyup', (e) => { keys[e.key] = false; });
function update(dt) {
  if (keys['ArrowLeft']) player.x -= player.speed * dt;
  if (keys['ArrowRight']) player.x += player.speed * dt;
  spawnTimer += dt;
  if (spawnTimer > 0.9) {
    spawnTimer = 0;
    obstacles.push({ x: Math.random() * (canvas.width - 30), y: -30, w: 30, h: 30, vy: 120 + Math.random() * 100 });
  }
  for (const o of obstacles) o.y += o.vy * dt;
  obstacles = obstacles.filter((o) => o.y < canvas.height);
}
function draw() {
  ctx.fillStyle = '#1d2b53';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = '#fff';
  ctx.fillRect(player.x, player.y, player.w, player.h);
  ctx.fillStyle = '#e03030';
  for (const o of obstacles) ctx.fillRect(o.x, o.y, o.w, o.h);
}
function frame(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  update(dt);
  draw();
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
