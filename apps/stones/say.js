// What is said after a throw: how many, how far, and the one thing that held it back.
const WORDS = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty'];
export const count = (n) => `${WORDS[n] || n} skip${n === 1 ? '' : 's'}`;
export function say(t, place, first) {
  const { n, why } = { n: t.skips.length, why: t.end.why };
  if (why === 'shore') return ['Right across the lake!', 'It is lying in front of the house.'];
  if (!n) return { steep: ['Too steep. It went straight in.', 'Flick sideways, low over the water.'], nose: ['It dug its nose in.', 'A little higher next time.'], slow: ['Too slow to come out again.', 'Flick faster.'] }[why] || ['Straight to the bottom.', 'Low, flat and fast.'];
  const what = `${count(n)}, ${Math.round(t.metres)} metres.`;
  const help = why === 'tipped' ? 'It tipped over: bend the flick, that is spin.' : why === 'nose' ? 'Its nose dug in: a little higher.' : t.angle > 9 ? 'Flatter, and it goes on.' : t.speed < 13 ? 'Faster, and it goes on.' : t.spin < 7.6 ? 'Bend the flick a little: more spin.' : n > 13 ? 'Hardly anybody does that.' : 'That was a good one.';
  return [what, place === 0 && !first ? 'Your best so far.' : help];
}
