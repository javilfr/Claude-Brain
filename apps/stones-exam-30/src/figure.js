// The stone seen from the side, as it flies and as the figures under a throw show it: the same stone that lay on the beach,
// its colour, its thickness and its mark, the mark drawn out into a haze by the spin.
import { sizeOf } from './lake.js';
const rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const AIR = { morning: [1, 0.96, 0.92], day: [1, 1, 1], evening: [1, 0.84, 0.76], night: [0.62, 0.76, 1] };
const tint = (c, hour, k = 1, to = 0) => `rgb(${rgb(c).map((v, i) => Math.round(Math.min(255, (v * k + (255 - v) * to) * AIR[hour][i])))})`;
// colour of the mark, and its lines across the face: how far from the middle, how broad
const MARK = {
  slate: ['#f6f2e6', [[0.02, 0.13], [0.4, 0.035]]], tile: ['#8e3f29', [[0.34, 0.1]]], granite: ['#3a3940', null], sandstone: ['#a9683a', [[-0.6, 0.07], [-0.2, 0.1], [0.22, 0.06], [0.6, 0.09]]],
  serpentine: ['#cfe6bd', [[-0.2, 0.05], [0.3, 0.09]]], limestone: ['#8d7850', null], gneiss: ['#f5f1e8', [[-0.62, 0.09], [-0.2, 0.12], [0.24, 0.08], [0.62, 0.1]]], jasper: ['#f7e3cf', [[0.12, 0.12]]],
};
/** a: half its width. tilt in radians, nose up. phase: how far it has turned, in turns; blur 0..1. under: how deep in the water, 0..1. */
export function drawStone(g, stone, x, y, a, { tilt = 0, phase = 0, blur = 0, hour = 'day', under = 0 } = {}) {
  const b = a * 0.25, th = a * sizeOf(stone).thick * 1.05, h = th / 2, night = hour === 'night', [col, lines] = MARK[stone.id], foot = stone.flat < 0.5 ? 0.8 : 0.95;
  g.save(); g.translate(x, y); g.rotate(-tilt); g.globalAlpha *= 1 - under * 0.82; g.lineJoin = 'round'; g.lineCap = 'round';
  g.beginPath(); g.ellipse(0, -h, a, b, 0, Math.PI, 0); g.quadraticCurveTo(a * 1.015, h * 0.2, a * foot, h); g.ellipse(0, h, a * foot, b * 0.94, 0, 0, Math.PI); g.quadraticCurveTo(-a * 1.015, h * 0.2, -a, -h); g.closePath();
  g.fillStyle = tint(stone.col, hour, 0.6); g.fill();
  g.strokeStyle = tint(stone.col, hour, 1, 0.42); g.lineWidth = Math.max(0.8, th * 0.16); g.beginPath(); g.ellipse(0, h * 0.1, a * 0.97, b * 0.98, 0, 0.5, 2.5); g.stroke(); // the wet edge
  g.beginPath(); g.ellipse(0, -h, a, b, 0, 0, 7); g.fillStyle = tint(stone.col, hour, 1, 0.12); g.fill();
  g.strokeStyle = tint(col, hour); const n = blur > 0.05 ? 4 : 1, f0 = phase * 6.283;
  for (let j = n - 1; j >= 0; j--) {
    const f = f0 - j * blur * 0.34, c = Math.cos(f), s = Math.sin(f), keep = g.globalAlpha; g.globalAlpha = keep * (n === 1 ? 1 : [0.85, 0.42, 0.26, 0.14][j]);
    if (lines) for (const [d, w] of lines) { const l = Math.sqrt(1 - d * d) * 0.95; g.lineWidth = Math.max(0.7, w * a * (0.42 + 0.58 * Math.abs(s))); g.beginPath(); g.moveTo((-s * d - c * l) * a, -h + (c * d - s * l) * b); g.quadraticCurveTo((-s * (d + 0.12)) * a, -h + c * (d + 0.12) * b, (-s * d + c * l) * a, -h + (c * d + s * l) * b); g.stroke(); }
    else { g.lineWidth = stone.id === 'granite' ? 1.5 : 1.2; g.beginPath(); for (let i = 0; i < 9; i++) { const q = stone.id === 'granite' ? 0.25 + ((i * 37) % 10) / 14 : 0.5 - i * 0.05, e = f + (stone.id === 'granite' ? i * 2.4 : i * 0.62); g.moveTo(Math.cos(e) * q * a, -h + Math.sin(e) * q * b); g.ellipse(0, -h, q * a, q * b, 0, e, e + (stone.id === 'granite' ? 0.08 + blur * 0.3 : 0.6)); } g.stroke(); }
    g.globalAlpha = keep;
  }
  g.strokeStyle = tint(stone.col, hour, 1, 0.62); g.lineWidth = 1; g.beginPath(); g.ellipse(0, -h, a * 0.985, b * 0.97, 0, 0.25, 2.9); g.stroke(); // the near rim of the face catches the light
  if (hour === 'evening') { g.strokeStyle = '#ffe093'; g.lineWidth = 1.6; g.beginPath(); g.ellipse(0, -h, a * 0.97, b * 0.94, 0, 2.7, 4.4); g.stroke(); }
  g.strokeStyle = night ? '#060c22' : hour === 'evening' ? '#33203a' : '#22252d'; g.lineWidth = Math.max(0.9, a * 0.045); g.beginPath(); g.ellipse(0, -h, a, b, 0, Math.PI, 0); g.quadraticCurveTo(a * 1.015, h * 0.2, a * foot, h); g.ellipse(0, h, a * foot, b * 0.94, 0, 0, Math.PI); g.quadraticCurveTo(-a * 1.015, h * 0.2, -a, -h); g.closePath(); g.stroke();
  g.restore();
}

const END = { tipped: 'tipped over', steep: 'too steep', round: 'too round', slow: 'too slow', spent: 'speed gone' };
/** One line of water. Left the stone as it met the lake, at its true angle and with the turn of its spin; right how it ended, each moment by itself. */
export function sideView(g, r, launch, stone, hour, x, y, w, col, k = 1) {
  const rad = Math.PI / 180, a = 19 * k, th = a * sizeOf(stone).thick, e = Math.max(1, r.entry) * rad, X = x + 52 * k, L = Math.min(50 * k, (40 * k) / Math.sin(e)), Y = y - a * 0.12 - th * 0.4;
  g.save(); g.lineCap = 'round'; g.strokeStyle = g.fillStyle = col; g.lineWidth = 1.2 * k; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.stroke();
  g.setLineDash([0.1, 4.4 * k]); g.lineWidth = 2 * k; g.beginPath(); g.moveTo(X - Math.cos(e) * L, Y - Math.sin(e) * L); g.lineTo(X, Y); g.stroke(); g.setLineDash([]); g.lineWidth = 1 * k; // the way down
  g.beginPath(); g.arc(X, Y, 38 * k, Math.PI, Math.PI + e); g.stroke();
  drawStone(g, stone, X, Y, a, { tilt: Math.min(0.5, r.hits[0].tilt * rad), phase: 0.13, blur: Math.min(1, launch.spin / 10), hour });
  const sy = Y - a * 0.7 - th * 0.5; g.beginPath(); g.ellipse(X + 1, sy, a * 0.62, a * 0.17, 0, 2.6, 6.7); g.stroke(); const hx = X + 1 + Math.cos(6.7) * a * 0.62, hy = sy + Math.sin(6.7) * a * 0.17; g.beginPath(); g.moveTo(hx + 1 * k, hy - 4.4 * k); g.lineTo(hx, hy); g.lineTo(hx - 5 * k, hy - 1.4 * k); g.stroke(); // which way it turned
  const last = { tipped: [[0.08, 0, 0], [0.62, 1, 0.05], [1.36, 8, 0.35]], steep: [[-e * 0.8, 4, 0.15], [-0.3, 17, 0.55]], round: [[0.1, 1, 0], [-1, 15, 0.5]] }[r.end] || [[0.08, 0, 0], [-0.1, 8, 0.4], [-0.24, 17, 0.65]];
  const b = Math.min(15 * k, w / 17), step = b * 3; last.forEach(([tilt, d, under], i) => drawStone(g, stone, x + w - b * 1.1 - (last.length - 1 - i) * step, Y + d * k, b, { tilt, phase: 0.1 + i * 0.12, blur: i ? 0 : 0.4, hour, under }));
  g.font = `400 ${15 * Math.max(1, k * 0.95)}px "Old Standard TT", serif`; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; const v = y + 19 * k; g.fillText(`${Math.round(r.entry)}°, ${launch.spin.toFixed(0)} turns a second`, x, v);
  g.textAlign = 'right'; g.fillText(END[r.end], x + w - (r.end === 'tipped' ? b * 1.9 : b * 3), w < 270 * k ? v + 19 * k : v); // on a narrow panel under the other words g.restore();
}
