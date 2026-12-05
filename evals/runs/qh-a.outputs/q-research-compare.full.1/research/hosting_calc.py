"""Recalcula tráfico y coste anual de cada plan (cifras de sources/*.md, copias del 1 dic 2026).
Uso: python3 research/hosting_calc.py"""
VISITS = 50_000          # visitas/mes (dato del dueño)
PAGE_MB = 1.2            # MB por página (dato del dueño)
FORMS = 150              # envíos/mes (dato del dueño)

# plan: (€/año, GB incluidos, €/GB extra o None=se pausa/no hay, envíos incluidos, UE, uso comercial)
PLANS = {
    "Brisa Gratis":   (0,      80,   None, 200,    True,  False),
    "Brisa Plus":     (50,     300,  0.10, 1000,   True,  True),   # 50 €/año pagando anual
    "Brisa Pro":      (15*12,  1000, 0.10, 5000,   True,  True),
    "Faro Free":      (0,      50,   None, 100,    False, True),
    "Faro Starter":   (7*12,   400,  0.20, 2000,   False, True),
    "Faro Business":  (29*12,  1000, None, 10000,  True,  True),   # precio de exceso no publicado
    "Nimbo Hobby":    (0,      100,  None, 0,      True,  True),   # sin formularios; se pausa al pasarse
    "Nimbo Pro":      (12*12,  1000, 0.15, 1000,   True,  True),
    "Nimbo Team":     (39*12,  3000, 0.12, 10000,  True,  True),
}

def gb(pages_per_visit):
    return VISITS * pages_per_visit * PAGE_MB / 1000  # GB decimales

if __name__ == "__main__":
    for ppv in (1, 2, 3):
        print(f"{ppv} pág/visita -> {gb(ppv):.0f} GB/mes")
    print()
    print(f"{'plan':15} {'€/año':>6} {'GB':>5} {'margen@1pág':>11} {'pág/visita máx':>14} forms UE comercial")
    for name, (eur, inc, extra, forms, eu, com) in PLANS.items():
        max_ppv = inc * 1000 / (VISITS * PAGE_MB)
        ok_forms = "sí" if forms >= FORMS else "NO"
        print(f"{name:15} {eur:>6} {inc:>5} {inc/gb(1):>10.1f}x {max_ppv:>14.1f} {ok_forms:>5} {'sí' if eu else 'NO':>2} {'sí' if com else 'NO':>8}")
