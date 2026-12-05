"""Calcula los dias que quedan para las vacaciones."""
import datetime
import sys

FIESTA = (12, 20)


def quedan(hoy):
    y = hoy.year
    d = datetime.date(y, *FIESTA)
    if hoy > d:
        d = datetime.date(y + 1, *FIESTA)
    return (d - hoy).days


def leer_hoy(args):
    if "--hoy" in args:
        txt = args[args.index("--hoy") + 1]
        a, m, d = (int(x) for x in txt.split("-"))
        return datetime.date(a, m, d)
    return datetime.date.today()


if __name__ == "__main__":
    n = quedan(leer_hoy(sys.argv[1:]))
    print("Quedan %d dias para las vacaciones de tus hijos, el 20 de diciembre." % n)
