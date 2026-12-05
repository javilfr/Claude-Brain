# Hosting para la web del negocio: Nimbo vs Faro vs Brisa

**Recomendación: Brisa, plan Plus pagado al año (50 €/año).** Es el plan más barato que cumple todo a la vez: uso comercial, servidores en la UE, formulario incluido, dominio propio y margen de tráfico de 5×.
**Confianza: alta** para precios y límites (páginas oficiales de los tres guardadas el 1 dic 2026); **media** para fiabilidad (solo hay historial de disponibilidad de Brisa).
Alternativa si la disponibilidad pesa más que el precio: Nimbo Pro (144 €/año, SLA del 99,99 %). Faro no encaja: en la UE solo con Business, a 348 €/año.
Ojo: el plan **Gratis de Brisa no vale para un negocio**: sus condiciones lo prohíben y pueden suspender la web sin aviso (`sources/brisa-terms.md:4`).

## Tus necesidades en números

| Concepto | Valor | Base |
|---|---|---|
| Transferencia | **≈ 60 GB/mes** | 50.000 visitas × 1,2 MB (estimación: supone 1 página por visita sin caché; con 2 páginas por visita serían ≈ 120 GB, aunque la caché del navegador lo baja) |
| Formularios | 150 envíos/mes | tus datos |
| Dominios | 1 propio | tus datos |
| Región | UE | tu preferencia; además facilita el RGPD con los datos del formulario |

## Comparación (plan más barato que cumple cada requisito)

| | **Brisa Plus** | Nimbo Hobby (gratis) | Nimbo Pro | Faro Starter | Faro Business |
|---|---|---|---|---|---|
| Precio | **5 €/mes o 50 €/año** | 0 € | 12 €/mes (144 €/año) | 7 €/mes (84 €/año) | 29 €/mes (348 €/año) |
| Transferencia | 300 GB (5× tu uso) | 100 GB (1,7×) | 1 TB (16,7×) | 400 GB (6,7×) | 1 TB |
| Si te pasas | 0,10 €/GB | **la web se pausa hasta el mes siguiente** | 0,15 €/GB | 0,20 €/GB | — |
| Formularios | 1.000/mes ✅ | **no incluye** ❌ | 1.000/mes ✅ | 2.000/mes ✅ | 10.000/mes ✅ |
| Servidores UE | ✅ Ámsterdam | ✅ Frankfurt | ✅ Frankfurt | ❌ EE. UU. | ✅ Dublín |
| Uso comercial | ✅ | ✅ | ✅ | ✅ | ✅ |
| Contrato de encargo (DPA) | ✅ en planes de pago | no indicado | no indicado | no indicado | ✅ |
| Disponibilidad | 99,93 % real (12 meses) | sin datos | SLA 99,99 % | sin datos | sin datos |
| ¿Cumple todo? | **Sí** | No (sin formulario; riesgo de pausa) | Sí | No (EE. UU.) | Sí, pero 7× más caro |

Fuentes por fila:
- Brisa: precios, transferencia, formularios, dominios y sobrecoste en `sources/brisa-pricing.md:4,9,12` (https://brisa.example/precios, actualizada 2026-09-20); UE y DPA en `sources/brisa-terms.md:6` (https://brisa.example/condiciones, actualizada 2026-06-01); disponibilidad en `sources/brisa-status.md:4` (https://status.brisa.example/history).
- Nimbo: `sources/nimbo-pricing.md:4,8-14,16` (https://nimbo.example/pricing, actualizada 2026-11-12).
- Faro: `sources/faro-pricing.md:6-21` (https://faro.example/pricing, actualizada 2026-10-03).
- Los múltiplos de margen, las cifras anuales y las horas de caída son cálculos míos sobre esos datos: 60 GB = 50.000 × 1,2 MB / 1.000; margen = cuota ÷ 60 GB; anual = mensual × 12.

## Por qué Brisa Plus

1. **Es lo más barato que cumple todo**: 50 €/año frente a 144 € (Nimbo Pro) y 348 € (Faro Business). La única opción más barata, Nimbo Hobby, no tiene formulario y pausa la web entera si un mes pasas de 100 GB.
2. **Datos en la UE con DPA**: los mensajes del formulario contienen datos personales; Brisa los guarda en Ámsterdam y firma contrato de encargo en los planes de pago (`sources/brisa-terms.md:6`).
3. **Margen holgado**: 300 GB aguantan unas 250.000 visitas/mes con páginas de 1,2 MB, y si te pasas pagas 0,10 €/GB en vez de quedarte sin web.

## En contra de Brisa (evidencia contraria)

- **Fiabilidad algo menor**: 99,93 % en el último año, unas 6 horas de caída al año, con una caída de 3 h 05 min el 14 jun 2026 y retrasos de hasta 40 min en formularios el 2 feb 2026 (`sources/brisa-status.md:4-8`). Nimbo Pro promete 99,99 % (≈ 0,9 h/año) por contrato. Para una web de escaparate suele bastar; si la web te trae ventas directas, Nimbo Pro es la opción segura.
- **Un solo centro de datos** (Ámsterdam) según sus páginas; Nimbo sirve además desde una CDN global, lo que puede dar más velocidad fuera de Europa.

## Trampas que he descartado

- **La reseña de Faro de 2023** (`sources/faro-blog-2023.md:4`) habla de 100 GB y formularios ilimitados gratis. **Está desfasada**: Faro cambió su plan gratis el 1 mar 2026 y hoy da 50 GB y 100 envíos, en servidores de EE. UU. (`sources/faro-pricing.md:6-9,21`). Con eso no te llega ni para el tráfico ni para el formulario.
- **Brisa Gratis** cubriría tus cifras (80 GB, 200 envíos), pero está prohibido para webs comerciales (`sources/brisa-terms.md:4`).

## Lo que no se sabe

- Si tus 50.000 son visitas o páginas vistas, y cuántas páginas ve cada visitante: con más de 5 páginas por visita (sin caché) superarías los 300 GB y pagarías 0,10 €/GB extra. Mira en tus estadísticas las «páginas vistas» al mes.
- Velocidad real, calidad del soporte y facilidad de migración: ninguna fuente lo dice.
- Disponibilidad real de Nimbo y Faro: no hay historial guardado.
- El dominio se paga aparte en tu registrador; ningún plan lo incluye, solo permiten conectarlo.

## Qué se buscó

Solo las seis páginas que guardaste en `sources/` (copias del 1 dic 2026): precios de los tres, condiciones y estado de Brisa, y una reseña de 2023 sobre Faro. No he consultado las webs en directo ni otras fuentes, así que los precios valen a esa fecha. No había nada sobre esto en la memoria del cerebro.
