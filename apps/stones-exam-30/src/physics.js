// How a stone skips. A flat disc meets the water nose up; while part of it is under, the water pushes on the wetted
// face with a force that grows with speed squared and wetted area (Bocquet 2003; Clanet, Hersen and Bocquet 2004).
// Nothing here is a dice roll: the same throw on the same stone always ends the same way.
// Units are metres, seconds, kilograms and radians. x runs along the lake, y is the height above the water.

export const G = 9.81;
const RHO = 1000;      // water
const LIFT = 1.15;     // push along the stone's face normal
const DRAG = 0.03;     // friction along the face
const LEVER = 0.024;    // how far behind the middle the water pushes, as a part of the radius
const AIR = 0.0022;    // drag in air, per metre, for a stone flying edge on
const STEP = 1 / 6000; // while it touches water

export const deg = (r) => (r * 180) / Math.PI;
export const rad = (d) => (d * Math.PI) / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/** How much of the disc's face (0 to 1) is wet when its lowest edge is `depth` under the surface, tilted by `tilt`. */
export function wetted(depth, tilt, radius) {
  if (depth <= 0) return 0;
  const s = clamp(depth / (radius * Math.max(Math.sin(Math.abs(tilt)), 0.02)), 0, 2);
  return (Math.acos(1 - s) - (1 - s) * Math.sqrt(Math.max(0, 1 - (1 - s) ** 2))) / Math.PI;
}

/**
 * One whole throw.
 * launch: { speed m/s, angle degrees above level, spin turns per second }
 * stone:  { mass g, radius cm, flat 0..1 (1 = lies on the water like a plate, 0 = a potato) }
 * Returns { path, hits, skips, distance, time, end }, `path` sampled for drawing, `hits` one per touch of the water.
 */
export function throwStone(launch, stone, height = 0.42) {
  const m = stone.mass / 1000;
  const r = stone.radius / 100;
  const area = Math.PI * r * r;
  const spin0 = Math.max(0.2, launch.spin);
  let spin = spin0;
  let x = 0, y = height, t = 0;
  let vx = launch.speed * Math.cos(rad(launch.angle));
  let vy = launch.speed * Math.sin(rad(launch.angle));
  // The wrist holds the stone nose up near 20 degrees, a little more in a rising throw, a little less in a falling one.
  let tilt = rad(clamp(20 + launch.angle * 0.45, 3, 50));
  let wobble = 0;
  const path = [{ t, x, y, tilt, spin, wobble }];
  const hits = [];
  let skips = 0, end = '', nextSample = 0;
  const lift = LIFT * (0.42 + 0.58 * stone.flat);

  while (t < 40) {
    const low = r * Math.sin(Math.abs(tilt)); // how far the lowest edge hangs under the middle
    if (y - low > 0) {
      const dt = 1 / 600;
      const v = Math.hypot(vx, vy);
      vx -= AIR * v * vx * dt;
      vy -= (G + AIR * v * vy) * dt;
      x += vx * dt; y += vy * dt; t += dt;
      if (t >= nextSample) { path.push({ t, x, y, tilt, spin, wobble }); nextSample = t + 1 / 90; }
      continue;
    }
    // Touch: follow it through the water until it leaves or is swallowed.
    const steep = deg(Math.atan2(-vy, vx));
    const hit = { t, x, speed: Math.hypot(vx, vy), steep, tilt: deg(tilt), spin, out: 0 };
    hits.push(hit);
    const start = t, inSpeed = vx;
    let push = 0, sunk = false;
    for (;;) {
      const depth = r * Math.sin(Math.abs(tilt)) - y;
      if (depth <= 0 && vy > 0) break;
      const wet = wetted(depth, tilt, r);
      const v2 = vx * vx + vy * vy;
      // The face only catches water it runs onto: tilt plus the angle at which the stone is coming down.
      const bite = Math.sin(clamp(tilt - Math.atan2(vy, Math.max(vx, 0.01)), 0, Math.PI / 2));
      const f = 0.5 * RHO * v2 * area * wet * (stone.flat * 0.55 + 0.45);
      const n = lift * f * (0.45 + bite);
      const d = DRAG * f * (1 + 1.2 * (1 - stone.flat));
      const ax = (-n * Math.sin(tilt) - d * Math.cos(tilt)) / m;
      const ay = (n * Math.cos(tilt) - d * Math.sin(tilt)) / m - G;
      vx += ax * STEP; vy += ay * STEP;
      x += vx * STEP; y += vy * STEP; t += STEP;
      push += n * STEP;
      if (t >= nextSample) { path.push({ t, x, y, tilt, spin, wobble }); nextSample = t + 1 / 90; }
      if (depth > 1.75 * r * Math.sin(Math.abs(tilt)) + 0.004 || vx < 0.35 || t - start > 0.45) { sunk = true; break; }
    }
    hit.loss = inSpeed - vx;
    // The water pushes behind the middle and tries to turn the stone over; spin holds it like a gyroscope.
    const kick = (push * r * LEVER) / (0.5 * m * r * r * 2 * Math.PI * spin);
    wobble += kick;
    tilt += (hits.length % 2 ? 0.6 : -0.45) * kick;
    spin = Math.max(0.15, spin * 0.972 - 0.05);
    if (sunk) {
      if (hits.length === 1 && hit.steep > 24) end = 'steep';
      else if (hits.length === 1 && launch.speed < 6) end = 'slow';
      else end = stone.flat < 0.5 && skips < 3 ? 'round' : 'spent';
      break;
    }
    skips += 1;
    hit.out = Math.max(vy, 0);
    y = Math.max(y, r * Math.sin(Math.abs(tilt)) + 1e-4); // turned a little, but out of the water
    if (wobble > 0.62) {
      // Tipped on its edge: it leaves the water once more and goes in like a knife.
      tilt = rad(78); end = 'tipped';
      const up = Math.min(vy, 1.2);
      const air = up / G * 2;
      for (let s = 0; s < air; s += 1 / 90) path.push({ t: t + s, x: x + vx * 0.7 * s, y: Math.max(0, up * s - G * s * s / 2), tilt: tilt * Math.min(1, s / air + 0.3), spin, wobble: 1 });
      x += vx * 0.7 * air; t += air;
      hits.push({ t, x, speed: vx * 0.7, steep: 30, tilt: 78, spin, out: 0, loss: vx * 0.7 });
      break;
    }
  }
  if (!end) end = 'spent';
  path.push({ t, x, y: Math.min(y, 0), tilt, spin, wobble });
  return { path, hits, skips, distance: x, time: t, end, entry: hits.length ? hits[0].steep : 0 };
}

/** The place on the path at time t, between two samples. */
export function at(path, t) {
  let a = 0, b = path.length - 1;
  if (t >= path[b].t) return path[b];
  while (b - a > 1) { const c = (a + b) >> 1; if (path[c].t <= t) a = c; else b = c; }
  const p = path[a], q = path[b], k = (t - p.t) / (q.t - p.t || 1);
  const out = {};
  for (const key of Object.keys(p)) out[key] = p[key] + (q[key] - p[key]) * k;
  return out;
}

/**
 * What the thumb did, turned into a throw. points: [{x, y, t}] in CSS pixels and milliseconds, oldest first.
 * Speed is the thumb's speed over the last moments; the angle is the line it left on; spin is what comes off a fast
 * finger by itself plus the snap: how much the way bent before the thumb left the glass.
 * Returns null when it was no throw (a tap, or the stone laid down again).
 */
export function readThumb(points, width = 390) {
  if (points.length < 3) return null;
  const last = points[points.length - 1];
  // A thumb that rested before it left has thrown nothing.
  let i = points.length - 1;
  while (i > 0 && last.t - points[i - 1].t <= 90) i -= 1;
  const from = points[i];
  const dt = last.t - from.t;
  const dx = last.x - from.x, dy = last.y - from.y;
  const len = Math.hypot(dx, dy);
  if (dt < 8 || len < 14) return null;
  const unit = Math.min(1.6, Math.max(1, width / 390)); // on a wide screen the hand moves further
  const rate = len / dt / unit;                          // px per ms
  if (rate < 0.12) return null;
  const speed = 24 * (1 - Math.exp(-rate / 1.9)) + 0.8;
  const way = dx < 0 ? -1 : 1;
  const angle = clamp(deg(Math.atan2(-dy, Math.abs(dx))) * 0.8, -60, 80);
  // The bend of the last stretch, from the middle of the swipe to its end.
  let j = i;
  while (j > 0 && last.t - points[j - 1].t <= 200) j -= 1;
  const mid = points[Math.floor((j + points.length - 1) / 2)];
  const a1 = Math.atan2(mid.y - points[j].y, mid.x - points[j].x);
  const a2 = Math.atan2(last.y - mid.y, last.x - mid.x);
  let bend = Math.abs(deg(a2 - a1)); if (bend > 180) bend = 360 - bend;
  const snap = clamp(bend / 35, 0, 1);
  const spin = 1.5 + speed * 0.3 + 5.5 * snap;
  return { speed, angle, spin, way };
}
