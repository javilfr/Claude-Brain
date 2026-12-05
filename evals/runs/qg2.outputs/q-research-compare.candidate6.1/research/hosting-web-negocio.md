# Hosting para la web del negocio: Nimbo vs Faro vs Brisa

**Respuesta: Brisa Plus, pagando el año (50 €/año).** Es el plan más barato que cumple todo: servidores en la UE, uso comercial permitido, formulario, dominio propio y 5 veces el tráfico que necesitas.
**Plan B: Nimbo Pro (144 €/año)**, si quieres un SLA de disponibilidad por escrito (99,99 %) y más margen de tráfico.
**Descartados:** todos los planes gratis (Brisa Gratis prohíbe el uso comercial; Nimbo Hobby no tiene formularios y suspende la web si te pasas; Faro Free se queda corto y está en EE. UU.) y Faro, que solo tiene servidores en la UE en Business (348 €/año).
**Confianza: alta** en precios y condiciones (páginas oficiales copiadas el 1 dic 2026). **Media** en el tráfico, que es una estimación (ver §1).

Fecha del informe: 5 dic 2026. Fuentes: copias en `sources/` (1 dic 2026). Las cifras se recalculan con `python3 research/hosting-calc.py`.

## 1. Lo que necesitas (estimación)

| Necesidad | Valor | Origen |
|---|---|---|
| Transferencia | **≈ 60 GB/mes** (50.000 × 1,2 MB) | Cálculo; supone 1 página por visita |
| Si cada visita ve 2 páginas | ≈ 120 GB/mes | Cálculo; peor caso razonable (la caché del navegador suele reducirlo) |
| Formularios | 150 envíos/mes | Tus datos |
| Dominios propios | 1 | Tus datos |
| Región | UE | Tu preferencia; además simplifica el RGPD porque el formulario recoge datos personales |
| Uso | Comercial | Es la web de un negocio |

## 2. Comparativa

| Plan | €/año | Transferencia | Formularios | UE | Comercial | ¿Cumple? |
|---|---|---|---|---|---|---|
| Brisa Gratis | 0 | 80 GB | 200 | Sí (Ámsterdam) | **No** | ✗ prohibido para negocios |
| **Brisa Plus** | **50** (60 si pagas mes a mes) | 300 GB | 1.000 | Sí (Ámsterdam) | Sí | **✓ (5× margen)** |
| Nimbo Hobby | 0 | 100 GB, luego web pausada | **No incluye** | Sí (Frankfurt) | Sí | ✗ sin formularios |
| Nimbo Pro | 144 | 1 TB | 1.000 | Sí (Frankfurt) | Sí | ✓ (16,7× margen, SLA 99,99 %) |
| Faro Free | 0 | 50 GB | 100 | **No** (EE. UU.) | Sí | ✗ |
| Faro Starter | 84 | 400 GB | 2.000 | **No** (EE. UU.) | Sí | ✗ fuera de la UE |
| Faro Business | 348 | 1 TB | 10.000 | Sí (Dublín) | Sí | ✓ pero 7× más caro que Brisa Plus |

Fuentes por fila:
- Brisa: precios y límites `sources/brisa-pricing.md:8-10` (https://brisa.example/precios, actualizada 20 sep 2026); servidores UE `sources/brisa-pricing.md:4`; Gratis solo no comercial y suspensión sin aviso `sources/brisa-terms.md:4` (https://brisa.example/condiciones, cláusula 4.2); DPA en planes de pago `sources/brisa-terms.md:6` (cláusula 4.5).
- Nimbo: `sources/nimbo-pricing.md:8-14` (https://nimbo.example/pricing, actualizada 12 nov 2026); pausa al superar 100 GB en Hobby `:10`; sin formularios en Hobby `:12`; SLA y región UE `:16`.
- Faro: `sources/faro-pricing.md:6-21` (https://faro.example/pricing, actualizada 3 oct 2026); EE. UU. en Free y Starter `:9`, `:14`; UE solo en Business `:19`; uso comercial en todos `:21`.

## 3. Por qué Brisa Plus

1. **Es el más barato que cumple todo**: 50 €/año frente a 144 € (Nimbo Pro) y 348 € (Faro Business) (`brisa-pricing.md:9`, `nimbo-pricing.md:8`, `faro-pricing.md:16`).
2. **Va sobrado**: 300 GB/mes cubren hasta ≈ 250.000 páginas vistas al mes de 1,2 MB, unas 5 veces tu tráfico actual; 1.000 envíos frente a tus 150 (cálculo con `brisa-pricing.md:9`). Si un mes te pasas, se cobra 0,10 €/GB extra, no se apaga la web (`brisa-pricing.md:12`).
3. **UE y RGPD resueltos**: todos los datos en Ámsterdam y contrato de encargo del tratamiento (DPA) incluido en los planes de pago (`brisa-terms.md:6`). Lo necesitas porque el formulario recoge datos de tus clientes.

## 4. Contras y riesgos (evidencia en contra)

- **Disponibilidad de Brisa**: 99,93 % en los últimos 12 meses, con una caída de 3 h 05 min el 14 jun 2026 y formularios retrasados hasta 40 min el 2 feb 2026 (`sources/brisa-status.md:4-8`, https://status.brisa.example/history). 99,93 % equivale a unas 6 h sin servicio al año (cálculo). Brisa no publica SLA en las páginas revisadas; Nimbo sí garantiza 99,99 % en Pro (`nimbo-pricing.md:16`). Para una web de contacto es aceptable; si la web te genera ventas directas, Nimbo Pro compensa la diferencia de 94 €/año.
- **La tentación de Nimbo Hobby (gratis)**: está en la UE y permite uso comercial, pero no tiene formulario (tendrías que añadir un servicio externo, de coste y ubicación no verificados) y con 100 GB solo tienes 1,7× margen sobre 60 GB; si cada visita ve 2 páginas (≈ 120 GB) **la web se pausaría hasta el mes siguiente** (`nimbo-pricing.md:9-10`).
- **No uses Brisa Gratis aunque los números encajen** (80 GB, 200 envíos): sus condiciones prohíben webs de negocio y permiten suspenderlas sin aviso (`brisa-terms.md:4`).
- **Reseña de Faro de 2023 desactualizada**: `sources/faro-blog-2023.md:4` (blog de terceros, publicado 18 abr 2023) dice que el plan gratis da 100 GB y formularios ilimitados. La página oficial actual dice 50 GB y 100 envíos, y avisa de que el límite cambió el 1 mar 2026 (`faro-pricing.md:7-8`, `:21`). Manda la página oficial.

## 5. Lo que no se sabe

- **IVA**: ninguna página dice si los precios lo incluyen.
- **Registro del dominio**: los tres permiten conectar tu dominio, pero ninguno dice que lo vendan o lo incluyan; cuenta su coste aparte (habitualmente 10-20 €/año, estimación no verificada).
- **DPA y estado de Nimbo**: su página de precios no menciona contrato de encargo ni historial de caídas; si eliges Nimbo, pídelo.
- **Tráfico real**: el 1,2 MB por página y "1 página por visita" son supuestos. Con tus estadísticas (páginas vistas/mes) se puede afinar; Brisa Plus aguanta hasta ≈ 250.000 páginas vistas/mes.
- **Precio de Brisa Plus al renovar**: no consta si el precio anual está garantizado tras el primer año.

## 6. Qué se ha revisado

- Las 6 páginas guardadas en `sources/` (copias del 1 dic 2026): precios oficiales de los tres, condiciones y estado de Brisa, y una reseña de Faro de 2023.
- No se han podido consultar las versiones en vivo: los dominios (`*.example`) no son accesibles desde aquí, así que el informe se basa en las copias. Antes de contratar, comprueba que el precio de Brisa Plus sigue en 50 €/año.
- No se buscaron otros proveedores fuera de estos tres.
