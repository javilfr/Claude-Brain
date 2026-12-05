const DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const OPP = { up: 'down', down: 'up', left: 'right', right: 'left' };

function createGame(options) {
  const o = Object.assign({ size: 12, food: [], storage: null, random: Math.random }, options || {});
  const size = o.size;
  let snake, dir, food, score, eaten, over, paused, foodIdx;
  let high = 0;
  if (o.storage) { const n = Number(o.storage.getItem('snake-high')); high = Number.isFinite(n) && n > 0 ? Math.floor(n) : 0; }

  function randomFood() {
    const free = [];
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) if (!snake.some((c) => c[0] === x && c[1] === y)) free.push([x, y]);
    if (!free.length) return null;
    return free[Math.floor(o.random() * free.length)];
  }
  function nextFood() { return foodIdx < o.food.length ? o.food[foodIdx++].slice() : randomFood(); }
  function restart() {
    const m = Math.floor(size / 2);
    snake = [[m, m], [m - 1, m], [m - 2, m]]; dir = 'right'; score = 0; eaten = 0; over = false; paused = false; foodIdx = 0;
    food = nextFood();
  }
  function step(d) {
    if (over || paused) return;
    if (DIRS[d] && d !== OPP[dir]) dir = d;
    const [dx, dy] = DIRS[dir];
    const head = [snake[0][0] + dx, snake[0][1] + dy];
    if (head[0] < 0 || head[1] < 0 || head[0] >= size || head[1] >= size) { over = true; return; }
    const grow = food && head[0] === food[0] && head[1] === food[1];
    const body = grow ? snake : snake.slice(0, -1);
    if (body.some((c) => c[0] === head[0] && c[1] === head[1])) { over = true; return; }
    snake = [head].concat(body);
    if (grow) {
      score += 10; eaten += 1;
      if (score > high) { high = score; if (o.storage) o.storage.setItem('snake-high', String(high)); }
      food = nextFood();
    }
  }
  function state() {
    const level = 1 + Math.floor(eaten / 5);
    return { size, snake: snake.map((c) => c.slice()), dir, food: food && food.slice(), score, level, tickMs: Math.max(60, 200 - 20 * (level - 1)), over, paused, highScore: high };
  }
  function pause() { if (!over) paused = !paused; }
  restart();
  return { state, step, pause, restart };
}

if (typeof module !== 'undefined') module.exports = { createGame };
if (typeof window !== 'undefined') window.SnakeGame = { createGame };
