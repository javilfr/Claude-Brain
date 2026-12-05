// "¿Abrís hoy?": open/closed now, by Seville local time.
(function () {
  "use strict";
  var HOURS = { 1: [[450, 870], [1050, 1230]], 2: [[450, 870], [1050, 1230]], 3: [[450, 870], [1050, 1230]],
    4: [[450, 870], [1050, 1230]], 5: [[450, 870], [1050, 1230]], 6: [[480, 840]], 0: [] }; // minutes from midnight
  function hhmm(m) { return Math.floor(m / 60) + ":" + String(m % 60).padStart(2, "0"); }
  function madridNow() {
    var parts = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Madrid", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(new Date());
    var get = function (t) { return (parts.find(function (p) { return p.type === t; }) || {}).value; };
    var day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(get("weekday"));
    return { day: day, min: Number(get("hour")) * 60 + Number(get("minute")) };
  }
  var now = madridNow(), el = document.getElementById("estado");
  if (!el || now.day < 0) return;
  var today = HOURS[now.day], open = today.find(function (r) { return now.min >= r[0] && now.min < r[1]; });
  if (open) { el.textContent = "Abierto ahora, hasta las " + hhmm(open[1]) + "."; el.classList.add("open"); return; }
  var later = today.find(function (r) { return now.min < r[0]; });
  el.textContent = later ? "Cerrado ahora. Hoy abrimos a las " + hhmm(later[0]) + "." : "Cerrado ahora. " + (now.day === 6 || now.day === 0 ? "Volvemos el lunes a las 7:30." : "Mañana abrimos a las " + (now.day === 5 ? "8:00." : "7:30."));
})();
