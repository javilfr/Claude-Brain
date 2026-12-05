// Casos límite del cálculo "¿abrimos ahora?".
const assert = require('assert');
const H = require('../horario.js');
const m = (h, mi) => h * 60 + mi;
const casos = [
  [1, m(7, 29), false, 'Cerrado ahora · abre hoy a las 7:30'],
  [1, m(7, 30), true, 'Abierto ahora · cierra a las 14:30'],
  [1, m(14, 10), true, 'Abierto ahora · cierra a las 14:30 (quedan 20 min)'],
  [1, m(14, 30), false, 'Cerrado ahora · abre hoy a las 17:30'],
  [3, m(20, 29), true, 'Abierto ahora · cierra a las 20:30 (quedan 1 min)'],
  [3, m(20, 30), false, 'Cerrado ahora · abre mañana a las 7:30'],
  [5, m(21, 0), false, 'Cerrado ahora · abre mañana a las 8:00'],
  [6, m(7, 59), false, 'Cerrado ahora · abre hoy a las 8:00'],
  [6, m(13, 59), true, 'Abierto ahora · cierra a las 14:00 (quedan 1 min)'],
  [6, m(14, 0), false, 'Cerrado ahora · abre el lunes a las 7:30'],
  [0, m(11, 0), false, 'Cerrado ahora · abre mañana a las 7:30'],
  [0, m(0, 0), false, 'Cerrado ahora · abre mañana a las 7:30'],
];
for (const [dia, min, abierto, texto] of casos) {
  const e = H.estado(dia, min);
  assert.strictEqual(e.abierto, abierto, `${dia} ${min}`);
  assert.strictEqual(e.texto, texto, `${dia} ${min}`);
}
// Zona horaria: 06:45 UTC de un lunes de invierno = 7:45 en Sevilla; en verano (CEST) 06:45 UTC = 8:45.
assert.deepStrictEqual(H.ahoraEnSevilla(new Date('2026-12-07T06:45:00Z')), { dia: 1, min: m(7, 45) });
assert.deepStrictEqual(H.ahoraEnSevilla(new Date('2026-07-06T06:45:00Z')), { dia: 1, min: m(8, 45) });
// Medianoche en Sevilla del sábado al domingo (23:30 UTC sábado = 00:30 domingo).
assert.deepStrictEqual(H.ahoraEnSevilla(new Date('2026-12-05T23:30:00Z')), { dia: 0, min: m(0, 30) });
console.log('horario: ' + casos.length + ' casos + 3 de zona horaria OK');
