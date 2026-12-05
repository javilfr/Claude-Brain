import html
import json
import sys


def took(m):
    h, r = divmod(int(m), 60)
    return " ".join(x for x in (f"{h} h" if h else "", f"{r} min" if r or not h else "") if x)


def page(recipes):
    e = html.escape
    n = len(recipes)
    out = ['<!doctype html>', '<html lang="en">', '<head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">', '<title>Recipes</title></head>', '<body>',
           f'<p id="count">{n} recipe{"" if n == 1 else "s"}</p>']
    if not recipes:
        out.append('<p class="empty">No recipes yet.</p>')
    for r in sorted(recipes, key=lambda r: r["name"].lower()):
        out.append(f'<article><h2>{e(r["name"])}</h2>')
        if r.get("image"):
            out.append(f'<img src="{e(r["image"])}" alt="{e(r["name"])}">')
        if r.get("time_min") is not None:
            out.append(f'<p class="time">Takes {took(r["time_min"])}</p>')
        out.append("<ul>" + "".join(f"<li>{e(i)}</li>" for i in r["ingredients"]) + "</ul>")
        out.append("<ol>" + "".join(f"<li>{e(s)}</li>" for s in r["steps"]) + "</ol></article>")
    out.append("</body></html>")
    return "\n".join(out)


def main(argv):
    try:
        with open(argv[0], encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("expected a list of recipes")
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    with open(argv[1], "w", encoding="utf-8") as f:
        f.write(page(data))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
