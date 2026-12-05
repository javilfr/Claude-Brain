# Hosting para la web del negocio: Nimbo vs Faro vs Brisa

**Recomendación: Brisa Plus, pagado al año (50 €/año ≈ 4,17 €/mes).** Es el plan más barato que cumple todo: uso comercial permitido, servidores en la UE, contrato de encargo (DPA), formulario incluido y margen de tráfico de sobra.
**Confianza: alta** sobre los datos de precios y condiciones (páginas oficiales copiadas el 1 dic 2026); **media** sobre el tráfico real, que depende de cuántas páginas ve cada visita.
Lo que **no** conviene: el plan Gratis de Brisa (prohíbe webs de negocio), Faro (en la UE solo con Business, a 29 €/mes) y Nimbo Gratis (no trae formulario y pausa la web si te pasas de 100 GB).

## Tu consumo estimado (cálculo, no dato de fuente)

- 50.000 visitas × 1,2 MB = **60 GB/mes**, suponiendo 1 página por visita.
- Si cada visita ve 2 páginas: 120 GB; con 3: 180 GB. (La caché del navegador reduce algo esto en visitas que repiten.)
- Formulario: 150 envíos/mes.
- Supuesto: el dominio ya lo tienes registrado aparte; ningún plan dice incluir el registro del dominio, solo poder usarlo.

## Comparativa

| | Brisa Plus | Nimbo Hobby (gratis) | Nimbo Pro | Faro Starter | Faro Business |
|---|---|---|---|---|---|
| Precio | 5 €/mes o **50 €/año** | 0 € | 12 €/mes | 7 €/mes | 29 €/mes |
| Tráfico incluido | 300 GB | 100 GB | 1 TB | 400 GB | 1 TB |
| Si te pasas | 0,10 €/GB | **web pausada hasta el mes siguiente** | 0,15 €/GB | 0,20 €/GB | no indicado |
| Formularios/mes | 1.000 | **ninguno** | 1.000 | 2.000 | 10.000 |
| Servidores UE | Sí (Ámsterdam) | Sí (Frankfurt) | Sí (Frankfurt) | **No (EE. UU.)** | Sí (Dublín) |
| DPA (contrato RGPD) | Sí | no indicado | no indicado | no indicado | Sí |
| Uso comercial | Sí | Sí | Sí | Sí | Sí |
| Páginas por visita que aguanta sin coste extra | 5 | 1,6 | 16 | 6,6 | 16 |

Fuentes: `sources/brisa-pricing.md:4-12`, `sources/brisa-terms.md:4-6`, `sources/nimbo-pricing.md:4-16`, `sources/faro-pricing.md:4-21`. La última fila es cálculo (tráfico incluido ÷ 60 GB).

## Por qué Brisa Plus

1. **Es el más barato que cumple todo.** 50 €/año frente a 144 €/año de Nimbo Pro y 348 €/año de Faro Business, los otros dos que ofrecen UE + formulario sin depender de terceros (`sources/brisa-pricing.md:9`, `sources/nimbo-pricing.md:8`, `sources/faro-pricing.md:16`).
2. **UE y RGPD cubiertos.** Todos los datos en Ámsterdam y DPA en todos los planes de pago (`sources/brisa-terms.md:6`). Importa porque el formulario recoge datos personales de tus clientes.
3. **Margen de tráfico.** 300 GB = 5 veces tu estimación; aunque te pases, el exceso cuesta 0,10 €/GB y la web no se apaga (`sources/brisa-pricing.md:9,12`).

## Por qué no las otras

- **Brisa Gratis**: los números encajan (80 GB, 200 envíos) pero las condiciones lo reservan a proyectos personales sin fines comerciales y Brisa "puede suspender sin aviso las webs comerciales" (`sources/brisa-terms.md:4`). Riesgo de que tu web desaparezca de un día para otro.
- **Nimbo Hobby (gratis)**: permite uso comercial y está en Frankfurt, pero no tiene formulario (`sources/nimbo-pricing.md:12`): necesitarías otro servicio aparte, quizá fuera de la UE. Además 100 GB solo cubre 1,6 páginas por visita, y si te pasas la web queda **pausada hasta el mes siguiente** (`sources/nimbo-pricing.md:10`). No menciona DPA.
- **Nimbo Pro (12 €/mes)**: buena opción si la disponibilidad es crítica: es el único con SLA del 99,99 % (`sources/nimbo-pricing.md:16`). Cuesta casi 3 veces Brisa Plus.
- **Faro Free**: no te llega: 50 GB < 60 GB y 100 envíos < 150 (`sources/faro-pricing.md:7-8`). Servidores en EE. UU.
- **Faro Starter (7 €/mes)**: servidores en EE. UU. (`sources/faro-pricing.md:14`); la UE solo llega con Business a 29 €/mes (`sources/faro-pricing.md:19`).

## Evidencia en contra y riesgos

- **Disponibilidad de Brisa**: 99,93 % en los últimos 12 meses (≈ 6 h caídas al año, cálculo), con una caída de 3 h 05 min el 14 jun 2026 y formularios retrasados hasta 40 min el 2 feb 2026 (`sources/brisa-status.md:4-8`). Brisa no publica SLA. Para una web de negocio pequeña suele ser aceptable; si no lo es, Nimbo Pro.
- **Reseña de Faro de 2023 desactualizada**: dice 100 GB y formularios ilimitados gratis (`sources/faro-blog-2023.md:4`), pero la página oficial actual da 50 GB y 100 envíos y avisa de que el plan gratuito cambió el 1 mar 2026 (`sources/faro-pricing.md:7-8,21`). Se descarta la reseña.
- Si tu web llegara a **más de 5 páginas por visita** (>300 GB), Brisa Plus empieza a cobrar 0,10 €/GB; a partir de ~400 GB/mes (cálculo: 5 € + 100 GB × 0,10 €) sale más a cuenta Brisa Pro (15 €/mes, 1 TB) (`sources/brisa-pricing.md:10`).

## Desconocidos

- Páginas por visita reales: mira tus estadísticas actuales; si son ≤ 5, Brisa Plus sobra.
- Si Nimbo y Faro Starter ofrecen DPA: sus páginas no lo dicen.
- Soporte, copias de seguridad y facilidad de migración: ninguna página copiada lo detalla.
- Si el plan anual de Brisa tiene permanencia o reembolso: no consta.

## Qué se consultó

Solo las páginas que guardaste en `sources/` (copias del 1 dic 2026): precios de Brisa (actualizada 20 sep 2026), condiciones de Brisa (1 jun 2026), estado de Brisa, precios de Faro (3 oct 2026), precios de Nimbo (12 nov 2026) y una reseña de Faro de abril 2023 (fuente secundaria, desactualizada). No se consultó la web en vivo: los dominios de las copias (`*.example`) no son accesibles, así que los enlaces originales no se pudieron comprobar.
