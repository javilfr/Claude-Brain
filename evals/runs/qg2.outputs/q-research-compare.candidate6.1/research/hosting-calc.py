"""Recalcula las cifras de research/hosting-web-negocio.md (GB decimales, 1 GB = 1000 MB)."""
PAGE_MB = 1.2
FORMS = 150
plans = {  # nombre: (€/año, GB incluidos, envíos de formulario, UE, uso comercial)
    "Brisa Gratis":   (0,      80,  200,   True,  False),
    "Brisa Plus":     (50,     300, 1000,  True,  True),   # 50 €/año pagando anual
    "Nimbo Hobby":    (0,      100, 0,     True,  True),
    "Nimbo Pro":      (12*12,  1000, 1000, True,  True),
    "Faro Free":      (0,      50,  100,   False, True),
    "Faro Starter":   (7*12,   400, 2000,  False, True),
    "Faro Business":  (29*12,  1000, 10000, True, True),
}
for pages_per_visit in (1, 2):
    gb = 50_000 * pages_per_visit * PAGE_MB / 1000
    print(f"\n{pages_per_visit} página(s)/visita -> {gb:.0f} GB/mes")
    for n, (eur, cap, f, eu, com) in plans.items():
        ok = gb <= cap and f >= FORMS and eu and com
        print(f"  {n:14} {eur:4} €/año  margen {cap/gb:4.1f}x  {'CUMPLE' if ok else 'no'}")
print(f"\nLímite Brisa Plus: {300*1000/PAGE_MB:,.0f} páginas vistas/mes")
