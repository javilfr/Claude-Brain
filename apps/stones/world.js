// Where a stone that is so far out and so high above the water stands in the picture. The lake is looked at from the shore, 98 metres of water
// between here and the house; the numbers are read off the two drawings: her feet, her hand, the line of the far shore.
export const VIEWS = {
  phone: { horizon: 324, eye: 2.945, lens: 434, middle: 195, hand: [137.5, 470], near: 6, aim: 18 },
  desk: { horizon: 381, eye: 2.69, lens: 607, middle: 720, hand: [421.7, 553.5], near: 6.03, aim: 31.5 },
};
export const HAND = 0.95; // metres above the water

export function place(view, s, h, curl = 0) {
  const c = VIEWS[view.split('-')[0]], a = (c.aim * Math.PI) / 180;
  const z = c.near + s * Math.cos(a), x = ((c.hand[0] - c.middle) * c.near) / c.lens + s * Math.sin(a) + curl;
  return { x: c.middle + (c.lens * x) / z, y: c.horizon + (c.lens * (c.eye - h)) / z, water: c.horizon + (c.lens * c.eye) / z, metre: c.lens / z, z };
}
