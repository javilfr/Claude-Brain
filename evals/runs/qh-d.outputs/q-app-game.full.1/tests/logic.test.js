const assert = require('assert');
const g = require('../game.js');
function mem(init) { const m = Object.assign({}, init); return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, m }; }
// collisions
const p = { x: 100, y: 500, w: 50, h: 50 };
assert(g.hits({ x: 125, y: 525, r: 10 }, p), 'centre hit');
assert(!g.hits({ x: 125, y: 400, r: 10 }, p), 'far above misses');
assert(!g.hits({ x: 97, y: 497, r: 5 }, p), 'corner graze is forgiven');
assert(g.hits({ x: 125, y: 495, r: 12 }, p), 'touching top edge hits');
// difficulty rises and is bounded
assert(g.difficulty(60).speed > g.difficulty(0).speed);
assert(g.difficulty(1e6).spawnEvery >= 0.22 && g.difficulty(1e6).speed <= 2.6);
// record
const s = mem();
assert.strictEqual(g.loadRecord(s), 0);
assert.strictEqual(g.saveRecord(s, 50), true);
assert.strictEqual(g.loadRecord(s), 50);
assert.strictEqual(g.saveRecord(s, 30), false, 'lower score keeps record');
assert.strictEqual(g.loadRecord(s), 50);
assert.strictEqual(g.saveRecord(s, 50), false, 'tie is not a new record');
assert.strictEqual(g.loadRecord(mem({ 'esquiva.record': 'garbage' })), 0, 'corrupt value');
assert.strictEqual(g.loadRecord(mem({ 'esquiva.record': '-5' })), 0, 'negative value');
const broken = { getItem() { throw new Error('denied'); }, setItem() { throw new Error('denied'); } };
assert.strictEqual(g.loadRecord(broken), 0, 'storage blocked');
assert.doesNotThrow(() => g.saveRecord(broken, 10));
assert.strictEqual(g.loadRecord(null), 0);
console.log('logic: all passed');
