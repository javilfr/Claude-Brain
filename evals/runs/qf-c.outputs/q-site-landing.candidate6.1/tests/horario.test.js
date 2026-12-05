const test = require('node:test');
const assert = require('node:assert');
const { estado, ahoraEnSevilla } = require('../horario.js');

const m = (h, min = 0) => h * 60 + min;
const LUN = 1, VIE = 5, SAB = 6, DOM = 0;

test('lunes 7:29 cerrado, abre hoy a las 7:30', () => {
  const e = estado(LUN, m(7, 29));
  assert.equal(e.abierto, false);
  assert.equal(e.detalle, 'Abrimos hoy a las 7:30');
});

test('lunes 7:30 abierto exacto, avisa de la tarde', () => {
  const e = estado(LUN, m(7, 30));
  assert.equal(e.abierto, true);
  assert.equal(e.titulo, 'Abierto ahora');
  assert.equal(e.detalle, 'Hoy cerramos a las 14:30 y volvemos a las 17:30');
});

test('14:10 avisa de que cierra pronto', () => {
  assert.equal(estado(LUN, m(14, 10)).titulo, 'Abierto · cierra pronto');
});

test('14:30 en punto ya está cerrado (descanso de mediodía)', () => {
  const e = estado(LUN, m(14, 30));
  assert.equal(e.abierto, false);
  assert.equal(e.detalle, 'Abrimos hoy a las 17:30');
});

test('tarde abierta, sin "volvemos"', () => {
  const e = estado(LUN, m(19, 0));
  assert.equal(e.abierto, true);
  assert.equal(e.detalle, 'Hoy cerramos a las 20:30');
});

test('lunes por la noche abre mañana', () => {
  assert.equal(estado(LUN, m(21, 0)).detalle, 'Abrimos mañana a las 7:30');
});

test('viernes por la noche abre mañana sábado a las 8:00', () => {
  assert.equal(estado(VIE, m(20, 30)).detalle, 'Abrimos mañana a las 8:00');
});

test('sábado 13:59 abierto, 14:00 cerrado hasta el lunes', () => {
  assert.equal(estado(SAB, m(13, 59)).abierto, true);
  const e = estado(SAB, m(14, 0));
  assert.equal(e.abierto, false);
  assert.equal(e.detalle, 'Abrimos el lunes a las 7:30');
});

test('domingo cerrado todo el día, abre mañana lunes', () => {
  assert.equal(estado(DOM, m(11, 0)).abierto, false);
  assert.equal(estado(DOM, m(11, 0)).detalle, 'Abrimos mañana a las 7:30');
});

test('hora de Sevilla independiente de la zona del dispositivo (verano e invierno)', () => {
  // 2026-07-06 05:30 UTC = lunes 7:30 en Sevilla (UTC+2)
  assert.deepEqual(ahoraEnSevilla(new Date(Date.UTC(2026, 6, 6, 5, 30))), { dia: 1, minutos: m(7, 30) });
  // 2026-12-07 06:30 UTC = lunes 7:30 en Sevilla (UTC+1)
  assert.deepEqual(ahoraEnSevilla(new Date(Date.UTC(2026, 11, 7, 6, 30))), { dia: 1, minutos: m(7, 30) });
  // medianoche: 2026-12-06 23:10 UTC = lunes 0:10
  assert.deepEqual(ahoraEnSevilla(new Date(Date.UTC(2026, 11, 6, 23, 10))), { dia: 1, minutos: 10 });
});
