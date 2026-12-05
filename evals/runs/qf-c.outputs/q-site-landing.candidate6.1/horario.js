/* Horario de Panadería La Espiga y cálculo de "¿abrimos ahora?".
   Funciona en el navegador (window.LaEspiga) y en Node (module.exports) para las pruebas. */
(function (root) {
  'use strict';

  // Minutos desde medianoche. Índice = día de la semana (0 domingo … 6 sábado).
  var LV = [[7 * 60 + 30, 14 * 60 + 30], [17 * 60 + 30, 20 * 60 + 30]];
  var HORARIO = [
    [],                          // domingo: cerrado
    LV, LV, LV, LV, LV,          // lunes a viernes
    [[8 * 60, 14 * 60]]          // sábado
  ];
  var DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
  var AVISO_CIERRE = 30; // minutos antes del cierre en que avisamos "cierra pronto"

  function hora(min) {
    var h = Math.floor(min / 60), m = min % 60;
    return h + ':' + (m < 10 ? '0' : '') + m;
  }

  // Día y minuto actuales en Sevilla, sea cual sea la zona horaria del móvil.
  function ahoraEnSevilla(fecha) {
    var partes = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Europe/Madrid', weekday: 'short',
      hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
    }).formatToParts(fecha || new Date());
    var p = {};
    partes.forEach(function (x) { p[x.type] = x.value; });
    var dia = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday);
    return { dia: dia, minutos: (parseInt(p.hour, 10) % 24) * 60 + parseInt(p.minute, 10) };
  }

  // dia: 0-6, minutos: 0-1439. Devuelve { abierto, titulo, detalle }.
  function estado(dia, minutos) {
    var tramos = HORARIO[dia];
    for (var i = 0; i < tramos.length; i++) {
      var t = tramos[i];
      if (minutos >= t[0] && minutos < t[1]) {
        var queda = t[1] - minutos;
        return {
          abierto: true,
          titulo: queda <= AVISO_CIERRE ? 'Abierto · cierra pronto' : 'Abierto ahora',
          detalle: 'Hoy cerramos a las ' + hora(t[1]) +
            (i + 1 < tramos.length ? ' y volvemos a las ' + hora(tramos[i + 1][0]) : '')
        };
      }
    }
    // Cerrado: buscar la próxima apertura (hoy más tarde o en los próximos 7 días).
    for (var d = 0; d < 8; d++) {
      var diaB = (dia + d) % 7;
      var lista = HORARIO[diaB];
      for (var j = 0; j < lista.length; j++) {
        if (d === 0 && lista[j][0] <= minutos) continue;
        var cuando = d === 0 ? 'hoy' : d === 1 ? 'mañana' : 'el ' + DIAS[diaB];
        return {
          abierto: false,
          titulo: 'Cerrado ahora',
          detalle: 'Abrimos ' + cuando + ' a las ' + hora(lista[j][0])
        };
      }
    }
    return { abierto: false, titulo: 'Cerrado ahora', detalle: '' };
  }

  var api = { HORARIO: HORARIO, DIAS: DIAS, hora: hora, estado: estado, ahoraEnSevilla: ahoraEnSevilla };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.LaEspiga = api;
})(this);
