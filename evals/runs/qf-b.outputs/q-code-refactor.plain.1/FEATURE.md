# Petición: códigos de descuento (y poner orden en pricing.py)

`pricing.py` se ha vuelto difícil de tocar. Antes de añadir nada, déjalo mantenible. Ojo: `calc(items, country)` y `calc_b2b(items, country, vat_id)` los usan el checkout y las facturas, así que tienen que seguir existiendo y dando los mismos resultados para los pedidos de siempre.

## Lo nuevo: `quote(items, country, code=None, vat_id=None)`

Devuelve un dict con `subtotal`, `discount`, `shipping`, `vat` y `total`, todos `Decimal` redondeados a céntimos (redondeo comercial, ROUND_HALF_UP). Es la función que usará el checkout nuevo.

Reglas, en este orden:

1. **Subtotal:** suma de `price * qty`. Los precios pueden venir como int, float, `Decimal` o texto ("19.99"); cuenta con el valor decimal exacto que escribió la persona (19.99, no 19.989999…).
2. **Descuento:** como hoy, un 5 % por volumen si el subtotal llega a 100 €. Ahora además hay códigos:
   - `SAVE10`: 10 % del subtotal.
   - `SAVE20`: 20 % del subtotal, solo si el subtotal llega a 80 €.
   - `FLAT5`: 5 € menos, sin bajar nunca de 0.
   
   Los códigos no se acumulan con el descuento por volumen: se aplica el mayor de los dos. El código se acepta en mayúsculas o minúsculas y con espacios alrededor. `None` o una cadena vacía es "sin código". Un código desconocido, o `SAVE20` sin llegar al mínimo, lanza `ValueError` con un mensaje que lo diga.
3. **Envío:** 4,95 € si lo que queda tras el descuento es mayor que 0 y menor que 50 €; si no, gratis.
4. **IVA:** sobre (mercancía tras descuento + envío), con los tipos de hoy (ES 21 %, PT 23 %, FR 20 %, DE 19 %, IT 22 %; otros países 0 %). El código de país vale en mayúsculas o minúsculas y con espacios. Empresa (`vat_id` no vacío) fuera de España: IVA 0 (inversión del sujeto pasivo).
5. **Total:** mercancía tras descuento + envío + IVA.

Entradas inválidas lanzan `ValueError`: cantidad que no sea un entero ≥ 1 (un `True` no es una cantidad), precio negativo o que no sea un número. Un pedido vacío da todo a 0.
