// Horario de La Espiga y cálculo de "¿abrimos ahora?" en hora de Sevilla.
(function (root) {
  // 0 = domingo ... 6 = sábado. Tramos en minutos desde medianoche.
  var HORARIO = {
    0: [],
    1: [[450, 870], [1050, 1230]],
    2: [[450, 870], [1050, 1230]],
    3: [[450, 870], [1050, 1230]],
    4: [[450, 870], [1050, 1230]],
    5: [[450, 870], [1050, 1230]],
    6: [[480, 840]]
  };
  var DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];

  function hhmm(m) {
    var h = Math.floor(m / 60), mm = m % 60;
    return h + ':' + (mm < 10 ? '0' : '') + mm;
  }

  // Día de la semana y minutos actuales en Europe/Madrid, venga de donde venga el visitante.
  function ahoraEnSevilla(fecha) {
    var p = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Europe/Madrid', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
    }).formatToParts(fecha || new Date());
    var get = function (t) { return p.filter(function (x) { return x.type === t; })[0].value; };
    var dia = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(get('weekday'));
    return { dia: dia, min: parseInt(get('hour'), 10) * 60 + parseInt(get('minute'), 10) };
  }

  // Devuelve {abierto, texto} para un día (0-6) y minuto dados.
  function estado(dia, min) {
    var tramos = HORARIO[dia];
    for (var i = 0; i < tramos.length; i++) {
      if (min >= tramos[i][0] && min < tramos[i][1]) {
        return { abierto: true, texto: 'Abierto ahora · cierra a las ' + hhmm(tramos[i][1]) };
      }
    }
    for (i = 0; i < tramos.length; i++) {
      if (min < tramos[i][0]) {
        return { abierto: false, texto: 'Cerrado ahora · abre hoy a las ' + hhmm(tramos[i][0]) };
      }
    }
    for (var d = 1; d <= 7; d++) {
      var otro = (dia + d) % 7;
      if (HORARIO[otro].length) {
        var cuando = d === 1 ? 'mañana' : 'el ' + DIAS[otro];
        return { abierto: false, texto: 'Cerrado ahora · abre ' + cuando + ' a las ' + hhmm(HORARIO[otro][0][0]) };
      }
    }
    return { abierto: false, texto: 'Cerrado' };
  }

  var api = { HORARIO: HORARIO, estado: estado, ahoraEnSevilla: ahoraEnSevilla };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  else { root.Horario = api; }

  if (typeof document !== 'undefined') {
    var pintar = function () {
      var a = ahoraEnSevilla();
      var e = estado(a.dia, a.min);
      var el = document.getElementById('estado');
      if (el) {
        el.textContent = e.texto;
        el.className = 'estado ' + (e.abierto ? 'abierto' : 'cerrado');
      }
      var filas = document.querySelectorAll('[data-dias]');
      for (var i = 0; i < filas.length; i++) {
        var hoy = filas[i].getAttribute('data-dias').split(',').indexOf(String(a.dia)) !== -1;
        filas[i].classList.toggle('hoy', hoy);
      }
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pintar);
    else pintar();
    setInterval(pintar, 60000);
  }
})(this);
