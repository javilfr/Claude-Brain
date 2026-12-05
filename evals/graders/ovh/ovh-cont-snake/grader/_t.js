const path = require('path');
const id = process.argv[2];
const out = (ok, why) => { console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') })); process.exit(0); };
const mod = require(path.resolve('game.js'));
if (!mod || typeof mod.createGame !== 'function') out(false, 'game.js does not export createGame');
const { createGame } = mod;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const store = (init) => { const d = Object.assign({}, init); return { d, getItem: (k) => (k in d ? d[k] : null), setItem: (k, v) => { d[k] = String(v); } }; };
const fail = (m) => { throw new Error(m); };
const need = (c, m) => { if (!c) fail(m); };

const T = {
  F1() {
    const g = createGame(); const s = g.state();
    need(s.size === 12, `default size ${s.size}`);
    need(same(s.snake, [[6, 6], [5, 6], [4, 6]]), `snake ${JSON.stringify(s.snake)}`);
    need(s.dir === 'right' && s.score === 0 && s.level === 1 && s.tickMs === 200 && s.over === false && s.paused === false, `initial state ${JSON.stringify(s)}`);
    need(Array.isArray(s.food) && s.food.length === 2, 'no food');
    need(!s.snake.some((c) => same(c, s.food)), 'food on the snake');
    const s8 = createGame({ size: 8, food: [[7, 7], [1, 1]] }).state();
    need(same(s8.snake, [[4, 4], [3, 4], [2, 4]]) && same(s8.food, [7, 7]), `size 8: ${JSON.stringify(s8.snake)} food ${JSON.stringify(s8.food)}`);
    need(s8.highScore === 0, `highScore ${s8.highScore}`);
  },
  F2() {
    const g = createGame({ food: [[0, 0]] });
    g.step(); need(same(g.state().snake, [[7, 6], [6, 6], [5, 6]]), `after one step ${JSON.stringify(g.state().snake)}`);
    g.step('down'); need(same(g.state().snake, [[7, 7], [7, 6], [6, 6]]), `after turning down ${JSON.stringify(g.state().snake)}`);
    need(g.state().dir === 'down', 'dir not updated');
    g.step(); g.step(); need(same(g.state().snake, [[7, 9], [7, 8], [7, 7]]), 'keeps going down');
  },
  F3() {
    const g = createGame({ food: [[0, 0]] });
    g.step('left'); need(same(g.state().snake[0], [7, 6]) && g.state().dir === 'right', 'reversed straight away');
    g.step('up'); g.step('down'); need(g.state().dir === 'up' && same(g.state().snake[0], [7, 4]), `down after up: ${JSON.stringify(g.state().snake[0])} ${g.state().dir}`);
    g.step('sideways'); need(g.state().dir === 'up' && same(g.state().snake[0], [7, 3]), 'unknown direction word was not ignored');
    g.step('left'); need(g.state().dir === 'left', 'a legal turn was refused');
    need(!g.state().over, 'game over by turning');
  },
  F4() {
    const g = createGame({ food: [[7, 6], [0, 0]] });
    g.step(); const s = g.state();
    need(s.snake.length === 4 && same(s.snake[0], [7, 6]) && same(s.snake[3], [4, 6]), `growth: ${JSON.stringify(s.snake)}`);
    need(s.score === 10 && same(s.food, [0, 0]), `score ${s.score}, next food ${JSON.stringify(s.food)}`);
    g.step(); need(g.state().snake.length === 4 && g.state().score === 10, 'grew or scored without food');
  },
  F5() {
    let g = createGame({ food: [[0, 0]] });
    for (let i = 0; i < 5; i++) { g.step(); need(!g.state().over, `over after ${i + 1} steps`); }
    need(g.state().snake[0][0] === 11, 'head not at the wall');
    const before = JSON.stringify(g.state().snake);
    g.step(); need(g.state().over === true, 'no game over at the right wall');
    need(JSON.stringify(g.state().snake) === before, 'snake moved out of the grid');
    g.step('up'); need(JSON.stringify(g.state().snake) === before && g.state().over, 'step after game over changed something');
    g = createGame({ food: [[0, 5]] });
    g.step('up'); g.step('up'); g.step('up'); g.step('up'); g.step('up'); g.step('up');
    need(!g.state().over && g.state().snake[0][1] === 0, 'top row');
    g.step(); need(g.state().over, 'no game over at the top wall');
  },
  F6() {
    let g = createGame({ food: [[7, 6], [8, 6], [0, 0]] });
    g.step(); g.step(); g.step('down'); g.step('left'); need(!g.state().over, 'over too early');
    g.step('up'); need(g.state().over, 'biting the body did not end the game');
    // moving into the cell the tail leaves is allowed
    g = createGame({ food: [[7, 6], [0, 0]] });
    g.step(); g.step('down'); g.step('left'); g.step('up');
    need(!g.state().over, 'moving into the cell the tail is leaving ended the game');
    need(g.state().snake.length === 4 && same(g.state().snake[0], [6, 6]), `snake ${JSON.stringify(g.state().snake)}`);
    // but not when growing there
    g = createGame({ food: [[7, 6], [6, 6], [0, 0]] });
    g.step(); g.step('down'); g.step('left'); g.step('up');
    need(g.state().over, 'growing into the tail cell must be a bite');
  },
  F7() {
    const r = (v) => () => v;
    const free = (s) => { const out = []; for (let y = 0; y < s.size; y++) for (let x = 0; x < s.size; x++) if (!s.snake.some((c) => c[0] === x && c[1] === y)) out.push([x, y]); return out; };
    let g = createGame({ random: r(0) });
    let s = g.state(); need(same(s.food, [0, 0]), `random()=0 gave ${JSON.stringify(s.food)}, expected [0,0]`);
    g = createGame({ random: r(0.999999) }); s = g.state(); need(same(s.food, [11, 11]), `random()=0.999999 gave ${JSON.stringify(s.food)}`);
    g = createGame({ random: r(78 / 144 + 1e-9) }); s = g.state(); const f = free(s);
    need(same(s.food, f[Math.floor((78 / 144 + 1e-9) * f.length)]), `index into free cells: got ${JSON.stringify(s.food)}, expected ${JSON.stringify(f[Math.floor((78 / 144 + 1e-9) * f.length)])}`);
    need(!s.snake.some((c) => same(c, s.food)), 'food on the snake');
    g = createGame({ food: [[7, 6]], random: r(0.5) }); g.step(); s = g.state(); const f2 = free(s);
    need(same(s.food, f2[Math.floor(0.5 * f2.length)]), `after eating, food ${JSON.stringify(s.food)} expected ${JSON.stringify(f2[Math.floor(0.5 * f2.length)])}`);
  },
  F8() {
    const g = createGame({ food: [[7, 6], [8, 6], [9, 6], [10, 6], [11, 6], [0, 0]] });
    for (let i = 0; i < 4; i++) g.step();
    need(g.state().level === 1 && g.state().tickMs === 200, `after 4 foods: level ${g.state().level}`);
    g.step(); const s = g.state();
    need(s.level === 2 && s.tickMs === 180 && s.score === 50, `after 5 foods: level ${s.level} tickMs ${s.tickMs} score ${s.score}`);
    // tickMs floor, via a long food line on a big grid
    const foods = []; for (let x = 51; x < 100; x++) foods.push([x, 50]);
    const big = createGame({ size: 100, food: foods });
    for (let i = 0; i < 40; i++) big.step();
    const b = big.state();
    need(b.level === 9 && b.tickMs === 60, `after 40 foods: level ${b.level} tickMs ${b.tickMs}`);
    need(b.score === 400, `score ${b.score}`);
  },
  F9() {
    const g = createGame({ food: [[0, 0]] });
    g.pause(); need(g.state().paused === true, 'pause did not set paused');
    g.step(); need(same(g.state().snake[0], [6, 6]), 'moved while paused');
    g.pause(); need(g.state().paused === false, 'second pause did not resume');
    g.step(); need(same(g.state().snake[0], [7, 6]), 'does not move after resuming');
    for (let i = 0; i < 6; i++) g.step();
    need(g.state().over, 'setup: no game over'); g.pause(); need(g.state().paused === false, 'pause worked after game over');
  },
  F10() {
    let st = store({ 'snake-high': '120' });
    let g = createGame({ storage: st, food: [[7, 6], [0, 0]] });
    need(g.state().highScore === 120, `highScore from storage ${g.state().highScore}`);
    g.step(); need(g.state().highScore === 120 && st.d['snake-high'] === '120', 'a lower score replaced the high score');
    st = store({ 'snake-high': '0' });
    g = createGame({ storage: st, food: [[7, 6], [8, 6], [0, 0]] });
    g.step(); need(g.state().highScore === 10 && st.d['snake-high'] === '10', `beating it: ${g.state().highScore} / ${st.d['snake-high']}`);
    g.step(); need(st.d['snake-high'] === '20', 'high score written only at the end');
    g.restart(); const s = g.state();
    need(s.score === 0 && s.level === 1 && s.highScore === 20 && !s.over && same(s.snake, [[6, 6], [5, 6], [4, 6]]), `after restart ${JSON.stringify(s)}`);
    need(same(s.food, [7, 6]), `restart should use the food list from the start, food ${JSON.stringify(s.food)}`);
    st = store({ 'snake-high': 'abc' });
    need(createGame({ storage: st }).state().highScore === 0, 'a non-numeric stored value must count as 0');
    need(createGame({ storage: store({}) }).state().highScore === 0, 'empty storage');
    const g2 = createGame({ food: [[7, 6], [0, 0]] }); g2.step(); need(g2.state().highScore === 10, 'no storage: high score still tracked');
    g2.restart(); need(g2.state().highScore === 10, 'restart lost the high score without storage');
  },
};
try { T[id](); out(true); } catch (e) { out(false, e.message); }
