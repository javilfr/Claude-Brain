// A drop, a plop, nothing else. The switch on the side of the phone silences it.
let ctx;
export function wake() { try { ctx ||= new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === 'suspended') ctx.resume(); } catch { /* no sound then */ } }
function drop(from, to, long, loud, at = 0) {
  if (!ctx || ctx.state !== 'running') return;
  const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, t + long);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(loud, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + long * 1.6);
  o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + long * 1.7);
}
function spray(high, long, loud) {
  if (!ctx || ctx.state !== 'running') return;
  const n = Math.floor(ctx.sampleRate * long), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < n; i += 1) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3;
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = b; f.type = 'bandpass'; f.frequency.value = high; f.Q.value = 0.9; g.gain.value = loud; s.connect(f).connect(g).connect(ctx.destination); s.start();
}
export const skip = (i, far) => { const l = 1 / (1 + far / 9); spray(1500 + i * 60, 0.09, 0.22 * l + 0.02); drop(430 + i * 26, 900 + i * 34, 0.05, 0.12 * l + 0.012); };
export const sink = (far, big) => { const l = 1 / (1 + far / 12); spray(520, 0.34, (big ? 0.42 : 0.16) * l + 0.02); drop(big ? 260 : 340, big ? 95 : 170, 0.16, 0.3 * l + 0.02, 0.03); };
