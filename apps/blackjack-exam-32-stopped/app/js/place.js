// Where things lie. The drawing brings its own measures (data/place.json: the eye, the cards, the shoe); what only the game needs stands here.
const drawn = await (await fetch('data/place.json')).json();
const GAME = {
  phone: { room: 196, step: [.43, .13], rise: 26, wide: 366, from: 12, reach: 330, split: [.88, .7, .58], insurance: [258, 300, 60, 330] },
  desk: { room: 450, step: [.43, .1], rise: 38, wide: 640, from: 275, reach: 460, split: [.92, .8, .7], insurance: [386, 418, 520, 920] },
};
const across = (m, [x, y], mm) => { const w = m[2][1] * y + 1; void x; return (m[0][0] * mm) / w; }; // points that so many millimetres take at this place
export const PLACE = Object.fromEntries(Object.entries(drawn).filter(([f, d]) => GAME[f] && d.matrix).map(([f, d]) => {
  const q = GAME[f], [a, b] = d.mine, pt = (t) => ({ x: t.point[0], y: t.point[1], scale: t.scale ?? 1, turn: t.turn ?? 0 });
  const mid = [(a.point[0] + b.point[0]) / 2, (a.point[1] + b.point[1]) / 2], w = across(d.matrix, a.mm, 63.5 * a.scale), dw = across(d.matrix, d.up.mm, 63.5 * d.up.scale);
  return [f, {
    matrix: d.matrix,
    dealer: { x: d.hole.point[0], y: d.hole.point[1], w: dw, scale: d.up.scale, gap: (d.up.point[0] - d.hole.point[0]) / dw, room: q.room },
    player: { x: mid[0], low: a.point[1], w, scale: a.scale, step: q.step, rise: q.rise, room: q.reach, wide: d.wide ?? q.wide, from: d.from ?? q.from, split: q.split },
    shoe: pt({ ...d.shoe, point: d.shoe.face || d.shoe.point, scale: .7, turn: d.shoe.turn }), rack: pt(d.rack),
    red: { x: d.red.point[0], y: d.red.point[1], w: d.red.size[0], h: d.red.size[1] + (f === 'phone' ? 14 : 26), turn: -1.2 },
    pocket: d.grid,
    insurance: d.insurance || q.insurance, inks: d.inks || drawn.inks, steps: d.steps || { cuts: [0, 1, 2, 3, 4, 5, 6, 7, 8], stack: [0, 1, 3, 6, 10, 20, 35], rack: [0, 15, 32, 50, 66], bet: [1, 2, 3, 4] },
  }];
}));
