import argparse
import sys
from datetime import date


def dias_faltan(hoy, mes=12, dia=20):
    meta = date(hoy.year, mes, dia)
    if meta < hoy:
        meta = date(hoy.year + 1, mes, dia)
    return (meta - hoy).days


def main(argv=None):
    ap = argparse.ArgumentParser(description="Cuántos días faltan para las vacaciones de los niños (20 de diciembre).")
    ap.add_argument("--hoy", help="fecha de hoy en formato AAAA-MM-DD (para probar)")
    a = ap.parse_args(argv)
    try:
        hoy = date.fromisoformat(a.hoy) if a.hoy else date.today()
    except ValueError:
        print("La fecha no es válida. Usa el formato AAAA-MM-DD, por ejemplo 2025-06-15.")
        return 2
    n = dias_faltan(hoy)
    if n == 0:
        print("¡Hoy empiezan las vacaciones de los niños!")
    elif n == 1:
        print("Falta 1 día para las vacaciones de los niños.")
    else:
        print(f"Faltan {n} días para las vacaciones de los niños.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
