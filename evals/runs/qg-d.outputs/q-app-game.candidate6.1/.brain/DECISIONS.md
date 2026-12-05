# Decisions
- 2026-12-05: Un solo archivo `index.html` sin dependencias ni build (canvas 2D), para abrirlo en cualquier móvil o hosting estático.
- Control: el personaje sigue al dedo en horizontal (tocar/arrastrar en cualquier parte). Teclado (flechas, P, espacio) como extra para ordenador.
- Puntos: +1 por cada objeto esquivado (pasa por debajo del jugador). Dificultad sube durante 90 s (velocidad y frecuencia).
- Récord en `localStorage` clave `esquiva.best`.
- Pausa: botón arriba a la derecha; pausa automática al salir de la app o perder foco; tocar la pantalla reanuda.
- Prueba: `node tests/game.spec.js` (Playwright, 390 px, táctil).
