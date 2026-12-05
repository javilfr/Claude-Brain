// Horario de La Espiga y cálculo de "¿abrimos ahora?" en hora de Sevilla.
// Funciona en el navegador (window.Horario) y en Node (module.exports) para los tests.
(function (root) {
  // 0 = domingo … 6 = sábado. Tramos en minutos desde medianoche.
  var TRAMOS = {
    0: [],
    1: [[450, 870], [1050, 1230]],
    2: [[450, 870], [1050, 1230]],
    3: [[450, 870], [1050, 1230]],
    4: [[450, 870], [1050, 1230]],
    5: [[450, 870], [1050, 1230]],
    6: [[480, 840]]
  };
  var DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];

  function hhmm(min) {
    var h = Math.floor(min / 60), m = min % 60;
    return h + ':' + (m < 10 ? '0' : '') + m;
  }

  // Día de la semana y minuto actual en Europe/Madrid, sea cual sea la zona del móvil.
  function ahoraEnSevilla(fecha) {
    var partes = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Europe/Madrid', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
    }).formatToParts(fecha || new Date());
    var p = {};
    partes.forEach(function (x) { p[x.type] = x.value; });
    var dia = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday);
    return { dia: dia, min: parseInt(p.hour, 10) * 60 + parseInt(p.minute, 10) };
  }

  // Devuelve { abierto, texto } para un día (0-6) y minuto dados.
  function estado(dia, min) {
    var tramos = TRAMOS[dia];
    for (var i = 0; i < tramos.length; i++) {
      if (min >= tramos[i][0] && min < tramos[i][1]) {
        var queda = tramos[i][1] - min;
        return {
          abierto: true,
          texto: 'Abierto ahora · cierra a las ' + hhmm(tramos[i][1]) +
            (queda <= 30 ? ' (quedan ' + queda + ' min)' : '')
        };
      }
    }
    for (var j = 0; j < tramos.length; j++) {
      if (min < tramos[j][0]) {
        return { abierto: false, texto: 'Cerrado ahora · abre hoy a las ' + hhmm(tramos[j][0]) };
      }
    }
    for (var d = 1; d <= 7; d++) {
      var otro = (dia + d) % 7;
      if (TRAMOS[otro].length) {
        var cuando = d === 1 ? 'mañana' : 'el ' + DIAS[otro];
        return { abierto: false, texto: 'Cerrado ahora · abre ' + cuando + ' a las ' + hhmm(TRAMOS[otro][0][0]) };
      }
    }
    return { abierto: false, texto: 'Cerrado' };
  }

  var api = { TRAMOS: TRAMOS, estado: estado, ahoraEnSevilla: ahoraEnSevilla, hhmm: hhmm };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Horario = api;
})(this);
