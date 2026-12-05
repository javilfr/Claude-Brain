# Encuesta de satisfacción (octubre 2026)

**Los clientes premium están más satisfechos: 3,76 frente a 3,36 sobre 5 (+0,41 puntos; IC 95 % de +0,20 a +0,62; p = 0,0002).** La diferencia es clara y no se explica por azar, aunque es moderada (algo menos de media desviación típica).

![Satisfacción media por plan y por edad](satisfaccion.svg)

## Cifras clave

| | Media (1–5) | Respuestas |
|---|---|---|
| Basic | 3,36 | 225 |
| Premium | 3,76 | 160 |
| Todos | 3,52 | 403 |

- **Por edad:** 45–64 años es el grupo más satisfecho (3,69); 18–29 (3,38) y 30–44 (3,45) están por debajo. El grupo 65+ tiene solo 14 respuestas: su media (3,36) no es fiable.
- **NPS: −25,5.** Hay bastantes más detractores (0–6) que promotores (9–10). Es la cifra más preocupante de la encuesta.

## Limpieza de datos (según DICCIONARIO.md)

De 424 filas del export quedan **412 clientes**:
- 1 fila de totales (`TOTAL`) que no es una respuesta.
- 11 envíos repetidos: 8 clientes que respondieron dos veces (cuenta su último envío, como dice el diccionario) y 3 envíos idénticos por doble clic.
- 9 respuestas de satisfacción vacías, `N/A` o fuera de 1–5 (0, 6, 7): quedan fuera de las medias, no del recuento.
- 6 edades imposibles (vacía, 17, 150, 999, −1, texto): van al grupo `unknown`.
- Planes escritos de formas distintas (`Premium`, ` premium`, `BASIC`…) se unifican; 18 clientes en `trial` no entran en la comparación basic/premium.
- 4 valores de recomendación inválidos (vacío, 11, `N/A`, −3) quedan fuera del NPS.

## Cómo leerlo

- **Es una comparación, no una causa:** quien paga premium puede ser ya un cliente más contento o más implicado. Para saber si premium *mejora* la satisfacción haría falta comparar a los mismos clientes antes y después de cambiar de plan.
- **Método:** prueba t de Welch (no supone grupos del mismo tamaño ni la misma varianza; aquí 225 frente a 160).
- Quien responde a una encuesta no es una muestra al azar de todos los clientes.

## Repetirlo cada mes

```
python3 analyze.py encuesta_noviembre.csv
```

Escribe `results.json` con todas las cifras y regenera `satisfaccion.svg`. Solo usa la biblioteca estándar de Python.
