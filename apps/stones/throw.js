// How a flat stone meets water. Plain numbers in metres, seconds, kilograms and radians; nothing here knows of a screen.
//
// Between two touches the stone flies through the air. At a touch the water pushes on the part of its lower face that is under, at right angles
// to the face: half the density times speed squared times that area times the sine of the angle at which water and face meet (Clanet, Hersen
// and Bocquet, Nature 427, 2004; Rosellini and others, Journal of Fluid Mechanics 543, 2005). The upward part of it throws the stone out again,
// the part against its way takes speed. So it comes out only if it is fast enough for its weight and does not go in steeply.
// Spin is what keeps the face at its angle: every touch tips the stone a little, the slower it turns the more; once it has tipped, an edge digs in.
const WATER = 1000, AIR = 1.2, G = 9.81, STEP = 1 / 20000;

// Three stones as they lie on that shore: half their width, thickness, weight.
export const STONES = {
  'stone-1': { name: 'the green one', rock: 'serpentine', a: 0.047, thick: 0.009, kg: 0.105 },
  'stone-2': { name: 'the red one', rock: 'radiolarite', a: 0.045, thick: 0.013, kg: 0.165 },
  'stone-3': { name: 'the speckled one', rock: 'granite', a: 0.051, thick: 0.017, kg: 0.275 },
};
export const FACE = (14 * Math.PI) / 180; // how far a good hand leans the stone back
const TIP = (24 * Math.PI) / 180; // leaning further than this out of its place, an edge digs in

// the area of a round face that is under water when its lower edge is `deep` below the surface
function wet(deep, a, lean) {
  const s = deep / Math.sin(lean);
  if (s <= 0) return 0;
  if (s >= 2 * a) return Math.PI * a * a;
  const u = 1 - s / a;
  return a * a * (Math.acos(u) - u * Math.sqrt(1 - u * u));
}

// One touch. vx along the water, vz downwards (positive), lean of the face. -> what comes out, or null if it goes under.
export function touch({ a, kg }, vx, vz, lean) {
  let deep = 0, down = vz, on = vx, t = 0, far = 0;
  const s = Math.sin(lean), c = Math.cos(lean);
  while (t < 0.25) {
    const push = 0.5 * WATER * 1.7 * (on * on + down * down) * wet(deep, a, lean) * Math.max(0, Math.sin(lean + Math.atan2(down, on)));
    on -= (push * (s + 0.02 * c)) / kg * STEP; // against its way, with a little rubbing
    down += (G - (push * (c - 0.02 * s)) / kg) * STEP; // and up
    deep += down * STEP; far += on * STEP; t += STEP;
    if (on < 0.4 || deep > 2 * a * s + 0.012) return null; // all of it is under
    if (deep <= 0) return { vx: on, vz: -down * 1.05, t, far, deep }; // the wave it has pushed up gives a little back
  }
  return null;
}

// A whole throw: speed in m/s, angle over the water in degrees (0 flat, below 0 downwards), spin in turns a second.
// -> { skips: [{ t, s, v, down }], end: { t, s, why }, legs: [{ t, s, h, vs, vh }] for at(), metres }
export function throwStone({ speed, angle, spin, stone = STONES['stone-1'], height = 0.95, far = 92 }) {
  const { a, thick, kg } = stone, th = (angle * Math.PI) / 180;
  const drag = (0.5 * AIR * 0.6 * (2 * a * thick + 0.12 * Math.PI * a * a)) / kg;
  const face = FACE + th * (th > 0 ? 0.75 : 0.5); // who throws upwards leans the stone back as well, who throws downwards lets its nose drop
  let vs = speed * Math.cos(th), vh = speed * Math.sin(th), h = height, s = 0, t = 0, turns = spin, tipped = 0;
  const skips = [], legs = [];
  for (let n = 0; n < 60; n += 1) {
    const flight = (vh + Math.sqrt(vh * vh + 2 * G * h)) / G;
    legs.push({ t, s, h, vs, vh, drag });
    const way = Math.log(1 + drag * vs * flight) / drag;
    t += flight; s += way;
    vs /= 1 + drag * vs * flight; vh -= G * flight; h = 0;
    const steep = (Math.atan2(-vh, vs) * 180) / Math.PI;
    if (s >= far) return done('shore', steep);
    const lean = face + tipped * (n % 2 ? -0.35 : 1);
    if (tipped > TIP) return done('tipped', steep);
    if (lean < 0.075) return done('nose', steep); // the front edge catches the water
    const out = touch(stone, vs, -vh, lean);
    if (!out) return done(steep > 24 || face > 0.55 ? 'steep' : 'slow', steep);
    skips.push({ t, s, v: vs, down: -vh, steep });
    tipped += (0.55 * -vh) / (a * 2 * Math.PI * turns * 9.2); // the push does not go through its middle
    turns *= 0.985;
    t += out.t; s += out.far; vs = out.vx; vh = out.vz;
    if (vh < 0.16) return done('slow', steep); // it lies down on the water and glides under
  }
  return done('slow', 0);

  function done(why, steep) {
    return { skips, legs, end: { t, s, why, steep, v: vs }, metres: s, speed, angle, spin };
  }
}

// Where the stone is after t seconds: how far along the water, how high above it.
export function at(throw_, t) {
  const { legs, end } = throw_;
  if (t >= end.t) return { s: end.s, h: 0, leg: legs.length - 1, over: true };
  let i = legs.length - 1;
  while (i > 0 && legs[i].t > t) i -= 1;
  const l = legs[i], d = t - l.t;
  return { s: Math.min(l.s + Math.log(1 + l.drag * l.vs * d) / l.drag, (legs[i + 1] || end).s), h: Math.max(0, l.h + l.vh * d - (G * d * d) / 2), leg: i, over: false };
}

// A thumb's way over the glass -> a throw. points: [{ x, y, t }] in points of the screen and milliseconds.
// The quick part before it lets go counts, a third of a second at most: how fast, how flat (sideways is flat, upwards is a lob), and how much
// the wrist bends the way, which is spin. A way that bends is taken from its beginning to its end, else spin would cost the throw its aim.
export function hand(points) {
  if (points.length < 2) return null;
  const last = points[points.length - 1];
  let way = 0, late = 0, best = 0; const run = [];
  for (let i = points.length - 1; i > 0 && last.t - points[i - 1].t <= 330; i -= 1) {
    way += Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y);
    const ms = last.t - points[i - 1].t;
    if (ms <= 80) late = way;
    if (ms >= 40) best = Math.max(best, way / ms);
    run.push([i - 1, way, ms]);
  }
  const quickest = run.filter(([, w, ms]) => w / Math.max(1, ms) >= 0.72 * best).pop();
  if (!quickest || (late < 10 && run[run.length - 1][2] > 80)) return null; // it lay still before it let go
  const p = points.slice(quickest[0]), first = p[0], ms = quickest[2];
  way = quickest[1];
  const dx = Math.abs(last.x - first.x), up = first.y - last.y;
  if (ms < 12 || way < 28) return null; // a touch, no throw
  const quick = (way / ms) * 1000; // points a second: 500 is lazy, 3000 is all a thumb can do
  const speed = 3.5 + 20.5 * Math.min(1, Math.max(0, (quick - 200) / 3000)) ** 0.8; // the best arms of the world reach 25 m/s
  let angle = (Math.atan2(up, Math.max(1, dx)) * 180) / Math.PI;
  angle = Math.max(-35, Math.min(80, angle)) * 0.62 - 3; // a thumb turns round its root: what feels flat rises a little
  let bend = 0; // how far the way turns between its first and its last third
  const third = (k) => { const q = p.slice(Math.floor((p.length * k) / 3), Math.max(Math.floor((p.length * (k + 1)) / 3) + 1, 2)); return Math.atan2(q[q.length - 1].y - q[0].y, q[q.length - 1].x - q[0].x); };
  if (p.length >= 5) { bend = Math.abs(third(2) - third(0)); if (bend > Math.PI) bend = 2 * Math.PI - bend; }
  const spin = 3.4 + 4.6 * ((speed - 3.5) / 20.5) + 6 * Math.min(1, bend / 0.7);
  return { speed, angle, spin, back: last.x < first.x };
}
