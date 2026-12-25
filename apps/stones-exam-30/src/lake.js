// Where everything stands. The drawing, the game and the lake map all read it here. Metres along the lake from where you stand.
export const LAKE = {
  bank: { scale: 24, from: -16, to: 84, above: 300, below: 10 }, // points per metre of the far bank, and the picture's edges
  back: { width: 1700, height: 430 }, sun: [236, 249],
  beach: { width: 1000, height: 250 },
  near: 40,        // points per metre where the stone flies, seen from the hand; on a wide screen the whole flight has to fit: wide
  wide: 24,
  length: 78,
  lights: [[20.28, 52, 26], [20.28, 90, 16], [45.6, 46, 16], [46.7, 46, 16], [47.8, 46, 16], [50.1, 146, 14], [50.8, 146, 14]], // windows and lamps: metres, points above the water, reach
  places: [
    { x: 9, name: 'off the jetty', short: 'Jetty' },
    { x: 20, name: 'off the boathouse', short: 'Boathouse' },
    { x: 28.5, name: 'by the willow', short: 'Willow' },
    { x: 37, name: 'off the hayrack', short: 'Hayrack' },
    { x: 48, name: 'below the church', short: 'Church' },
    { x: 57.5, name: 'near the heron', short: 'Heron' },
    { x: 66, name: 'at the bridge', short: 'Bridge' },
    { x: 76, name: 'in the far reeds', short: 'Reeds' },
  ],
};
export const placeAt = (x) => (x < 4 ? 'at your feet' : LAKE.places.reduce((a, b) => (Math.abs(b.x - x) < Math.abs(a.x - x) ? b : a)).name);

// The stones of this beach. mass in grams, radius in centimetres, flat: 1 lies like a plate, 0 is a potato.
export const STONES = [
  { id: 'slate', name: 'Slate', mass: 125, radius: 4.6, flat: 1, note: 'thin and even', col: '#5f7185' },
  { id: 'tile', name: 'Roof tile', mass: 90, radius: 4.2, flat: 0.92, note: 'light, worn round by the lake', col: '#c4623f' },
  { id: 'granite', name: 'Granite', mass: 270, radius: 4.1, flat: 0.32, note: 'thick and heavy', col: '#c9bfb4' },
  { id: 'sandstone', name: 'Sandstone', mass: 150, radius: 4.7, flat: 0.82, note: 'flat, a little rough', col: '#d6a862' },
  { id: 'serpentine', name: 'Serpentine', mass: 185, radius: 4.6, flat: 0.9, note: 'smooth and heavy', col: '#3f7d63' },
  { id: 'limestone', name: 'Limestone', mass: 140, radius: 4.3, flat: 0.72, note: 'an ammonite in it', col: '#e6dcc3' },
  { id: 'gneiss', name: 'Gneiss', mass: 165, radius: 4.5, flat: 0.8, note: 'banded', col: '#9a93a0' },
  { id: 'jasper', name: 'Jasper', mass: 120, radius: 3.8, flat: 0.6, note: 'small and hard', col: '#a13d33' },
];
/** How a stone looks: half its width in points, and its thickness as a part of that, from its weight and its radius (2.55 g for each cubic centimetre). */
export const sizeOf = (s) => ({ w: 36 * (s.radius / 4.4) ** 2.1, thick: s.mass / (2.55 * Math.PI * s.radius ** 3) });
export const stoneOf = (id) => STONES.find((s) => s.id === id) || STONES[0];

/** Which of the four printings belongs to this moment: the light of a middle latitude, longer in summer. */
export function hourOf(date) {
  const day = (Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) - Date.UTC(date.getFullYear(), 0, 0)) / 864e5;
  const summer = -Math.cos(((day + 10) / 365) * 2 * Math.PI) * (date.getTimezoneOffset && isSouth() ? -1 : 1);
  const h = date.getHours() + date.getMinutes() / 60;
  const rise = 6.6 - summer * 0.8, set = 18.7 + summer * 1.3;
  if (h < rise - 0.6 || h > set + 0.7) return 'night';
  if (h < rise + 2.2) return 'morning';
  if (h > set - 1.6) return 'evening';
  return 'day';
}
/** Snow lies from December to February, in the south from June to August. */
export function seasonOf(date, south = isSouth()) { const m = date.getMonth(); return (south ? m > 4 && m < 8 : m > 10 || m < 2) ? 'winter' : 'summer'; }
/** The file of a plate: the summer printing carries only its hour, stones are the same all year. */
export const plate = (name, hour, season) => `${name}${season === 'winter' ? '-winter' : ''}-${hour}`;
export function isSouth() {
  try { return /^(Australia|Antarctica|America\/(Argentina|Santiago|Montevideo|Sao_Paulo|Asuncion|La_Paz|Lima)|Africa\/(Johannesburg|Maputo|Harare|Windhoek)|Pacific\/(Auckland|Fiji))/.test(Intl.DateTimeFormat().resolvedOptions().timeZone); } catch { return false; }
}

// The map of the lake. at(metres along, metres across towards the far bank) gives points on the plate, upright or wide.
// things: every place on it, the foot of its drawing on the shoreline at its true distance, and its name: where, and how it stands there ('right': it ends there; 'water': it lies on the lake).
export const CHART = {
  tall: { w: 640, h: 1010, s: 7.2, up: 62, q: 0.3, mid: 310, at: (m, a) => [392 - a * 7.2, 704 - m * 7.2],
    things: { jetty: [[224, 646], [219, 641], 'right'], boathouse: [[205, 577], [177, 564], 'right'], willow: [[222, 517], [196, 503], 'right'], hayrack: [[218, 452], [190, 440], 'right'], church: [[208, 376], [175, 367], 'right'], heron: [[233, 297], [220, 291], 'right'], bridge: [[190, 236], [182, 211]], reeds: [null, [300, 98]] } },
  wide: { w: 1700, h: 940, s: 12.6, up: 0, q: 0.66, mid: 0, at: (m, a) => [330 + m * 12.6, 560 - a * 12.6],
    things: { jetty: [[382, 288], [440, 263]], boathouse: [[582, 274], [582, 178]], willow: [[689, 272], [689, 174]], hayrack: [[796, 270], [796, 184]], church: [[936, 262], [906, 184]], heron: [[1066, 296], [1052, 275], 'right'], bridge: [[1161, 278], [1118, 219]], reeds: [null, [1258, 486], 'water'] } },
};
