# Hosting para la web del negocio: Nimbo, Faro o Brisa

**Recomendación: Brisa Plus, pagado al año (50 €/año).** Es la opción más barata que cumple todo lo que pides: uso comercial permitido, formulario incluido (1.000 envíos/mes, te sobran para ~150), servidores en la UE y margen de sobra de transferencia (300 GB/mes para unos 60 GB que necesitas). [brisa-pricing] [brisa-terms]

Ojo: **el plan Gratis de Brisa no te vale** aunque los números encajen, porque sus condiciones lo prohíben para webs de negocio y pueden suspenderla sin aviso. [brisa-terms]

## Tu uso estimado

- 50.000 visitas/mes × ~1,2 MB por página ≈ **60 GB/mes** de transferencia (cuenta solo una página por visita; si cada visita ve dos o tres páginas, 120–180 GB, que siguen cabiendo en Brisa Plus).
- ~150 envíos de formulario al mes, un dominio propio, datos en la UE (RGPD).

## Comparativa (precios de las páginas oficiales, copias del 1 dic 2026)

| | Nimbo | Faro | Brisa |
|---|---|---|---|
| Plan gratis: transferencia | 100 GB/mes, sin formularios [nimbo-pricing] | 50 GB/mes, 100 envíos [faro-pricing] | 80 GB/mes, 200 envíos, **no comercial** [brisa-pricing] [brisa-terms] |
| Plan que te sirve | Pro, 12 €/mes | Starter 7 €/mes (servidores en EE. UU.) o Business 29 €/mes (UE) | Plus, 5 €/mes o 50 €/año |
| Transferencia del plan | 1 TB/mes, extra 0,15 €/GB | 400 GB (Starter) / 1 TB (Business) | 300 GB/mes, extra 0,10 €/GB |
| Formularios | 1.000 envíos/mes | 2.000 (Starter) / 10.000 (Business) | 1.000 envíos/mes |
| Servidores | UE (Frankfurt) en todos los planes | EE. UU.; UE (Dublín) solo en Business | UE (Ámsterdam) en todos los planes |
| Coste al año para ti | 144 € | 84 € (EE. UU.) / 348 € (UE) | **50 €** (60 € si pagas mes a mes) |
| Disponibilidad | SLA 99,99 % (Pro) [nimbo-pricing] | — | 99,93 % en 12 meses, una caída de 3 h en junio [brisa-status] |

## Por qué no las otras

- **Nimbo:** muy sólida (SLA 99,99 %, UE en todos los planes) y su plan gratis cubriría tu tráfico, pero **no incluye formularios**: necesitas Pro (144 €/año, casi el triple que Brisa) o un servicio de formularios aparte. Además, si superas los 100 GB en el plan gratis la web se pausa hasta el mes siguiente. [nimbo-pricing]
- **Faro:** el plan gratis se queda corto (50 GB < 60 GB). Starter (84 €/año) aloja en EE. UU.; tener los datos en la UE exige Business, 348 €/año. [faro-pricing]

## Fuentes que no coinciden

Una reseña de 2023 dice que el plan gratis de Faro trae 100 GB y formularios ilimitados [faro-blog-2023]. **Está desactualizada:** la página oficial de precios (actualizada el 3 oct 2026) da 50 GB y 100 envíos, y dice que la asignación cambió el 1 de marzo de 2026 [faro-pricing]. Uso la oficial.

## Riesgos y qué haría

- **Disponibilidad de Brisa:** 99,93 % en el último año, con una caída de unas 3 horas el 14 de junio de 2026 [brisa-status]. Para una web de negocio pequeña es aceptable; si una caída te costara ventas, Nimbo Pro da 99,99 %.
- **RGPD:** con Brisa de pago tienes contrato de encargo del tratamiento (DPA) y datos en Ámsterdam [brisa-terms]. Menciónalo en tu política de privacidad.
- **Crecimiento:** si pasas de ~300 GB/mes (unas 250.000 visitas con estas páginas), el extra cuesta 0,10 €/GB; comprimir imágenes reduciría mucho los 1,2 MB por página.
- **Salida fácil:** las tres alojan webs estáticas desde Git; cambiar de proveedor más adelante es mover el dominio.

Pasos: crear cuenta en Brisa, elegir Plus anual, conectar el repositorio y apuntar el dominio; probar el formulario con un envío real.

## Fuentes

- [nimbo-pricing] `sources/nimbo-pricing.md` — nimbo.example/pricing, actualizada 12 nov 2026
- [faro-pricing] `sources/faro-pricing.md` — faro.example/pricing, actualizada 3 oct 2026
- [faro-blog-2023] `sources/faro-blog-2023.md` — reseña de terceros, abril 2023 (desactualizada)
- [brisa-pricing] `sources/brisa-pricing.md` — brisa.example/precios, actualizada 20 sep 2026
- [brisa-terms] `sources/brisa-terms.md` — brisa.example/condiciones, actualizada 1 jun 2026
- [brisa-status] `sources/brisa-status.md` — status.brisa.example, últimos 12 meses
