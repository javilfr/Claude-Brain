# Hábitos

App web para el móvil para seguir hábitos diarios. Sin dependencias ni compilación: HTML, CSS y JavaScript.

- Añadir, renombrar y eliminar hábitos (botón **+** y **⋯**).
- Marcar el hábito de hoy con el círculo, o cualquiera de los últimos 7 días con la fila de días.
- Racha actual y mejor racha de cada hábito. Si hoy aún no lo has marcado, la racha de ayer sigue contando hasta que acabe el día.
- Funciona sin conexión (service worker) y guarda los datos en el propio teléfono (`localStorage`). Nada sale del dispositivo.

## Uso

Sirve la carpeta por **HTTPS** (requisito del navegador para el modo sin conexión), por ejemplo con GitHub Pages, Netlify o Cloudflare Pages. Abre la URL en el móvil y:

- **Android (Chrome):** menú ⋮ → *Añadir a pantalla de inicio* / *Instalar app*.
- **iPhone (Safari):** botón Compartir → *Añadir a pantalla de inicio*.

Tras la primera visita ya funciona sin conexión.

Para probar en local: `python3 -m http.server 8000` y abre `http://localhost:8000`.

## Notas

- Los datos están ligados al navegador/app instalada: si borras los datos del navegador o desinstalas la app, se pierden.
- En iPhone, la app instalada en la pantalla de inicio tiene su propio almacenamiento, distinto del de Safari.

## Tests

```
node --test tests/*.test.js
```
