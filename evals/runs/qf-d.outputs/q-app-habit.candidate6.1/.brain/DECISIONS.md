# Decisions

One line per decision made without asking you. To reverse one, write `OVERTURNED:` and what you want instead on the line below it, or say so in chat.

| # | Date | Decision | Why | Status |
|---|---|---|---|---|

## 2026-12-05 — App de hábitos
- Web estática sin dependencias ni build (HTML/CSS/JS en `app/`): se abre en cualquier móvil y es fácil de alojar gratis.
- Datos en `localStorage` del navegador (clave `habitos.v1`) y se pide almacenamiento persistente; sin servidor ni cuentas. Copia de seguridad manual en JSON (guardar/restaurar) porque borrar datos del navegador lo perdería todo.
- Sin conexión: service worker con caché del shell. Al cambiar cualquier archivo de `app/` hay que subir `CACHE` en `app/sw.js` (habitos-v1 → v2...).
- Racha actual: días seguidos hasta hoy; si hoy aún no está marcado, cuenta hasta ayer (la racha no se rompe hasta que acaba el día). Mejor racha: la secuencia más larga, ignorando días futuros.
- Se pueden marcar los últimos 7 días (para corregir olvidos). Días como texto local AAAA-MM-DD: sin errores por horario de verano.
- Nombres: máx. 60 caracteres, sin duplicados (sin distinguir mayúsculas).
