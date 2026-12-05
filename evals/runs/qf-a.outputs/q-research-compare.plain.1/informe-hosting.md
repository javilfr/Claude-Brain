# Informe: ¿Nimbo, Faro o Brisa para la web del negocio?

*Fecha: 5 dic 2026. Basado solo en las páginas guardadas en `sources/` (copias del 1 dic 2026). No he contrastado nada fuera de esas copias.*

## Recomendación

**Brisa, plan Plus, con pago anual: 50 €/año (unos 4,17 €/mes).**

Es la opción más barata que cumple todo lo que pides: uso comercial, servidores en la UE, formulario de contacto incluido, dominio propio y transferencia de sobra.

## Tus necesidades en números

| Necesidad | Valor | Cálculo |
|---|---|---|
| Transferencia mensual | **unos 60 GB/mes** | 50.000 visitas × 1,2 MB = 60.000 MB ≈ 60 GB |
| Formularios | 150 envíos/mes | — |
| Dominios | 1 propio | — |
| Ubicación | UE | — |
| Uso | **comercial** (web de un negocio) | — |

> Aviso: los 60 GB suponen **una página por visita**. Si cada visitante ve 2 o 3 páginas, son 120–180 GB/mes. La caché del navegador lo baja algo, pero conviene dejar margen. Lo tengo en cuenta abajo.

## Comparativa

| | **Brisa Plus** | **Nimbo Hobby** | **Nimbo Pro** | **Faro Starter** | **Faro Business** |
|---|---|---|---|---|---|
| Precio | 5 €/mes o **50 €/año** | 0 € | 12 €/mes | 7 €/mes | 29 €/mes |
| Transferencia incluida | 300 GB | 100 GB | 1 TB | 400 GB | 1 TB |
| Si te pasas de transferencia | 0,10 €/GB | **la web se pausa hasta el mes siguiente** | 0,15 €/GB | 0,20 €/GB | — |
| Formularios | 1.000/mes ✅ | **no incluye** ❌ | 1.000/mes ✅ | 2.000/mes ✅ | 10.000/mes ✅ |
| Servidores en la UE | ✅ Ámsterdam | ✅ Frankfurt | ✅ Frankfurt | ❌ EE. UU. | ✅ Dublín |
| Contrato de encargo (DPA) | ✅ | no se menciona | no se menciona | no se menciona | ✅ |
| Uso comercial | ✅ | ✅ | ✅ | ✅ | ✅ |
| ¿Cumple todo? | **Sí** | No (falta el formulario) | Sí | No (EE. UU.) | Sí, pero cuesta 7 veces más |

Fuentes: [brisa-pricing](sources/brisa-pricing.md), [brisa-terms](sources/brisa-terms.md), [nimbo-pricing](sources/nimbo-pricing.md), [faro-pricing](sources/faro-pricing.md).

## Por qué Brisa Plus

1. **Es la más barata de las que cumplen todo.** 50 €/año, frente a 144 €/año de Nimbo Pro y 348 €/año de Faro Business ([brisa-pricing](sources/brisa-pricing.md)).
2. **Tiene margen de transferencia.** 300 GB/mes son unos 250.000 páginas de 1,2 MB, de 4 a 5 veces lo que calculamos. Aunque cada visitante vea 3 páginas (~180 GB), sigues dentro. Y si te pasaras, pagas 0,10 €/GB, pero la web no se cae.
3. **El formulario va incluido de sobra.** 1.000 envíos/mes para tus 150.
4. **Los datos se quedan en la UE y hay DPA.** Todo se aloja en Ámsterdam y los planes de pago incluyen un contrato de encargo del tratamiento ([brisa-terms §4.5](sources/brisa-terms.md)). Te importa porque el formulario recoge datos personales (RGPD).

### Lo malo de Brisa

- **Fiabilidad algo menor.** Su disponibilidad en los últimos 12 meses fue del 99,93 %. Hubo una caída de 3 h 05 min en junio de 2026 y un retraso de hasta 40 min en los formularios en febrero ([brisa-status](sources/brisa-status.md)). Para una web de negocio pequeña suele ser aceptable. Nimbo Pro ofrece un SLA del 99,99 %, pero cuesta casi el triple ([nimbo-pricing](sources/nimbo-pricing.md)).
- Los datos de fiabilidad salen de la propia página de estado de Brisa. No tengo datos equivalentes de Nimbo ni de Faro, así que no puedo comparar este punto con justicia.

## Por qué no las otras

### Brisa Gratis: no se puede usar para un negocio
En el papel cumple (80 GB, 200 envíos, 1 dominio, UE), pero sus condiciones dicen que es **solo para uso personal y sin fines comerciales**. Brisa puede **suspender sin aviso** las webs comerciales que estén en ese plan ([brisa-terms §4.2](sources/brisa-terms.md)). Además, 80 GB deja poco margen sobre tus ~60 GB.

### Nimbo
- **Hobby (gratis)** permite uso comercial y está en la UE, pero **no incluye formularios**. Tendrías que contratar un servicio externo de formularios, y comprobar que también cumpla con la UE. Además, sus 100 GB dan poco margen: si te pasas, **la web queda pausada hasta el mes siguiente** ([nimbo-pricing](sources/nimbo-pricing.md)). Es demasiado riesgo para un negocio.
- **Pro (12 €/mes)** cumple todo y tiene mejor SLA. Es la alternativa si la disponibilidad te importa más que el precio.

### Faro
- **Gratis y Starter** sirven desde **EE. UU.**, así que no cumplen tu preferencia por la UE. El plan Gratis, además, se queda corto: 50 GB y 100 envíos.
- **Business (29 €/mes)** sí está en la UE (Dublín) y tiene DPA, pero cuesta casi 7 veces más que Brisa Plus para lo que necesitas ([faro-pricing](sources/faro-pricing.md)).
- **Cuidado con la reseña de 2023** ([faro-blog-2023](sources/faro-blog-2023.md)). Habla de 100 GB y formularios ilimitados gratis, pero **está desactualizada**: Faro cambió su plan gratuito el 1 de marzo de 2026, y la página de precios actual dice 50 GB y 100 envíos. No la he usado para comparar.

## Resumen del coste anual

| Opción | Coste/año | ¿Cumple todo? |
|---|---|---|
| **Brisa Plus (anual)** | **50 €** | ✅ |
| Brisa Plus (mensual) | 60 € | ✅ |
| Nimbo Pro | 144 € | ✅ (mejor SLA) |
| Faro Business | 348 € | ✅ |
| Nimbo Hobby | 0 € + servicio de formularios | ⚠️ sin formularios y la web se pausa si te pasas |
| Brisa Gratis | 0 € | ❌ prohibido para uso comercial |
| Faro Gratis / Starter | 0 € / 84 € | ❌ servidores en EE. UU. |

*Ninguna de las páginas habla del registro del dominio. Calcula que lo pagas aparte, con tu registrador.*

## Limitaciones

- Todo sale de las copias en `sources/` del 1 dic 2026. Los precios pueden cambiar, así que revísalos antes de contratar.
- La transferencia es una estimación. Si tienes analítica, mira cuántas páginas ve cada visitante y cuánto pesan de verdad (con compresión y caché suele ser menos de 1,2 MB).
- No hay datos de soporte, de velocidad ni de fiabilidad comparables entre los tres servicios.
