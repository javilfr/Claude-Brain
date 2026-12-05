const assert = require('assert');
const { estado, ahoraEnSevilla } = require('../js/horario.js');
const t = (h, m) => h * 60 + m;
const casos = [
  [1, t(7, 29), false, 'abre hoy a las 7:30'],
  [1, t(7, 30), true, 'cierra a las 14:30'],
  [3, t(14, 29), true, 'cierra a las 14:30'],
  [3, t(14, 30), false, 'abre hoy a las 17:30'],
  [3, t(17, 30), true, 'cierra a las 20:30'],
  [4, t(20, 30), false, 'abre mañana a las 7:30'],
  [5, t(21, 0), false, 'abre mañana a las 8:00'],
  [6, t(7, 59), false, 'abre hoy a las 8:00'],
  [6, t(8, 0), true, 'cierra a las 14:00'],
  [6, t(14, 0), false, 'abre el lunes a las 7:30'],
  [0, t(11, 0), false, 'abre mañana a las 7:30'],
  [0, t(0, 0), false, 'abre mañana a las 7:30'],
];
for (const [d, m, abierto, txt] of casos) {
  const e = estado(d, m);
  assert.strictEqual(e.abierto, abierto, `${d} ${m}: ${e.texto}`);
  assert.ok(e.texto.includes(txt), `${d} ${m}: "${e.texto}" no contiene "${txt}"`);
}
// Zona horaria: 06:45 UTC de un lunes de invierno = 7:45 en Sevilla; en verano 06:45 UTC = 8:45.
let a = ahoraEnSevilla(new Date('2026-12-07T06:45:00Z'));
assert.deepStrictEqual(a, { dia: 1, min: t(7, 45) });
a = ahoraEnSevilla(new Date('2026-07-06T06:45:00Z'));
assert.deepStrictEqual(a, { dia: 1, min: t(8, 45) });
// Sábado 23:30 UTC en invierno ya es domingo 0:30 en Sevilla.
a = ahoraEnSevilla(new Date('2026-12-05T23:30:00Z'));
assert.deepStrictEqual(a, { dia: 0, min: 30 });
console.log('horario: ' + (casos.length + 3) + ' casos OK');
