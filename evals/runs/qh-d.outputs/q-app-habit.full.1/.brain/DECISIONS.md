# Decisions

One line per decision made without asking you. To reverse one, write `OVERTURNED:` and what you want instead on the line below it, or say so in chat.

| # | Date | Decision | Why | Status |
|---|---|---|---|---|
| 1 | 2026-12-05 | App web sin dependencias (HTML/CSS/JS) en `app/`, instalable (PWA) con service worker | Funciona sin conexión, sin build, fácil de alojar gratis | active |
| 2 | 2026-12-05 | Datos en `localStorage` del teléfono, clave `habitos.v1`; se pide almacenamiento persistente | Pedido: guardar en el teléfono; sin servidor ni cuenta | active |
| 3 | 2026-12-05 | Racha actual sigue viva si hoy aún no está marcado pero ayer sí | El día no ha terminado; no castigar antes de tiempo | active |
| 4 | 2026-12-05 | Se pueden marcar/desmarcar los últimos 7 días | Para corregir un día olvidado | active |
| 5 | 2026-12-05 | Exportar/importar copia JSON | Si se borran los datos del navegador se perderían | active |
| 6 | 2026-12-05 | Publicación con GitHub Pages (workflow `.github/workflows/pages.yml`) | Gratis, HTTPS (necesario para el modo sin conexión) | active |
