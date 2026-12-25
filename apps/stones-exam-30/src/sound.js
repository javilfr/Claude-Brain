// Three small sounds, made on the spot: the tick of a skip, the plop at the end, the click of a stone laid back.
let ctx = null, noise = null;
export function wake() {
  try {
    ctx ||= new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === 'suspended') ctx.resume();
    if (!noise) { noise = ctx.createBuffer(1, ctx.sampleRate * 0.5, ctx.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
  } catch { ctx = null; }
}
function hiss(at, len, freq, q, vol) {
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = noise; f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q;
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, at + len);
  s.connect(f).connect(g).connect(ctx.destination); s.start(at, Math.random() * 0.2, len + 0.05);
}
function drop(at, from, to, len, vol) {
  const o = ctx.createOscillator(), g = ctx.createGain();
  o.frequency.setValueAtTime(from, at); o.frequency.exponentialRampToValueAtTime(to, at + len);
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, at + len);
  o.connect(g).connect(ctx.destination); o.start(at); o.stop(at + len + 0.02);
}
export function skip(speed) { if (!ctx) return; const t = ctx.currentTime, v = Math.min(1, speed / 16); hiss(t, 0.07 + v * 0.09, 1500 + v * 1700, 0.9, 0.05 + v * 0.12); drop(t, 380 + v * 260, 760 + v * 420, 0.05, 0.05 + v * 0.05); }
export function plop() { if (!ctx) return; const t = ctx.currentTime; hiss(t, 0.22, 700, 0.7, 0.14); drop(t + 0.02, 420, 130, 0.13, 0.2); drop(t + 0.15, 240, 620, 0.09, 0.11); drop(t + 0.3, 330, 700, 0.06, 0.05); }
export function clack() { if (!ctx) return; const t = ctx.currentTime; hiss(t, 0.03, 3200, 2.4, 0.16); hiss(t + 0.05, 0.02, 2600, 3, 0.07); }
