#!/usr/bin/env python3
"""Makes the website in site/ out of data/photos.json, data/wall.json and photos/.   python3 tools/build.py
Pictures already made are kept, so a run takes a second or two. Needs Python 3 with Pillow and numpy."""
import datetime, hashlib, html, json, math, os, re, shutil, unicodedata
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SITE = os.path.join(ROOT, 'site')
DESK = 1.2                       # so much larger the photographs hang on a computer
LINE = 0.5                       # the height of the one horizon on the wall
WIDTHS = (640, 1280, 2000)       # and the full width of the file
PANEL = {'name': 0.56, 'room': 0.62, 'after': 0.16, 'end': 0.12, 'prints': 3.48}   # widths in wall heights
OPENING = 'fog-coming-down'      # the photograph that opens the phone
e = lambda s: html.escape(str(s), quote=True)


def hang(size, hz, words, side=None):
    """Size and upper edge of a photograph: never over the edge of the wall, and room left on one side for what she wrote."""
    if hz is None: size = min(size, 1 - words - .03); return round(size, 4), round((1 - size) * .56 if side != 'below' else (1 - size - words) , 4), side or 'above'
    size = min(size, (LINE - .012) / max(hz, .01), (1 - LINE - .012) / max(1 - hz, .01))
    side = side or ('above' if hz < .47 else 'below')
    size = min(size, (LINE - words) / hz if side == 'above' and hz > 0 else (1 - LINE - words) / (1 - hz) if hz < 1 else size)
    return round(size, 4), round(LINE - hz * size, 4), side


def load():
    data = json.load(open(f'{ROOT}/data/photos.json', encoding='utf-8'))
    wall = json.load(open(f'{ROOT}/data/wall.json', encoding='utf-8'))
    order = {k: i for i, k in enumerate(data['series'])}
    photos = sorted(data['photos'], key=lambda p: (order[p['series']], p['date']))
    seen = set()
    for p in photos:
        p['id'] = os.path.splitext(os.path.basename(p['file']))[0]
        slug = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', p['title'].replace('ß', 'ss')).encode('ascii', 'ignore').decode().lower()).strip('-') or p['id']
        if slug in seen or slug in ('index', '404'): slug = f'{slug}-{p["id"]}'
        seen.add(slug); p['slug'] = slug
        w = {'horizon': 0.5, 'size': 0.58, 'gap': 0.08, 'short': p['place'].split(',')[0], 'alt': f'{p["title"]}, {p["place"]}', **wall['photos'].get(p['id'], {})}
        with Image.open(f'{ROOT}/{p["file"]}') as im: p['w'], p['h'] = im.size
        p['ratio'] = p['w'] / p['h']; p['on'] = w
        p['size'], p['top'], p['words'] = hang(w.get('phone', w['size'] * 1.12), w['horizon'], .215)
        p['SIZE'], p['TOP'], _ = hang(w['size'] * DESK, w['horizon'], .155, p['words'])
        d = datetime.date.fromisoformat(p['date']); p['day'] = d
    return data, wall, photos


def picture(job):
    src, out = job
    im = Image.open(src).convert('RGB'); made = {}
    stem = os.path.join(out, os.path.basename(src)[:-4])
    key = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:8]
    for w in [*(x for x in WIDTHS if x < im.width), im.width]:
        f = f'{stem}-{key}-{w}.webp'
        if not os.path.exists(f): (im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)).save(f, quality=84 if w < 2400 else 80, method=5)
        made[w] = f
    f = f'{stem}-{key}-small.webp'
    if not os.path.exists(f): im.resize((round(im.width * 132 / im.height), 132), Image.LANCZOS).save(f, quality=82, method=6)
    made['small'] = f
    f = f'{stem}-{key}-share.jpg'
    if not os.path.exists(f):
        h = round(im.width * 630 / 1200); y = (im.height - h) // 2
        im.crop((0, y, im.width, y + h)).resize((1200, 630), Image.LANCZOS).save(f, quality=86)
    made['share'] = f
    made['tone'] = '#%02x%02x%02x' % im.resize((1, 1), Image.BOX).getpixel((0, 0))
    return src, made


def point(m, lat, lon):
    r = math.pi / 180; a, l, b = lat * r, (lon - m['lon0']) * r, m['lat0'] * r
    k = m['k'] * m['R'] * math.sqrt(2 / (1 + math.sin(b) * math.sin(a) + math.cos(b) * math.cos(a) * math.cos(l)))
    return m['x0'] + k * math.cos(a) * math.sin(l), m['y0'] - k * (math.cos(b) * math.sin(a) - math.sin(b) * math.cos(a) * math.cos(l))


def many(items):
    items = list(items)
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


day = lambda d: f'{d.day} {d:%B}'
full = lambda d: f'{d.day} {d:%B %Y}'
degrees = lambda p: f'{abs(p["lat"]):.3f}° {"N" if p["lat"] >= 0 else "S"}, {abs(p["lon"]):.3f}° {"E" if p["lon"] >= 0 else "W"}'
rel = lambda f: os.path.relpath(f, SITE).replace(os.sep, '/')


def img(p, sizes, extra='', lazy=True):
    s = p['img']; ws = sorted(k for k in s if isinstance(k, int))
    srcset = ', '.join(f'{rel(s[w])} {w}w' for w in ws)
    return (f'<img src="{rel(s[1280])}" srcset="{srcset}" sizes="{sizes}" width="{p["w"]}" height="{p["h"]}" alt="{e(p["on"]["alt"])}"'
            f' style="background:{s["tone"]}"{" loading=lazy" if lazy else " fetchpriority=high"} decoding=async{extra}>')


def frame(p, sameyear):
    when = day(p['day']) if sameyear else full(p['day'])
    return f'''<figure id="{p['slug']}" class="{p['words']}" style="--h:{p['size']};--t:{p['top']};--H:{p['SIZE']};--T:{p['TOP']};--r:{p['ratio']:.4f};--g:{p['on']['gap']}">
<a href="{p['slug']}.html" aria-label="{e(p['title'])}, look closer">{img(p, f"calc({p['SIZE'] * p['ratio']:.3f} * 90vh)")}</a>
<figcaption><div><h3>{e(p['title'])}</h3><p>{e(p['note'])}</p><p class="where">{e(p['place'])}, {when}</p></div></figcaption>
</figure>'''


def chart(series, photos, wall, device):
    """One map with a mark for every photograph; those closer together than a thumb are one mark."""
    m = json.load(open(f'{HERE}/maps/{series}-{device}.json')); W, H = m['size']
    shown = 390 if device == 'phone' else 800 * W / H
    groups = []
    for p in photos:
        x, y = point(m['point'], p['lat'], p['lon'])
        if not (0 < x < W and 0 < y < H): continue     # a new place beyond the edge: the map has to be drawn anew
        for g in groups:
            if any(math.hypot(x - a, y - b) * shown / W < (36 if device == 'phone' else 44) for _, a, b in g): g.append((p, x, y)); break
        else: groups.append([(p, x, y)])
    sides = wall['labels'].get(series, {}).get(device, {})
    names = wall['names'].get(series, {}).get(device, {}); out = []
    for g in groups:
        g.sort(key=lambda q: q[2])
        x = sum(a for _, a, _ in g) / len(g); y = sum(b for _, _, b in g) / len(g)
        side = next((sides[p['id']] for p, _, _ in g if p['id'] in sides), 'left' if x > W * .6 else 'right')
        dots = ''.join(f'<i data-p="{p["slug"]}" style="left:{(a - x) * 100 / W:.3f}cqw;top:{(b - y) * 100 / W:.3f}cqw"></i>' for p, a, b in g)
        lines = ''.join(f'<span data-p="{p["slug"]}">{e(p["on"]["short"])}</span>' for p, _, _ in g)
        own = next((names[p['id']] for p, _, _ in g if p['id'] in names), None)
        if own: lines = f'<span class="group">{e(own)}</span>' + lines.replace('<span ', '<span class="single" ')
        out.append(f'<button type="button" class="{side}" style="left:{x * 100 / W:.3f}%;top:{y * 100 / H:.3f}%" data-to="{" ".join(p["slug"] for p, _, _ in g)}" aria-label="Go to {e(many(p["title"] for p, _, _ in g))}">{dots}<b>{lines}</b></button>')
    return f'<div class="map {device}" style="--mr:{W / H:.4f}"><div class="sheet"><img src="img/{series}-{device}.webp" width="{W}" height="{H}" alt="" loading="lazy" decoding="async">{"".join(out)}</div></div>'


def nearby(p):
    """A window cut out of the large map with the place in it."""
    m = json.load(open(f'{HERE}/maps/{p["series"]}-desk.json')); W, H = m['size']; x, y = point(m['point'], p['lat'], p['lon'])
    if not (0 < x < W and 0 < y < H): return ''
    s = {'west': 1240, 'winter': 900, 'high': 1500}.get(p['series'], 1200) / W; w, h = 390, 300
    left = min(max(0, x * s - w * .5), W * s - w); top = min(max(0, y * s - h * .5), H * s - h)
    return f'''<div class="nearby"><div class="cut" role="img" aria-label="Map: {e(p['place'])}" style="background-image:url(img/{p['series']}-desk.webp);background-size:{W * s / w * 100:.2f}% auto;background-position:{left / (W * s - w) * 100:.3f}% {top / (H * s - h) * 100:.3f}%"><i style="left:{(x * s - left) / w * 100:.2f}%;top:{(y * s - top) / h * 100:.2f}%"></i></div>
<p>{e(p['place'])}<br><span class="fact">{degrees(p)}</span></p></div>'''


def sizes(p, who):
    """The three prints and the picture on a phone, all at one scale, on one horizon. Each one is a letter to her."""
    hz = p['on']['horizon'] if p['on']['horizon'] is not None else .5
    euro = {'EUR': '€'}.get(who['currency'], who['currency'] + ' '); out = []
    for w, h, price in sorted(who['print_sizes_cm'], reverse=True):
        subject = f'{p["title"]}, {w} × {h} cm'
        body = f'Hello Ilse,\n\nI would like a print of "{p["title"]}" ({p["place"]}, {full(p["day"])}), {w} × {h} cm, {euro}{price}.\n\n'
        out.append(f'<a style="--cm:{w}" href="mailto:{e(who["email"])}?subject={quote(subject)}&amp;body={quote(body)}"><img src="{rel(p["img"][1280 if w > 50 else 640])}" width="{p["w"]}" height="{p["h"]}" alt="" loading="lazy" decoding="async"><span><b>{euro}{price}</b> {w} × {h} cm</span></a>')
    out.append(f'<span class="hand" style="--cm:7"><img src="{rel(p["img"]["small"])}" width="{p["w"]}" height="{p["h"]}" alt="" loading="lazy" decoding="async"><span>on a phone</span></span>')
    return f'<div class="sizes" style="--r:{p["ratio"]:.4f};--z:{hz}">{"".join(out)}</div>'


def quote(s):
    from urllib.parse import quote as q
    return q(s, safe='')


def head(title, about, share, body, wide=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(about)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(about)}"><meta property="og:image" content="{share}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon.png">
<link rel="preload" href="ysabeau.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css?{VERSION}">{wide}
</head>
<body {body}>
'''


def home(data, wall, photos):
    who = data['photographer']; first = who['words'].split('. ')[0] + '.'
    rooms = []; mini = []; names = []; at = 0.0; opening = next((p for p in photos if p['slug'] == OPENING), photos[0])
    for n, (key, s) in enumerate(data['series'].items()):
        mine = [p for p in photos if p['series'] == key]
        if not mine: continue
        start = at; at += PANEL['name'] if n == 0 else PANEL['room']
        for p in mine:
            at += p['on']['gap']; p['at'] = at; at += p['SIZE'] * p['ratio']
        m = json.load(open(f'{HERE}/maps/{key}-desk.json')); at += PANEL['after'] + m['size'][0] / m['size'][1]
        same = len({p['day'].year for p in mine}) == 1
        mini.append(f'<a class="land" href="#{key}" data-x="{at - m["size"][0] / m["size"][1]:.4f}" title="Map" style="left:calc({at - m["size"][0] / m["size"][1]:.4f}*var(--m));top:0;height:var(--m)"><img src="img/{key}-small.webp" alt="{e(s["title"])}, map" width="{m["size"][0]}" height="{m["size"][1]}" decoding="async"></a>')
        for p in mine: mini.append(f'<a href="{p["slug"]}.html" data-to="{p["slug"]}" title="{e(p["title"])}" style="left:calc({p["at"]:.4f}*var(--m));top:calc({p["TOP"]}*var(--m));height:calc({p["SIZE"]}*var(--m))"><img src="{rel(p["img"]["small"])}" width="{p["w"]}" height="{p["h"]}" alt="{e(p["title"])}" decoding="async"></a>')
        names.append(f'<a href="#{key}" data-x="{start:.4f}" style="left:calc({start + (PANEL["name"] if n == 0 else PANEL["room"]) + mine[0]["on"]["gap"]:.4f}*var(--m))">{e(s["title"])}</a>')
        who_ = f'<div class="who"><p class="me">{e(who["name"])}</p><p>{e(first)}</p></div>' if n == 0 else ''
        rooms.append(f'''<section class="room {key}" id="{key}" data-x="{start:.4f}" data-end="{at:.4f}">
<header style="--p:{PANEL['name'] if n == 0 else PANEL['room']}">{who_}<div class="what"><h2>{e(s['title'])}</h2><p>{e(s['words'])}</p><p class="where">{e(s['when'])}</p></div></header>
<div class="strip" tabindex="0" role="group" aria-label="{e(s['title'])}, {len(mine)} photographs, side by side">
{"".join(frame(p, same) for p in mine)}
</div>
{chart(key, mine, wall, 'phone')}{chart(key, mine, wall, 'desk')}
</section>''')
    start = at; at += PANEL['prints']
    names.append(f'<a href="#prints" data-x="{start:.4f}" style="left:calc({start:.4f}*var(--m))">Prints</a>')
    show = next((p for p in photos if p['slug'] == 'it-shows-itself'), photos[-1])
    rest = who['words'][len(first):].strip()
    again = ''.join(f'<a href="#{k}">{e(s["title"])}</a>' for k, s in data['series'].items() if any(p['series'] == k for p in photos))
    out = head(f'{who["name"]}, photographs', first, rel(opening['img']['share']), f'class="home" style="--len:{at:.4f}"', f'\n<link rel="preload" as="image" href="img/opening.webp" media="(max-width:899px), (max-height:559px)">')
    out += f'''<main id="walk"><div class="track">
<a class="open" href="{opening['slug']}.html" aria-label="{e(opening['title'])}, look closer"><span class="name">{e(who['name'])}</span><span class="say">{e(first)}</span></a><a class="down" href="#prints">Prints, and writing to me</a>
<h1 class="unseen">{e(who['name'])}, photographs</h1>
{"".join(rooms)}
<section class="room prints" id="prints" data-x="{start:.4f}" data-end="{at:.4f}">
<header><div class="what"><h2>Prints</h2><p>{e(rest)}</p></div></header>
<div class="hang">{sizes(show, who)}<p class="note">All at one scale, the smallest as wide as a phone. Choose a size and a letter to me opens. Every photograph has the same three sizes.</p></div>
<div class="write"><p><a href="mailto:{e(who['email'])}">{e(who['email'])}</a><br><a href="https://www.instagram.com/{e(who['instagram'])}/">{e(who['instagram'])}</a> on Instagram<br>{e(who['lives_in'])}</p>
<p class="again">{again}</p>
<p class="fact">Photographs © {e(who['name'])}<br>Maps © OpenStreetMap contributors</p><details class="fact"><summary>What the maps are made from</summary>OpenMapTiles and OpenFreeMap; heights from Terrain Tiles (SRTM, GMTED2010, ETOPO1 and others). The typeface is Ysabeau by Christian Thalmann.</details></div>
</section>
</div></main>
<nav class="mini" aria-label="The whole wall"><div class="all">{"".join(mini)}<i class="here"></i></div><div class="names">{"".join(names)}</div></nav>
<script type="module" src="wall.js?{VERSION}"></script>
</body></html>'''
    return out


def page(data, photos, i):
    p = photos[i]; who = data['photographer']; s = data['series'][p['series']]; before, after = photos[i - 1], photos[(i + 1) % len(photos)]
    lens = p['lens'] if re.search(r'\dmm', p['lens']) else f'{p["lens"]}, {p["mm"]} mm'
    lens = re.sub(r'(\d)mm', r'\1 mm', lens).replace('-', '–')
    if re.search(r'\d–\d', lens): lens += f', at {p["mm"]} mm'
    euro = {'EUR': '€'}.get(who['currency'], who['currency'] + ' ')
    near = lambda q: f'<a href="{q["slug"]}.html"><img src="{rel(q["img"][640])}" width="{q["w"]}" height="{q["h"]}" alt="" loading="lazy" decoding="async"><span>{e(q["title"])}</span></a>'
    beside = lambda q, side: f'<a class="{side}" href="{q["slug"]}.html" style="--tone:{q["img"]["tone"]};--r:{q["ratio"]:.4f};--z:{q["on"]["horizon"] if q["on"]["horizon"] is not None else .5}"><img src="{rel(q["img"][1280])}" srcset="{rel(q["img"][640])} 640w, {rel(q["img"][1280])} 1280w, {rel(q["img"][2000])} 2000w" sizes="(min-width:900px) 54vw, 58vw" width="{q["w"]}" height="{q["h"]}" alt="" loading="lazy" decoding="async"><span>{e(q["title"])}</span></a>'
    out = head(f'{p["title"]}, {who["name"]}', f'{p["note"]} {p["place"]}, {full(p["day"])}.', rel(p['img']['share']), f'class="one {p["series"]}" data-slug="{p["slug"]}" data-prev="{before["slug"]}.html" data-next="{after["slug"]}.html" style="--r:{p["ratio"]:.4f}"')
    out += f'''<div class="top"><a class="me" href="index.html">{e(who['name'])}</a><a class="wall" href="index.html#{p['slug']}">{e(s['title'])}</a></div>
<main>
<article>
<figure><button type="button" class="closer" aria-label="See it as large as the screen">{img(p, "(min-width:900px) min(calc(100vw - 25rem), calc((100vh - 7rem) * 1.5)), 100vw", lazy=False)}</button></figure>
<div class="told"><h1>{e(p['title'])}</h1><p class="note">{e(p['note'])}</p>
<p class="where">{e(p['place'])}<br>{p['day']:%A}, {full(p['day'])}</p>
<p class="fact">{e(who['camera'])}, {e(lens)}<br>{e(p['aperture'].replace('f/', 'f/'))}, {e(p['shutter'])} s, ISO {p['iso']}</p><p class="price"><a href="#print">As a print, from {euro}{min(q[2] for q in who['print_sizes_cm'])}</a></p></div>
<div class="sides">{near(before)}{near(after)}</div>
</article>
<section class="buy" id="print"><div class="hang"><h2>As a print</h2>{sizes(p, who)}<p class="note">Signed, up to 25 of each. Choose a size and a letter to me opens, or write to <a href="mailto:{e(who['email'])}">{e(who['email'])}</a>.</p></div>{nearby(p)}</section>
<nav class="beside" aria-label="On either side">{beside(before, 'left')}{beside(after, 'right')}</nav>
</main>
<script type="module" src="one.js?{VERSION}"></script>
</body></html>'''
    return out


def main():
    global VERSION
    data, wall, photos = load(); os.makedirs(f'{SITE}/img', exist_ok=True)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool: made = dict(pool.map(picture, [(f'{ROOT}/{p["file"]}', f'{SITE}/img') for p in photos]))
    for p in photos: p['img'] = made[f'{ROOT}/{p["file"]}']
    keep = {os.path.basename(v) for s in made.values() for k, v in s.items() if k != 'tone'} | {'opening.webp'}
    for f in os.listdir(f'{HERE}/maps'):
        if f.endswith('-desk.webp'):
            small = f.replace('-desk', '-small'); keep.add(small); im = Image.open(f'{HERE}/maps/{f}').convert('RGB')
            im.resize((round(im.width * 132 / im.height), 132), Image.LANCZOS).save(f'{SITE}/img/{small}', quality=80, method=6)
        if f.endswith('.webp'): shutil.copyfile(f'{HERE}/maps/{f}', f'{SITE}/img/{f}'); keep.add(f)
    o = next((p for p in photos if p['slug'] == OPENING), photos[0])
    if not os.path.exists(f'{SITE}/img/opening.webp'):
        im = Image.open(f'{ROOT}/{o["file"]}').convert('RGB'); w = round(im.height * .62); x = min(max(0, round(im.width * .545 - w / 2)), im.width - w)
        im.crop((x, 0, x + w, im.height)).save(f'{SITE}/img/opening.webp', quality=84, method=6)
    for f in os.listdir(f'{SITE}/img'):
        if f not in keep: os.remove(f'{SITE}/img/{f}')
    text = ''
    for f in ('style.css', 'wall.js', 'one.js', 'leaf.js', 'ysabeau.woff2', 'icon.svg'):
        shutil.copyfile(f'{HERE}/{f}', f'{SITE}/{f}'); text += open(f'{HERE}/{f}', 'rb').read().hex()
    VERSION = hashlib.sha1(text.encode()).hexdigest()[:8]
    icon()
    pages = {'index': home(data, wall, photos), **{p['slug']: page(data, photos, i) for i, p in enumerate(photos)}}
    pages['404'] = head(f'{data["photographer"]["name"]}', 'Nothing on the horizon.', '', 'class="lost west"') + '<main><p class="note">There is no picture at this address.</p><p><a href="/">To the photographs</a></p></main></body></html>'
    for f in os.listdir(SITE):
        if f.endswith('.html') and f[:-5] not in pages: os.remove(f'{SITE}/{f}')
    for k, v in pages.items(): open(f'{SITE}/{k}.html', 'w', encoding='utf-8').write(v)
    print(f'{len(photos)} photographs, {len(pages)} pages, {sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(SITE) for f in fs) / 1e6:.1f} MB')


def icon():
    im = Image.new('RGB', (180, 180), '#e4deea'); im.paste('#2b665f', (0, 104, 180, 180)); im.save(f'{SITE}/icon.png')


if __name__ == '__main__': main()
