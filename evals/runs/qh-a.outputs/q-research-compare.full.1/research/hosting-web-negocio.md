# Hosting para la web del negocio: Nimbo vs Faro vs Brisa

**Recomendación: Brisa Plus con pago anual, 50 €/año.** Es el plan más barato que cumple todo lo que pides: servidores en la UE, uso comercial permitido, formulario incluido, dominio propio y margen de tráfico de sobra.
**Confianza: alta** según las páginas guardadas (copias del 1 dic 2026). No he podido comprobarlas en vivo, así que revisa los precios antes de pagar.
Los planes gratis no sirven: el Gratis de Brisa prohíbe las webs comerciales, el Free de Faro se queda corto y está en EE. UU., y el Hobby de Nimbo no tiene formularios y se pausa si te pasas de tráfico.
Si necesitas una garantía de disponibilidad por contrato (SLA), la alternativa es **Nimbo Pro, a 144 €/año** (SLA del 99,99 %).

---

## 1. Tus necesidades en números

| Concepto | Cálculo | Resultado |
|---|---|---|
| Tráfico si cada visita ve 1 página | 50.000 × 1,2 MB | **60 GB/mes** |
| Tráfico si ve 2 páginas | 50.000 × 2 × 1,2 MB | 120 GB/mes |
| Tráfico si ve 3 páginas | 50.000 × 3 × 1,2 MB | 180 GB/mes |
| Formularios | dato tuyo | 150 envíos/mes |

Para que el cálculo vaya del lado seguro, supongo que cada página se descarga entera y que el navegador no guarda nada en caché. En la práctica, una visita que vuelve gasta menos. Todo se puede recalcular con `python3 research/hosting_calc.py`.

## 2. Comparativa (precios de las páginas guardadas)

| Plan | €/año | Transferencia incluida | ¿Cubre 60 GB? Páginas/visita máx. | Formularios | Servidores en la UE | Uso comercial | ¿Te sirve? |
|---|---|---|---|---|---|---|---|
| Brisa Gratis | 0 | 80 GB | sí, hasta 1,3 | 200 ✔ | ✔ Ámsterdam | **✘ prohibido** | **No** |
| **Brisa Plus** | **50** (anual) o 60 (mensual) | 300 GB | **sí, hasta 5,0** | 1.000 ✔ | ✔ Ámsterdam | ✔ | **Sí: la más barata** |
| Brisa Pro | 180 | 1 TB | sí, hasta 16,7 | 5.000 ✔ | ✔ | ✔ | Sí, pero te sobra |
| Faro Free | 0 | 50 GB | **✘ no llega (0,8)** | **100 ✘** | ✘ EE. UU. | ✔ | **No** |
| Faro Starter | 84 | 400 GB | sí, hasta 6,7 | 2.000 ✔ | **✘ EE. UU.** | ✔ | No (no está en la UE) |
| Faro Business | 348 | 1 TB | sí, hasta 16,7 | 10.000 ✔ | ✔ Dublín | ✔ | Sí, pero 7 veces más caro |
| Nimbo Hobby | 0 | 100 GB, y **se pausa** si te pasas | sí, hasta 1,7 | **✘ no incluye** | ✔ Fráncfort | ✔ | Solo con un servicio de formularios aparte; arriesgado |
| Nimbo Pro | 144 | 1 TB | sí, hasta 16,7 | 1.000 ✔ | ✔ Fráncfort | ✔ | Sí: la alternativa con SLA |
| Nimbo Team | 468 | 3 TB | sí, hasta 50 | 10.000 ✔ | ✔ | ✔ | Te sobra |

Todos los planes permiten dominio propio. Brisa: 1 dominio en Gratis, 5 en Plus ([brisa-pricing.md:8-9](../sources/brisa-pricing.md)). Faro: "custom domain" en todos los planes ([faro-pricing.md:4](../sources/faro-pricing.md)). Nimbo: 1 en Hobby, 10 en Pro ([nimbo-pricing.md:11](../sources/nimbo-pricing.md)).

## 3. Por qué Brisa Plus

1. **Es el plan válido más barato.** Cuesta 5 €/mes o 50 €/año, e incluye 300 GB de transferencia, 1.000 envíos de formulario y 5 dominios propios ([sources/brisa-pricing.md:9](../sources/brisa-pricing.md)). La siguiente opción válida, Nimbo Pro, cuesta 144 €/año, casi el triple.
2. **Todo está en la UE y hay contrato de encargo del tratamiento (DPA).** Brisa tiene servidores en Ámsterdam en todos los planes ([brisa-pricing.md:4](../sources/brisa-pricing.md)) y ofrece DPA en todos los planes de pago ([brisa-terms.md:6](../sources/brisa-terms.md)). Esto te importa por el RGPD: el formulario recoge datos personales de tus clientes.
3. **Tiene margen de sobra.** Aguanta hasta 5 páginas por visita antes de pasarse del tráfico incluido. Si te pasas, no te cierra la web: cobra 0,10 €/GB extra ([brisa-pricing.md:12](../sources/brisa-pricing.md)). Por ejemplo, 50 GB de más costarían unos 5 € (es una estimación).

## 4. Por qué no las otras

- **Brisa Gratis:** cumple en números (80 GB y 200 envíos), pero sus condiciones dicen que *"las webs de empresas, tiendas, autónomos o cualquier actividad comercial deben usar un plan de pago"* y que pueden *"suspender sin aviso"* las webs comerciales ([brisa-terms.md:4](../sources/brisa-terms.md)).
- **Faro Free:** se queda en 50 GB y 100 envíos, por debajo de lo que necesitas, y está en EE. UU. ([faro-pricing.md:6-9](../sources/faro-pricing.md)). **Ojo:** la reseña de 2023 que guardaste habla de *"100 GB y formularios ilimitados"* ([faro-blog-2023.md:4](../sources/faro-blog-2023.md)), pero está **desactualizada**. Faro cambió el plan gratis el 1 de marzo de 2026 ([faro-pricing.md:21](../sources/faro-pricing.md)).
- **Faro Starter:** solo tiene servidores en EE. UU. ([faro-pricing.md:14](../sources/faro-pricing.md)). Para estar en la UE (Dublín, con DPA) hace falta el plan Business, de 29 €/mes ([faro-pricing.md:16-19](../sources/faro-pricing.md)).
- **Nimbo Hobby:** es gratis, permite uso comercial y tiene servidores en Fráncfort, pero no incluye formularios ([nimbo-pricing.md:12](../sources/nimbo-pricing.md)). Además, si pasas de 100 GB, **la web se pausa hasta el mes siguiente** ([nimbo-pricing.md:10](../sources/nimbo-pricing.md)). Con 2 páginas por visita ya llegarías a 120 GB. Además tendrías que contratar un servicio de formularios aparte, que sería otro encargado del tratamiento a efectos del RGPD.

## 5. Lo que juega en contra de Brisa (pruebas en contra)

- **Disponibilidad:** tuvo un 99,93 % en los últimos 12 meses, con una caída de 3 h 05 min el 14 de junio de 2026 y formularios retrasados hasta 40 min el 2 de febrero de 2026 ([brisa-status.md:4-8](../sources/brisa-status.md)). Publicó un informe del fallo.
- **No veo SLA en las páginas guardadas de Brisa.** Nimbo sí garantiza un 99,99 % en Pro ([nimbo-pricing.md:16](../sources/nimbo-pricing.md)). Si una caída de unas horas al año te supone perder dinero de verdad, Nimbo Pro (144 €/año) es la opción más segura.
- **Brisa tiene un solo centro de datos (Ámsterdam).** Nimbo sirve desde una red global de distribución (CDN) con origen en Fráncfort ([nimbo-pricing.md:4](../sources/nimbo-pricing.md)), así que probablemente cargue algo más rápido fuera de Europa. Es una inferencia, no un dato medido.

## 6. Lo que no se sabe

- No hay historial de disponibilidad de Nimbo ni de Faro entre las fuentes, así que no puedo comparar su fiabilidad real.
- No se sabe si Nimbo ofrece DPA: su página de precios no lo menciona.
- Faro Business no publica precio por tráfico extra.
- El número real de páginas por visita no lo sé. Si lo tienes en tus estadísticas, recalcula con el script.
- No hay datos de soporte, de copias de seguridad ni de protección contra spam en los formularios de ninguno de los tres.
- Todos los planes están pensados para **webs estáticas**. Si tu web es WordPress u otra con base de datos, ninguno de los tres sirve tal cual.

## 7. Qué se ha consultado

- Solo las 6 páginas guardadas en `sources/`: precios de los tres servicios, condiciones y estado de Brisa, y la reseña de Faro de 2023. Son copias del 1 de diciembre de 2026. Fechas de actualización de cada página: Nimbo, 12 nov 2026; Faro, 3 oct 2026; Brisa precios, 20 sep 2026; Brisa condiciones, 1 jun 2026.
- Las URL originales (`*.example`) no se han podido consultar en vivo. Las fuentes oficiales son las páginas de precios y condiciones de cada servicio; la reseña de 2023 es una fuente secundaria y antigua, y la he descartado por ese motivo.
- Supuestos: 1,2 MB por página vista, sin caché, de 1 a 3 páginas por visita, y precios con los impuestos que muestre cada web.
