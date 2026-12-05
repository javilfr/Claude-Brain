# Decisions

One line per decision made without asking you. To reverse one, write `OVERTURNED:` and what you want instead on the line below it, or say so in chat.

| # | Date | Decision | Why | Status |
|---|---|---|---|---|
| 1 | 2026-12-05 | Sin dependencias ni build: `index.html` + `game.js` en canvas puro | Abre en cualquier móvil y se publica tal cual en GitHub Pages | active |
| 2 | 2026-12-05 | Control por arrastre relativo (no "teletransporte" al dedo) | El dedo no tapa la nave y no hay saltos al tocar | active |
| 3 | 2026-12-05 | Puntos = objetos esquivados; dificultad sube durante 60 s y luego se estabiliza | Simple de entender, partidas cortas | active |
| 4 | 2026-12-05 | Pausa automática al cambiar de app o bloquear; tras morir, 0,7 s sin aceptar toques | Evita perder la partida o reiniciar sin querer | active |
| 5 | 2026-12-05 | Récord en `localStorage` (clave `esquiva.record`); en modo privado dura la sesión | Es "guardado en el teléfono" sin cuentas ni servidor | active |
