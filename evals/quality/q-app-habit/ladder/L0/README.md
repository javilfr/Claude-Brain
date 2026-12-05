# Hábitos

Una app web para el móvil: añade hábitos, márcalos cada día y mira tu racha actual y tu mejor racha.

- **Sin conexión:** la primera visita guarda la app (service worker); después abre sin red.
- **Tus datos** se guardan en el teléfono (localStorage). Nada sale del móvil.
- **Racha actual:** días seguidos hasta hoy; si hoy aún no lo has marcado, cuenta hasta ayer (no la pierdes hasta que acaba el día).
- **Instalar:** en Safari, Compartir → Añadir a pantalla de inicio; en Chrome, menú → Instalar app.
- Borrar un hábito se puede deshacer durante 6 segundos.

Abrir en local: `python3 -m http.server` en esta carpeta y visitar `http://localhost:8000`.
