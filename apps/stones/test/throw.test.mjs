import test from 'node:test';
import assert from 'node:assert/strict';
import { throwStone, touch, at, hand, STONES, FACE } from '../throw.js';

const n = (o) => throwStone({ speed: 14, angle: 3, spin: 9, ...o }).skips.length;
const rock = Object.values(STONES);

test('flat and fast with spin it skips, and a good throw skips more than ten times', () => {
  for (const stone of rock) { assert.ok(n({ stone, speed: 20 }) >= 12, stone.rock); assert.ok(n({ stone, speed: 20 }) <= 22, stone.rock); }
});
test('too steep and it sinks, however fast', () => {
  for (const stone of rock) for (const speed of [8, 14, 24]) { const t = throwStone({ speed, angle: 45, spin: 9, stone }); assert.ok(t.skips.length <= 1, `${stone.rock} ${speed}: ${t.skips.length}`); assert.equal(t.end.why, 'steep'); }
});
test('the steeper, the fewer', () => {
  for (const stone of rock) { const all = [4, 12, 20, 30].map((angle) => n({ stone, angle, speed: 18 })); assert.deepEqual([...all].sort((a, b) => b - a), all, stone.rock); }
});
test('the faster, the more, and the further', () => {
  for (const stone of rock) {
    const all = [5, 8, 11, 14, 18, 23].map((speed) => throwStone({ speed, angle: 3, spin: 9, stone }));
    for (let i = 1; i < all.length; i += 1) { assert.ok(all[i].skips.length >= all[i - 1].skips.length, stone.rock); assert.ok(all[i].metres > all[i - 1].metres, stone.rock); }
  }
});
test('a lazy throw goes under at once or nearly so', () => { for (const stone of rock) assert.ok(n({ stone, speed: 3.5 }) <= 1, stone.rock); });
test('without spin it tips over early', () => {
  for (const stone of rock) { const t = throwStone({ speed: 17, angle: 3, spin: 3, stone }); assert.equal(t.end.why, 'tipped'); assert.ok(t.skips.length < n({ stone, speed: 17 }) - 4, stone.rock); }
});
test('thrown downwards it digs its nose in', () => { for (const stone of rock) assert.equal(throwStone({ speed: 20, angle: -14, spin: 9, stone }).end.why, 'nose'); });
test('a heavy stone needs a stronger arm and then runs further', () => {
  const [light, , heavy] = rock;
  assert.ok(n({ stone: light, speed: 8 }) > n({ stone: heavy, speed: 8 }));
  assert.ok(throwStone({ speed: 24, angle: 3, spin: 11, stone: heavy }).metres > throwStone({ speed: 24, angle: 3, spin: 11, stone: light }).metres);
});
test('a touch takes speed and never gives any, and the leaps grow shorter', () => {
  for (const stone of rock) for (const vx of [5, 10, 20]) for (const vz of [.5, 1.5, 4]) { const o = touch(stone, vx, vz, FACE); if (o) { assert.ok(o.vx < vx); assert.ok(o.vx ** 2 + o.vz ** 2 < vx ** 2 + vz ** 2); assert.ok(o.t < .09 && o.far < .6); } }
  const { skips } = throwStone({ speed: 18, angle: 3, spin: 10 });
  for (let i = 2; i < skips.length; i += 1) assert.ok(skips[i].s - skips[i - 1].s < skips[i - 1].s - skips[i - 2].s + .01);
});
test('at() begins in the hand, touches the water at every skip, never dives under and never goes back', () => {
  const t = throwStone({ speed: 16, angle: 6, spin: 9 });
  assert.ok(Math.abs(at(t, 0).h - 1) < .3 && at(t, 0).s === 0);
  for (const k of t.skips) assert.ok(at(t, k.t).h < .03, `${k.t}: ${at(t, k.t).h}`);
  let s = 0; for (let x = 0; x < t.end.t + .2; x += .004) { const p = at(t, x); assert.ok(p.h >= 0 && p.s >= s - 1e-9, `${x}`); s = p.s; }
  assert.equal(at(t, 99).over, true);
});
test('the other shore stops it', () => { const t = throwStone({ speed: 60, angle: 4, spin: 14 }); assert.equal(t.end.why, 'shore'); assert.ok(t.metres < 110); });

const way = (dx, dy, ms, bend = 0, k = 10) => Array.from({ length: k + 1 }, (_, i) => { const u = i / k; return { x: 60 + dx * u, y: 700 + dy * u - bend * 4 * u * (1 - u), t: 1000 + ms * u }; });
test('a thumb: sideways is flat, upwards is steep, quick is fast, a bend is spin, both hands may', () => {
  const flat = hand(way(230, -25, 90)), up = hand(way(20, -230, 90)), slow = hand(way(120, -10, 260)), bent = hand(way(230, -25, 90, 34)), left = hand(way(-230, -25, 90));
  assert.ok(Math.abs(flat.angle) < 6, `${flat.angle}`); assert.ok(up.angle > 40); assert.ok(flat.speed > 15 && flat.speed <= 24); assert.ok(slow.speed < 9);
  assert.ok(bent.spin > flat.spin + 1.5); assert.equal(left.back, true); assert.ok(Math.abs(left.speed - flat.speed) < 1e-9);
  assert.ok(n({ ...flat, stone: rock[0] }) >= 9); assert.ok(n({ ...up, stone: rock[0] }) <= 1);
});
test('a bend gives spin and does not turn the throw down or up, at whatever pace', () => {
  for (const ms of [90, 160, 240]) for (const bow of [-40, 40]) { const a = hand(way(240, -20, ms)), b = hand(way(240, -20, ms, bow)); assert.ok(Math.abs(a.angle - b.angle) < 1.5, `${ms} ms, ${bow}: ${a.angle} and ${b.angle}`); assert.ok(b.spin > a.spin + 1); }
});
test('a slow beginning does not take the speed away', () => { const p = way(230, -20, 90), slow = Array.from({ length: 10 }, (_, i) => ({ x: 40 + 2 * i, y: 700, t: 800 + 20 * i })); assert.ok(Math.abs(hand([...slow, ...p]).speed - hand(p).speed) < 3); });
test('a tap and a trembling finger throw nothing', () => { assert.equal(hand([{ x: 1, y: 1, t: 0 }]), null); assert.equal(hand(way(6, 3, 60)), null); assert.equal(hand(way(200, 0, 5)), null); });
test('a thumb that rests before it lets go throws with what it did last', () => { const p = way(230, -20, 90); const rest = Array.from({ length: 12 }, (_, i) => ({ x: 290, y: 680, t: 1090 + 16 * (i + 1) })); assert.equal(hand([...p, ...rest]), null); });
