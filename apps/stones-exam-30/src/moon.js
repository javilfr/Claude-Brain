// The moon as it stands today. Counted from the new moon of 6 January 2000, 18:14 UTC.
const MONTH = 29.530588853;
export function moonPhase(date) {
  const days = (date.getTime() - Date.UTC(2000, 0, 6, 18, 14)) / 864e5, age = ((days % MONTH) + MONTH) % MONTH, part = age / MONTH;
  return { part, lit: (1 - Math.cos(part * 2 * Math.PI)) / 2 };
}
const SEAS = [[-0.28, -0.42, 0.3, 0.22], [0.2, -0.36, 0.2, 0.17], [0.38, -0.08, 0.24, 0.2], [0.7, -0.3, 0.09, 0.13], [-0.58, -0.04, 0.22, 0.36], [-0.24, 0.32, 0.24, 0.14], [0.58, 0.18, 0.11, 0.17]]; // Imbrium, Serenitatis, Tranquillitatis, Crisium, Procellarum, Nubium, Fecunditatis
export function drawMoon(g, x, y, r, { part }) {
  g.save(); g.translate(x, y); const halo = g.createRadialGradient(0, 0, r, 0, 0, r * 3.4); halo.addColorStop(0, 'rgba(190,212,244,.3)'); halo.addColorStop(1, 'rgba(190,212,244,0)'); g.fillStyle = halo; g.beginPath(); g.arc(0, 0, r * 3.4, 0, 7); g.fill();
  g.fillStyle = '#1d3767'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); // the dark part hides what lies behind it, as in the sky: no star shines on the moon
  const wax = part < 0.5, k = Math.cos(part * 2 * Math.PI); g.beginPath(); // the lit limb is a half circle, the line of dusk half an ellipse
  g.arc(0, 0, r, -Math.PI / 2, Math.PI / 2, !wax); g.ellipse(0, 0, Math.abs(k) * r, r, 0, Math.PI / 2, -Math.PI / 2, wax ? k > 0 : k < 0); g.closePath(); g.fillStyle = '#fbf1d3'; g.fill(); g.clip();
  g.fillStyle = 'rgba(150,146,150,.26)'; g.beginPath(); for (const [a, b, c, d] of SEAS) { g.moveTo((a + c) * r, b * r); g.ellipse(a * r, b * r, c * r, d * r, 0, 0, 6.284); } g.fill(); g.restore();
}
